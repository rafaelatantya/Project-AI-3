"""Modul persiapan data, audit atribut, dan konversi fakta UCI Nursery.

Menangani pemuatan dataset UCI Nursery secara reprodusibel, validasi &
normalisasi domain nilai atribut, audit empiris distribusi dan ekuivalensi,
serta konversi baris data menjadi representasi fakta predikat untuk mesin
inferensi sistem pakar Topik 3 KOM1327.
"""

from __future__ import annotations

import csv
import math
import re
import urllib.request
import zipfile
from itertools import product
from pathlib import Path
from typing import Any, Mapping

import pandas as pd

RANDOM_SEED = 42
UCI_NURSERY_ZIP_URL = "https://archive.ics.uci.edu/static/public/76/nursery.zip"

FEATURE_COLUMNS: list[str] = [
    "parents",
    "has_nurs",
    "form",
    "children",
    "housing",
    "finance",
    "social",
    "health",
]
ALL_COLUMNS: list[str] = [*FEATURE_COLUMNS, "label_original"]

VALID_DOMAIN: dict[str, tuple[str, ...]] = {
    "parents": ("usual", "pretentious", "great_pret"),
    "has_nurs": ("proper", "less_proper", "improper", "critical", "very_crit"),
    "form": ("complete", "completed", "incomplete", "foster"),
    "children": ("1", "2", "3", "more"),
    "housing": ("convenient", "less_conv", "critical"),
    "finance": ("convenient", "inconv"),
    "social": ("nonprob", "slightly_prob", "problematic"),
    "health": ("recommended", "priority", "not_recom"),
}

# Normalisasi anomali dokumentasi (nursery.names tertulis 'non-prob', data aktual 'nonprob')
VALUE_ALIASES: dict[str, dict[str, str]] = {
    "social": {"non-prob": "nonprob"},
}

LABEL_4CLASS_MAP: dict[str, str] = {
    "not_recom": "not_recom",
    "recommend": "recommend",
    "very_recom": "recommend",
    "priority": "priority",
    "spec_prior": "spec_prior",
}

_FACT_PATTERN = re.compile(r"^([a-z_]+)\(([a-z0-9_]+)\)$")


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    if isinstance(value, str) and value.strip().lower() in {"", "nan", "none", "null", "?"}:
        return True
    return pd.isna(value)


def ensure_nursery_data(
    data_dir: str | Path = "data",
    auto_download: bool = False,
) -> Path:
    """Memastikan berkas ``nursery.data`` tersedia pada direktori target."""
    target_dir = Path(data_dir)
    data_file = target_dir / "nursery.data"
    if data_file.exists():
        return data_file

    if not auto_download:
        raise FileNotFoundError(
            f"Berkas dataset tidak ditemukan di '{data_file}'. "
            "Letakkan nursery.data di folder data/ atau aktifkan auto_download=True."
        )

    target_dir.mkdir(parents=True, exist_ok=True)
    zip_path = target_dir / "nursery.zip"
    urllib.request.urlretrieve(UCI_NURSERY_ZIP_URL, zip_path)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(target_dir)
    if zip_path.exists():
        zip_path.unlink()

    if not data_file.exists():
        raise FileNotFoundError(f"Ekstraksi selesai tetapi '{data_file}' tidak ditemukan.")
    return data_file


def _validate_unique_feature_names(names: pd.Index) -> None:
    """Tolak fitur berulang sebelum nilai dapat hilang saat konversi dictionary."""
    duplicates = sorted(set(names[names.duplicated()]) & set(FEATURE_COLUMNS))
    if duplicates:
        raise ValueError(f"Atribut fitur duplikat tidak diizinkan: {', '.join(duplicates)}.")


def normalize_record(
    record: Mapping[str, Any],
    strict: bool = True,
) -> dict[str, str]:
    """Membersihkan nilai atribut, memetakan alias, dan memvalidasi domain.

    Nilai kosong/None/NaN diabaikan agar mendukung fakta parsial (mis. TC-07).
    """
    if isinstance(record, pd.Series):
        _validate_unique_feature_names(record.index)
    normalized: dict[str, str] = {}
    for col in FEATURE_COLUMNS:
        if col not in record:
            continue
        raw_val = record[col]
        if _is_missing(raw_val):
            continue

        val = str(raw_val).strip()
        aliases = VALUE_ALIASES.get(col, {})
        val = aliases.get(val, val)

        if strict and val not in VALID_DOMAIN[col]:
            raise ValueError(
                f"Nilai tidak valid untuk atribut '{col}': '{val}'. "
                f"Domain valid: {VALID_DOMAIN[col]}"
            )
        normalized[col] = val

    return normalized


