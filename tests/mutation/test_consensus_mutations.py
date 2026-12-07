"""Mutation tests verifying Byzantine equivocation, quorum loss, and debate/LATS flips."""

from __future__ import annotations

import pytest

from lats_bft_consensus_engine import (
    DoorType,
    LatsNode,
    compute_agora_pagerank,
    evaluate_bft_consensus,
    evaluate_dialectical_debate,
    extract_best_path,
    step_stigmergic_swarm,
)


def test_mutation_equivocation_breaks_bft_quorum() -> None:
    honest_votes = [
        {"node_id": "n1", "proposal": "X"},
        {"node_id": "n2", "proposal": "X"},
        {"node_id": "n3", "proposal": "X"},
    ]
    assert evaluate_bft_consensus(honest_votes, total_nodes=4).reached_quorum is True

    # Mutate n3 to equivocate -> only 2 honest votes left (< quorum 3)
    mutated_votes = honest_votes + [{"node_id": "n3", "proposal": "Y"}]
    res = evaluate_bft_consensus(mutated_votes, total_nodes=4)
    assert res.reached_quorum is False
    assert res.equivocators == ["n3"]


def test_mutation_swarm_evaporation_drops_quorum_when_competing_trail_spikes() -> None:
    res1 = step_stigmergic_swarm({"A": 10.0, "B": 1.0}, {"A": 0.0, "B": 0.0}, quorum_fraction=0.6)
    assert res1.quorum_reached is True

    res2 = step_stigmergic_swarm({"A": 10.0, "B": 1.0}, {"A": 0.0, "B": 8.0}, quorum_fraction=0.6)
    assert res2.quorum_reached is False


@pytest.mark.parametrize(
    ("door", "expected_escalation"),
    [
        (DoorType.TWO_WAY_DOOR, "ARBITRATED_TWO_WAY_DOOR"),
        (DoorType.ONE_WAY_DOOR, "WAITING_HUMAN"),
    ],
)
def test_mutation_dialectical_door_type_flips_escalation(door: DoorType, expected_escalation: str) -> None:
    res = evaluate_dialectical_debate(
        thesis_score=0.65,
        antithesis_score=0.60,
        synthesis_score=0.50,
        door_type=door,
    )
    assert res.converged is False
    assert res.escalation == expected_escalation


def test_mutation_lats_reward_flip_changes_best_path() -> None:
    c1 = LatsNode(node_id="c1", state="s1", visits=2, total_reward=1.8)
    c2 = LatsNode(node_id="c2", state="s2", visits=2, total_reward=0.4)
    root = LatsNode(node_id="root", state="init", visits=4, total_reward=2.2, children=[c1, c2])
    assert extract_best_path(root) == ["root", "c1"]

    c2.total_reward = 1.95
    assert extract_best_path(root) == ["root", "c2"]


def test_mutation_agora_endorsement_flip_changes_top_agent() -> None:
    r1 = compute_agora_pagerank({"a": ["b"], "b": ["c"], "c": ["b"]})
    assert r1.top_agent == "b"

    r2 = compute_agora_pagerank({"a": ["c"], "b": ["c"], "c": ["a"]})
    assert r2.top_agent == "c"
