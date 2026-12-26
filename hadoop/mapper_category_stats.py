#!/usr/bin/env python3
"""Hadoop Streaming Mapper: emits category_id -> (count, views, likes, comments)."""

import csv
import sys


def main() -> None:
    reader = csv.DictReader(sys.stdin)
    for row in reader:
        try:
            cid = (row.get("category_id") or "24").strip()
            views = int(float(row.get("views") or 0))
            likes = int(float(row.get("likes") or 0))
            comments = int(float(row.get("comment_count") or 0))
        except (ValueError, TypeError):
            continue
        sys.stdout.write(f"{cid}\t1\t{views}\t{likes}\t{comments}\n")


if __name__ == "__main__":
    main()
