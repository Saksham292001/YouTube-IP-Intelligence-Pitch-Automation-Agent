#!/usr/bin/env python3
"""Hadoop Streaming Reducer: aggregates count, views, likes, comments, engagement% per category_id."""

import sys


def emit(key: str, count: int, views: int, likes: int, comments: int) -> None:
    eng = ((likes + comments) / views * 100.0) if views > 0 else 0.0
    avg_v = views / count if count > 0 else 0.0
    sys.stdout.write(f"{key}\t{count}\t{views}\t{avg_v:.2f}\t{likes}\t{comments}\t{eng:.2f}\n")


def main() -> None:
    current_key = None
    count = views = likes = comments = 0
    for line in sys.stdin:
        parts = line.rstrip("\n").split("\t")
        if len(parts) != 5:
            continue
        key = parts[0]
        try:
            c, v, lk, cm = int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4])
        except ValueError:
            continue
        if key != current_key:
            if current_key is not None:
                emit(current_key, count, views, likes, comments)
            current_key = key
            count = c
            views = v
            likes = lk
            comments = cm
        else:
            count += c
            views += v
            likes += lk
            comments += cm
    if current_key is not None:
        emit(current_key, count, views, likes, comments)


if __name__ == "__main__":
    main()
