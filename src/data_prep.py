"""Modul persiapan data, audit atribut, dan konversi fakta UCI Nursery.

Menangani pemuatan dataset UCI Nursery secara reprodusibel, validasi &
normalisasi domain nilai atribut, audit empiris distribusi dan ekuivalensi,
serta konversi baris data menjadi representasi fakta predikat untuk mesin
inferensi sistem pakar Topik 3 KOM1327.
"""

from __future__ import annotations

import math
import re
import urllib.request
import zipfile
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


def normalize_record(
    record: Mapping[str, Any],
    strict: bool = True,
) -> dict[str, str]:
    """Membersihkan nilai atribut, memetakan alias, dan memvalidasi domain.

    Nilai kosong/None/NaN diabaikan agar mendukung fakta parsial (mis. TC-07).
    """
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


def audit_nursery_dataset(df: pd.DataFrame) -> dict[str, Any]:
    """Menjalankan audit komprehensif terhadap dataset UCI Nursery."""
    n_rows, n_cols = int(df.shape[0]), int(df.shape[1])
    missing_per_col = {col: int((df[col] == "").sum() + df[col].isna().sum()) for col in df.columns}
    missing_total = sum(missing_per_col.values())
    duplicate_rows = int(df[FEATURE_COLUMNS].duplicated().sum())

    expected_cartesian = math.prod(len(VALID_DOMAIN[c]) for c in FEATURE_COLUMNS)
    unique_feature_combos = int(len(df[FEATURE_COLUMNS].drop_duplicates()))

    invalid_values: dict[str, list[str]] = {}
    attr_distributions: dict[str, dict[str, int]] = {}
    for col in FEATURE_COLUMNS:
        invalid = sorted(set(df[col].unique()) - set(VALID_DOMAIN[col]))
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
            n_rows == expected_cartesian and unique_feature_combos == expected_cartesian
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
