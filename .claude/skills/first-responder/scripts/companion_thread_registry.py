#!/usr/bin/env python3
"""
Persist and query oncall-thread -> companion-feed-thread mappings.

The first-responder workflow uses one short bridge reply in the oncall channel
and keeps all detailed automation updates in a companion thread in the feed
channel. This script stores both the mapping and the durable per-ticket
lifecycle state so restarts do not cause duplicate bridge replies, orphaned
feed threads, or lost proactive follow-up obligations.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_REGISTRY = Path.home() / ".first-responder" / "companion_threads.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_registry(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"mappings": {}}
    return json.loads(path.read_text())


def save_registry(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)


def mapping_key(oncall_channel: str, oncall_thread_ts: str) -> str:
    return f"{oncall_channel}:{oncall_thread_ts}"


def cmd_get(args: argparse.Namespace) -> int:
    data = load_registry(args.registry)
    key = mapping_key(args.oncall_channel, args.oncall_thread_ts)
    record = data.get("mappings", {}).get(key)
    if record is None:
        return 1
    print(json.dumps(record, indent=2, sort_keys=True))
    return 0


def cmd_set(args: argparse.Namespace) -> int:
    data = load_registry(args.registry)
    key = mapping_key(args.oncall_channel, args.oncall_thread_ts)
    mappings = data.setdefault("mappings", {})
    existing = mappings.get(key, {})
    mappings[key] = {
        **existing,
        "updated_at_utc": utc_now(),
        "oncall_channel": args.oncall_channel,
        "oncall_thread_ts": args.oncall_thread_ts,
        # Feed fields are optional so single-thread fallback mode (no companion
        # channel) can still keep a durable lifecycle record per ticket.
        "feed_channel": args.feed_channel or existing.get("feed_channel"),
        "feed_thread_ts": args.feed_thread_ts or existing.get("feed_thread_ts"),
        "feed_message_ts": args.feed_message_ts or existing.get("feed_message_ts"),
        "feed_permalink": args.feed_permalink or existing.get("feed_permalink"),
        "bridge_message_ts": args.bridge_message_ts or existing.get("bridge_message_ts"),
        "bridge_permalink": args.bridge_permalink or existing.get("bridge_permalink"),
        "bridge_posted": args.bridge_posted if args.bridge_posted is not None else existing.get("bridge_posted"),
        "solution_message_ts": args.solution_message_ts or existing.get("solution_message_ts"),
        "last_bridge_update_utc": args.last_bridge_update_utc or existing.get("last_bridge_update_utc"),
        "ticket_status": args.ticket_status or existing.get("ticket_status"),
        "ticket_open": args.ticket_open if args.ticket_open is not None else existing.get("ticket_open"),
        "followup_due": args.followup_due if args.followup_due is not None else existing.get("followup_due"),
        "followup_reason": args.followup_reason or existing.get("followup_reason"),
        "pr_number": args.pr_number or existing.get("pr_number"),
        "pr_url": args.pr_url or existing.get("pr_url"),
        "branch": args.branch or existing.get("branch"),
        "head_sha": args.head_sha or existing.get("head_sha"),
        "last_feed_update_utc": args.last_feed_update_utc or existing.get("last_feed_update_utc"),
        "last_material_state_hash": args.last_material_state_hash or existing.get("last_material_state_hash"),
        "last_oncall_activity_ts": args.last_oncall_activity_ts or existing.get("last_oncall_activity_ts"),
        "last_feed_activity_ts": args.last_feed_activity_ts or existing.get("last_feed_activity_ts"),
        "notes": args.notes or existing.get("notes"),
    }
    save_registry(args.registry, data)
    print(json.dumps(mappings[key], indent=2, sort_keys=True))
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    data = load_registry(args.registry)
    mappings = data.get("mappings", {})
    print(json.dumps({"count": len(mappings), "mappings": mappings}, indent=2, sort_keys=True))
    return 0


def cmd_list_open(args: argparse.Namespace) -> int:
    data = load_registry(args.registry)
    mappings = data.get("mappings", {})
    open_mappings = {k: v for k, v in mappings.items() if v.get("ticket_open") is True}
    print(json.dumps({"count": len(open_mappings), "mappings": open_mappings}, indent=2, sort_keys=True))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage first-responder companion thread mappings")
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY, help="Path to the registry JSON file")
    sub = parser.add_subparsers(dest="command", required=True)

    get_p = sub.add_parser("get", help="Fetch one mapping")
    get_p.add_argument("--oncall-channel", required=True)
    get_p.add_argument("--oncall-thread-ts", required=True)
    get_p.set_defaults(func=cmd_get)

    set_p = sub.add_parser("set", help="Create or update one mapping")
    set_p.add_argument("--oncall-channel", required=True)
    set_p.add_argument("--oncall-thread-ts", required=True)
    set_p.add_argument("--feed-channel", help="Omit in single-thread fallback mode")
    set_p.add_argument("--feed-thread-ts", help="Omit in single-thread fallback mode")
    set_p.add_argument("--feed-message-ts")
    set_p.add_argument("--feed-permalink")
    set_p.add_argument("--bridge-message-ts")
    set_p.add_argument("--bridge-permalink")
    set_p.add_argument("--solution-message-ts", help="ts of the one definitive solution reply in the oncall thread")
    set_p.add_argument("--bridge-posted", action=argparse.BooleanOptionalAction, default=None)
    set_p.add_argument("--last-bridge-update-utc")
    set_p.add_argument("--ticket-status")
    set_p.add_argument("--ticket-open", action=argparse.BooleanOptionalAction, default=None)
    set_p.add_argument("--followup-due", action=argparse.BooleanOptionalAction, default=None)
    set_p.add_argument("--followup-reason")
    set_p.add_argument("--pr-number")
    set_p.add_argument("--pr-url")
    set_p.add_argument("--branch")
    set_p.add_argument("--head-sha")
    set_p.add_argument("--last-feed-update-utc")
    set_p.add_argument("--last-material-state-hash")
    set_p.add_argument("--last-oncall-activity-ts")
    set_p.add_argument("--last-feed-activity-ts")
    set_p.add_argument("--notes")
    set_p.set_defaults(func=cmd_set)

    list_p = sub.add_parser("list", help="List all mappings")
    list_p.set_defaults(func=cmd_list)

    list_open_p = sub.add_parser("list-open", help="List only open ticket mappings")
    list_open_p.set_defaults(func=cmd_list_open)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    args.registry = args.registry.expanduser().resolve()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
