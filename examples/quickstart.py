"""Quickstart demonstrating all five engines of lats-bft."""

from __future__ import annotations

from lats_bft import (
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


def main() -> None:
    # 1. LATS UCT Tree Search
    child_a = LatsNode(node_id="plan_a", state="refactor_api", visits=4, total_reward=3.2)
    child_b = LatsNode(node_id="plan_b", state="patch_inline", visits=2, total_reward=0.8)
    root = LatsNode(node_id="root", state="init", visits=6, total_reward=4.0, children=[child_a, child_b])

    score_a = uct_score(child_a, parent_visits=root.visits)
    selected = select_best_uct_child(root)
    backpropagate_reward([root, child_a], reward=1.0)
    best_path = extract_best_path(root)
    print(f"LATS UCT: score_a={score_a:.4f}, selected={selected.node_id if selected else None}, path={best_path}")

    # 2. Dialectical Self-Debate
    debate = evaluate_dialectical_debate(
        thesis_score=0.62,
        antithesis_score=0.55,
        synthesis_score=0.88,
        door_type=DoorType.TWO_WAY_DOOR,
    )
    print(
        f"Dialectical: converged={debate.converged}, winner={debate.winning_position}, escalation={debate.escalation}"
    )  # noqa: E501

    # 3. 3f+1 BFT Consensus with equivocation detection
    bft = evaluate_bft_consensus(
        votes=[
            {"node_id": "n1", "proposal": "deploy_v2"},
            {"node_id": "n2", "proposal": "deploy_v2"},
            {"node_id": "n3", "proposal": "deploy_v2"},
            {"node_id": "n4", "proposal": "deploy_v2"},
            {"node_id": "n4", "proposal": "rollback"},  # equivocator excluded
        ],
        total_nodes=4,
    )
    print(f"BFT: quorum={bft.reached_quorum}, winner={bft.winning_proposal}, equivocators={bft.equivocators}")

    # 4. Insectoid Stigmergic Swarm
    swarm = step_stigmergic_swarm(
        trails={"route_a": 5.0, "route_b": 1.0},
        deposits={"route_a": 4.0, "route_b": 0.0},
    )
    print(f"Swarm: dominant={swarm.dominant_trail}, quorum={swarm.quorum_reached}, entropy={swarm.entropy}")

    # 5. Agora PageRank Epistemic Reputation
    agora = compute_agora_pagerank(
        edges={"agent_a": ["agent_b"], "agent_b": ["agent_c"], "agent_c": ["agent_b"]},
    )
    print(f"Agora: converged={agora.converged}, top_agent={agora.top_agent}, scores={agora.scores}")


if __name__ == "__main__":
    main()
