"""Unit tests for LATS UCT, Dialectical Self-Debate, 3f+1 BFT, Insectoid Swarm, and Agora."""

from __future__ import annotations

from lats_bft_consensus_engine import (
    DoorType,
    LatsNode,
    backpropagate_reward,
    compute_agora_pagerank,
    evaluate_bft_consensus,
    evaluate_dialectical_debate,
    extract_best_path,
    select_best_uct_child,
    step_stigmergic_swarm,
    uct_score,
)


def test_lats_uct_selection_and_backprop() -> None:
    unvisited = LatsNode(node_id="u", state="unexplored", visits=0, total_reward=0.0)
    visited = LatsNode(node_id="v", state="explored", visits=5, total_reward=4.0)
    root = LatsNode(node_id="root", state="init", visits=5, total_reward=4.0, children=[visited, unvisited])
    assert uct_score(unvisited, root.visits) == float("inf")
    assert select_best_uct_child(root) is unvisited

    backpropagate_reward([root, unvisited], 1.0)
    assert unvisited.visits == 1
    assert unvisited.mean_reward == 1.0
    assert extract_best_path(root) == ["root", "u"]


def test_dialectical_door_escalation() -> None:
    conv = evaluate_dialectical_debate(
        thesis_score=0.6,
        antithesis_score=0.5,
        synthesis_score=0.85,
        door_type=DoorType.ONE_WAY_DOOR,
    )
    assert conv.converged is True
    assert conv.escalation == "AUTO_RESOLVED"

    one_way = evaluate_dialectical_debate(
        thesis_score=0.65,
        antithesis_score=0.62,
        synthesis_score=0.50,
        door_type=DoorType.ONE_WAY_DOOR,
    )
    assert one_way.converged is False
    assert one_way.escalation == "WAITING_HUMAN"

    two_way = evaluate_dialectical_debate(
        thesis_score=0.65,
        antithesis_score=0.62,
        synthesis_score=0.50,
        door_type=DoorType.TWO_WAY_DOOR,
    )
    assert two_way.escalation == "ARBITRATED_TWO_WAY_DOOR"


def test_bft_quorum_and_equivocation_detection() -> None:
    votes = [
        {"node_id": "n1", "proposal": "A"},
        {"node_id": "n2", "proposal": "A"},
        {"node_id": "n3", "proposal": "A"},
        {"node_id": "n4", "proposal": "A"},
        {"node_id": "n4", "proposal": "B"},  # double vote -> disqualified
    ]
    res = evaluate_bft_consensus(votes, total_nodes=4)
    assert res.max_byzantine_faults == 1
    assert res.quorum_threshold == 3
    assert res.equivocators == ["n4"]
    assert res.reached_quorum is True
    assert res.winning_proposal == "A"


def test_insectoid_swarm_and_agora_pagerank() -> None:
    sw = step_stigmergic_swarm({"path1": 10.0, "path2": 2.0}, {"path1": 5.0, "path2": 0.0})
    assert sw.dominant_trail == "path1"
    assert sw.quorum_reached is True

    ag = compute_agora_pagerank({"a": ["b"], "b": ["c"], "c": ["b"]})
    assert ag.converged is True
    assert ag.top_agent == "b"
    assert abs(sum(ag.scores.values()) - 1.0) < 1e-4
