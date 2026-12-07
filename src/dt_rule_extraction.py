"""Modul induksi Decision Tree ID3 untuk akuisisi aturan sistem pakar Topik 3.

Membuktikan asal-usul 15 aturan (R1-R15) secara objektif menggunakan
Entropy, Information Gain, perbandingan Tree A (8 atribut penuh) vs
Tree B (7 atribut fairness-aware tanpa 'parents'), serta analisis ambang
pemangkasan (Confidence-Threshold Pruning) merujuk pada Quinlan (1987).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from src.data_prep import FEATURE_COLUMNS, load_nursery_dataset

FAIR_FEATURES: list[str] = [c for c in FEATURE_COLUMNS if c != "parents"]


@dataclass
class ID3Node:
    """Representasi simpul pada pohon keputusan ID3."""

    depth: int
    n_samples: int
    entropy: float
    majority_class: str
    purity: float
    class_distribution: dict[str, int]
    split_attr: str | None = None
    info_gain: float = 0.0
    children: dict[str, "ID3Node"] = field(default_factory=dict)

    @property
    def is_leaf(self) -> bool:
        return self.split_attr is None or not self.children


def compute_entropy(series: pd.Series) -> float:
    """Menghitung Shannon Entropy (basis 2) dari kolom label target."""
    n = len(series)
    if n == 0:
        return 0.0
    probs = series.value_counts(normalize=True)
    return float(-sum(p * math.log2(p) for p in probs if p > 0.0))


def compute_information_gain(
    df: pd.DataFrame,
    attr: str,
    target_col: str = "label_4class",
) -> float:
    """Menghitung Information Gain dari pemisahan atribut kategorikal ``attr``."""
    n = len(df)
    if n == 0:
        return 0.0
    parent_entropy = compute_entropy(df[target_col])
    weighted_entropy = 0.0
    for _, group in df.groupby(attr, observed=True):
        weighted_entropy += (len(group) / n) * compute_entropy(group[target_col])
    return float(parent_entropy - weighted_entropy)


def rank_information_gain(
    df: pd.DataFrame,
    features: list[str],
    target_col: str = "label_4class",
) -> pd.DataFrame:
    """Mengurutkan seluruh fitur kandidat berdasarkan Information Gain menurun."""
    parent_h = compute_entropy(df[target_col])
    n = len(df)
    rows = [
        {
            "Atribut": feat,
            "Information_Gain": round(compute_information_gain(df, feat, target_col), 6),
            "Parent_Entropy": round(parent_h, 6),
            "N": int(n),
        }
        for feat in features
    ]
    return (
        pd.DataFrame(rows)
        .sort_values(by=["Information_Gain", "Atribut"], ascending=[False, True])
        .reset_index(drop=True)
    )


def build_id3_tree(
    df: pd.DataFrame,
    features: list[str],
    target_col: str = "label_4class",
    max_depth: int = 3,
    min_gain: float = 1e-4,
    _depth: int = 0,
) -> ID3Node:
    """Membangun pohon keputusan ID3 secara rekursif hingga ``max_depth``."""
    n = len(df)
    entropy = compute_entropy(df[target_col])
    vc = df[target_col].value_counts()
    dist = {str(k): int(v) for k, v in vc.items()}
    majority_class = str(vc.index[0])
    purity = float(vc.iloc[0] / n) if n > 0 else 0.0

    if _depth >= max_depth or purity >= 0.999999 or not features:
        return ID3Node(
            depth=_depth,
            n_samples=n,
            entropy=entropy,
            majority_class=majority_class,
            purity=purity,
            class_distribution=dist,
        )

    best_attr: str | None = None
    best_ig = -1.0
    for feat in features:
        ig = compute_information_gain(df, feat, target_col)
        if ig > best_ig:
            best_ig = ig
            best_attr = feat

    if best_attr is None or best_ig <= min_gain:
        return ID3Node(
            depth=_depth,
            n_samples=n,
            entropy=entropy,
            majority_class=majority_class,
            purity=purity,
            class_distribution=dist,
        )

    remaining_features = [f for f in features if f != best_attr]
    children: dict[str, ID3Node] = {}
    for val in sorted(df[best_attr].unique()):
        subset = df[df[best_attr] == val]
        children[str(val)] = build_id3_tree(
            subset,
            remaining_features,
            target_col=target_col,
            max_depth=max_depth,
            min_gain=min_gain,
            _depth=_depth + 1,
        )

    return ID3Node(
        depth=_depth,
        n_samples=n,
        entropy=entropy,
        majority_class=majority_class,
        purity=purity,
        class_distribution=dist,
        split_attr=best_attr,
        info_gain=best_ig,
        children=children,
    )


def format_id3_tree(node: ID3Node, indent: str = "") -> str:
    """Memformat pohon ID3 menjadi teks hierarkis yang mudah dibaca."""
    if node.is_leaf:
        dist_str = ", ".join(f"{k}:{v}" for k, v in node.class_distribution.items())
        return (
            f"{indent}-> LEAF: {node.majority_class} "
            f"(N={node.n_samples}, Purity={node.purity * 100:.2f}% | {dist_str})"
        )

    lines = [f"{indent}[SPLIT {node.split_attr} | IG={node.info_gain:.4f} | N={node.n_samples}]"]
    for val, child in node.children.items():
        lines.append(f"{indent}  IF {node.split_attr} = {val}:")
        lines.append(format_id3_tree(child, indent + "    "))
    return "\n".join(lines)


def extract_tree_leaves(
    node: ID3Node,
    path: tuple[tuple[str, str], ...] = (),
) -> list[dict[str, Any]]:
    """Mengekstrak seluruh jalur root-to-leaf dari pohon ID3."""
    if node.is_leaf:
        correct = int(node.class_distribution.get(node.majority_class, 0))
        return [
            {
                "conditions": path,
                "depth": node.depth,
                "majority_class": node.majority_class,
                "support": node.n_samples,
                "correct": correct,
                "purity": node.purity,
                "class_distribution": node.class_distribution,
            }
        ]

    leaves: list[dict[str, Any]] = []
    assert node.split_attr is not None
    for val, child in node.children.items():
        leaves.extend(extract_tree_leaves(child, (*path, (node.split_attr, val))))
    return leaves


def _count_attribute_usage(leaves: list[dict[str, Any]], attr: str) -> int:
    return sum(1 for leaf in leaves if any(cond_attr == attr for cond_attr, _ in leaf["conditions"]))


def compare_tree_a_vs_tree_b(df: pd.DataFrame, max_depth: int = 3) -> dict[str, Any]:
    """Membandingkan Tree A (8 atribut penuh) vs Tree B (7 atribut tanpa 'parents')."""
    root_entropy = compute_entropy(df["label_4class"])
    df_valid = df[df["health"] != "not_recom"]
    valid_subtree_entropy = compute_entropy(df_valid["label_4class"])

    ig_level0 = rank_information_gain(df, FEATURE_COLUMNS, "label_4class")
    ig_valid_subtree = rank_information_gain(df_valid, FEATURE_COLUMNS, "label_4class")

    tree_a = build_id3_tree(df, FEATURE_COLUMNS, max_depth=max_depth)
    tree_b = build_id3_tree(df, FAIR_FEATURES, max_depth=max_depth)

    leaves_a = extract_tree_leaves(tree_a)
    leaves_b = extract_tree_leaves(tree_b)

    tree_a_uses_parents = _count_attribute_usage(leaves_a, "parents")
    tree_b_uses_parents = _count_attribute_usage(leaves_b, "parents")
    low_purity_leaves = [leaf for leaf in leaves_b if leaf["purity"] < 0.70]

    # Verifikasi cabang recommend (R15): housing=convenient & finance=convenient
    rec_branch = df[
        (df["health"] == "recommended")
        & (df["has_nurs"].isin(["proper", "less_proper"]))
        & (df["social"].isin(["nonprob", "slightly_prob"]))
        & (df["housing"] == "convenient")
        & (df["finance"] == "convenient")
    ]
    rec_total = int(len(rec_branch))
    rec_correct_all = int((rec_branch["label_4class"] == "recommend").sum())
    rec_non_great_pret = rec_branch[rec_branch["parents"] != "great_pret"]
    rec_non_gp_total = int(len(rec_non_great_pret))
    rec_non_gp_correct = int((rec_non_great_pret["label_4class"] == "recommend").sum())

    return {
        "root_entropy": float(root_entropy),
        "valid_subtree_entropy": float(valid_subtree_entropy),
        "ig_level0": ig_level0,
        "ig_valid_subtree": ig_valid_subtree,
        "tree_a": tree_a,
        "tree_b": tree_b,
        "leaves_a": leaves_a,
        "leaves_b": leaves_b,
        "tree_a_uses_parents": tree_a_uses_parents,
        "tree_b_uses_parents": tree_b_uses_parents,
        "tree_b_low_purity_leaves": low_purity_leaves,
        "recommend_branch_check": {
            "total_without_parents": rec_total,
            "correct_without_parents": rec_correct_all,
            "purity_without_parents": (rec_correct_all / rec_total) if rec_total else 0.0,
            "total_parents_not_great_pret": rec_non_gp_total,
            "correct_parents_not_great_pret": rec_non_gp_correct,
            "purity_parents_not_great_pret": (
                rec_non_gp_correct / rec_non_gp_total if rec_non_gp_total else 0.0
            ),
        },
    }


def analyze_pruning_thresholds(
    df: pd.DataFrame,
    thresholds: tuple[float, ...] = (0.60, 0.70, 0.80),
) -> pd.DataFrame:
    """Menganalisis sensitivitas Confidence-Threshold Pruning pada daun Tree B."""
    tree_b = build_id3_tree(df, FAIR_FEATURES, max_depth=3)
    leaves_b = extract_tree_leaves(tree_b)
    total_rows = len(df)

    records = []
    for tau in thresholds:
        kept = [lf for lf in leaves_b if lf["purity"] >= tau]
        pruned = [lf for lf in leaves_b if lf["purity"] < tau]
        covered_rows = sum(lf["support"] for lf in kept)
        correct_rows = sum(lf["correct"] for lf in kept)
        undecided_rows = total_rows - covered_rows
        records.append(
            {
                "threshold": tau,
                "kept_leaves": len(kept),
                "pruned_leaves": len(pruned),
                "covered_rows": int(covered_rows),
                "coverage_pct": round((covered_rows / total_rows) * 100.0, 2),
                "undecided_rows": int(undecided_rows),
                "undecided_pct": round((undecided_rows / total_rows) * 100.0, 2),
                "agreement_on_covered_pct": round(
                    ((correct_rows / covered_rows) * 100.0) if covered_rows else 0.0,
                    2,
                ),
            }
        )
    return pd.DataFrame(records)


if __name__ == "__main__":
    df_nursery = load_nursery_dataset("data/nursery.data")
    summary = compare_tree_a_vs_tree_b(df_nursery, max_depth=3)

    print("=== INFORMATION GAIN LEVEL 0 (N=12.960) ===")
    print(f"Root Entropy (4 kelas): {summary['root_entropy']:.4f}")
    print(summary["ig_level0"].to_string(index=False))

    print("\n=== INFORMATION GAIN SUB-POHON health != not_recom (N=8.640) ===")
    print(f"Sub-tree Entropy      : {summary['valid_subtree_entropy']:.4f}")
    print(summary["ig_valid_subtree"].to_string(index=False))

    print("\n=== PERBANDINGAN TREE A (8 ATRIBUT) VS TREE B (FAIRNESS-AWARE) ===")
    print(f"Total daun Tree A            : {len(summary['leaves_a'])}")
    print(f"Daun Tree A memakai 'parents': {summary['tree_a_uses_parents']}")
    print(f"Total daun Tree B            : {len(summary['leaves_b'])}")
    print(f"Daun Tree B memakai 'parents': {summary['tree_b_uses_parents']}")
    print(f"Daun Tree B Purity < 70%     : {len(summary['tree_b_low_purity_leaves'])} daun")
    print(f"Cek cabang recommend (R15)   : {summary['recommend_branch_check']}")

    print("\n=== SENSITIVITAS AMBANG PEMANGKASAN (TREE B) ===")
    print(analyze_pruning_thresholds(df_nursery).to_string(index=False))

    print("\n=== STRUKTUR POHON TREE B (TANPA 'parents', max_depth=3) ===")
    print(format_id3_tree(summary["tree_b"]))
