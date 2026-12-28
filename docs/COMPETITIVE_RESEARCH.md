# Competitive Research — `lats-bft` (`v1.0.1`)

## Executive Summary

`lats-bft` combines **in-memory reasoning search** (LATS UCT, Zhou et al. 2023) with **deterministic multi-agent consensus** (`3f+1` BFT quorum with equivocator exclusion, dialectical debate escalation, stigmergic swarm recruitment, and Agora PageRank reputation) inside a zero-dependency Python `3.11+` library and stdio MCP `2026-07-28` server. Distributed-systems BFT protocols (**`PBFT`**, **`Tendermint`**, **`HotStuff` / `HotStuff-2`**) are networked state-machine replication daemons built for blockchains, while LLM tree-search frameworks (**`LATS`**, **`RAP`**, **`ToT`**) rely on live LLM loops without BFT equivocator exclusion or `ONE_WAY_DOOR` escalation.

## Key Research Findings

1. **`LATS` (Zhou et al., ICML / `arXiv:2310.04406`) Unifies Reasoning, Acting & Planning:** LATS applies Monte Carlo Tree Search with **UCT** (`V(s) + w * sqrt(ln N(p) / N(s))`) grounded in real external environment feedback and verbal self-reflections, achieving `92.7% pass@1` on HumanEval (GPT-4) and `75.9` on WebShop (GPT-3.5) (`https://arxiv.org/abs/2310.04406`).
2. **`RAP` & `ToT` Rely on Internal LM Simulation Rather Than External Grounding:** *Reasoning via Planning* (`RAP`) uses an LM-simulated world model, while *Tree of Thoughts* (`ToT`) scores internal thoughts without integrated iterative execution correction. Both risk hallucination loops when internal value estimates drift from real environment outcomes.
3. **Classical BFT (`PBFT`, `Tendermint`, `HotStuff`) Targets Networked Deterministic Nodes:** **PBFT** uses 3 phases with `O(n^2)` all-to-all broadcast; **Tendermint** uses round-robin proposers with instant finality; **HotStuff / HotStuff-2** streamlines communication to `O(n)` star-topology Quorum Certificates (`https://github.com/relab/hotstuff`). None natively model stochastic LLM hallucinations or `DoorType` escalation.
4. **Correlated LLM Hallucinations Break Naive Majority Voting:** Even "honest" LLM agents sharing training data can produce identical wrong answers ("false majority") or sycophantically conform to peers. Recent research (**Weighted BFT / WBFT**, **Self-Anchored Consensus**) introduces reputation weighting—directly matching `lats-bft`'s Agora PageRank `reputation_weights` integration.
5. **Stigmergic Pheromone Trails Model Decentralized Recruitment:** Applying `(1 - rho) * tau + deposit` evaporation/deposit updates and Shannon entropy over trail shares captures swarm convergence cleanly in pure Python stdlib without external graph libraries.
6. **Zero-Dependency In-Process Evaluation Fits Agent Orchestrators:** Running `lats`, `debate`, `bft`, `swarm`, and `agora` synchronously inside a `mypy --strict` Python package (with `4 MiB`-guarded stdio MCP) avoids deploying blockchain daemons for small multi-agent coding teams.

## Competitor Profiles

### 1. `LATS` (`andyz245/LanguageAgentTreeSearch`, `arXiv:2310.04406`)
- **URL:** `https://arxiv.org/abs/2310.04406`
- **Strengths:** Reference research implementation combining MCTS/UCT with real environment feedback and verbal self-reflection.
- **Limitations vs `lats-bft`:** Tree search only; no `3f+1` BFT quorum evaluation, equivocator exclusion, dialectical door escalation, stigmergic swarm, or Agora PageRank.

### 2. `PBFT` (Castro & Liskov, 1999)
- **URL:** `https://pmg.csail.mit.edu/papers/osdi99.pdf`
- **Strengths:** Foundational 3-phase networked BFT consensus guaranteeing safety under `f < n / 3` Byzantine faults.
- **Limitations vs `lats-bft`:** `O(n^2)` message complexity; heavy distributed daemon focused on deterministic SMR rather than in-memory LLM quorum scoring.

