#!/usr/bin/env python3
"""Hadoop Streaming Reducer: aggregates counts & views per region::sentiment_bucket."""

import sys


def main() -> None:
    cur_key = None
    cnt = 0
    views = 0
    for line in sys.stdin:
        parts = line.rstrip("\n").split("\t")
        if len(parts) != 3:
            continue
        key = parts[0]
        try:
            c, v = int(parts[1]), int(parts[2])
        except ValueError:
            continue
        if key != cur_key:
            if cur_key is not None:
                sys.stdout.write(f"{cur_key}\t{cnt}\t{views}\n")
            cur_key = key
            cnt = c
            views = v
        else:
            cnt += c
            views += v
    if cur_key is not None:
        sys.stdout.write(f"{cur_key}\t{cnt}\t{views}\n")


if __name__ == "__main__":
    main()
