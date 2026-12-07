"""MCP 2026-07-28 stdio JSON-RPC 2.0 server for LATS-BFT Consensus Engine."""

from __future__ import annotations

import json
import sys
from typing import Any, BinaryIO

from .engine import (
    compute_agora_pagerank,
    evaluate_bft_consensus,
    evaluate_dialectical_debate,
    extract_best_path,
    lats_node_from_dict,
    select_best_uct_child,
    step_stigmergic_swarm,
    uct_score,
)
from .models import DoorType

MCP_PROTOCOL_VERSION = "2026-07-28"
MAX_MESSAGE_BYTES = 4 * 1024 * 1024  # 4 MiB stdio frame guard
SERVER_NAME = "lats-bft-consensus-engine"
SERVER_VERSION = "1.0.0"

_TOOLS: list[dict[str, Any]] = [
    {
        "name": "lats_select_uct",
        "description": "Select the best UCT child and extract the highest-reward path from a LATS search tree.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tree": {"type": "object", "description": "Nested LatsNode dict."},
                "exploration_c": {"type": "number", "default": 1.41421356237},
            },
            "required": ["tree"],
        },
    },
    {
        "name": "dialectical_evaluate",
        "description": "Evaluate Thesis/Antithesis/Synthesis debate convergence and DoorType escalation.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "thesis_score": {"type": "number"},
                "antithesis_score": {"type": "number"},
                "synthesis_score": {"type": "number"},
                "door_type": {"type": "string", "enum": ["TWO_WAY_DOOR", "ONE_WAY_DOOR"]},
                "convergence_threshold": {"type": "number", "default": 0.7},
            },
            "required": ["thesis_score", "antithesis_score", "synthesis_score"],
        },
    },
    {
        "name": "bft_evaluate_quorum",
        "description": "Evaluate 3f+1 BFT consensus quorum and detect equivocators.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "votes": {"type": "array", "items": {"type": "object"}},
                "total_nodes": {"type": "integer"},
                "reputation_weights": {"type": "object"},
            },
            "required": ["votes", "total_nodes"],
        },
    },
    {
        "name": "swarm_step_pheromone",
        "description": "Execute one Insectoid Swarm stigmergic pheromone evaporation and deposit step.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "trails": {"type": "object"},
                "deposits": {"type": "object"},
                "evaporation_rho": {"type": "number", "default": 0.15},
                "quorum_fraction": {"type": "number", "default": 0.6},
            },
            "required": ["trails", "deposits"],
        },
    },
    {
        "name": "agora_compute_reputation",
        "description": "Compute PageRank epistemic reputation scores over an agent endorsement graph.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "edges": {"type": "object", "description": "Adjacency list {agent: [endorsed_agents]}."},
                "damping": {"type": "number", "default": 0.85},
            },
            "required": ["edges"],
        },
    },
]


def _jsonrpc_result(req_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _jsonrpc_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _tool_text_result(payload: Any, *, is_error: bool = False) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": json.dumps(payload, indent=2)}],
        "isError": is_error,
    }


def _dispatch_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "lats_select_uct":
        tree_raw = arguments.get("tree")
        if not isinstance(tree_raw, dict):
            return _tool_text_result({"error": "'tree' must be a JSON object."}, is_error=True)
        c = float(arguments.get("exploration_c", 1.41421356237))
        root = lats_node_from_dict(tree_raw)
        best_child = select_best_uct_child(root, exploration_c=c)
        return _tool_text_result(
            {
                "selected_child_id": best_child.node_id if best_child else None,
                "selected_uct_score": (
                    uct_score(best_child, root.visits, c)
                    if best_child and best_child.visits > 0
                    else ("inf" if best_child else None)
                ),
                "best_path": extract_best_path(root),
            }
        )

    if name == "dialectical_evaluate":
        try:
            door = DoorType(str(arguments.get("door_type", "TWO_WAY_DOOR")))
            res = evaluate_dialectical_debate(
                thesis_score=float(arguments["thesis_score"]),
                antithesis_score=float(arguments["antithesis_score"]),
                synthesis_score=float(arguments["synthesis_score"]),
                door_type=door,
                convergence_threshold=float(arguments.get("convergence_threshold", 0.70)),
            )
        except (KeyError, TypeError, ValueError) as exc:
            return _tool_text_result({"error": str(exc)}, is_error=True)
        return _tool_text_result(res.to_dict())

    if name == "bft_evaluate_quorum":
        votes = arguments.get("votes")
        total_nodes = arguments.get("total_nodes")
        rep = arguments.get("reputation_weights")
        if not isinstance(votes, list) or not isinstance(total_nodes, int):
            return _tool_text_result({"error": "'votes' (list) and 'total_nodes' (int) required."}, is_error=True)
        try:
            bft_res = evaluate_bft_consensus(
                votes,
                total_nodes,
                reputation_weights=rep if isinstance(rep, dict) else None,
            )
        except ValueError as exc:
            return _tool_text_result({"error": str(exc)}, is_error=True)
        return _tool_text_result(bft_res.to_dict())

    if name == "swarm_step_pheromone":
        trails = arguments.get("trails")
        deposits = arguments.get("deposits")
        if not isinstance(trails, dict) or not isinstance(deposits, dict):
            return _tool_text_result({"error": "'trails' and 'deposits' must be objects."}, is_error=True)
        try:
            swarm_res = step_stigmergic_swarm(
                {str(k): float(v) for k, v in trails.items()},
                {str(k): float(v) for k, v in deposits.items()},
                evaporation_rho=float(arguments.get("evaporation_rho", 0.15)),
                quorum_fraction=float(arguments.get("quorum_fraction", 0.60)),
            )
        except (TypeError, ValueError) as exc:
            return _tool_text_result({"error": str(exc)}, is_error=True)
        return _tool_text_result(swarm_res.to_dict())

    if name == "agora_compute_reputation":
        edges = arguments.get("edges")
        if not isinstance(edges, dict):
            return _tool_text_result({"error": "'edges' must be an adjacency dict."}, is_error=True)
        clean_edges = {str(k): [str(d) for d in v] for k, v in edges.items() if isinstance(v, list)}
        agora_res = compute_agora_pagerank(clean_edges, damping=float(arguments.get("damping", 0.85)))
        return _tool_text_result(agora_res.to_dict())

    return _tool_text_result({"error": f"Unknown tool: {name}"}, is_error=True)


