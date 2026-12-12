# Changelog

All notable changes to `lats-bft` are documented in this file.

## [1.0.2] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [1.0.1] - 2026-12-08

### Changed
- Renamed package and repository from `lats-bft-consensus-engine` (`lats_bft_consensus_engine`) to `lats-bft` (`lats_bft`), including CLI (`lats-bft`) and MCP server (`lats-bft-mcp`) entrypoints.
- Updated `pyproject.toml` with pain-first description and updated repository/issue URLs.
- Polished `README.md` with verified Python API, CLI, and MCP examples, plus Technical Architecture, When NOT to Use, and Maintainer sections.

### Added
- Added `examples/quickstart.py` demonstrating all five consensus and search primitives.
- Added `docs/spec.md` documenting public API, CLI, MCP interfaces, and non-goals.

## [1.0.0] - 2026-12-07

### Added
- Initial release with LATS UCT tree search, Dialectical Self-Debate, 3f+1 BFT consensus, Insectoid Stigmergic Swarm, Agora PageRank, CLI, and MCP `2026-07-28` stdio server.