def load_nursery_dataset(
    data_path: str | Path = "data/nursery.data",
    auto_download: bool = False,
) -> pd.DataFrame:
    """Memuat UCI Nursery Dataset, membersihkan baris kosong, dan memvalidasi kolom."""
    path = Path(data_path)
    if not path.exists():
        path = ensure_nursery_data(path.parent, auto_download=auto_download)

    # Periksa field mentah sebelum Pandas dapat memakai kolom berlebih sebagai indeks.
    with path.open(encoding="utf-8", newline="") as source:
        lines = source.readlines()
        reader = csv.reader(lines)
        record_start = 0
        for fields in reader:
            line_number = record_start + 1
            raw_record = lines[record_start:reader.line_num]
            record_start = reader.line_num
            if not any(line.strip() for line in raw_record):
                continue
            if len(fields) != len(ALL_COLUMNS):
                raise ValueError(
                    f"Jumlah field CSV tidak valid pada baris {line_number} "
                    f"di '{path}': diharapkan {len(ALL_COLUMNS)}, "
                    f"ditemukan {len(fields)}."
                )

    df = pd.read_csv(
        path,
        header=None,
        names=ALL_COLUMNS,
        dtype=str,
        skip_blank_lines=True,
        keep_default_na=False,
    )

    if df.shape[1] != len(ALL_COLUMNS):
        raise ValueError(f"Jumlah kolom diharapkan {len(ALL_COLUMNS)}, ditemukan {df.shape[1]}.")

    for col in ALL_COLUMNS:
        df[col] = df[col].str.strip()
        if col in VALUE_ALIASES:
            df[col] = df[col].replace(VALUE_ALIASES[col])

    # Hapus baris sisa jika seluruh kolom kosong
    df = df[~(df[ALL_COLUMNS] == "").all(axis=1)].reset_index(drop=True)

    # Validasi domain seluruh atribut dan label asli
    for col in FEATURE_COLUMNS:
        invalid = set(df[col].unique()) - set(VALID_DOMAIN[col])
        if invalid:
            raise ValueError(f"Nilai tidak valid pada kolom '{col}': {sorted(invalid)}")

    invalid_labels = set(df["label_original"].unique()) - set(LABEL_4CLASS_MAP.keys())
    if invalid_labels:
        raise ValueError(f"Label asli tidak dikenal: {sorted(invalid_labels)}")

    df["label_4class"] = df["label_original"].map(LABEL_4CLASS_MAP)
    return df


def _conditional_class_distribution(
    df_subset: pd.DataFrame,
    col: str,
    val: str,
) -> dict[str, int]:
    sub = df_subset[df_subset[col] == val]
    counts = sub["label_4class"].value_counts().to_dict()
    return {k: int(counts[k]) for k in sorted(counts)}


