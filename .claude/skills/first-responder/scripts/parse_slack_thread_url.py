#!/usr/bin/env python3
"""
Parse a Slack archive thread URL into the channel id and message timestamp that
the Slack tools need.

This keeps the skill from re-deriving Slack's `p1234567890123456` format by
hand every time a user pastes a thread link.
"""

from __future__ import annotations

import argparse
import re
import sys
from urllib.parse import parse_qs, urlparse


# C = public/private channel, G = legacy private channel/group, D = DM.
ARCHIVE_RE = re.compile(r"/archives/(?P<channel>[CGD][A-Z0-9]+)/p(?P<raw_ts>\d{16})$")


def raw_ts_to_message_ts(raw_ts: str) -> str:
    """Convert Slack's 16-digit archive timestamp into `seconds.microseconds`."""
    return f"{raw_ts[:10]}.{raw_ts[10:]}"


def parse_thread_url(url: str) -> tuple[str, str]:
    """
    Parse the two common thread URL shapes:
    - `/archives/<channel>/p<ts>`
    - `/archives/<channel>/p<ts>?thread_ts=<ts>&cid=<channel>`
    """

    parsed = urlparse(url)
    match = ARCHIVE_RE.search(parsed.path)
    if not match:
        raise ValueError("URL does not look like a Slack thread or channel archive link")

    channel_id = match.group("channel")
    query = parse_qs(parsed.query)

    # Prefer explicit `thread_ts` when present because replies can be linked via a
    # child message while the actual thread root is carried in the query string.
    thread_ts = query.get("thread_ts", [None])[0]
    if thread_ts:
        return channel_id, thread_ts

    return channel_id, raw_ts_to_message_ts(match.group("raw_ts"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Parse a Slack thread URL")
    parser.add_argument("url", help="Slack thread URL")
    args = parser.parse_args()

    try:
        channel_id, message_ts = parse_thread_url(args.url)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"channel_id={channel_id}")
    print(f"message_ts={message_ts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
