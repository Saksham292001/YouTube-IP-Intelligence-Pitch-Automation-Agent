"""Regression and classification evaluation metrics."""

from __future__ import annotations

import math
from typing import Dict, List, Sequence


def regression_metrics(y_true: Sequence[float], y_pred: Sequence[float]) -> Dict[str, float]:
    """Compute MAE, RMSE, R^2, and MAPE."""
    n = len(y_true)
    if n == 0:
        return {"mae": 0.0, "rmse": 0.0, "r2": 0.0, "mape": 0.0}
    abs_err = [abs(a - b) for a, b in zip(y_true, y_pred)]
    sq_err = [(a - b) ** 2 for a, b in zip(y_true, y_pred)]
    mae = sum(abs_err) / n
    rmse = math.sqrt(sum(sq_err) / n)
    mean_y = sum(y_true) / n
    ss_tot = sum((a - mean_y) ** 2 for a in y_true)
    ss_res = sum(sq_err)
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 1e-12 else 0.0
    mape_vals = [abs(a - b) / max(abs(a), 1e-6) for a, b in zip(y_true, y_pred)]
    mape = (sum(mape_vals) / n) * 100.0
    return {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "r2": round(r2, 4),
        "mape": round(mape, 2),
    }


def classification_metrics(
    y_true: Sequence[int],
    y_pred: Sequence[int],
    num_classes: int = 4,
) -> Dict[str, object]:
    """Compute accuracy, macro precision/recall/F1, and confusion matrix."""
    n = len(y_true)
    matrix: List[List[int]] = [[0 for _ in range(num_classes)] for _ in range(num_classes)]
    correct = 0
    for yt, yp in zip(y_true, y_pred):
        if 0 <= yt < num_classes and 0 <= yp < num_classes:
            matrix[yt][yp] += 1
        if yt == yp:
            correct += 1
    acc = (correct / n) if n > 0 else 0.0

    precisions: List[float] = []
    recalls: List[float] = []
    f1s: List[float] = []
    for c in range(num_classes):
        tp = matrix[c][c]
        fp = sum(matrix[r][c] for r in range(num_classes) if r != c)
        fn = sum(matrix[c][k] for k in range(num_classes) if k != c)
        p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
        precisions.append(p)
        recalls.append(r)
        f1s.append(f1)

    return {
        "accuracy": round(acc, 4),
        "macro_precision": round(sum(precisions) / num_classes, 4),
        "macro_recall": round(sum(recalls) / num_classes, 4),
        "macro_f1": round(sum(f1s) / num_classes, 4),
        "confusion_matrix": matrix,
    }
