#!/usr/bin/env python3
"""Hadoop Streaming Mapper: classifies each record into region::sentiment_bucket."""

import csv
import sys

RISK_WORDS = ("controversy", "scandal", "backlash", "boycott", "disaster", "rumor")


def main() -> None:
    reader = csv.DictReader(sys.stdin)
    for row in reader:
        region = (row.get("region") or "US").strip().upper()
        desc = (row.get("description") or "").lower()
        try:
            views = int(float(row.get("views") or 0))
            likes = int(float(row.get("likes") or 0))
            dislikes = int(float(row.get("dislikes") or 0))
        except (ValueError, TypeError):
            continue
        ratio = (likes / (likes + dislikes)) if (likes + dislikes) > 0 else 0.90
        if any(w in desc for w in RISK_WORDS) or ratio < 0.84:
            bucket = "Caution"
        elif ratio >= 0.94:
            bucket = "Positive"
        else:
            bucket = "Neutral"
        sys.stdout.write(f"{region}::{bucket}\t1\t{views}\n")


if __name__ == "__main__":
    main()
