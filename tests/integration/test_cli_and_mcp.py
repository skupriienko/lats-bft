"""Integration tests for CLI commands and MCP 2026-07-28 stdio JSON-RPC 2.0 server."""

from __future__ import annotations

import io
import json
from pathlib import Path

from lats_bft_consensus_engine.cli import main as cli_main
from lats_bft_consensus_engine.mcp_server import MCP_PROTOCOL_VERSION, serve_stdio


def test_cli_end_to_end(tmp_path: Path, capsys: object) -> None:
    tree_path = tmp_path / "tree.json"
    tree_path.write_text(
        json.dumps(
            {
                "node_id": "root",
                "state": "init",
                "visits": 4,
                "total_reward": 3.0,
                "children": [{"node_id": "c1", "state": "opt1", "visits": 2, "total_reward": 1.8}],
            }
        ),
        encoding="utf-8",
    )
    bft_path = tmp_path / "bft.json"
    bft_path.write_text(
        json.dumps(
            {
                "total_nodes": 4,
                "votes": [
                    {"node_id": "n1", "proposal": "P"},
                    {"node_id": "n2", "proposal": "P"},
                    {"node_id": "n3", "proposal": "P"},
                ],
            }
        ),
        encoding="utf-8",
    )

    assert cli_main(["selftest", "--json"]) == 0
    assert cli_main(["version", "--json"]) == 0
    assert cli_main(["lats", str(tree_path), "--json"]) == 0
    assert cli_main(["bft", str(bft_path), "--json"]) == 0

    captured = capsys.readouterr()  # type: ignore[attr-defined]
    assert '"ok": true' in captured.out
    assert '"reached_quorum": true' in captured.out


def test_mcp_stdio_protocol_and_all_tools() -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": MCP_PROTOCOL_VERSION}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "lats_select_uct",
                "arguments": {
                    "tree": {
                        "node_id": "root",
                        "visits": 4,
                        "total_reward": 2.0,
                        "children": [{"node_id": "c1", "visits": 2, "total_reward": 1.5}],
                    }
                },
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "dialectical_evaluate",
                "arguments": {"thesis_score": 0.6, "antithesis_score": 0.5, "synthesis_score": 0.85},
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "bft_evaluate_quorum",
                "arguments": {
                    "total_nodes": 4,
                    "votes": [
                        {"node_id": "n1", "proposal": "A"},
                        {"node_id": "n2", "proposal": "A"},
                        {"node_id": "n3", "proposal": "A"},
                    ],
                },
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 6,
            "method": "tools/call",
            "params": {
                "name": "swarm_step_pheromone",
                "arguments": {"trails": {"A": 6.0, "B": 1.0}, "deposits": {"A": 2.0, "B": 0.0}},
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 7,
            "method": "tools/call",
            "params": {"name": "agora_compute_reputation", "arguments": {"edges": {"a": ["b"], "b": ["a"]}}},
        },
    ]
    stdin_buf = io.BytesIO(b"".join((json.dumps(r) + "\n").encode("utf-8") for r in requests))
    stdout_buf = io.BytesIO()

    assert serve_stdio(stdin=stdin_buf, stdout=stdout_buf) == 0

    responses = [json.loads(line) for line in stdout_buf.getvalue().decode("utf-8").splitlines() if line.strip()]
    assert len(responses) == 7
    assert responses[0]["result"]["protocolVersion"] == MCP_PROTOCOL_VERSION
    tools = responses[1]["result"]["tools"]
    assert len(tools) >= 5
    for tool_resp in responses[2:]:
        assert tool_resp["result"]["isError"] is False
