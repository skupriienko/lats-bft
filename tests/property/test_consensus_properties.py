"""Property-based tests for BFT 3f+1 math, PageRank conservation, and Swarm entropy."""

from __future__ import annotations

from lats_bft_consensus_engine import compute_agora_pagerank, evaluate_bft_consensus, step_stigmergic_swarm


def test_property_bft_quorum_formula_for_n_1_to_20() -> None:
    for n in range(1, 21):
        res = evaluate_bft_consensus([], total_nodes=n)
        f = (n - 1) // 3
        assert res.max_byzantine_faults == f
        assert res.quorum_threshold == 2 * f + 1
        assert res.reached_quorum is False


def test_property_agora_pagerank_sums_to_one() -> None:
    graphs = [
        {"a": ["b"], "b": ["a"]},
        {"a": ["b", "c"], "b": ["c"], "c": []},
        {"n1": ["n2"], "n2": ["n3"], "n3": ["n4"], "n4": ["n1"]},
    ]
    for g in graphs:
        res = compute_agora_pagerank(g)
        assert res.converged is True
        assert abs(sum(res.scores.values()) - 1.0) < 1e-4
        assert all(v > 0.0 for v in res.scores.values())


def test_property_swarm_entropy_non_negative() -> None:
    for rho in (0.0, 0.15, 0.5, 0.9):
        sw = step_stigmergic_swarm({"A": 4.0, "B": 4.0}, {"A": 1.0, "B": 1.0}, evaporation_rho=rho)
        assert sw.entropy >= 0.0
        assert sw.quorum_reached is False
