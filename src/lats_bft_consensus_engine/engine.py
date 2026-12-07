"""Core algorithms: LATS UCT, Dialectical Self-Debate, 3f+1 BFT, Insectoid Swarm, and Agora PageRank."""

from __future__ import annotations

import math
from typing import Any

from .models import (
    AgoraReputationResult,
    BftConsensusResult,
    DialecticalResult,
    DoorType,
    LatsNode,
    SwarmQuorumResult,
)


def uct_score(node: LatsNode, parent_visits: int, exploration_c: float = 1.41421356237) -> float:
    """Compute UCT1 score: mean_reward + c * sqrt(ln(N_parent) / N_child)."""
    if node.visits == 0:
        return float("inf")
    if parent_visits <= 0:
        return node.mean_reward
    return node.mean_reward + exploration_c * math.sqrt(math.log(parent_visits) / node.visits)


def select_best_uct_child(parent: LatsNode, exploration_c: float = 1.41421356237) -> LatsNode | None:
    """Select the child node maximizing UCT1 score."""
    if not parent.children:
        return None
    return max(parent.children, key=lambda child: uct_score(child, parent.visits, exploration_c))


def backpropagate_reward(path: list[LatsNode], reward: float) -> None:
    """Backpropagate a rollout reward up a LATS path."""
    for node in path:
        node.visits += 1
        node.total_reward += reward


def extract_best_path(root: LatsNode) -> list[str]:
    """Greedily extract the highest-mean-reward path from root to leaf."""
    path: list[str] = [root.node_id]
    curr = root
    while curr.children:
        curr = max(curr.children, key=lambda c: (c.mean_reward, c.visits))
        path.append(curr.node_id)
    return path


def lats_node_from_dict(data: dict[str, Any]) -> LatsNode:
    """Construct a LatsNode tree from a nested JSON dict."""
    children_raw = data.get("children", [])
    children = [lats_node_from_dict(c) for c in children_raw if isinstance(c, dict)]
    return LatsNode(
        node_id=str(data.get("node_id", "root")),
        state=str(data.get("state", "")),
        visits=int(data.get("visits", 0)),
        total_reward=float(data.get("total_reward", 0.0)),
        children=children,
    )


def evaluate_dialectical_debate(
    *,
    thesis_score: float,
    antithesis_score: float,
    synthesis_score: float,
    door_type: DoorType = DoorType.TWO_WAY_DOOR,
    convergence_threshold: float = 0.70,
) -> DialecticalResult:
    """Evaluate Thesis/Antithesis/Synthesis debate convergence and DoorType escalation."""
    converged = synthesis_score >= convergence_threshold and synthesis_score >= max(thesis_score, antithesis_score)
    if converged:
        winning = "SYNTHESIS"
        escalation = "AUTO_RESOLVED"
        rationale = f"Synthesis ({synthesis_score:.2f}) achieved convergence >= {convergence_threshold:.2f}."
    elif door_type == DoorType.ONE_WAY_DOOR:
        winning = "THESIS" if thesis_score >= antithesis_score else "ANTITHESIS"
        escalation = "WAITING_HUMAN"
        rationale = "ONE_WAY_DOOR stalemate requires human arbitration."
    else:
        winning = "THESIS" if thesis_score >= antithesis_score else "ANTITHESIS"
        escalation = "ARBITRATED_TWO_WAY_DOOR"
        rationale = f"TWO_WAY_DOOR stalemate auto-arbitrated to {winning}."

    return DialecticalResult(
        converged=converged,
        synthesis_score=round(synthesis_score, 4),
        door_type=door_type,
        escalation=escalation,
        winning_position=winning,
        rationale=rationale,
    )