### 3. `Tendermint` / `CometBFT` (`cometbft/cometbft`)
- **URL:** `https://github.com/cometbft/cometbft`
- **Strengths:** Production Go BFT SMR engine with instant finality and Cosmos-SDK integration.
- **Limitations vs `lats-bft`:** Rigid block-time synchronization conflicts with variable LLM latency; massive infrastructure footprint compared to an in-memory evaluator.

### 4. `HotStuff` / `HotStuff-2` (`relab/hotstuff`)
- **URL:** `https://github.com/relab/hotstuff`
- **Strengths:** Linear `O(n)` star-topology communication via Quorum Certificates; strong fit for large decentralized peer-to-peer agent networks.
- **Limitations vs `lats-bft`:** Networked cryptographic protocol; does not bundle LATS UCT, dialectical debate, or stigmergic swarm recruitment.

## Multi-Dimensional Comparison Matrix

| Dimension | `lats-bft` | `LATS` (paper) | `PBFT` | `CometBFT` / `Tendermint` | `HotStuff` / `HotStuff-2` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Zero External Runtime Deps** | Yes (`stdlib`) | No (LLM SDKs) | Daemon | Go stack | Rust / C++ |
| **LATS UCT Tree Search** | Yes (`engine.py`) | Yes | No | No | No |
| **`3f+1` BFT + Equivocator Exclusion** | Yes (in-memory) | No | Yes (net) | Yes (net) | Yes (net) |
| **Dialectical Debate + `DoorType`** | Yes | No | No | No | No |
| **Reputation-Weighted Voting (PageRank)** | Yes (`agora`) | No | No | Stake-based | No |
| **Stigmergic Swarm Entropy** | Yes (`swarm`) | No | No | No | No |
| **Networked WAL / Socket Replication** | No (in-memory) | No | Yes | Yes | Yes |
| **Built-In Stdio MCP Server** | Yes (`2026-07-28`) | No | No | No | No |

## When Competitors Are Strictly Superior

- **Choose `CometBFT` / `Tendermint` or `HotStuff`** when deploying **networked, multi-host, persistent Byzantine fault-tolerant state-machine replication** with cryptographic signatures and WAL durability.
- **Choose the full `LATS` loop** when you need an end-to-end LLM runner that calls external web/compiler environments and generates verbal self-reflections directly.
- **Choose `PBFT` implementations** when studying or auditing classic 3-phase all-to-all deterministic consensus in small distributed clusters.

## Decision Summary

| Primary Need | Recommended Tool | Why |
| :--- | :--- | :--- |
| In-memory LATS UCT + `3f+1` BFT + debate + swarm + PageRank | `lats-bft` (`v1.0.1`) | Zero deps, `mypy --strict`, stdio MCP `2026-07-28` |
| End-to-end networked blockchain / SMR consensus | `CometBFT` / `HotStuff-2` | Persistent WAL, sockets, `O(n)` QCs |
| Live LLM reflection-driven code/web tree search | `LATS` (`arXiv:2310.04406`) | Integrated external environment feedback |

## Frequently Asked Questions

- **Is `lats-bft` a replacement for Raft, Tendermint, or HotStuff?** No. It is a deterministic, in-memory Python evaluator for orchestrator-scale agent voting and search.
- **How does `lats-bft` handle correlated LLM hallucinations?** It supports optional `reputation_weights` from Agora PageRank so historically reliable agents carry more weight than noisy peers.
- **What happens when a `ONE_WAY_DOOR` debate stalemates?** `evaluate_dialectical_debate()` returns `WAITING_HUMAN` instead of auto-arbitrating an irreversible action.

## Primary Sources

- LATS paper (Zhou et al., 2023): https://arxiv.org/abs/2310.04406
- `cometbft/cometbft` (Tendermint): https://github.com/cometbft/cometbft
- `relab/hotstuff`: https://github.com/relab/hotstuff
- PBFT (Castro & Liskov, 1999): https://pmg.csail.mit.edu/papers/osdi99.pdf
- Weighted BFT for Multi-LLM Networks (arXiv): https://arxiv.org/list/cs.MA/recent

