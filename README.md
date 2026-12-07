# lats-bft-consensus-engine

[![CI](https://github.com/skupriienko/lats-bft-consensus-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/lats-bft-consensus-engine/actions/workflows/ci.yml) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-brightgreen.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

Zero-dependency consolidated LATS UCT tree search, dialectical self-debate, 3f+1 BFT consensus, insectoid stigmergic swarm, and Agora PageRank epistemic reputation engine.

## Why It Exists

Multi-agent orchestration breaks down when agents hallucinate consensus or spin in unpruned search trees. `lats-bft-consensus-engine` provides mathematically grounded tree search, Byzantine fault tolerance, and reputation weighting in pure Python.

## First-Principles Architecture

- **LATS UCT Tree Search (`engine.py`)**: Computes Upper Confidence Bound for Trees (`uct_score`, `select_best_uct_child`), backpropagates rewards (`backpropagate_reward`), and extracts optimal paths (`extract_best_path`).
- **Dialectical Self-Debate & 3f+1 BFT Consensus**: Evaluates thesis/antithesis debates (`evaluate_dialectical_debate`) and enforces Byzantine `3f + 1` quorum thresholds (`evaluate_bft_consensus`).
- **Insectoid Stigmergic Swarm & Agora PageRank**: Steps pheromone-weighted swarm quorums (`step_stigmergic_swarm`) and computes epistemic reputation (`compute_agora_pagerank`).

## Installation

```bash
pip install "git+https://github.com/skupriienko/lats-bft-consensus-engine.git"
```

## CLI Quickstart

Available subcommands: `selftest`, `version`

```bash
lats-bft-consensus-engine --help
lats-bft-consensus-engine selftest
```

## Python API Quickstart

```python
from lats_bft_consensus_engine import uct_score, evaluate_bft_consensus

score = uct_score(value=0.8, visits=5, parent_visits=20)
quorum = evaluate_bft_consensus(votes=["approve", "approve", "approve", "reject"])
print(score, quorum)
```

## MCP Server Configuration

Expose this toolkit over stdio JSON-RPC 2.0 (`MCP 2026-07-28`) via `lats-bft-consensus-engine-mcp`.

Available MCP tools: `lats_select_uct`, `dialectical_evaluate`, `bft_evaluate_quorum`, `swarm_step_pheromone`, `agora_compute_reputation`

```json
{
  "mcpServers": {
    "lats-bft-consensus-engine": {
      "command": "lats-bft-consensus-engine-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under the **Apache-2.0** License. See [LICENSE](LICENSE) for full details.
