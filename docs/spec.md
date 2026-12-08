# lats-bft Technical Specification

## 1. Scope & Guarantees

`lats-bft` is a zero-dependency Python 3.11+ library, CLI, and MCP (`2026-07-28`) stdio server providing five deterministic multi-agent reasoning and consensus primitives:

1. **LATS UCT Tree Search**: Upper Confidence Bound for Trees (UCT1) selection, reward backpropagation, and greedy best-path extraction over `LatsNode` trees.
2. **Dialectical Self-Debate**: Thesis/Antithesis/Synthesis convergence evaluation with reversible (`TWO_WAY_DOOR`) auto-arbitration vs irreversible (`ONE_WAY_DOOR`) human escalation (`WAITING_HUMAN`).
3. **3f+1 Byzantine Fault Tolerant (BFT) Consensus**: Quorum threshold $2f + 1$ where $f = \lfloor (N - 1) / 3 \rfloor$, automatic equivocation detection (excluding nodes that vote for multiple distinct proposals in the same view), and optional Agora reputation weighting.
4. **Insectoid Stigmergic Swarm**: Pheromone evaporation $(1 - \rho) \cdot \tau + \Delta\tau$, dominant trail selection, Shannon entropy calculation, and quorum recruitment detection.
5. **Agora PageRank Epistemic Reputation**: Damped power-iteration PageRank over directed agent endorsement graphs with dangling-node redistribution and $L_1$ convergence tolerance.

## 2. Public Interfaces

### Python API (`lats_bft`)

- `LatsNode(node_id, state, visits=0, total_reward=0.0, children=[])`
- `uct_score(node, parent_visits, exploration_c=1.41421356237) -> float`
- `select_best_uct_child(parent, exploration_c=1.41421356237) -> LatsNode | None`
- `backpropagate_reward(path, reward) -> None`
- `extract_best_path(root) -> list[str]`
- `lats_node_from_dict(data) -> LatsNode`
- `evaluate_dialectical_debate(*, thesis_score, antithesis_score, synthesis_score, door_type=DoorType.TWO_WAY_DOOR, convergence_threshold=0.70) -> DialecticalResult`
- `evaluate_bft_consensus(votes, total_nodes, *, reputation_weights=None) -> BftConsensusResult`
- `step_stigmergic_swarm(trails, deposits, *, evaporation_rho=0.15, quorum_fraction=0.60) -> SwarmQuorumResult`
- `compute_agora_pagerank(edges, *, damping=0.85, max_iter=100, tol=1e-7) -> AgoraReputationResult`

### CLI (`lats-bft`)

Subcommands: `lats`, `debate`, `bft`, `swarm`, `agora`, `selftest`, `version`.

### MCP Stdio Server (`lats-bft-mcp`)

Protocol version `2026-07-28`, JSON-RPC 2.0 over stdio with a 4 MiB (`4 * 1024 * 1024` bytes) line frame guard.
Tools: `lats_select_uct`, `dialectical_evaluate`, `bft_evaluate_quorum`, `swarm_step_pheromone`, `agora_compute_reputation`.

## 3. Non-Goals

- Network transport, distributed socket consensus, or persistent Raft/Paxos logs (this is a deterministic, in-memory decision & consensus evaluator).
- LLM invocation or prompt execution (scores and votes are supplied by the caller or orchestrator).