## Research Methodology

- LATS UCT, classical BFT (`PBFT`, `Tendermint`, `HotStuff`), and multi-agent LLM consensus findings were verified via targeted web searches.
- All `lats-bft` symbols (`LatsNode`, `DoorType`, `uct_score`, `select_best_uct_child`, `backpropagate_reward`, `extract_best_path`, `evaluate_dialectical_debate`, `evaluate_bft_consensus`), CLI subcommands, and MCP tools reflect the repository's `README.md`.
- Zero unverified benchmark figures or synthetic speedups are claimed in this document.

## Layer-by-Layer Positioning

| Layer | `lats-bft` Role | Complementary Tool |
| :--- | :--- | :--- |
| Reasoning Tree Selection | Core strength (`lats_select_uct`) | Host LLM orchestrator |
| In-Memory BFT & Debate Gate | Core strength (`bft`, `debate`) | Human approval for `ONE_WAY_DOOR` |
| Networked SMR Consensus | Out of scope | `CometBFT`, `HotStuff-2`, `PBFT` |

## Related Documentation

- [README](../README.md)
- [Architecture](ARCHITECTURE.md)
- [Specification](spec.md)
- [Quickstart Example](../examples/quickstart.py)
- [License](../LICENSE)

## Glossary of Reasoning & Consensus Terms

- **UCT (Upper Confidence Bounds for Trees):** Selection formula balancing exploitation (`mean_reward`) and exploration (`c * sqrt(ln(N_parent) / N_child)`).
- **LATS:** Language Agent Tree Search (Zhou et al., 2023, `arXiv:2310.04406`) unifying MCTS with external environment feedback.
- **Equivocator:** Faulty or adversarial node submitting `> 1` distinct proposal in the same BFT view, excluded from quorum tally.
- **`3f+1` Quorum:** Classic BFT threshold tolerating `f = floor((N - 1) / 3)` Byzantine faults with quorum size `2f + 1`.
- **Stigmergy:** Indirect coordination via environment pheromone trails `(1 - rho) * tau + deposit` and Shannon entropy.
- **Agora PageRank:** Damped power-iteration (`d=0.85`, `tol=1e-7`) reputation weighting with dangling-node redistribution.
- **Quorum Certificate (QC):** Aggregated linear `O(n)` vote proof used by `HotStuff` and `HotStuff-2`.

## Adoption Checklist

1. Run `lats-bft selftest --json` to verify all five engines offline.
2. Use `DoorType.ONE_WAY_DOOR` for irreversible actions so dialectical stalemates escalate to `WAITING_HUMAN`.
3. Pass Agora PageRank `reputation_weights` into `evaluate_bft_consensus()` when agent reliability varies.
4. Escalate to `CometBFT` / `HotStuff-2` when networked, multi-host WAL durability is required.

## Maintenance & Re-Audit Cadence

- Track emerging multi-agent BFT and weighted-quorum papers on `arXiv cs.MA` annually.
- Confirm `lats-bft` remains strictly zero-dependency and `mypy --strict` clean on Python `3.11+`.
- Keep `lats-bft-mcp` compliant with stdio JSON-RPC 2.0 (`protocolVersion: 2026-07-28`, `4 MiB` frame guard).

## Comparison Summary: Consensus Topology

| Protocol | Communication Complexity | Environment | Suitable Agent Scale |
| :--- | :--- | :--- | :--- |
| `lats-bft` (`bft`) | In-memory tally (`O(n)`) | Single-process Python | Small-to-medium teams |
| `PBFT` | `O(n^2)` all-to-all broadcast | Networked SMR | Small clusters (`n <= 20`) |
| `Tendermint` / `CometBFT` | `O(n^2)` / `O(n)` optimistic | Networked Go daemon | Medium-to-large validator sets |
| `HotStuff` / `HotStuff-2` | `O(n)` star-topology QCs | Networked Rust/C++ | Large peer-to-peer networks |
