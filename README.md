# lats-bft

[![CI](https://github.com/skupriienko/lats-bft/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/lats-bft/actions/workflows/ci.yml) ![Version 1.0.1](https://img.shields.io/badge/version-1.0.1-blue.svg) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-brightgreen.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

**Stop multi-agent loops and hallucinated consensus before they ship.** `lats-bft` gives Python orchestrators five deterministic, zero-dependency reasoning and consensus primitives—LATS UCT tree search, dialectical self-debate, `3f+1` Byzantine Fault Tolerant quorum evaluation, stigmergic swarm recruitment, and Agora PageRank epistemic reputation—exposed as a library, CLI, and MCP (`2026-07-28`) stdio server.

## The Problem
Multi-agent systems fail in predictable ways:
- **Unpruned search trees** burn tokens repeating low-reward branches instead of balancing exploration and exploitation.
- **Naive majority voting** breaks when a single faulty or adversarial agent equivocates (votes for two proposals in the same round).
- **Silent stalemates** either stall forever or auto-merge irreversible (`ONE_WAY_DOOR`) changes without human sign-off.

`lats-bft` replaces ad-hoc heuristics with pure-Python, strictly typed (`mypy --strict`) mathematical evaluators.

## Installation

```bash
pip install "git+https://github.com/skupriienko/lats-bft.git"
```

## Quickstart

### CLI

```bash
lats-bft --help
lats-bft selftest --json
lats-bft version --json
lats-bft bft path/to/votes.json --json
```

Available subcommands: `lats`, `debate`, `bft`, `swarm`, `agora`, `selftest`, `version`.

## Python API Quickstart

See [examples/quickstart.py](examples/quickstart.py) for the full runnable script:

```python
from lats_bft import (
    DoorType,
    LatsNode,
    backpropagate_reward,
    evaluate_bft_consensus,
    evaluate_dialectical_debate,
    extract_best_path,
    select_best_uct_child,
    uct_score,
)

child_a = LatsNode(node_id="plan_a", state="refactor_api", visits=4, total_reward=3.2)
child_b = LatsNode(node_id="plan_b", state="patch_inline", visits=2, total_reward=0.8)
root = LatsNode(node_id="root", state="init", visits=6, total_reward=4.0, children=[child_a, child_b])

score_a = uct_score(child_a, parent_visits=root.visits)
selected = select_best_uct_child(root)
backpropagate_reward([root, child_a], reward=1.0)
best_path = extract_best_path(root)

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
print(score_a, selected.node_id if selected else None, best_path, bft.winning_proposal, bft.equivocators)
```

## MCP Server Configuration

Expose all five engines over stdio JSON-RPC 2.0 (`MCP 2026-07-28`) via `lats-bft-mcp` (with a 4 MiB frame guard):

```json
{
  "mcpServers": {
    "lats-bft": {
      "command": "lats-bft-mcp",
      "args": []
    }
  }
}
```

Available MCP tools: `lats_select_uct`, `dialectical_evaluate`, `bft_evaluate_quorum`, `swarm_step_pheromone`, `agora_compute_reputation`.

## Technical Architecture & Specialist Reference

- **LATS UCT (`src/lats_bft/engine.py`)**: Computes `mean_reward + c * sqrt(ln(N_parent) / N_child)` (`uct_score`), selects unvisited children first (`inf`), backpropagates rollout rewards (`backpropagate_reward`), and greedily extracts the highest-mean-reward path (`extract_best_path`).
- **Dialectical Self-Debate**: Evaluates `thesis_score`, `antithesis_score`, and `synthesis_score` against `convergence_threshold` (`0.70`). Stalemates on `TWO_WAY_DOOR` auto-arbitrate (`ARBITRATED_TWO_WAY_DOOR`); stalemates on `ONE_WAY_DOOR` escalate to `WAITING_HUMAN`.
- **3f+1 BFT Consensus**: Computes $f = \lfloor (N - 1) / 3 \rfloor$ and quorum $2f + 1$. Any `node_id` submitting $>1$ distinct proposal in the same view is flagged in `equivocators` and excluded from the tally. Supports optional `reputation_weights` from Agora PageRank.
- **Insectoid Stigmergic Swarm**: Applies `(1 - rho) * tau + deposit` evaporation/deposit updates, computes Shannon entropy over trail shares, and detects dominant-trail quorum recruitment.
- **Agora PageRank**: Damped power-iteration (`damping=0.85`, `tol=1e-7`) over directed agent endorsement graphs with dangling-node redistribution.
- **Specification**: See [docs/spec.md](docs/spec.md).

## Competitive Comparison Matrix

| Capability | `lats-bft` | `PBFT` (classic) | `Tendermint` | `HotStuff` / `HotStuff-2` | `RAP` / `ToT` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| LATS UCT Tree Search | Yes (`engine.py`) | No | No | No | Internal LM only |
| `3f+1` BFT Quorum + Equivocation Check | Yes (in-memory) | Yes (network) | Yes (network) | Yes (network) | No |
| Dialectical Debate + Door Escalation | Yes (`DoorType`) | No | No | No | No |
| Stigmergic Swarm + Agora PageRank | Yes | No | No | No | No |
| Zero External Runtime Dependencies | Yes (`stdlib`) | Daemon stack | Go / Cosmos | Rust / C++ | LLM SDKs |

## When NOT to Use

- **Distributed network consensus**: `lats-bft` is an in-memory evaluator, not a networked Raft/Tendermint/HotStuff daemon with persistent WAL or socket transport.
- **Sub-millisecond high-frequency trading or massive graphs**: Pure-Python loops target agent orchestration scales (tens to thousands of nodes/edges), not multi-million-node graph analytics.
- **Single-agent linear chains**: If your workflow has no branching search, no multi-agent voting, and no reversible/irreversible escalation gates, plain function calls are simpler.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Licensed under the **Apache-2.0** License. See [LICENSE](LICENSE) for full details.
