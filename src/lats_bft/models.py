"""Data models for LATS UCT, Dialectical Self-Debate, BFT 3f+1, Insectoid Swarm, and Agora."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any


class DoorType(StrEnum):
    """Decision reversibility classification."""

    TWO_WAY_DOOR = "TWO_WAY_DOOR"
    ONE_WAY_DOOR = "ONE_WAY_DOOR"


@dataclass(slots=True)
class LatsNode:
    """A node in a Language Agent Tree Search (LATS) MCTS tree."""

    node_id: str
    state: str
    visits: int = 0
    total_reward: float = 0.0
    children: list[LatsNode] = field(default_factory=list)

    @property
    def mean_reward(self) -> float:
        return self.total_reward / self.visits if self.visits > 0 else 0.0


@dataclass(slots=True)
class DialecticalResult:
    """Result of a Thesis / Antithesis / Synthesis self-debate evaluation."""

    converged: bool
    synthesis_score: float
    door_type: DoorType
    escalation: str
    winning_position: str
    rationale: str

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["door_type"] = self.door_type.value
        return data


@dataclass(slots=True)
class BftConsensusResult:
    """Result of 3f+1 Byzantine Fault Tolerant quorum evaluation."""

    total_nodes: int
    max_byzantine_faults: int
    quorum_threshold: int
    reached_quorum: bool
    winning_proposal: str | None
    equivocators: list[str] = field(default_factory=list)
    tally: dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class SwarmQuorumResult:
    """Result of Insectoid Swarm stigmergic pheromone step."""

    trails: dict[str, float]
    dominant_trail: str | None
    quorum_reached: bool
    entropy: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class AgoraReputationResult:
    """Result of Agora PageRank epistemic reputation computation."""

    scores: dict[str, float]
    iterations: int
    converged: bool
    top_agent: str | None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self, indent: int | None = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)
