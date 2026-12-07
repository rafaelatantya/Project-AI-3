"""Unit tests untuk modul persiapan data, audit, dan Fact Encoder (src/data_prep.py)."""

from __future__ import annotations

import unittest
from pathlib import Path

from src.data_prep import (
    FEATURE_COLUMNS,
    audit_nursery_dataset,
    build_standard_test_cases,
    decode_fact,
    encode_dataframe_to_facts,
    encode_row_to_facts,
    load_nursery_dataset,
    normalize_record,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "nursery.data"


class TestDataPrepPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.df = load_nursery_dataset(DATA_FILE)
        cls.audit = audit_nursery_dataset(cls.df)

    def test_load_dataset_shape_and_cleanliness(self) -> None:
        self.assertEqual(self.df.shape, (12960, 10))
        self.assertEqual(self.audit["n_rows"], 12960)
        self.assertEqual(self.audit["missing_values_total"], 0)
        self.assertEqual(self.audit["duplicate_rows"], 0)
        for col in [*FEATURE_COLUMNS, "label_original", "label_4class"]:
            self.assertIn(col, self.df.columns)

    def test_audit_integrity_and_equivalences(self) -> None:
        self.assertTrue(self.audit["is_complete_cartesian"])
        self.assertEqual(self.audit["expected_cartesian_size"], 12960)

        self.assertEqual(
            self.audit["label_5class_distribution"],
            {
                "not_recom": 4320,
                "priority": 4266,
                "spec_prior": 4044,
                "very_recom": 328,
                "recommend": 2,
            },
        )
        self.assertEqual(
            self.audit["label_4class_distribution"],
            {
                "not_recom": 4320,
                "priority": 4266,
                "spec_prior": 4044,
                "recommend": 330,
            },
        )

        veto = self.audit["health_not_recom_veto"]
        self.assertEqual(veto["total"], 4320)
        self.assertEqual(veto["matched_not_recom"], 4320)
        self.assertEqual(veto["purity"], 1.0)

        eq = self.audit["equivalence_checks"]
        self.assertTrue(eq["has_nurs_proper_vs_less_proper"]["is_identical"])
        self.assertTrue(eq["social_nonprob_vs_slightly_prob"]["is_identical"])

    def test_normalization_and_validation(self) -> None:
        norm = normalize_record({"social": " non-prob ", "health": "recommended"})
        self.assertEqual(norm, {"social": "nonprob", "health": "recommended"})

        with self.assertRaises(ValueError):
            normalize_record({"health": "invalid_health_value"}, strict=True)

    def test_fact_encoding_complete_partial_and_timestamps(self) -> None:
        row0 = self.df.iloc[0]
        facts_fair = encode_row_to_facts(row0, include_parents=False)
        self.assertEqual(len(facts_fair), 7)
        self.assertNotIn("parents(usual)", facts_fair)
        self.assertIn("health(recommended)", facts_fair)

        facts_full = encode_row_to_facts(row0, include_parents=True)
        self.assertEqual(len(facts_full), 8)
        self.assertEqual(facts_full[0], "parents(usual)")

        # Round-trip decode check
        for f in facts_full:
            attr, val = decode_fact(f)
            self.assertEqual(row0[attr], val)

        # Partial facts (TC-07)
        partial = encode_row_to_facts(
            {"housing": "critical", "finance": "inconv", "social": "problematic", "health": None}
        )
        self.assertEqual(
            partial,
            ["housing(critical)", "finance(inconv)", "social(problematic)"],
        )

        # Timestamps for Working Memory Recency
        ts_facts = encode_row_to_facts(row0, include_parents=False, include_timestamps=True)
        self.assertEqual(
            ts_facts,
            {
                "has_nurs(proper)": 0,
                "form(complete)": 1,
                "children(1)": 2,
                "housing(convenient)": 3,
                "finance(convenient)": 4,
                "social(nonprob)": 5,
                "health(recommended)": 6,
            },
        )

        # Batch encoding on sample slice
        batch = encode_dataframe_to_facts(self.df.head(5), include_parents=False)
        self.assertEqual(len(batch), 5)
        self.assertTrue(all(len(item) == 7 for item in batch))

    def test_standard_test_cases(self) -> None:
        cases = build_standard_test_cases()
        self.assertEqual(len(cases), 7)
        ids = [c["id"] for c in cases]
        self.assertEqual(ids, ["TC-01", "TC-02", "TC-03", "TC-04", "TC-05", "TC-06", "TC-07"])
        self.assertTrue(cases[4]["expected_conflict"])
        self.assertEqual(cases[4]["expected_decision"], "spec_prior")
        self.assertEqual(cases[5]["expected_decision"], "undecided")
        self.assertEqual(cases[6]["expected_decision"], "undecided")
        self.assertEqual(len(cases[6]["facts"]), 3)


if __name__ == "__main__":
    unittest.main()
