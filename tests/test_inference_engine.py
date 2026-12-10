"""Unit tests untuk mesin inferensi mandiri (Anggota C — src/inference_engine.py)."""

from __future__ import annotations

from collections import Counter

from src.data_prep import (
    build_standard_test_cases,
    encode_dataframe_to_facts,
    load_nursery_dataset,
)
from src.inference_engine import (
    RuleBasedInferenceEngine,
    format_how_trace,
    format_why_not,
)
from src.knowledge_base import Rule, build_knowledge_base


def test_seven_standard_test_cases_indexed_and_naive() -> None:
    rules = build_knowledge_base()
    engine = RuleBasedInferenceEngine(rules)
    test_cases = build_standard_test_cases()

    for tc in test_cases:
        res_idx = engine.infer_indexed(tc["facts"], strategy="hierarchical")
        res_naive = engine.infer_naive(tc["facts"], strategy="hierarchical")

        assert res_idx.decision == tc["expected_decision"], f"{tc['id']} indexed mismatch"
        assert res_naive.decision == tc["expected_decision"], f"{tc['id']} naive mismatch"
        assert set(res_idx.fired_layer1) == set(tc["expected_layer1"]), f"{tc['id']} L1 mismatch"
        assert set(res_naive.fired_layer1) == set(tc["expected_layer1"])
        assert res_idx.has_conflict is tc["expected_conflict"]
        assert res_naive.has_conflict is tc["expected_conflict"]

        if tc["expected_decision"] == "undecided":
            assert len(res_idx.why_not) > 0
            assert "WHY-NOT" in format_why_not(res_idx)
        else:
            assert len(res_idx.why_not) == 0

        trace_text = format_how_trace(res_idx)
        assert f"Decision={tc['expected_decision']}" in trace_text


def test_order_invariance_hierarchical_vs_rule_ordering() -> None:
    rules = build_knowledge_base()
    reversed_rules = list(reversed(rules))

    engine_normal = RuleBasedInferenceEngine(rules)
    engine_reversed = RuleBasedInferenceEngine(reversed_rules)

    tc05 = next(tc for tc in build_standard_test_cases() if tc["id"] == "TC-05")

    # Hierarchical harus 100% tahan terhadap pembalikan urutan aturan
    assert engine_normal.infer_indexed(tc05["facts"], strategy="hierarchical").decision == "spec_prior"
    assert engine_reversed.infer_indexed(tc05["facts"], strategy="hierarchical").decision == "spec_prior"

    # Rule Ordering rentan terhadap urutan: R14 muncul sebelum R11 saat dibalik -> priority
    assert engine_normal.infer_indexed(tc05["facts"], strategy="rule_ordering").decision == "spec_prior"
    assert engine_reversed.infer_indexed(tc05["facts"], strategy="rule_ordering").decision == "priority"


def test_full_dataset_equivalence_and_empirical_profile() -> None:
    df = load_nursery_dataset("data/nursery.data")
    all_facts = encode_dataframe_to_facts(df, include_parents=False)
    engine = RuleBasedInferenceEngine(build_knowledge_base())

    dist_idx: Counter[str] = Counter()
    conflicts_idx = 0
    evals_idx = 0
    evals_naive = 0

    for facts in all_facts:
        r_idx = engine.infer_indexed(facts, strategy="hierarchical")
        r_naive = engine.infer_naive(facts, strategy="hierarchical")

        assert r_idx.decision == r_naive.decision
        assert r_idx.decision_rule_id == r_naive.decision_rule_id
        assert r_idx.has_conflict == r_naive.has_conflict

        dist_idx[r_idx.decision] += 1
        if r_idx.has_conflict:
            conflicts_idx += 1
        evals_idx += r_idx.premise_evaluations
        evals_naive += r_naive.premise_evaluations

    assert sum(dist_idx.values()) == 12960
    assert dist_idx["not_recom"] == 4320
    assert dist_idx["priority"] == 3552
    assert dist_idx["spec_prior"] == 2304
    assert dist_idx["recommend"] == 192
    assert dist_idx["undecided"] == 2592
    assert conflicts_idx == 576
    assert evals_idx < evals_naive


def test_memoized_backward_chaining_and_cycle_guard() -> None:
    engine = RuleBasedInferenceEngine(build_knowledge_base())
    tcs = {tc["id"]: tc for tc in build_standard_test_cases()}

    bc1 = engine.prove_backward(tcs["TC-01"]["facts"], "keputusan(recommend)")
    assert bc1.proven is True
    assert bc1.proof_tree["rule_id"] == "R15"

    bc4 = engine.prove_backward(tcs["TC-04"]["facts"], "keputusan(not_recom)")
    assert bc4.proven is True
    assert bc4.proof_tree["rule_id"] == "R9"

    bc5 = engine.prove_backward(tcs["TC-05"]["facts"], "keputusan(spec_prior)")
    assert bc5.proven is True
    assert bc5.proof_tree["rule_id"] == "R11"

    bc6 = engine.prove_backward(tcs["TC-06"]["facts"], "keputusan(recommend)")
    assert bc6.proven is False

    # Uji cycle guard pada aturan siklik sintetis
    cyclic_rules = [
        Rule("C1", 1, (frozenset({"b"}),), "a", 10, 1, "synthetic"),
        Rule("C2", 1, (frozenset({"a"}),), "b", 10, 1, "synthetic"),
    ]
    cyclic_engine = RuleBasedInferenceEngine(cyclic_rules)
    bc_cycle = cyclic_engine.prove_backward([], "a")
    assert bc_cycle.proven is False
