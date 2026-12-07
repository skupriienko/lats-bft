# LATS-BFT Consensus Engine (`lats-bft-consensus-engine`)

[![OSS License](https://img.shields.io/static/v1?label=OSS%20License&message=Apache-2.0&color=blue)](LICENSE)
[![Python](https://img.shields.io/static/v1?label=Python&message=3.11%2B&color=blue)](pyproject.toml)

Zero-dependency consolidated multi-agent reasoning & consensus library (**OSS Apache-2.0**) combining 5 BWI architectures:

1. **LATS (Language Agent Tree Search)**: UCT Monte-Carlo selection (`mean_reward + c * sqrt(ln(N_parent) / N_child)`), backpropagation, and best-path extraction.
2. **Dialectical Self-Debate Engine**: Thesis / Antithesis / Synthesis rounds, convergence scoring, and `TWO_WAY_DOOR` vs `ONE_WAY_DOOR` escalation.
3. **Decentralized BFT (3f+1) Consensus**: `N >= 3f + 1` Byzantine fault tolerance, `2f + 1` quorum verification, equivocation/double-vote detection, and reputation-weighted tallying.
4. **Insectoid Swarm**: Stigmergic pheromone trail deposit, evaporation decay (`rho`), and quorum recruitment.
5. **Agora Epistemic Reputation**: PageRank over agent endorsement graphs (`d = 0.85`) with deterministic convergence.

## Quickstart

```bash
lats-bft-consensus-engine selftest --json
lats-bft-consensus-engine version --json
lats-bft-consensus-engine-mcp
```
