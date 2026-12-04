#!/usr/bin/env python3
"""
Build canonical Slack archive permalinks from channel/message/thread timestamps.

The main use is to generate companion-thread links that always target the
thread parent (`thread_ts`) rather than accidentally using a child reply ts.
"""

from __future__ import annotations

import argparse


def normalize_ts(ts: str) -> str:
    if "." in ts:
        seconds, micros = ts.split(".", 1)
        micros = (micros + "000000")[:6]
        return f"{seconds}.{micros}"
    digits = "".join(ch for ch in ts if ch.isdigit())
    if len(digits) >= 16:
        return f"{digits[:10]}.{digits[10:16]}"
    raise ValueError(f"Unsupported Slack timestamp: {ts}")


def raw_ts(ts: str) -> str:
    normalized = normalize_ts(ts)
    seconds, micros = normalized.split(".", 1)
    return f"{seconds}{micros}"


def build_permalink(workspace: str, channel_id: str, message_ts: str, thread_ts: str | None = None) -> str:
    normalized_message_ts = normalize_ts(message_ts)
    normalized_thread_ts = normalize_ts(thread_ts) if thread_ts else normalized_message_ts
    return (
        f"https://{workspace}.slack.com/archives/{channel_id}/p{raw_ts(normalized_message_ts)}"
        f"?thread_ts={normalized_thread_ts}&cid={channel_id}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a canonical Slack archive permalink")
    parser.add_argument(
        "--workspace",
        required=True,
        help="Slack workspace subdomain (derived from the connected Slack runtime)",
    )
    parser.add_argument("--channel-id", required=True)
    parser.add_argument("--message-ts", required=True, help="Message ts for the linked message")
    parser.add_argument(
        "--thread-ts",
        help="Thread root ts. Defaults to --message-ts. Use the companion parent ts when linking to a thread.",
    )
    args = parser.parse_args()
    print(build_permalink(args.workspace, args.channel_id, args.message_ts, args.thread_ts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
