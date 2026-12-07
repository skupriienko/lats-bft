"""Consolidated LATS UCT, Dialectical Self-Debate, BFT 3f+1, Insectoid Swarm & Agora Engine."""

from .engine import (
    backpropagate_reward,
    compute_agora_pagerank,
    evaluate_bft_consensus,
    evaluate_dialectical_debate,
    extract_best_path,
    lats_node_from_dict,
    select_best_uct_child,
    step_stigmergic_swarm,
    uct_score,
)
from .models import (
    AgoraReputationResult,
    BftConsensusResult,
    DialecticalResult,
    DoorType,
    LatsNode,
    SwarmQuorumResult,
)

__all__ = [
    "AgoraReputationResult",
    "BftConsensusResult",
    "DialecticalResult",
    "DoorType",
    "LatsNode",
    "SwarmQuorumResult",
    "backpropagate_reward",
    "compute_agora_pagerank",
    "evaluate_bft_consensus",
    "evaluate_dialectical_debate",
    "extract_best_path",
    "lats_node_from_dict",
    "select_best_uct_child",
    "step_stigmergic_swarm",
    "uct_score",
]

__version__ = "1.0.0"
