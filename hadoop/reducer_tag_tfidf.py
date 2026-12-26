#!/usr/bin/env python3
"""Hadoop Streaming Reducer: aggregates document frequency and average views per tag."""

import sys


def main() -> None:
    current_tag = None
    doc_freq = 0
    total_views = 0
    for line in sys.stdin:
        parts = line.rstrip("\n").split("\t")
        if len(parts) != 3:
            continue
        tag = parts[0]
        try:
            c, v = int(parts[1]), int(parts[2])
        except ValueError:
            continue
        if tag != current_tag:
            if current_tag is not None:
                sys.stdout.write(f"{current_tag}\t{doc_freq}\t{total_views}\t{total_views / doc_freq:.1f}\n")
            current_tag = tag
            doc_freq = c
            total_views = v
        else:
            doc_freq += c
            total_views += v
    if current_tag is not None:
        sys.stdout.write(f"{current_tag}\t{doc_freq}\t{total_views}\t{total_views / doc_freq:.1f}\n")


if __name__ == "__main__":
    main()