def _audit_paired_equivalence(
    df_subset: pd.DataFrame,
    attribute: str,
    left_value: str,
    right_value: str,
) -> dict[str, Any]:
    """Cocokkan satu-lawan-satu pada domain health != not_recom.

    Pasangan diharapkan berasal dari domain, termasuk kunci yang kedua sisinya
    hilang. Duplikat tetap ambigu walaupun labelnya sama. Contoh dibatasi lima.
    """
    match_columns = [col for col in FEATURE_COLUMNS if col != attribute]
    domains = [
        tuple(v for v in VALID_DOMAIN[col] if col != "health" or v != "not_recom")
        for col in match_columns
    ]
    expected_pairs = math.prod(len(domain) for domain in domains)
    selected = df_subset[df_subset[attribute].isin((left_value, right_value))]
    legal = selected[FEATURE_COLUMNS].isin(VALID_DOMAIN).all(axis=1)
    groups: dict[str, dict[tuple[str, ...], list[dict[str, Any]]]] = {
        left_value: {}, right_value: {}
    }
    for record in selected[legal].to_dict(orient="records"):
        key = tuple(record[col] for col in match_columns)
        groups[record[attribute]].setdefault(key, []).append(record)

    label_domains = {
        "label_original": set(LABEL_4CLASS_MAP),
        "label_4class": set(LABEL_4CLASS_MAP.values()),
    }
    label_results = {
        col: {"same_pairs": 0, "different_pairs": 0,
              "unavailable_label_pairs": 0, "difference_examples": []}
        for col in label_domains
    }
    compared = missing = ambiguous = 0
    missing_examples: list[dict[str, Any]] = []
    ambiguous_examples: list[dict[str, Any]] = []
    for key in product(*domains):
        left = groups[left_value].get(key, [])
        right = groups[right_value].get(key, [])
        is_missing = not left or not right
        is_ambiguous = len(left) > 1 or len(right) > 1
        context = dict(zip(match_columns, key))
        counts = {left_value: len(left), right_value: len(right)}
        if is_missing:
            missing += 1
            if len(missing_examples) < 5:
                missing_examples.append({"features": context, "row_counts": counts})
        if is_ambiguous:
            ambiguous += 1
            if len(ambiguous_examples) < 5:
                ambiguous_examples.append({"features": context, "row_counts": counts})
        if is_missing or is_ambiguous:
            continue
        compared += 1
        for col, domain in label_domains.items():
            result = label_results[col]
            lhs, rhs = left[0][col], right[0][col]
            if _is_missing(lhs) or _is_missing(rhs) or lhs not in domain or rhs not in domain:
                result["unavailable_label_pairs"] += 1
            elif lhs == rhs:
                result["same_pairs"] += 1
            else:
                result["different_pairs"] += 1
                if len(result["difference_examples"]) < 5:
                    result["difference_examples"].append(
                        {"features": context, left_value: lhs, right_value: rhs}
                    )

    for result in label_results.values():
        available = result["same_pairs"] + result["different_pairs"]
        result["agreement_pct"] = (
            100.0 * result["same_pairs"] / available if available else None
        )
        result["is_fully_equivalent"] = (
            compared == expected_pairs
            and result["same_pairs"] == expected_pairs
            and not bool((~legal).any())
        )
    return {
        "attribute": attribute,
        "values": [left_value, right_value],
        "scope": "health != not_recom; valid feature domains",
        "match_columns": match_columns,
        "expected_pairs": expected_pairs,
        "compared_pairs": compared,
        # Missing dan ambigu dapat tumpang tindih pada kunci yang sama.
        "missing_pairs": missing,
        "ambiguous_pairs": ambiguous,
        "excluded_invalid_feature_rows": int((~legal).sum()),
        "missing_examples": missing_examples,
        "ambiguous_examples": ambiguous_examples,
        "label_results": label_results,
    }


def audit_nursery_dataset(df: pd.DataFrame) -> dict[str, Any]:
    """Menjalankan audit komprehensif terhadap dataset UCI Nursery."""
    n_rows, n_cols = int(df.shape[0]), int(df.shape[1])
    missing_per_col = {col: int((df[col] == "").sum() + df[col].isna().sum()) for col in df.columns}
    missing_total = sum(missing_per_col.values())
    duplicate_rows = int(df[FEATURE_COLUMNS].duplicated().sum())

    expected_cartesian = math.prod(len(VALID_DOMAIN[c]) for c in FEATURE_COLUMNS)
    unique_feature_combos = int(len(df[FEATURE_COLUMNS].drop_duplicates()))

    invalid_values: dict[str, list[Any]] = {}
    attr_distributions: dict[str, dict[str, int]] = {}
    for col in FEATURE_COLUMNS:
        invalid = sorted(set(df[col].unique()) - set(VALID_DOMAIN[col]), key=str)
        invalid_values[col] = invalid
        vc = df[col].value_counts()
        attr_distributions[col] = {val: int(vc.get(val, 0)) for val in VALID_DOMAIN[col]}

    label_5_vc = df["label_original"].value_counts()
    label_5class_dist = {str(k): int(v) for k, v in label_5_vc.items()}

    label_4_vc = df["label_4class"].value_counts()
    label_4class_dist = {str(k): int(v) for k, v in label_4_vc.items()}

    # Cek veto kesehatan: health == 'not_recom' => label_original == 'not_recom'
    health_nr = df[df["health"] == "not_recom"]
    veto_total = int(len(health_nr))
    veto_matched = int((health_nr["label_original"] == "not_recom").sum())
    veto_purity = (veto_matched / veto_total) if veto_total > 0 else 0.0

    # Cek ekuivalensi distribusi bersyarat pada subset health != 'not_recom'
    df_valid = df[df["health"] != "not_recom"]
    dist_proper = _conditional_class_distribution(df_valid, "has_nurs", "proper")
    dist_less_proper = _conditional_class_distribution(df_valid, "has_nurs", "less_proper")
    dist_nonprob = _conditional_class_distribution(df_valid, "social", "nonprob")
    dist_slightly_prob = _conditional_class_distribution(df_valid, "social", "slightly_prob")

    return {
        "n_rows": n_rows,
        "n_cols": n_cols,
        "missing_values_total": missing_total,
        "missing_per_column": missing_per_col,
        "duplicate_rows": duplicate_rows,
        "expected_cartesian_size": expected_cartesian,
        "unique_feature_combinations": unique_feature_combos,
        "is_complete_cartesian": (
            n_rows == expected_cartesian
            and unique_feature_combos == expected_cartesian
            # Kombinasi unik sebanyak ukuran ruang hanya cukup jika semua fitur legal.
            # Label tidak menentukan keanggotaan dalam ruang Kartesian fitur.
            and all(df[col].isin(VALID_DOMAIN[col]).all() for col in FEATURE_COLUMNS)
        ),
        "invalid_values_per_column": invalid_values,
        "attribute_distributions": attr_distributions,
        "label_5class_distribution": label_5class_dist,
        "label_4class_distribution": label_4class_dist,
        "health_not_recom_veto": {
            "total": veto_total,
            "matched_not_recom": veto_matched,
            "purity": veto_purity,
        },
        "equivalence_checks": {
            "has_nurs_proper_vs_less_proper": {
                "proper": dist_proper,
                "less_proper": dist_less_proper,
                "is_identical": dist_proper == dist_less_proper,
            },
            "social_nonprob_vs_slightly_prob": {
                "nonprob": dist_nonprob,
                "slightly_prob": dist_slightly_prob,
                "is_identical": dist_nonprob == dist_slightly_prob,
            },
        },
        "paired_equivalence_checks": {
            "has_nurs_proper_vs_less_proper": _audit_paired_equivalence(
                df_valid, "has_nurs", "proper", "less_proper"
            ),
            "social_nonprob_vs_slightly_prob": _audit_paired_equivalence(
                df_valid, "social", "nonprob", "slightly_prob"
            ),
        },
    }


