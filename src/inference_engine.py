"""Mesin Inferensi Mandiri (Forward Chaining, Conflict Resolution, Backward Chaining).

Implementasi 100% mandiri menggunakan Python standard library (tanpa library
expert system siap pakai) untuk Proyek Akhir KOM1327 — Topik 3 (Kelompok 17).

Komponen utama:
1. Agenda-Driven Indexed Forward Chaining (O(N + K), Dowling-Gallier + Alpha Fact Index)
2. Naive Iterative Scan Forward Chaining (O(R^2 * P), baseline pembanding)
3. Hierarchical Conflict Resolution (Refractoriness -> Salience -> Specificity -> Recency -> Order)
   beserta mode pembanding ``specificity_only`` dan ``rule_ordering``
4. Dual-Mode Explanation Facility (HOW Trace & WHY-NOT Diagnostics)
5. Memoized Goal-Driven Backward Chaining dengan Cycle Guard (pengayaan)
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import time
from typing import Iterable, Literal

from src.knowledge_base import Rule

ConflictStrategy = Literal["hierarchical", "specificity_only", "rule_ordering"]
DECISION_PREFIX = "keputusan("


@dataclass(frozen=True)
class TraceStep:
    """Satu langkah eksekusi aturan pada jejak inferensi (HOW Trace)."""

    step: int
    fired_rule_id: str
    layer: int
    conclusion: str
    conflict_set: tuple[str, ...]
    matched_facts: tuple[str, ...]
    resolution_reason: str


@dataclass(frozen=True)
class ConflictEvent:
    """Rekaman konflik keputusan ketika >1 aturan Lapis 2 menghasilkan keputusan berbeda."""

    candidate_rules: tuple[tuple[str, str, int, int, int], ...]
    winner_rule_id: str
    winner_decision: str
    losers: tuple[tuple[str, str], ...]
    strategy: str
    reason: str


@dataclass(frozen=True)
class WhyNotItem:
    """Diagnostik near-miss aturan Lapis 2 yang gagal terpicu (WHY-NOT Diagnostics)."""

    rule_id: str
    conclusion: str
    satisfied_clauses: tuple[str, ...]
    missing_clauses: tuple[str, ...]
    missing_count: int


@dataclass(frozen=True)
class InferenceResult:
    """Hasil lengkap satu proses inferensi Forward Chaining."""

    decision: str
    decision_rule_id: str | None
    status: str
    engine: str
    strategy: str
    initial_facts: tuple[str, ...]
    derived_facts: tuple[str, ...]
    fired_rules: tuple[str, ...]
    fired_layer1: tuple[str, ...]
    fired_layer2: tuple[str, ...]
    trace: tuple[TraceStep, ...]
    conflicts: tuple[ConflictEvent, ...]
    has_conflict: bool
    why_not: tuple[WhyNotItem, ...]
    premise_evaluations: int
    iterations: int
    elapsed_ms: float


@dataclass(frozen=True)
class BackwardResult:
    """Hasil pembuktian hipotesis tunggal pada Memoized Backward Chaining."""

    goal: str
    proven: bool
    proof_tree: dict
    rules_checked: int
    facts_checked: int
    cache_hits: int
    elapsed_ms: float


def extract_decision_label(conclusion: str) -> str:
    """Mengambil label kelas dari predikat ``keputusan(label)``."""
    if conclusion.startswith(DECISION_PREFIX) and conclusion.endswith(")"):
        return conclusion[len(DECISION_PREFIX) : -1]
    return conclusion


def _format_clause(clause: frozenset[str]) -> str:
    items = sorted(clause)
    if len(items) == 1:
        return items[0]
    return "(" + " OR ".join(items) + ")"


class RuleBasedInferenceEngine:
    """Mesin inferensi berbasis aturan produksi untuk Knowledge Base ``R1``-``R15``."""

    def __init__(self, rules: Iterable[Rule]) -> None:
        self.rules: list[Rule] = list(rules)
        self.rule_by_id: dict[str, Rule] = {r.rule_id: r for r in self.rules}
        self.rule_order: dict[str, int] = {r.rule_id: idx for idx, r in enumerate(self.rules)}

        # Precompute Alpha / Inverted Fact-to-Rule Index: fact -> [(rule_id, clause_idx)]
        self.fact_index: dict[str, list[tuple[str, int]]] = {}
        for rule in self.rules:
            for clause_idx, clause in enumerate(rule.premises):
                for fact in clause:
                    self.fact_index.setdefault(fact, []).append((rule.rule_id, clause_idx))

        # Precompute Goal Index untuk Backward Chaining (urut Salience & Specificity)
        self.goal_index: dict[str, list[Rule]] = {}
        for rule in self.rules:
            self.goal_index.setdefault(rule.conclusion, []).append(rule)
        for goal, goal_rules in self.goal_index.items():
            goal_rules.sort(
                key=lambda r: (-r.salience, -r.specificity, self.rule_order[r.rule_id])
            )

    @staticmethod
    def _normalize_facts_input(
        facts: Iterable[str] | Iterable[tuple[str, int]],
    ) -> tuple[dict[str, int], tuple[str, ...]]:
        """Menerima iterable fakta string atau tuple ``(fact, timestamp)``."""
        wm: dict[str, int] = {}
        ordered: list[str] = []
        next_ts = 1
        for item in facts:
            if isinstance(item, tuple):
                fact, ts = str(item[0]), int(item[1])
            else:
                fact, ts = str(item), next_ts
                next_ts += 1
            if fact not in wm:
                wm[fact] = ts
                ordered.append(fact)
        return wm, tuple(ordered)

    def _rule_recency(self, rule: Rule, wm: dict[str, int]) -> int:
        """Timestamp terbaru (maksimum) dari fakta yang memenuhi premis aturan."""
        recency = 0
        for clause in rule.premises:
            clause_ts = [wm[f] for f in clause if f in wm]
            if clause_ts:
                recency = max(recency, max(clause_ts))
        return recency

    def _matched_facts_for_rule(self, rule: Rule, wm: dict[str, int]) -> tuple[str, ...]:
        matched: list[str] = []
        for clause in rule.premises:
            for fact in sorted(clause):
                if fact in wm:
                    matched.append(fact)
                    break
        return tuple(matched)

    def _rank_key(
        self,
        rule: Rule,
        wm: dict[str, int],
        strategy: ConflictStrategy,
    ) -> tuple:
        order = self.rule_order[rule.rule_id]
        recency = self._rule_recency(rule, wm)
        if strategy == "hierarchical":
            return (-rule.salience, -rule.specificity, -recency, order)
        if strategy == "specificity_only":
            return (-rule.specificity, order)
        if strategy == "rule_ordering":
            return (order,)
        raise ValueError(
            f"Strategi resolusi konflik tidak dikenal: {strategy!r}. "
            "Pilih salah satu dari: 'hierarchical', 'specificity_only', 'rule_ordering'."
        )

    def _select_from_conflict_set(
        self,
        conflict_set: Iterable[str],
        wm: dict[str, int],
        strategy: ConflictStrategy,
    ) -> tuple[Rule, str]:
        candidates = [self.rule_by_id[rid] for rid in conflict_set]
        candidates.sort(key=lambda r: self._rank_key(r, wm, strategy))
        winner = candidates[0]
        if len(candidates) == 1:
            return winner, "single_candidate"
        if strategy == "hierarchical":
            return (
                winner,
                f"hierarchical(salience={winner.salience}, specificity={winner.specificity}, "
                f"recency={self._rule_recency(winner, wm)})",
            )
        if strategy == "specificity_only":
            return winner, f"specificity_only(specificity={winner.specificity})"
        return winner, f"rule_ordering(order={self.rule_order[winner.rule_id]})"

    def _resolve_final_decision(
        self,
        fired_layer2: list[Rule],
        wm: dict[str, int],
        strategy: ConflictStrategy,
    ) -> tuple[str, str | None, tuple[ConflictEvent, ...]]:
        if not fired_layer2:
            return "undecided", None, ()

        ranked = sorted(fired_layer2, key=lambda r: self._rank_key(r, wm, strategy))
        winner = ranked[0]
        winner_decision = extract_decision_label(winner.conclusion)

        distinct_decisions = {extract_decision_label(r.conclusion) for r in ranked}
        conflicts: list[ConflictEvent] = []
        if len(distinct_decisions) > 1:
            candidates_info = tuple(
                (
                    r.rule_id,
                    extract_decision_label(r.conclusion),
                    r.salience,
                    r.specificity,
                    self._rule_recency(r, wm),
                )
                for r in ranked
            )
            losers = tuple(
                (r.rule_id, extract_decision_label(r.conclusion))
                for r in ranked[1:]
                if extract_decision_label(r.conclusion) != winner_decision
            )
            if strategy == "hierarchical":
                reason = (
                    f"{winner.rule_id} ({winner_decision}) menang via Hierarchical "
                    f"(Salience={winner.salience}, Specificity={winner.specificity}, "
                    f"Recency={self._rule_recency(winner, wm)})"
                )
            elif strategy == "specificity_only":
                reason = (
                    f"{winner.rule_id} ({winner_decision}) menang via Specificity-Only "
                    f"(Specificity={winner.specificity})"
                )
            else:
                reason = (
                    f"{winner.rule_id} ({winner_decision}) menang via Rule Ordering "
                    f"(Order={self.rule_order[winner.rule_id]})"
                )
            conflicts.append(
                ConflictEvent(
                    candidate_rules=candidates_info,
                    winner_rule_id=winner.rule_id,
                    winner_decision=winner_decision,
                    losers=losers,
                    strategy=strategy,
                    reason=reason,
                )
            )

        return winner_decision, winner.rule_id, tuple(conflicts)

    def _diagnose_why_not(self, wm: dict[str, int], top_k: int = 4) -> tuple[WhyNotItem, ...]:
        """Menghasilkan diagnostik near-miss untuk aturan Lapis 2 yang gagal terpicu."""
        items: list[WhyNotItem] = []
        for rule in self.rules:
            if rule.layer != 2:
                continue
            satisfied: list[str] = []
            missing: list[str] = []
            for clause in rule.premises:
                if any(f in wm for f in clause):
                    satisfied.append(_format_clause(clause))
                else:
                    missing.append(_format_clause(clause))
            if missing:
                items.append(
                    WhyNotItem(
                        rule_id=rule.rule_id,
                        conclusion=rule.conclusion,
                        satisfied_clauses=tuple(satisfied),
                        missing_clauses=tuple(missing),
                        missing_count=len(missing),
                    )
                )
        items.sort(key=lambda x: (x.missing_count, -len(x.satisfied_clauses), self.rule_order[x.rule_id]))
        return tuple(items[:top_k])

    def infer_indexed(
        self,
        facts: Iterable[str] | Iterable[tuple[str, int]],
        strategy: ConflictStrategy = "hierarchical",
    ) -> InferenceResult:
        """Agenda-Driven Indexed Forward Chaining (O(N + K))."""
        t0 = time.perf_counter()
        wm, initial_facts = self._normalize_facts_input(facts)
        next_ts = max(wm.values(), default=0) + 1

        agenda: deque[str] = deque(initial_facts)
        satisfied_clauses: dict[str, list[bool]] = {
            r.rule_id: [False] * len(r.premises) for r in self.rules
        }
        unsatisfied_count: dict[str, int] = {r.rule_id: len(r.premises) for r in self.rules}
        conflict_set: set[str] = set()
        fired: set[str] = set()

        trace: list[TraceStep] = []
        derived_facts: list[str] = []
        fired_order: list[str] = []
        fired_l1: list[str] = []
        fired_l2: list[Rule] = []

        premise_evaluations = 0
        iterations = 0

        while agenda or conflict_set:
            # 1. Proses semua fakta baru di agenda via Inverted Fact Index
            while agenda:
                fact = agenda.popleft()
                for rule_id, clause_idx in self.fact_index.get(fact, ()):
                    premise_evaluations += 1
                    if rule_id in fired:
                        continue
                    if not satisfied_clauses[rule_id][clause_idx]:
                        satisfied_clauses[rule_id][clause_idx] = True
                        unsatisfied_count[rule_id] -= 1
                        if unsatisfied_count[rule_id] == 0:
                            conflict_set.add(rule_id)

            if not conflict_set:
                break

            # 2. Resolusi konflik & eksekusi 1 aturan terpilih
            iterations += 1
            cs_snapshot = tuple(sorted(conflict_set, key=lambda rid: self.rule_order[rid]))
            winner, reason = self._select_from_conflict_set(conflict_set, wm, strategy)
            conflict_set.remove(winner.rule_id)
            fired.add(winner.rule_id)

            matched_facts = self._matched_facts_for_rule(winner, wm)
            fired_order.append(winner.rule_id)
            if winner.layer == 1:
                fired_l1.append(winner.rule_id)
            else:
                fired_l2.append(winner)

            if winner.conclusion not in wm:
                wm[winner.conclusion] = next_ts
                next_ts += 1
                derived_facts.append(winner.conclusion)
                agenda.append(winner.conclusion)

            trace.append(
                TraceStep(
                    step=iterations,
                    fired_rule_id=winner.rule_id,
                    layer=winner.layer,
                    conclusion=winner.conclusion,
                    conflict_set=cs_snapshot,
                    matched_facts=matched_facts,
                    resolution_reason=reason,
                )
            )

        decision, decision_rule_id, conflicts = self._resolve_final_decision(
            fired_l2, wm, strategy
        )
        why_not = self._diagnose_why_not(wm) if decision == "undecided" else ()
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        return InferenceResult(
            decision=decision,
            decision_rule_id=decision_rule_id,
            status="decided" if decision != "undecided" else "undecided",
            engine="indexed_fc",
            strategy=strategy,
            initial_facts=initial_facts,
            derived_facts=tuple(derived_facts),
            fired_rules=tuple(fired_order),
            fired_layer1=tuple(fired_l1),
            fired_layer2=tuple(r.rule_id for r in fired_l2),
            trace=tuple(trace),
            conflicts=conflicts,
            has_conflict=len(conflicts) > 0,
            why_not=why_not,
            premise_evaluations=premise_evaluations,
            iterations=iterations,
            elapsed_ms=elapsed_ms,
        )

    def infer_naive(
        self,
        facts: Iterable[str] | Iterable[tuple[str, int]],
        strategy: ConflictStrategy = "hierarchical",
    ) -> InferenceResult:
        """Naive Iterative Scan Forward Chaining (O(R^2 * P)) sebagai baseline pembanding."""
        t0 = time.perf_counter()
        wm, initial_facts = self._normalize_facts_input(facts)
        next_ts = max(wm.values(), default=0) + 1

        fired: set[str] = set()
        trace: list[TraceStep] = []
        derived_facts: list[str] = []
        fired_order: list[str] = []
        fired_l1: list[str] = []
        fired_l2: list[Rule] = []

        premise_evaluations = 0
        iterations = 0

        while True:
            conflict_set: list[str] = []
            for rule in self.rules:
                if rule.rule_id in fired:
                    continue
                all_satisfied = True
                for clause in rule.premises:
                    premise_evaluations += 1
                    if not any(f in wm for f in clause):
                        all_satisfied = False
                        break
                if all_satisfied:
                    conflict_set.append(rule.rule_id)

            if not conflict_set:
                break

            iterations += 1
            cs_snapshot = tuple(conflict_set)
            winner, reason = self._select_from_conflict_set(conflict_set, wm, strategy)
            fired.add(winner.rule_id)

            matched_facts = self._matched_facts_for_rule(winner, wm)
            fired_order.append(winner.rule_id)
            if winner.layer == 1:
                fired_l1.append(winner.rule_id)
            else:
                fired_l2.append(winner)

            if winner.conclusion not in wm:
                wm[winner.conclusion] = next_ts
                next_ts += 1
                derived_facts.append(winner.conclusion)

            trace.append(
                TraceStep(
                    step=iterations,
                    fired_rule_id=winner.rule_id,
                    layer=winner.layer,
                    conclusion=winner.conclusion,
                    conflict_set=cs_snapshot,
                    matched_facts=matched_facts,
                    resolution_reason=reason,
                )
            )

        decision, decision_rule_id, conflicts = self._resolve_final_decision(
            fired_l2, wm, strategy
        )
        why_not = self._diagnose_why_not(wm) if decision == "undecided" else ()
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        return InferenceResult(
            decision=decision,
            decision_rule_id=decision_rule_id,
            status="decided" if decision != "undecided" else "undecided",
            engine="naive_fc",
            strategy=strategy,
            initial_facts=initial_facts,
            derived_facts=tuple(derived_facts),
            fired_rules=tuple(fired_order),
            fired_layer1=tuple(fired_l1),
            fired_layer2=tuple(r.rule_id for r in fired_l2),
            trace=tuple(trace),
            conflicts=conflicts,
            has_conflict=len(conflicts) > 0,
            why_not=why_not,
            premise_evaluations=premise_evaluations,
            iterations=iterations,
            elapsed_ms=elapsed_ms,
        )

    def prove_backward(
        self,
        facts: Iterable[str] | Iterable[tuple[str, int]],
        goal: str,
    ) -> BackwardResult:
        """Memoized Goal-Driven Backward Chaining dengan Cycle Guard & Short-Circuit."""
        t0 = time.perf_counter()
        wm, _ = self._normalize_facts_input(facts)
        proven_cache: dict[str, tuple[bool, dict]] = {}
        active_goals: set[str] = set()
        stats = {"rules_checked": 0, "facts_checked": 0, "cache_hits": 0}

        def _prove(subgoal: str) -> tuple[bool, dict]:
            if subgoal in proven_cache:
                stats["cache_hits"] += 1
                return proven_cache[subgoal]

            stats["facts_checked"] += 1
            if subgoal in wm:
                node = {"goal": subgoal, "source": "initial_fact", "proven": True}
                proven_cache[subgoal] = (True, node)
                return True, node

            if subgoal in active_goals:
                return False, {"goal": subgoal, "source": "cycle_detected", "proven": False}

            active_goals.add(subgoal)
            candidate_rules = self.goal_index.get(subgoal, [])
            attempted: list[dict] = []

            for rule in candidate_rules:
                stats["rules_checked"] += 1
                clause_proofs: list[dict] = []
                rule_ok = True

                for clause in rule.premises:
                    clause_ok = False
                    clause_node: dict = {}
                    for option in sorted(clause):
                        ok, child = _prove(option)
                        if ok:
                            clause_ok = True
                            clause_node = child
                            break
                    if not clause_ok:
                        rule_ok = False
                        break  # Short-circuit AND evaluation
                    clause_proofs.append(clause_node)

                if rule_ok:
                    active_goals.remove(subgoal)
                    node = {
                        "goal": subgoal,
                        "source": "rule",
                        "rule_id": rule.rule_id,
                        "proven": True,
                        "premises": clause_proofs,
                    }
                    proven_cache[subgoal] = (True, node)
                    return True, node

                attempted.append({"rule_id": rule.rule_id, "proven": False})

            active_goals.remove(subgoal)
            fail_node = {
                "goal": subgoal,
                "source": "unprovable",
                "proven": False,
                "attempted_rules": attempted,
            }
            proven_cache[subgoal] = (False, fail_node)
            return False, fail_node

        proven, proof_tree = _prove(goal)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return BackwardResult(
            goal=goal,
            proven=proven,
            proof_tree=proof_tree,
            rules_checked=stats["rules_checked"],
            facts_checked=stats["facts_checked"],
            cache_hits=stats["cache_hits"],
            elapsed_ms=elapsed_ms,
        )


def format_how_trace(result: InferenceResult) -> str:
    """Memformat jejak inferensi (HOW Trace) menjadi teks terstruktur yang mudah dibaca."""
    lines = [
        f"Engine={result.engine} | Strategy={result.strategy} | "
        f"Decision={result.decision} (rule={result.decision_rule_id}) | "
        f"Conflict={result.has_conflict}",
        f"Fakta Awal ({len(result.initial_facts)}): {', '.join(result.initial_facts)}",
    ]
    if not result.trace:
        lines.append("  (Tidak ada aturan yang terpicu)")
    else:
        for step in result.trace:
            lines.append(
                f"  Step {step.step}: [{step.fired_rule_id} | L{step.layer}] "
                f"-> {step.conclusion} | matched={list(step.matched_facts)} "
                f"| CS={list(step.conflict_set)} | {step.resolution_reason}"
            )
    if result.conflicts:
        for conf in result.conflicts:
            lines.append(f"  [CONFLICT RESOLVED] {conf.reason} | losers={list(conf.losers)}")
    return "\n".join(lines)


def format_why_not(result: InferenceResult) -> str:
    """Memformat diagnostik WHY-NOT saat keputusan bernilai ``undecided``."""
    if result.decision != "undecided":
        return f"Keputusan sudah tercapai: {result.decision} (via {result.decision_rule_id})."
    lines = ["[WHY-NOT DIAGNOSTICS — Aturan Keputusan Terdekat yang Gagal Terpicu]"]
    for item in result.why_not:
        lines.append(
            f"  - {item.rule_id} -> {item.conclusion} | kurang {item.missing_count} premis: "
            f"{', '.join(item.missing_clauses)} (terpenuhi: {', '.join(item.satisfied_clauses) or '-'})"
        )
    return "\n".join(lines)
