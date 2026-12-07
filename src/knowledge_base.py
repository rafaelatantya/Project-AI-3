"""Definisi Knowledge Base 15 aturan (R1-R15) hasil ekstraksi Decision Tree.

Menyediakan struktur data ``Rule`` yang immutable dan siap dikonsumsi oleh
mesin inferensi Forward Chaining (termasuk Inverted Fact-to-Rule Index) serta
Backward Chaining yang akan diimplementasikan pada tahap berikutnya.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.data_prep import encode_row_to_facts, load_nursery_dataset


@dataclass(frozen=True)
class Rule:
    """Representasi terstruktur satu aturan produksi IF-THEN dalam bentuk CNF.

    ``premises`` berupa tuple dari ``frozenset[str]``:
    - Antar elemen tuple dihubungkan dengan logika konjungtif (AND).
    - Elemen di dalam satu ``frozenset`` dihubungkan dengan disjungsi (OR).
    """

    rule_id: str
    layer: int
    premises: tuple[frozenset[str], ...]
    conclusion: str
    salience: int
    specificity: int
    dt_origin: str
    expected_support: int | None = None
    expected_purity: float | None = None


def build_knowledge_base() -> list[Rule]:
    """Mengembalikan daftar tepat 15 aturan hierarkis (R1-R15) yang sudah terverifikasi."""
    return [
        # --- LAPISAN 1: 8 Aturan Pembentukan Fakta Antara ---
        Rule(
            rule_id="R1",
            layer=1,
            premises=(frozenset({"health(not_recom)"}),),
            conclusion="status_kesehatan(ditolak)",
            salience=100,
            specificity=1,
            dt_origin="Root Split ID3 (IG=0.9588, N=4320)",
        ),
        Rule(
            rule_id="R2",
            layer=1,
            premises=(frozenset({"health(priority)"}),),
            conclusion="status_kesehatan(prioritas_medis)",
            salience=85,
            specificity=1,
            dt_origin="Root Split ID3 (IG=0.9588, N=4320)",
        ),
        Rule(
            rule_id="R3",
            layer=1,
            premises=(frozenset({"health(recommended)"}),),
            conclusion="status_kesehatan(layak)",
            salience=80,
            specificity=1,
            dt_origin="Root Split ID3 (IG=0.9588, N=4320)",
        ),
        Rule(
            rule_id="R4",
            layer=1,
            premises=(frozenset({"has_nurs(critical)", "has_nurs(very_crit)"}),),
            conclusion="kondisi_asuh(darurat)",
            salience=85,
            specificity=1,
            dt_origin="Level-1 Split ID3 (IG=0.2898-0.3602)",
        ),
        Rule(
            rule_id="R5",
            layer=1,
            premises=(frozenset({"has_nurs(proper)", "has_nurs(less_proper)"}),),
            conclusion="kondisi_asuh(memadai)",
            salience=75,
            specificity=1,
            dt_origin="Level-1 Split ID3 (Ekuivalensi distribusi 100%)",
        ),
        Rule(
            rule_id="R6",
            layer=1,
            premises=(frozenset({"social(nonprob)", "social(slightly_prob)"}),),
            conclusion="kondisi_sosial(stabil)",
            salience=75,
            specificity=1,
            dt_origin="Level-2 Split ID3 (IG=0.1358-0.2050, Ekuivalensi 100%)",
        ),
        Rule(
            rule_id="R7",
            layer=1,
            premises=(
                frozenset({"housing(convenient)"}),
                frozenset({"finance(convenient)"}),
            ),
            conclusion="kondisi_ekonomi(stabil)",
            salience=70,
            specificity=2,
            dt_origin="Level-3 Split pemisah cabang recommend",
        ),
        Rule(
            rule_id="R8",
            layer=1,
            premises=(
                frozenset({"housing(less_conv)", "housing(critical)", "finance(inconv)"}),
            ),
            conclusion="kondisi_ekonomi(tertekan)",
            salience=70,
            specificity=1,
            dt_origin="Komplemen R7 untuk cabang priority",
        ),
        # --- LAPISAN 2: 7 Aturan Keputusan Akhir (Salience berbasis Purity DT) ---
        Rule(
            rule_id="R9",
            layer=2,
            premises=(frozenset({"status_kesehatan(ditolak)"}),),
            conclusion="keputusan(not_recom)",
            salience=100,
            specificity=1,
            dt_origin="Daun veto kesehatan (Support 4320, Purity 100.00%)",
            expected_support=4320,
            expected_purity=100.00,
        ),
        Rule(
            rule_id="R10",
            layer=2,
            premises=(
                frozenset({"status_kesehatan(prioritas_medis)"}),
                frozenset({"kondisi_asuh(darurat)"}),
            ),
            conclusion="keputusan(spec_prior)",
            salience=95,
            specificity=2,
            dt_origin="Cabang prioritas medis & asuh darurat (Support 1728, Purity 93.40%)",
            expected_support=1728,
            expected_purity=93.40,
        ),
        Rule(
            rule_id="R11",
            layer=2,
            premises=(
                frozenset({"status_kesehatan(layak)"}),
                frozenset({"kondisi_asuh(darurat)"}),
                frozenset({"social(problematic)"}),
            ),
            conclusion="keputusan(spec_prior)",
            salience=93,
            specificity=3,
            dt_origin="Cabang spesifik sosial bermasalah & asuh darurat (Support 576, Purity 93.40%)",
            expected_support=576,
            expected_purity=93.40,
        ),
        Rule(
            rule_id="R12",
            layer=2,
            premises=(
                frozenset({"status_kesehatan(layak)"}),
                frozenset({"kondisi_asuh(memadai)"}),
                frozenset({"kondisi_sosial(stabil)"}),
                frozenset({"kondisi_ekonomi(tertekan)"}),
            ),
            conclusion="keputusan(priority)",
            salience=86,
            specificity=4,
            dt_origin="Cabang asuh memadai & ekonomi tertekan (Support 960, Purity 85.83%)",
            expected_support=960,
            expected_purity=85.83,
        ),
        Rule(
            rule_id="R13",
            layer=2,
            premises=(
                frozenset({"status_kesehatan(prioritas_medis)"}),
                frozenset({"kondisi_asuh(memadai)"}),
            ),
            conclusion="keputusan(priority)",
            salience=80,
            specificity=2,
            dt_origin="Cabang medis prioritas & asuh memadai (Support 1728, Purity 78.13%)",
            expected_support=1728,
            expected_purity=78.13,
        ),
        Rule(
            rule_id="R14",
            layer=2,
            premises=(
                frozenset({"status_kesehatan(layak)"}),
                frozenset({"social(problematic)"}),
            ),
            conclusion="keputusan(priority)",
            salience=78,
            specificity=2,
            dt_origin="Condition dropping Quinlan (1987) dari cabang memadai (Purity 78.13%; raw match 1440)",
            expected_support=1440,
            expected_purity=42.92,
        ),
        Rule(
            rule_id="R15",
            layer=2,
            premises=(
                frozenset({"status_kesehatan(layak)"}),
                frozenset({"kondisi_asuh(memadai)"}),
                frozenset({"kondisi_sosial(stabil)"}),
                frozenset({"kondisi_ekonomi(stabil)"}),
            ),
            conclusion="keputusan(recommend)",
            salience=70,
            specificity=4,
            dt_origin="Cabang stabil penuh (Support 192, Purity 66.67% tanpa parents; 100% jika parents!=great_pret)",
            expected_support=192,
            expected_purity=66.67,
        ),
    ]


def format_rule_logic(rule: Rule) -> str:
    """Mengubah objek ``Rule`` menjadi string IF-THEN yang mudah dibaca."""
    clause_strs: list[str] = []
    for clause in rule.premises:
        sorted_alts = sorted(clause)
        if len(sorted_alts) == 1:
            clause_strs.append(sorted_alts[0])
        else:
            clause_strs.append("(" + " OR ".join(sorted_alts) + ")")
    lhs = " AND ".join(clause_strs)
    return f"IF {lhs} THEN {rule.conclusion}"


def knowledge_base_to_dataframe(rules: list[Rule]) -> pd.DataFrame:
    """Mengonversi daftar aturan menjadi DataFrame untuk tampilan laporan & notebook."""
    rows = [
        {
            "ID": r.rule_id,
            "Lapis": f"L{r.layer}",
            "Aturan IF-THEN": format_rule_logic(r),
            "Salience": r.salience,
            "Specificity": r.specificity,
            "Dasar Decision Tree": r.dt_origin,
        }
        for r in rules
    ]
    return pd.DataFrame(rows)


def _rule_matches(rule: Rule, facts: set[str]) -> bool:
    return all(bool(clause & facts) for clause in rule.premises)


def validate_knowledge_base_against_dataset(
    rules: list[Rule],
    df: pd.DataFrame,
) -> pd.DataFrame:
    """Memverifikasi Support dan Purity aturan Lapis 2 (R9-R15) pada data UCI Nursery."""
    layer1_rules = [r for r in rules if r.layer == 1]
    layer2_rules = [r for r in rules if r.layer == 2]

    stats: dict[str, dict[str, int]] = {
        r.rule_id: {"support": 0, "correct": 0} for r in layer2_rules
    }

    records = df.to_dict(orient="records")
    for rec in records:
        facts = set(encode_row_to_facts(rec, include_parents=False))  # type: ignore[arg-type]
        for r1 in layer1_rules:
            if _rule_matches(r1, facts):
                facts.add(r1.conclusion)

        target = f"keputusan({rec['label_4class']})"
        for r2 in layer2_rules:
            if _rule_matches(r2, facts):
                stats[r2.rule_id]["support"] += 1
                if r2.conclusion == target:
                    stats[r2.rule_id]["correct"] += 1

    rows = []
    for r2 in layer2_rules:
        sup = stats[r2.rule_id]["support"]
        cor = stats[r2.rule_id]["correct"]
        pur = round((cor / sup) * 100.0, 2) if sup > 0 else 0.0
        rows.append(
            {
                "rule_id": r2.rule_id,
                "conclusion": r2.conclusion,
                "support": sup,
                "correct": cor,
                "purity_pct": pur,
                "salience": r2.salience,
                "specificity": r2.specificity,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    kb_rules = build_knowledge_base()
    print("=== KNOWLEDGE BASE FINAL (15 ATURAN R1-R15) ===")
    for r in kb_rules:
        print(f"[{r.rule_id} | L{r.layer} | Sal={r.salience:3d} | Spec={r.specificity}] {format_rule_logic(r)}")

    df_nursery = load_nursery_dataset("data/nursery.data")
    print("\n=== VERIFIKASI SUPPORT & PURITY ATURAN LAPIS 2 PADA 12.960 DATA ===")
    print(validate_knowledge_base_against_dataset(kb_rules, df_nursery).to_string(index=False))