def encode_row_to_facts(
    row: Mapping[str, Any] | pd.Series,
    include_parents: bool = False,
    include_timestamps: bool = False,
    strict: bool = True,
) -> list[str] | dict[str, int]:
    """Mengonversi satu instansi atribut menjadi representasi fakta predikat.

    Secara default mengecualikan ``parents`` (pendekatan fairness-aware Tree B).
    """
    if isinstance(row, pd.Series):
        _validate_unique_feature_names(row.index)
    record = row.to_dict() if isinstance(row, pd.Series) else dict(row)
    normalized = normalize_record(record, strict=strict)

    target_cols = FEATURE_COLUMNS if include_parents else [c for c in FEATURE_COLUMNS if c != "parents"]
    facts = [f"{col}({normalized[col]})" for col in target_cols if col in normalized]

    if include_timestamps:
        return {fact: idx for idx, fact in enumerate(facts)}
    return facts


def decode_fact(fact: str) -> tuple[str, str]:
    """Memecah string fakta predikat ``atribut(nilai)`` menjadi tuple ``(atribut, nilai)``."""
    match = _FACT_PATTERN.match(fact.strip())
    if not match:
        raise ValueError(f"Format fakta tidak valid: '{fact}'. Harus berbentuk 'atribut(nilai)'.")
    return match.group(1), match.group(2)


def encode_dataframe_to_facts(
    df: pd.DataFrame,
    include_parents: bool = False,
    strict: bool = True,
) -> list[list[str]]:
    """Mengonversi seluruh baris DataFrame menjadi daftar fakta predikat."""
    _validate_unique_feature_names(df.columns)
    records = df[FEATURE_COLUMNS].to_dict(orient="records")
    return [
        encode_row_to_facts(rec, include_parents=include_parents, include_timestamps=False, strict=strict)  # type: ignore[misc]
        for rec in records
    ]