def handle_jsonrpc(request: dict[str, Any]) -> dict[str, Any] | None:
    """Process a single MCP JSON-RPC 2.0 request dict and return response dict (or None for notifications)."""
    req_id = request.get("id")
    method = request.get("method")
    if request.get("jsonrpc") != "2.0" or not isinstance(method, str):
        return _jsonrpc_error(req_id, -32600, "Invalid Request: expected jsonrpc='2.0' and string method.")

    params = request.get("params")
    if params is None:
        params_dict: dict[str, Any] = {}
    elif isinstance(params, dict):
        params_dict = params
    else:
        return _jsonrpc_error(req_id, -32602, "Invalid params: expected JSON object.")

    if method == "notifications/initialized" or method.startswith("notifications/"):
        return None

    if method == "initialize":
        return _jsonrpc_result(
            req_id,
            {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        )

    if method == "ping":
        return _jsonrpc_result(req_id, {})

    if method == "tools/list":
        return _jsonrpc_result(req_id, {"tools": _TOOLS})

    if method == "tools/call":
        tool_name = params_dict.get("name")
        arguments = params_dict.get("arguments", {})
        if not isinstance(tool_name, str) or not isinstance(arguments, dict):
            return _jsonrpc_error(req_id, -32602, "Invalid tools/call params: expected 'name' and 'arguments' object.")
        if tool_name not in {t["name"] for t in _TOOLS}:
            return _jsonrpc_error(req_id, -32601, f"Tool not found: {tool_name}")
        return _jsonrpc_result(req_id, _dispatch_tool(tool_name, arguments))

    return _jsonrpc_error(req_id, -32601, f"Method not found: {method}")


def handle_raw_line(raw_line: bytes) -> bytes | None:
    """Process a single raw UTF-8 JSON-RPC line with strict 4 MiB guard."""
    if len(raw_line) > MAX_MESSAGE_BYTES:
        err = _jsonrpc_error(None, -32600, f"Message exceeds maximum allowed size of {MAX_MESSAGE_BYTES} bytes.")
        return (json.dumps(err) + "\n").encode("utf-8")

    stripped = raw_line.strip()
    if not stripped:
        return None

    try:
        parsed = json.loads(stripped.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        err = _jsonrpc_error(None, -32700, f"Parse error: {exc}")
        return (json.dumps(err) + "\n").encode("utf-8")

    if not isinstance(parsed, dict):
        err = _jsonrpc_error(None, -32600, "Invalid Request: expected JSON object.")
        return (json.dumps(err) + "\n").encode("utf-8")

    resp = handle_jsonrpc(parsed)
    if resp is None:
        return None
    return (json.dumps(resp) + "\n").encode("utf-8")


def serve_stdio(stdin: BinaryIO | None = None, stdout: BinaryIO | None = None) -> int:
    """Run the MCP stdio JSON-RPC 2.0 loop until EOF."""
    in_stream = stdin or sys.stdin.buffer
    out_stream = stdout or sys.stdout.buffer

    while True:
        raw_line = in_stream.readline(MAX_MESSAGE_BYTES + 1)
        if not raw_line:
            break
        if len(raw_line) > MAX_MESSAGE_BYTES and not raw_line.endswith(b"\n"):
            while True:
                chunk = in_stream.read(65536)
                if not chunk or b"\n" in chunk:
                    break
        response_bytes = handle_raw_line(raw_line)
        if response_bytes is not None:
            out_stream.write(response_bytes)
            out_stream.flush()
    return 0


def main(argv: list[str] | None = None) -> int:
    """Entrypoint for lats-bft-consensus-engine-mcp."""
    _ = argv
    return serve_stdio()


if __name__ == "__main__":
    sys.exit(main())
