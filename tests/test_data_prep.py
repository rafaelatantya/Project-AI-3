"""Unit tests untuk modul persiapan data, audit, dan Fact Encoder (src/data_prep.py)."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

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

    def test_load_valid_csv_preserves_preprocessing(self) -> None:
        content = (
            '\n   \n"usual",proper,complete,1,convenient,convenient,'
            ' non-prob ,recommended,very_recom\n\n'
        )
        with TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "nursery.data"
            path.write_text(content, encoding="utf-8")
            df = load_nursery_dataset(path)

        self.assertEqual(df.shape, (1, 10))
        self.assertEqual(df.index.tolist(), [0])
        self.assertEqual(df.iloc[0]["parents"], "usual")
        self.assertEqual(df.iloc[0]["social"], "nonprob")
        self.assertEqual(df.iloc[0]["label_original"], "very_recom")
        self.assertEqual(df.iloc[0]["label_4class"], "recommend")

    def test_load_csv_rejects_too_few_fields(self) -> None:
        valid = "usual,proper,complete,1,convenient,convenient,nonprob,recommended,recommend"
        for invalid, field_count in [(valid.rsplit(",", 1)[0], 8), ('""', 1)]:
            with self.subTest(field_count=field_count):
                with TemporaryDirectory() as temp_dir:
                    path = Path(temp_dir) / "nursery.data"
                    path.write_text(f"{valid}\n\n{invalid}\n", encoding="utf-8")
                    with self.assertRaisesRegex(
                        ValueError, rf"baris 3 .*diharapkan 9, ditemukan {field_count}"
                    ):
                        load_nursery_dataset(path)

    def test_load_csv_rejects_too_many_fields(self) -> None:
        valid = "usual,proper,complete,1,convenient,convenient,nonprob,recommended,recommend"
        for content, line_number in [(f"extra,{valid}\n", 1), (f"{valid}\n{valid},extra\n", 2)]:
            with self.subTest(line_number=line_number):
                with TemporaryDirectory() as temp_dir:
                    path = Path(temp_dir) / "nursery.data"
                    path.write_text(content, encoding="utf-8")
                    with self.assertRaisesRegex(
                        ValueError, rf"baris {line_number} .*diharapkan 9, ditemukan 10"
                    ):
                        load_nursery_dataset(path)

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

    def test_cartesian_complete_original_dataset(self) -> None:
        self.assertTrue(self.audit["is_complete_cartesian"])
        self.assertEqual(self.audit["n_rows"], 12960)
        self.assertEqual(self.audit["unique_feature_combinations"], 12960)
        self.assertEqual(self.audit["duplicate_rows"], 0)

    def test_cartesian_rejects_illegal_feature_with_same_counts(self) -> None:
        df = self.df.copy()
        df.loc[0, "parents"] = "INVALID"
        audit = audit_nursery_dataset(df)
        self.assertEqual(audit["n_rows"], self.audit["n_rows"])
        self.assertEqual(
            audit["unique_feature_combinations"], self.audit["unique_feature_combinations"]
        )
        self.assertIn("INVALID", audit["invalid_values_per_column"]["parents"])
        self.assertFalse(audit["is_complete_cartesian"])

    def test_audit_reports_mixed_type_invalid_feature_values(self) -> None:
        cases = [
            ("string_and_none", ["INVALID", None]),
            ("string_and_nan", ["INVALID", float("nan")]),
            ("string_and_pd_na", ["INVALID", pd.NA]),
            ("string_and_number", ["INVALID", 42]),
            ("multiple_types", ["INVALID", None, float("nan"), pd.NA, 42, 3.5, "42", "nan"]),
        ]
        affected_indices = self.df.index[
            (self.df["health"] != "not_recom")
            & (self.df["has_nurs"] == "proper")
            & (self.df["social"] == "nonprob")
        ]
        for name, values in cases:
            with self.subTest(case=name):
                df = self.df.copy()
                # Pertahankan None/NaN/pd.NA sebagai nilai yang berbeda dalam fixture.
                df["parents"] = df["parents"].astype(object)
                for index, value in zip(affected_indices, values):
                    df.loc[index, "parents"] = value

                audit = audit_nursery_dataset(df)
                invalid = audit["invalid_values_per_column"]["parents"]
                self.assertEqual(len(invalid), len(values))
                for value in values:
                    if value is None or value is pd.NA:
                        self.assertTrue(any(actual is value for actual in invalid))
                    elif isinstance(value, float) and pd.isna(value):
                        self.assertTrue(any(
                            isinstance(actual, float) and pd.isna(actual) for actual in invalid
                        ))
                    else:
                        self.assertTrue(any(
                            type(actual) is type(value) and actual == value for actual in invalid
                        ))
                missing_count = sum(bool(pd.isna(value)) for value in values)
                self.assertEqual(audit["missing_per_column"]["parents"], missing_count)
                self.assertEqual(audit["missing_values_total"], missing_count)
                self.assertFalse(audit["is_complete_cartesian"])
                for pair_name, paired in audit["paired_equivalence_checks"].items():
                    baseline = self.audit["paired_equivalence_checks"][pair_name]
                    self.assertEqual(paired["expected_pairs"], baseline["expected_pairs"])
                    self.assertEqual(paired["compared_pairs"], baseline["compared_pairs"] - len(values))
                    self.assertEqual(paired["missing_pairs"], len(values))
                    self.assertEqual(paired["ambiguous_pairs"], 0)
                    self.assertEqual(paired["excluded_invalid_feature_rows"], len(values))
                    for label_result in paired["label_results"].values():
                        self.assertFalse(label_result["is_fully_equivalent"])

    def test_cartesian_rejects_missing_combination(self) -> None:
        audit = audit_nursery_dataset(self.df.iloc[1:])
        self.assertEqual(audit["n_rows"], 12959)
        self.assertEqual(audit["unique_feature_combinations"], 12959)
        self.assertEqual(audit["duplicate_rows"], 0)
        self.assertFalse(audit["is_complete_cartesian"])

    def test_cartesian_rejects_duplicate_combination(self) -> None:
        replaced = self.df.copy()
        replaced.loc[0, FEATURE_COLUMNS] = replaced.loc[1, FEATURE_COLUMNS]
        appended = pd.concat([self.df, self.df.iloc[[0]]], ignore_index=True)
        for df, n_rows, n_unique in [(replaced, 12960, 12959), (appended, 12961, 12960)]:
            with self.subTest(n_rows=n_rows):
                audit = audit_nursery_dataset(df)
                self.assertEqual(audit["n_rows"], n_rows)
                self.assertEqual(audit["unique_feature_combinations"], n_unique)
                self.assertEqual(audit["duplicate_rows"], 1)
                self.assertFalse(audit["is_complete_cartesian"])

    def test_cartesian_rejects_missing_feature_value(self) -> None:
        for missing in [None, float("nan"), pd.NA, ""]:
            with self.subTest(missing=repr(missing)):
                df = self.df.copy()
                df.loc[0, "parents"] = missing
                audit = audit_nursery_dataset(df)
                self.assertEqual(audit["n_rows"], 12960)
                self.assertEqual(audit["unique_feature_combinations"], 12960)
                self.assertEqual(audit["missing_per_column"]["parents"], 1)
                self.assertFalse(audit["is_complete_cartesian"])

    def test_cartesian_complete_after_reordering(self) -> None:
        shuffled = self.df.sample(frac=1, random_state=42)
        audit = audit_nursery_dataset(shuffled)
        self.assertTrue(audit["is_complete_cartesian"])
        self.assertEqual(audit["unique_feature_combinations"], 12960)

    def test_cartesian_feature_completeness_is_independent_of_labels(self) -> None:
        df = self.df.copy()
        df.loc[0, "label_original"] = "INVALID"
        df.loc[0, "label_4class"] = None
        audit = audit_nursery_dataset(df)
        self.assertTrue(audit["is_complete_cartesian"])
        self.assertEqual(audit["missing_per_column"]["label_4class"], 1)
        self.assertIn("INVALID", audit["label_5class_distribution"])

    def test_paired_equivalence_original_dataset(self) -> None:
        paired = self.audit["paired_equivalence_checks"]
        for name, expected, differences in [
            ("has_nurs_proper_vs_less_proper", 1728, 2),
            ("social_nonprob_vs_slightly_prob", 2880, 0),
        ]:
            with self.subTest(attribute=name):
                result = paired[name]
                self.assertEqual(result["expected_pairs"], expected)
                self.assertEqual(result["compared_pairs"], expected)
                self.assertEqual(result["missing_pairs"], 0)
                self.assertEqual(result["ambiguous_pairs"], 0)
                original = result["label_results"]["label_original"]
                self.assertEqual(original["different_pairs"], differences)
                self.assertEqual(original["same_pairs"], expected - differences)
                self.assertEqual(original["unavailable_label_pairs"], 0)
                self.assertAlmostEqual(
                    original["agreement_pct"], 100 * (expected - differences) / expected
                )
                self.assertEqual(original["is_fully_equivalent"], differences == 0)
                mapped = result["label_results"]["label_4class"]
                self.assertEqual(mapped["different_pairs"], 0)
                self.assertEqual(mapped["same_pairs"], expected)
                self.assertTrue(mapped["is_fully_equivalent"])
        examples = paired["has_nurs_proper_vs_less_proper"]["label_results"][
            "label_original"
        ]["difference_examples"]
        self.assertEqual(len(examples), 2)
        self.assertEqual({e["features"]["social"] for e in examples},
                         {"nonprob", "slightly_prob"})
        for example in examples:
            self.assertEqual(example["proper"], "recommend")
            self.assertEqual(example["less_proper"], "very_recom")

    def test_paired_equivalence_ignores_row_order_and_index(self) -> None:
        shuffled = self.df.sample(frac=1, random_state=42).reset_index(drop=True)
        self.assertEqual(
            audit_nursery_dataset(shuffled)["paired_equivalence_checks"],
            self.audit["paired_equivalence_checks"],
        )

    def test_identical_histograms_do_not_prove_paired_equivalence(self) -> None:
        df = self.df.copy()
        side = (df["has_nurs"] == "less_proper") & (df["health"] != "not_recom")
        i = df.index[side & (df["label_4class"] == "recommend")][0]
        j = df.index[side & (df["label_4class"] == "priority")][0]
        labels = ["label_original", "label_4class"]
        df.loc[[i, j], labels] = df.loc[[j, i], labels].to_numpy()
        audit = audit_nursery_dataset(df)
        name = "has_nurs_proper_vs_less_proper"
        self.assertEqual(audit["equivalence_checks"], self.audit["equivalence_checks"])
        self.assertTrue(audit["equivalence_checks"][name]["is_identical"])
        result = audit["paired_equivalence_checks"][name]["label_results"]["label_4class"]
        self.assertEqual(result["different_pairs"], 2)
        self.assertFalse(result["is_fully_equivalent"])

    def test_paired_equivalence_reports_missing_pairs(self) -> None:
        features = self.df.loc[0, [c for c in FEATURE_COLUMNS if c != "has_nurs"]]
        matching = (self.df[features.index] == features).all(axis=1)
        both_sides = matching & self.df["has_nurs"].isin(["proper", "less_proper"])
        for df in [self.df.drop(index=0), self.df[~both_sides]]:
            result = audit_nursery_dataset(df)["paired_equivalence_checks"][
                "has_nurs_proper_vs_less_proper"
            ]
            self.assertEqual(result["expected_pairs"], 1728)
            self.assertEqual(result["compared_pairs"], 1727)
            self.assertEqual(result["missing_pairs"], 1)
            self.assertEqual(len(result["missing_examples"]), 1)
            self.assertFalse(result["label_results"]["label_4class"]["is_fully_equivalent"])

    def test_paired_equivalence_rejects_duplicate_candidates(self) -> None:
        for label in [self.df.loc[0, "label_original"], "priority"]:
            with self.subTest(duplicate_label=label):
                extra = self.df.iloc[[0]].copy()
                extra["label_original"] = label
                df = pd.concat([self.df, extra], ignore_index=True)
                result = audit_nursery_dataset(df)["paired_equivalence_checks"][
                    "has_nurs_proper_vs_less_proper"
                ]
                self.assertEqual(result["ambiguous_pairs"], 1)
                self.assertEqual(result["compared_pairs"], 1727)
                self.assertEqual(result["ambiguous_examples"][0]["row_counts"],
                                 {"proper": 2, "less_proper": 1})
                self.assertFalse(result["label_results"]["label_4class"]["is_fully_equivalent"])

    def test_paired_equivalence_unavailable_pairs_and_labels(self) -> None:
        empty = audit_nursery_dataset(self.df.iloc[:0])["paired_equivalence_checks"]
        for result in empty.values():
            self.assertEqual(result["compared_pairs"], 0)
            self.assertEqual(result["missing_pairs"], result["expected_pairs"])
            self.assertLessEqual(len(result["missing_examples"]), 5)
            for labels in result["label_results"].values():
                self.assertIsNone(labels["agreement_pct"])
                self.assertFalse(labels["is_fully_equivalent"])
        for value in [None, "INVALID"]:
            with self.subTest(label=value):
                df = self.df.copy()
                df.loc[0, "label_original"] = value
                result = audit_nursery_dataset(df)["paired_equivalence_checks"][
                    "has_nurs_proper_vs_less_proper"
                ]
                original = result["label_results"]["label_original"]
                self.assertEqual(original["unavailable_label_pairs"], 1)
                self.assertFalse(original["is_fully_equivalent"])
                self.assertTrue(result["label_results"]["label_4class"]["is_fully_equivalent"])

    def test_paired_equivalence_excludes_health_veto(self) -> None:
        df = self.df.copy()
        df.loc[df["health"] == "not_recom", "label_original"] = "priority"
        self.assertEqual(
            audit_nursery_dataset(df)["paired_equivalence_checks"],
            self.audit["paired_equivalence_checks"],
        )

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

    def test_encoder_rejects_duplicate_series_features(self) -> None:
        for feature, first, other in [
            ("health", "recommended", "not_recom"),
            ("parents", "usual", "pretentious"),
        ]:
            for second in [first, other]:
                for strict in [True, False]:
                    with self.subTest(feature=feature, second=second, strict=strict):
                        row = pd.Series([first, second], index=[feature, feature])
                        with self.assertRaisesRegex(ValueError, rf"fitur duplikat.*{feature}"):
                            encode_row_to_facts(row, strict=strict)

    def test_normalizer_rejects_duplicate_series_features(self) -> None:
        for second in ["recommended", "not_recom"]:
            for strict in [True, False]:
                with self.subTest(second=second, strict=strict):
                    row = pd.Series(["recommended", second], index=["health", "health"])
                    with self.assertRaisesRegex(ValueError, r"fitur duplikat.*health"):
                        normalize_record(row, strict=strict)

    def test_batch_encoder_rejects_duplicate_feature_columns(self) -> None:
        for feature, first, other in [
            ("health", "recommended", "not_recom"),
            ("parents", "usual", "pretentious"),
        ]:
            for value in [first, other]:
                for strict in [True, False]:
                    with self.subTest(feature=feature, value=value, strict=strict):
                        df = pd.concat(
                            [self.df.head(1), pd.DataFrame({feature: [value]})], axis=1
                        )
                        with self.assertRaisesRegex(ValueError, rf"fitur duplikat.*{feature}"):
                            encode_dataframe_to_facts(df, strict=strict)

    def test_encoder_preserves_valid_empty_partial_and_timestamp_inputs(self) -> None:
        for strict in [True, False]:
            with self.subTest(strict=strict):
                self.assertEqual(encode_row_to_facts({}, strict=strict), [])
                self.assertEqual(
                    encode_row_to_facts({}, strict=strict, include_timestamps=True), {}
                )
                record = {
                    "health": pd.NA, "social": " non-prob ",
                    "finance": None, "housing": float("nan"), "form": "",
                }
                self.assertEqual(normalize_record(record, strict=strict), {"social": "nonprob"})
                self.assertEqual(
                    encode_row_to_facts(pd.Series(record), strict=strict), ["social(nonprob)"]
                )
                self.assertEqual(
                    encode_row_to_facts(record, strict=strict, include_timestamps=True),
                    {"social(nonprob)": 0},
                )
                self.assertEqual(
                    encode_row_to_facts(self.df.iloc[0], strict=strict, include_parents=True),
                    [f"{col}({self.df.iloc[0][col]})" for col in FEATURE_COLUMNS],
                )

    def test_encoder_ignores_target_labels_and_duplicate_nonfeatures(self) -> None:
        expected = encode_row_to_facts(self.df.iloc[0])
        record = self.df.iloc[0].to_dict()
        record.update(label_original="spec_prior", label_4class="priority", unknown="x")
        series = pd.concat([pd.Series(record), pd.Series({"label_original": "not_recom", "unknown": "y"})])
        df = pd.concat([pd.DataFrame([record]), pd.DataFrame({"label_original": ["not_recom"], "unknown": ["y"]})], axis=1)
        for strict in [True, False]:
            with self.subTest(strict=strict):
                self.assertEqual(encode_row_to_facts(record, strict=strict), expected)
                self.assertEqual(encode_row_to_facts(series, strict=strict), expected)
                self.assertEqual(encode_dataframe_to_facts(df, strict=strict), [expected])
                self.assertEqual(
                    normalize_record(series, strict=strict),
                    {col: record[col] for col in FEATURE_COLUMNS},
                )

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
