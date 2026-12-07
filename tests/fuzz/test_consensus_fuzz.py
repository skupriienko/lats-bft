"""Fuzz tests for LATS, BFT, Swarm, Agora, and MCP 4 MiB stdio guard."""

from __future__ import annotations

import random

from lats_bft_consensus_engine import compute_agora_pagerank, evaluate_bft_consensus, step_stigmergic_swarm
from lats_bft_consensus_engine.mcp_server import MAX_MESSAGE_BYTES, handle_raw_line


def test_fuzz_consensus_engines_never_crash() -> None:
    rng = random.Random(26)  # noqa: S311
    for _ in range(50):
        n = rng.randint(1, 12)
        votes = [
            {"node_id": f"n{rng.randint(1, n)}", "proposal": rng.choice(["A", "B", "C"])}
            for _ in range(rng.randint(0, n * 2))
        ]
        res = evaluate_bft_consensus(votes, total_nodes=n)
        assert res.total_nodes == n

        trails = {f"t{i}": rng.uniform(0.0, 20.0) for i in range(4)}
        deps = {f"t{i}": rng.uniform(0.0, 10.0) for i in range(4)}
        sw = step_stigmergic_swarm(trails, deps, evaporation_rho=rng.uniform(0.0, 0.9))
        assert sw.entropy >= 0.0

        edges = {f"a{i}": [f"a{rng.randint(0, 4)}" for _ in range(rng.randint(0, 3))] for i in range(5)}
        ag = compute_agora_pagerank(edges)
        assert abs(sum(ag.scores.values()) - 1.0) < 1e-3


def test_fuzz_mcp_4mib_guard_and_bad_json() -> None:
    oversized = b'{"jsonrpc":"2.0","id":1,"method":"ping","params":{"pad":"' + (b"x" * MAX_MESSAGE_BYTES) + b'"}}\n'
    resp = handle_raw_line(oversized)
    assert resp is not None
    assert b"-32600" in resp

    for bad in (b"{broken\n", b"\xff\xfe\n", b"[1,2]\n", b'{"jsonrpc":"1.0"}\n'):
        out = handle_raw_line(bad)
        assert out is not None
        assert b'"error"' in out
