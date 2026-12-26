#!/usr/bin/env python3
"""Hadoop Streaming Mapper: emits normalized pipe-separated tags -> (1, views)."""

import csv
import sys


def main() -> None:
    reader = csv.DictReader(sys.stdin)
    for row in reader:
        tags_raw = (row.get("tags") or "").strip()
        if not tags_raw or tags_raw.lower() == "[none]":
            continue
        try:
            views = int(float(row.get("views") or 0))
        except (ValueError, TypeError):
            views = 0
        seen = set()
        for t in tags_raw.split("|"):
            clean = t.strip().strip('"').lower()
            if len(clean) >= 3 and clean not in seen:
                seen.add(clean)
                sys.stdout.write(f"{clean}\t1\t{views}\n")


if __name__ == "__main__":
    main()