def evaluate_bft_consensus(
    votes: list[dict[str, Any]],
    total_nodes: int,
    *,
    reputation_weights: dict[str, float] | None = None,
) -> BftConsensusResult:
    """Evaluate 3f+1 Byzantine Fault Tolerant consensus with equivocation detection."""
    if total_nodes < 1:
        raise ValueError("total_nodes must be >= 1.")

    f = (total_nodes - 1) // 3
    quorum = 2 * f + 1

    # Detect equivocators (same node_id voting for >1 distinct proposal in the same view)
    node_proposals: dict[str, set[str]] = {}
    for vote in votes:
        nid = str(vote.get("node_id", "")).strip()
        prop = str(vote.get("proposal", "")).strip()
        if nid and prop:
            node_proposals.setdefault(nid, set()).add(prop)

    equivocators = sorted(nid for nid, props in node_proposals.items() if len(props) > 1)
    equiv_set = set(equivocators)

    tally: dict[str, float] = {}
    counted_nodes: set[str] = set()
    for vote in votes:
        nid = str(vote.get("node_id", "")).strip()
        prop = str(vote.get("proposal", "")).strip()
        if not nid or not prop or nid in equiv_set or nid in counted_nodes:
            continue
        counted_nodes.add(nid)
        weight = float(reputation_weights.get(nid, 1.0)) if reputation_weights else 1.0
        if weight > 0:
            tally[prop] = round(tally.get(prop, 0.0) + weight, 6)

    winning: str | None = None
    reached = False
    if tally:
        best_prop, best_score = max(tally.items(), key=lambda kv: kv[1])
        # For unweighted BFT, quorum is 2f+1; for weighted BFT, scale threshold by total honest weight / total_nodes
        if reputation_weights:
            total_weight = sum(float(reputation_weights.get(k, 1.0)) for k in reputation_weights) or float(total_nodes)
            req_weight = total_weight * (quorum / total_nodes)
            if best_score >= req_weight - 1e-9:
                winning = best_prop
                reached = True
        elif best_score >= quorum:
            winning = best_prop
            reached = True

    return BftConsensusResult(
        total_nodes=total_nodes,
        max_byzantine_faults=f,
        quorum_threshold=quorum,
        reached_quorum=reached,
        winning_proposal=winning,
        equivocators=equivocators,
        tally=tally,
    )


def step_stigmergic_swarm(
    trails: dict[str, float],
    deposits: dict[str, float],
    *,
    evaporation_rho: float = 0.15,
    quorum_fraction: float = 0.60,
) -> SwarmQuorumResult:
    """Apply pheromone evaporation (1 - rho) + deposits and check stigmergic quorum."""
    if not 0.0 <= evaporation_rho < 1.0:
        raise ValueError("evaporation_rho must be in [0.0, 1.0).")

    keys = set(trails.keys()) | set(deposits.keys())
    updated: dict[str, float] = {}
    for k in sorted(keys):
        val = max(0.0, trails.get(k, 0.0)) * (1.0 - evaporation_rho) + max(0.0, deposits.get(k, 0.0))
        updated[k] = round(val, 6)

    total = sum(updated.values())
    if total <= 0.0 or not updated:
        return SwarmQuorumResult(trails=updated, dominant_trail=None, quorum_reached=False, entropy=0.0)

    dom_key, dom_val = max(updated.items(), key=lambda kv: kv[1])
    entropy = 0.0
    for val in updated.values():
        if val > 0:
            p = val / total
            entropy -= p * math.log2(p)

    return SwarmQuorumResult(
        trails=updated,
        dominant_trail=dom_key,
        quorum_reached=(dom_val / total) >= quorum_fraction,
        entropy=round(entropy, 6),
    )


def compute_agora_pagerank(
    edges: dict[str, list[str]],
    *,
    damping: float = 0.85,
    max_iter: int = 100,
    tol: float = 1e-7,
) -> AgoraReputationResult:
    """Compute PageRank epistemic reputation weights over an agent endorsement graph."""
    nodes = sorted(set(edges.keys()) | {dst for dsts in edges.values() for dst in dsts})
    if not nodes:
        return AgoraReputationResult(scores={}, iterations=0, converged=True, top_agent=None)

    n = len(nodes)
    scores: dict[str, float] = {node: 1.0 / n for node in nodes}
    converged = False
    iters_done = 0

    for it in range(1, max_iter + 1):
        iters_done = it
        next_scores: dict[str, float] = {node: (1.0 - damping) / n for node in nodes}
        dangling_sum = sum(scores[node] for node in nodes if not edges.get(node))
        dangling_share = damping * dangling_sum / n
        for node in nodes:
            next_scores[node] += dangling_share

        for src in nodes:
            targets = edges.get(src, [])
            if not targets:
                continue
            share = damping * scores[src] / len(targets)
            for dst in targets:
                next_scores[dst] += share

        diff = sum(abs(next_scores[node] - scores[node]) for node in nodes)
        scores = next_scores
        if diff < tol:
            converged = True
            break

    rounded = {k: round(v, 6) for k, v in scores.items()}
    top_agent = max(rounded.items(), key=lambda kv: kv[1])[0]
    return AgoraReputationResult(
        scores=rounded,
        iterations=iters_done,
        converged=converged,
        top_agent=top_agent,
    )
