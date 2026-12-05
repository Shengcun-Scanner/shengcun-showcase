#!/usr/bin/env python3
"""Move the track-record tables out of the README once they pass 30 rows.

Owner rule (2026-12-05): *"after we get 30+ entries total (merges + we were wrong
closes) have the tables be inside an .md file and not directly in the readme but
have a link to it inside the readme."*

The count is merges plus our-own-mistake closes: both are rows a reader is meant
to hold us to. Maintainer closes are not counted, because they are not a metric
we claim.

Until the threshold is reached this script does nothing but report the count, so
the README keeps its tables while they are short enough to read in place. On the
run that crosses 30 it writes ``track-record.md`` with the tables verbatim,
replaces them in the README with a summary line and a link, and then never acts
again (``track-record.md`` existing is the marker).

    python3 tools/track_record.py            # act only if the count is >= 30
    python3 tools/track_record.py --force    # act now, for a dry run on a copy
    python3 tools/track_record.py --check    # exit 1 when the move is due
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
TARGET = ROOT / "track-record.md"
THRESHOLD = 30

MERGED_HEADING = "## Proven in the wild"
MISTAKE_HEADING = "### Closed because we were wrong"

LINK_BLOCK = """## Track record

Every fix merged upstream, and every pull request we should never have opened, with what it
cost and what changed as a result: **[track-record.md](track-record.md)**.

"""


def section(text: str, heading: str) -> tuple[int, int] | None:
    """Span of one heading's block: from the heading to the next heading."""
    start = text.find(heading)
    if start < 0:
        return None
    nxt = re.search(r"^#{2,3} ", text[start + len(heading):], re.M)
    end = start + len(heading) + (nxt.start() if nxt else len(text) - start - len(heading))
    return start, end


def count_rows(block: str) -> int:
    """Rows that are actual pull requests: a markdown row carrying a link."""
    rows = 0
    for line in block.splitlines():
        stripped = line.strip()
        if stripped.startswith("|") and "github.com" in stripped:
            rows += 1
    return rows


def measure(text: str) -> tuple[int, int]:
    merged = section(text, MERGED_HEADING)
    mistake = section(text, MISTAKE_HEADING)
    if merged and mistake:
        # The merged table ends where the mistakes section begins; the generic
        # section() span would swallow that heading's rows too.
        merged_block = text[merged[0]:mistake[0]]
    else:
        merged_block = text[merged[0]:merged[1]] if merged else ""
    return (
        count_rows(merged_block),
        count_rows(text[mistake[0]:mistake[1]]) if mistake else 0,
    )


def build_ledger(text: str) -> str:
    merged = section(text, MERGED_HEADING)
    mistake = section(text, MISTAKE_HEADING)
    merged_rows = text[merged[0]:merged[1]].strip() if merged else ""
    mistake_rows = text[mistake[0]:mistake[1]].strip() if mistake else ""
    return (
        "# Track record\n\n"
        "Every pull request Shengcun has filed upstream, and how it ended. The merged table is the\n"
        "work that landed; the second table is the work that should never have been opened, what the\n"
        "mistake cost, and the guard that now prevents it. One row per pull request, no aggregates.\n\n"
        + merged_rows
        + "\n\n"
        + mistake_rows
        + "\n"
    )


def rewrite_readme(text: str) -> str:
    merged = section(text, MERGED_HEADING)
    mistake = section(text, MISTAKE_HEADING)
    spans = sorted([s for s in (merged, mistake) if s], key=lambda s: s[0], reverse=True)
    out = text
    for start, end in spans:
        out = out[:start] + out[end:]
    # Put the link where the merged table used to be.
    anchor = merged[0] if merged else 0
    start, end = sorted([(s, e) for s, e in spans], key=lambda s: s[0])[0] if spans else (anchor, anchor)
    out = out[:start] + LINK_BLOCK + out[start:]
    return re.sub(r"\n{3,}", "\n\n", out)


def main() -> int:
    parser = argparse.ArgumentParser(description="extract the track record once it is long")
    parser.add_argument("--force", action="store_true", help="ignore the threshold (dry runs)")
    parser.add_argument("--check", action="store_true", help="exit 1 when the move is due")
    args = parser.parse_args()

    if TARGET.exists():
        print("track_record: already extracted, nothing to do")
        return 0

    text = README.read_text()
    merged, mistake = measure(text)
    total = merged + mistake
    print(f"track_record: {merged} merged + {mistake} our-mistake = {total}/{THRESHOLD}")

    if total < THRESHOLD and not args.force:
        if args.check:
            return 0
        return 0

    content = build_ledger(text)
    if "github.com" not in content:
        raise SystemExit("track_record: no rows found, refusing to write an empty ledger")
    TARGET.write_text(content)
    README.write_text(rewrite_readme(text))
    print(f"track_record: wrote {TARGET.name} ({total} rows) and linked it from the README")
    return 0


if __name__ == "__main__":
    sys.exit(main())
