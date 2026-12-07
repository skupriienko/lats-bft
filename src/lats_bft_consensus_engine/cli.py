"""CLI entrypoint for lats-bft-consensus-engine."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .engine import (
    backpropagate_reward,
    compute_agora_pagerank,
    evaluate_bft_consensus,
    evaluate_dialectical_debate,
    extract_best_path,
    lats_node_from_dict,
    select_best_uct_child,
    step_stigmergic_swarm,
)
from .models import DoorType, LatsNode

VERSION = "1.0.0"


def _run_selftest() -> dict[str, Any]:
    c1 = LatsNode(node_id="c1", state="plan_a", visits=4, total_reward=3.2)
    c2 = LatsNode(node_id="c2", state="plan_b", visits=2, total_reward=0.8)
    root = LatsNode(node_id="root", state="init", visits=6, total_reward=4.0, children=[c1, c2])
    best = select_best_uct_child(root)
    backpropagate_reward([root, c1], 1.0)
    lats_ok = best is not None and extract_best_path(root) == ["root", "c1"]

    deb_ok = evaluate_dialectical_debate(
        thesis_score=0.6,
        antithesis_score=0.5,
        synthesis_score=0.85,
        door_type=DoorType.TWO_WAY_DOOR,
    ).converged

    bft_res = evaluate_bft_consensus(
        [
            {"node_id": "n1", "proposal": "P1"},
            {"node_id": "n2", "proposal": "P1"},
            {"node_id": "n3", "proposal": "P1"},
            {"node_id": "n4", "proposal": "P1"},
            {"node_id": "n4", "proposal": "P2"},  # equivocator
        ],
        total_nodes=4,
    )
    bft_ok = bft_res.reached_quorum and bft_res.winning_proposal == "P1" and bft_res.equivocators == ["n4"]

    swarm_res = step_stigmergic_swarm({"A": 5.0, "B": 1.0}, {"A": 4.0, "B": 0.0})
    swarm_ok = swarm_res.quorum_reached and swarm_res.dominant_trail == "A"

    agora_res = compute_agora_pagerank({"a": ["b"], "b": ["c"], "c": ["b"]})
    agora_ok = agora_res.converged and agora_res.top_agent == "b"

    all_ok = lats_ok and deb_ok and bft_ok and swarm_ok and agora_ok
    return {
        "ok": all_ok,
        "checks": {
            "lats_uct": lats_ok,
            "dialectical_debate": deb_ok,
            "bft_3f_plus_1": bft_ok,
            "insectoid_swarm": swarm_ok,
            "agora_pagerank": agora_ok,
        },
        "version": VERSION,
    }


def main(argv: list[str] | None = None) -> int:
    """Run the LATS-BFT Consensus Engine CLI."""
    parser = argparse.ArgumentParser(
        prog="lats-bft-consensus-engine",
        description="LATS UCT, Dialectical Self-Debate, 3f+1 BFT, Insectoid Swarm & Agora PageRank",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    for name in ("lats", "debate", "bft", "swarm", "agora"):
        p_sub = sub.add_parser(name, help=f"Run {name} engine on a JSON input file")
        p_sub.add_argument("json_path", type=Path, help="Path to JSON input file")
        p_sub.add_argument("--json", action="store_true", help="Output JSON")

    p_st = sub.add_parser("selftest", help="Run built-in deterministic self-test")
    p_st.add_argument("--json", action="store_true")

    p_ver = sub.add_parser("version", help="Show version")
    p_ver.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)

    if args.command == "lats":
        data = json.loads(args.json_path.read_text(encoding="utf-8"))
        root = lats_node_from_dict(data)
        sel = select_best_uct_child(root)
        print(
            json.dumps(
                {"selected_child": sel.node_id if sel else None, "best_path": extract_best_path(root)},
                indent=2,
            )
        )
        return 0

    if args.command == "debate":
        data = json.loads(args.json_path.read_text(encoding="utf-8"))
        res = evaluate_dialectical_debate(
            thesis_score=float(data["thesis_score"]),
            antithesis_score=float(data["antithesis_score"]),
            synthesis_score=float(data["synthesis_score"]),
            door_type=DoorType(str(data.get("door_type", "TWO_WAY_DOOR"))),
        )
        print(json.dumps(res.to_dict(), indent=2))
        return 0

    if args.command == "bft":
        data = json.loads(args.json_path.read_text(encoding="utf-8"))
        bft_res = evaluate_bft_consensus(
            data["votes"],
            int(data["total_nodes"]),
            reputation_weights=data.get("reputation_weights"),
        )
        print(json.dumps(bft_res.to_dict(), indent=2))
        return 0 if bft_res.reached_quorum else 1

    if args.command == "swarm":
        data = json.loads(args.json_path.read_text(encoding="utf-8"))
        sw_res = step_stigmergic_swarm(data["trails"], data["deposits"])
        print(json.dumps(sw_res.to_dict(), indent=2))
        return 0

    if args.command == "agora":
        data = json.loads(args.json_path.read_text(encoding="utf-8"))
        ag_res = compute_agora_pagerank(data["edges"])
        print(ag_res.to_json(indent=2))
        return 0

    if args.command == "selftest":
        st = _run_selftest()
        print(json.dumps(st, indent=2))
        return 0 if st["ok"] else 1

    if args.command == "version":
        print(json.dumps({"name": "lats-bft-consensus-engine", "version": VERSION, "license": "Apache-2.0"}, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