def build_standard_test_cases() -> list[dict[str, Any]]:
    """Mengembalikan 7 kasus uji standar (TC-01 s.d. TC-07) untuk verifikasi sistem pakar."""
    raw_cases = [
        {
            "id": "TC-01",
            "category": "Normal — Rekomendasi Reguler",
            "raw_input": {
                "parents": "usual",
                "has_nurs": "proper",
                "form": "complete",
                "children": "1",
                "housing": "convenient",
                "finance": "convenient",
                "social": "nonprob",
                "health": "recommended",
            },
            "expected_layer1": ["R3", "R5", "R6", "R7"],
            "expected_decision": "recommend",
            "expected_conflict": False,
        },
        {
            "id": "TC-02",
            "category": "Prioritas Reguler via Ekonomi Tertekan",
            "raw_input": {
                "parents": "usual",
                "has_nurs": "proper",
                "form": "complete",
                "children": "2",
                "housing": "critical",
                "finance": "inconv",
                "social": "nonprob",
                "health": "recommended",
            },
            "expected_layer1": ["R3", "R5", "R6", "R8"],
            "expected_decision": "priority",
            "expected_conflict": False,
        },
        {
            "id": "TC-03",
            "category": "Darurat Asuh & Medis — Prioritas Khusus",
            "raw_input": {
                "parents": "pretentious",
                "has_nurs": "very_crit",
                "form": "complete",
                "children": "2",
                "housing": "convenient",
                "finance": "convenient",
                "social": "nonprob",
                "health": "priority",
            },
            "expected_layer1": ["R2", "R4", "R6", "R7"],
            "expected_decision": "spec_prior",
            "expected_conflict": False,
        },
        {
            "id": "TC-04",
            "category": "Veto Kelayakan Kesehatan",
            "raw_input": {
                "parents": "great_pret",
                "has_nurs": "very_crit",
                "form": "foster",
                "children": "more",
                "housing": "critical",
                "finance": "inconv",
                "social": "problematic",
                "health": "not_recom",
            },
            "expected_layer1": ["R1", "R4", "R8"],
            "expected_decision": "not_recom",
            "expected_conflict": False,
        },
        {
            "id": "TC-05",
            "category": "Konflik Aturan (R11 vs R14 — Condition Dropping)",
            "raw_input": {
                "parents": "usual",
                "has_nurs": "critical",
                "form": "complete",
                "children": "2",
                "housing": "convenient",
                "finance": "convenient",
                "social": "problematic",
                "health": "recommended",
            },
            "expected_layer1": ["R3", "R4", "R7"],
            "expected_decision": "spec_prior",
            "expected_conflict": True,
        },
        {
            "id": "TC-06",
            "category": "Aturan Tidak Terpenuhi / Cabang Terpangkas (tau=70%)",
            "raw_input": {
                "parents": "usual",
                "has_nurs": "improper",
                "form": "complete",
                "children": "1",
                "housing": "convenient",
                "finance": "convenient",
                "social": "nonprob",
                "health": "recommended",
            },
            "expected_layer1": ["R3", "R6", "R7"],
            "expected_decision": "undecided",
            "expected_conflict": False,
        },
        {
            "id": "TC-07",
            "category": "Fakta Input Tidak Lengkap (Incomplete Evidence)",
            "raw_input": {
                "housing": "critical",
                "finance": "inconv",
                "social": "problematic",
            },
            "expected_layer1": ["R8"],
            "expected_decision": "undecided",
            "expected_conflict": False,
        },
    ]

    for case in raw_cases:
        case["facts"] = encode_row_to_facts(case["raw_input"], include_parents=False)
        case["facts_with_timestamps"] = encode_row_to_facts(
            case["raw_input"], include_parents=False, include_timestamps=True
        )
    return raw_cases


if __name__ == "__main__":
    dataset = load_nursery_dataset("data/nursery.data")
    audit = audit_nursery_dataset(dataset)
    print("=== AUDIT DATASET UCI NURSERY ===")
    print(f"Jumlah baris         : {audit['n_rows']}")
    print(f"Jumlah kolom         : {audit['n_cols']} (termasuk label_4class)")
    print(f"Total missing values : {audit['missing_values_total']}")
    print(f"Duplikat fitur       : {audit['duplicate_rows']}")
    print(f"Ruang Kartesian penuh: {audit['is_complete_cartesian']} ({audit['expected_cartesian_size']})")
    print(f"Distribusi 5 kelas   : {audit['label_5class_distribution']}")
    print(f"Distribusi 4 kelas   : {audit['label_4class_distribution']}")
    print(f"Veto health=not_recom: {audit['health_not_recom_veto']}")
    print(
        "Ekuivalensi proper == less_proper : "
        f"{audit['equivalence_checks']['has_nurs_proper_vs_less_proper']['is_identical']}"
    )
    print(
        "Ekuivalensi nonprob == slightly_prob: "
        f"{audit['equivalence_checks']['social_nonprob_vs_slightly_prob']['is_identical']}"
    )

    sample_facts = encode_row_to_facts(dataset.iloc[0], include_parents=False)
    print("\n=== CONTOH KONVERSI BARIS 0 KE FAKTA ===")
    print(sample_facts)

    print("\n=== 7 KASUS UJI STANDAR ===")
    for tc in build_standard_test_cases():
        print(f"{tc['id']} ({tc['expected_decision']}, conflict={tc['expected_conflict']}): {tc['facts']}")
