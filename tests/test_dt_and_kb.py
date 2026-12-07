"""Unit tests untuk induksi Decision Tree ID3 dan Knowledge Base R1-R15."""

from __future__ import annotations

import unittest
from pathlib import Path

from src.data_prep import FEATURE_COLUMNS, load_nursery_dataset
from src.dt_rule_extraction import (
    analyze_pruning_thresholds,
    compare_tree_a_vs_tree_b,
    compute_entropy,
)
from src.knowledge_base import (
    build_knowledge_base,
    validate_knowledge_base_against_dataset,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "nursery.data"


class TestDecisionTreeAndKnowledgeBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.df = load_nursery_dataset(DATA_FILE)
        cls.summary = compare_tree_a_vs_tree_b(cls.df, max_depth=3)
        cls.rules = build_knowledge_base()

    def test_entropy_and_information_gain(self) -> None:
        self.assertAlmostEqual(compute_entropy(self.df["label_4class"]), 1.7151, places=3)
        ig0 = self.summary["ig_level0"]
        self.assertEqual(ig0.iloc[0]["Atribut"], "health")
        self.assertAlmostEqual(float(ig0.iloc[0]["Information_Gain"]), 0.9588, places=3)

        ig_sub = self.summary["ig_valid_subtree"]
        self.assertEqual(ig_sub.iloc[0]["Atribut"], "has_nurs")
        self.assertAlmostEqual(float(ig_sub.iloc[0]["Information_Gain"]), 0.2944, places=3)
        self.assertEqual(len(ig0), len(FEATURE_COLUMNS))

    def test_tree_a_vs_tree_b_fairness(self) -> None:
        self.assertEqual(self.summary["tree_a"].split_attr, "health")
        self.assertEqual(self.summary["tree_b"].split_attr, "health")
        self.assertGreater(self.summary["tree_a_uses_parents"], 0)
        self.assertEqual(self.summary["tree_b_uses_parents"], 0)

        rec_check = self.summary["recommend_branch_check"]
        self.assertEqual(rec_check["total_without_parents"], 192)
        self.assertAlmostEqual(rec_check["purity_without_parents"], 128 / 192, places=4)
        self.assertEqual(rec_check["total_parents_not_great_pret"], 128)
        self.assertAlmostEqual(rec_check["purity_parents_not_great_pret"], 1.0, places=4)

    def test_pruning_threshold_sensitivity(self) -> None:
        df_tau = analyze_pruning_thresholds(self.df, thresholds=(0.60, 0.70, 0.80))
        self.assertEqual(len(df_tau), 3)
        covs = df_tau["coverage_pct"].tolist()
        self.assertGreaterEqual(covs[0], covs[1])
        self.assertGreaterEqual(covs[1], covs[2])

    def test_knowledge_base_structure_and_validation(self) -> None:
        self.assertEqual(len(self.rules), 15)
        self.assertEqual(sum(1 for r in self.rules if r.layer == 1), 8)
        self.assertEqual(sum(1 for r in self.rules if r.layer == 2), 7)

        for r in self.rules:
            self.assertEqual(r.specificity, len(r.premises))
            self.assertTrue(r.conclusion)

        val_df = validate_knowledge_base_against_dataset(self.rules, self.df).set_index("rule_id")
        self.assertEqual(int(val_df.loc["R9", "support"]), 4320)
        self.assertAlmostEqual(float(val_df.loc["R9", "purity_pct"]), 100.00, places=2)
        self.assertEqual(int(val_df.loc["R10", "support"]), 1728)
        self.assertAlmostEqual(float(val_df.loc["R10", "purity_pct"]), 93.40, places=2)
        self.assertEqual(int(val_df.loc["R11", "support"]), 576)
        self.assertAlmostEqual(float(val_df.loc["R11", "purity_pct"]), 93.40, places=2)
        self.assertEqual(int(val_df.loc["R12", "support"]), 960)
        self.assertAlmostEqual(float(val_df.loc["R12", "purity_pct"]), 85.83, places=2)
        self.assertEqual(int(val_df.loc["R13", "support"]), 1728)
        self.assertAlmostEqual(float(val_df.loc["R13", "purity_pct"]), 78.12, places=2)
        self.assertEqual(int(val_df.loc["R14", "support"]), 1440)
        self.assertEqual(int(val_df.loc["R15", "support"]), 192)
        self.assertAlmostEqual(float(val_df.loc["R15", "purity_pct"]), 66.67, places=2)


if __name__ == "__main__":
    unittest.main()
