# Architecture — `lats-bft` (`v1.0.1`)

`lats-bft` gives Python orchestrators five deterministic, zero-runtime-dependency reasoning and consensus primitives—**LATS UCT tree search**, **dialectical self-debate**, **`3f+1` Byzantine Fault Tolerant quorum evaluation**, **stigmergic swarm recruitment**, and **Agora PageRank epistemic reputation**—exposed as a strictly typed (`mypy --strict`) library, 7-subcommand CLI (`lats-bft`), and stdio JSON-RPC 2.0 MCP `2026-07-28` server (`lats-bft-mcp`) with a `4 MiB` frame guard.

## Five-Engine Reasoning & Consensus Pipeline

```text
  Search Tree / Debate Scores / Agent Votes / Pheromone Trails / Endorsements
                                    |
                                    v
  +-------------------------------------------------------------------------+
  |  src/lats_bft/engine.py (Zero-Dependency Python 3.11+ Stdlib, mypy --strict) |
  |  1. LATS UCT Search        -> uct_score / select_best_uct_child / backprop |
  |  2. Dialectical Debate     -> evaluate_dialectical_debate (DoorType)    |
  |  3. 3f+1 BFT Quorum        -> evaluate_bft_consensus (equivocator excl) |
  |  4. Stigmergic Swarm       -> evaporation/deposit + Shannon entropy     |
  |  5. Agora PageRank         -> damped power iteration (d=0.85, 1e-7)     |
  +-------------------------------------------------------------------------+
                                    |
                                    v
  +-------------------------------------------------------------------------+
  |  cli.py (lats | debate | bft | swarm | agora | selftest | version)      |
  |  lats-bft-mcp (stdio JSON-RPC 2.0, 2026-07-28, 4 MiB guard, 5 tools)    |
  +-------------------------------------------------------------------------+
```

## Module Breakdown & MCP Surface

| Engine / Tool | Primary Symbols | Mathematical Contract |
| :--- | :--- | :--- |
| **LATS UCT** (`lats_select_uct`) | `LatsNode`, `uct_score`, `select_best_uct_child`, `backpropagate_reward`, `extract_best_path` | `mean_reward + c * sqrt(ln(N_parent) / N_child)`; unvisited children prioritized (`inf`) |
| **Dialectical Debate** (`dialectical_evaluate`) | `DoorType`, `evaluate_dialectical_debate` | `thesis_score`, `antithesis_score`, `synthesis_score` vs `convergence_threshold` (`0.70`) |
| **`3f+1` BFT Quorum** (`bft_evaluate_quorum`) | `evaluate_bft_consensus` | `f = floor((N - 1) / 3)`, quorum `2f + 1`; equivocators excluded; optional `reputation_weights` |
| **Stigmergic Swarm** (`swarm_step_pheromone`) | CLI `swarm` | `(1 - rho) * tau + deposit` update, Shannon entropy over trail shares, quorum recruitment |
| **Agora PageRank** (`agora_compute_reputation`) | CLI `agora` | Damped power iteration (`damping=0.85`, `tol=1e-7`) with dangling-node redistribution |

## Escalation & Fault-Tolerance Semantics

1. **Dialectical Door Escalation:** Stalemates on `DoorType.TWO_WAY_DOOR` auto-arbitrate (`ARBITRATED_TWO_WAY_DOOR`). Stalemates on `DoorType.ONE_WAY_DOOR` halt and escalate to `WAITING_HUMAN`, preventing silent merges of irreversible changes.
2. **Equivocator Exclusion (`3f+1` BFT):** Any `node_id` submitting `> 1` distinct proposal in the same view is recorded in `equivocators` and excluded from the vote tally before checking the `2f + 1` quorum threshold.
3. **Reputation-Weighted Voting:** Optional `reputation_weights` produced by Agora PageRank allow orchestrators to down-weight consistently unreliable or hallucinating agents.

## Failure Modes & Effects Analysis (AIAG-VDA FMEA)

| ID | Failure Mode | Effect | S | O | D | AP | Mitigation |
| :--- | :--- | :--- | :-: | :-: | :-: | :-: | :--- |
| LB-01 | Faulty agent double-votes (equivocates) | Split-brain or forged majority | 9 | 4 | 2 | High | `evaluate_bft_consensus()` excludes equivocators |
| LB-02 | Irreversible stalemate auto-merged | Unrecoverable production mutation | 10 | 2 | 2 | High | `ONE_WAY_DOOR` escalates to `WAITING_HUMAN` |
| LB-03 | Unvisited child starved in tree search | Suboptimal branch convergence | 7 | 4 | 2 | Med | `uct_score` assigns `inf` to unvisited nodes |
| LB-04 | Mistaken for networked Raft/Tendermint daemon | Missing WAL / socket replication | 7 | 3 | 2 | Med | Document in-memory scope in README & ARCHITECTURE |
| LB-05 | Oversized MCP stdio frame (`> 4 MiB`) | Host agent memory spike | 7 | 3 | 2 | Med | `lats-bft-mcp` enforces hard `4 MiB` frame guard |
| LB-06 | Dangling node leaks probability mass in PageRank | Non-convergent reputation weights | 6 | 3 | 2 | Low | Explicit dangling-node redistribution in power iteration |

## Operational Runbook

```bash
# Install from Git / checkout
pip install "git+https://github.com/skupriienko/lats-bft.git"

# Verify installation and built-in self-test
lats-bft selftest --json
lats-bft version --json

# Evaluate a 3f+1 BFT vote ledger
lats-bft bft path/to/votes.json --json

# Available CLI subcommands: lats, debate, bft, swarm, agora, selftest, version
```

## Explicit Architectural Non-Goals

- **Not Networked Consensus Infrastructure:** In-memory mathematical evaluator, not a networked Raft, Tendermint, or HotStuff daemon with persistent WAL or socket transport.
- **Not Massive-Graph Analytics:** Targets agent orchestration scales (tens to thousands of nodes/edges), not multi-million-node graph processing.
- **Not for Single-Agent Linear Chains:** Plain function calls are simpler when there is no branching search, voting, or escalation gating.

## Packaging & Security Posture

- Python `3.11+` with **zero external runtime dependencies** and `mypy --strict` typing.
- Apache-2.0 licensed (`LICENSE`).
- Zero outbound network calls; completely deterministic evaluation.

## Example Invocation

```python
from lats_bft import LatsNode, evaluate_bft_consensus, extract_best_path, select_best_uct_child

child_a = LatsNode(node_id="plan_a", state="refactor_api", visits=4, total_reward=3.2)
root = LatsNode(node_id="root", state="init", visits=6, total_reward=4.0, children=[child_a])
best = select_best_uct_child(root)
bft = evaluate_bft_consensus(
    votes=[
        {"node_id": "n1", "proposal": "deploy_v2"},
        {"node_id": "n2", "proposal": "deploy_v2"},
        {"node_id": "n3", "proposal": "deploy_v2"},
        {"node_id": "n4", "proposal": "deploy_v2"},
        {"node_id": "n4", "proposal": "rollback"},
    ],
    total_nodes=4,
)
assert bft.winning_proposal == "deploy_v2" and "n4" in bft.equivocators
```

## Related Documentation

- [README](../README.md)
- [Specification](spec.md)
- [Competitive Research](COMPETITIVE_RESEARCH.md)
- [Quickstart Example](../examples/quickstart.py)
- [License](../LICENSE)
- [CLI Reference](../src/lats_bft/cli.py)
