---
name: lats-bft-consensus-engine
description: Zero-dependency consolidated LATS UCT tree search, dialectical self-debate, 3f+1 BFT consensus, insectoid stigmergic swarm, and Agora PageRank epistemic reputation engine with CLI and MCP 2026-07-28 stdio server.
---

# `lats-bft-consensus-engine`

Unified multi-agent reasoning & consensus engine (OSS Apache-2.0) combining LATS UCT, Dialectical Self-Debate, 3f+1 BFT Consensus, Insectoid Stigmergic Swarm, and Agora PageRank Epistemic Reputation.

## CLI Usage

```bash
lats-bft-consensus-engine lats path/to/tree.json --json
lats-bft-consensus-engine debate path/to/debate.json --json
lats-bft-consensus-engine bft path/to/votes.json --json
lats-bft-consensus-engine swarm path/to/trails.json --json
lats-bft-consensus-engine agora path/to/graph.json --json
lats-bft-consensus-engine selftest --json
lats-bft-consensus-engine version --json
```

## MCP Server (`2026-07-28` stdio JSON-RPC 2.0)

Start via `lats-bft-consensus-engine-mcp` (4 MiB frame guard). Exposed tools:
- `lats_select_uct`: Run UCT selection & best-path extraction on a LATS search tree.
- `dialectical_evaluate`: Evaluate Thesis/Antithesis/Synthesis debate convergence & door type.
- `bft_evaluate_quorum`: Evaluate 3f+1 BFT quorum, equivocation detection, and weighted consensus.
- `swarm_step_pheromone`: Simulate stigmergic pheromone evaporation, deposit, and quorum recruitment.
- `agora_compute_reputation`: Compute PageRank epistemic reputation weights over an endorsement graph.
