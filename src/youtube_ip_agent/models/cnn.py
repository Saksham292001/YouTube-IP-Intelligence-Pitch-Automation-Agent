"""Real 1D-CNN and 2D-CNN implemented with explicit convolution, ReLU, pooling, and SGD backpropagation.

- Conv1DPerformanceNet: Learns temporal/hook filters over 12-step engagement & publish sequences.
- Conv2DThumbnailNet: Learns 3x3 spatial filters over 6x6 thumbnail visual salience proxy grids.

Zero third-party dependencies required; PyTorch GPU equivalents are included in the Colab notebook.
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Sequence, Tuple

from youtube_ip_agent.data.features import EngineeredSample
from youtube_ip_agent.models.metrics import regression_metrics


def _relu(x: float) -> float:
    return x if x > 0.0 else 0.0


def _clip(x: float, lo: float = -5.0, hi: float = 5.0) -> float:
    return lo if x < lo else (hi if x > hi else x)


class Conv1DPerformanceNet:
    """1D Convolutional Neural Network: Conv1D(F=4, K=3) -> ReLU -> MaxPool1D(2) -> Dense(1)."""

    def __init__(self, num_filters: int = 4, kernel_size: int = 3, seq_len: int = 12, seed: int = 42) -> None:
        self.num_filters = num_filters
        self.kernel_size = kernel_size
        self.seq_len = seq_len
        self.conv_len = seq_len - kernel_size + 1  # 10
        self.pool_len = self.conv_len // 2         # 5
        rng = random.Random(seed)
        scale = math.sqrt(2.0 / kernel_size)
        self.kernels: List[List[float]] = [
            [rng.gauss(0.0, scale) for _ in range(kernel_size)] for _ in range(num_filters)
        ]
        self.conv_bias: List[float] = [0.05] * num_filters
        flat_dim = num_filters * self.pool_len
        d_scale = math.sqrt(2.0 / flat_dim)
        self.fc_w: List[float] = [rng.gauss(0.0, d_scale) for _ in range(flat_dim)]
        self.fc_b: float = 0.0
        self.y_mean: float = 0.0
        self.y_std: float = 1.0
        self.loss_history: List[float] = []

    def _forward(self, x: Sequence[float]) -> Tuple[float, List[List[float]], List[int], List[float]]:
        conv_out: List[List[float]] = []
        pool_argmax: List[int] = []
        flat: List[float] = []
        for f in range(self.num_filters):
            k = self.kernels[f]
            b = self.conv_bias[f]
            fmap: List[float] = []
            for i in range(self.conv_len):
                s = b
                for j in range(self.kernel_size):
                    s += k[j] * x[i + j]
                fmap.append(_relu(s))
            conv_out.append(fmap)
            for p in range(self.pool_len):
                idx0, idx1 = 2 * p, 2 * p + 1
                if fmap[idx0] >= fmap[idx1]:
                    pool_argmax.append(idx0)
                    flat.append(fmap[idx0])
                else:
                    pool_argmax.append(idx1)
                    flat.append(fmap[idx1])
        pred = self.fc_b + sum(w * v for w, v in zip(self.fc_w, flat))
        return pred, conv_out, pool_argmax, flat

    def fit(self, samples: Sequence[EngineeredSample], epochs: int = 20, lr: float = 0.012, seed: int = 42) -> List[float]:
        ys = [s.target_log_views for s in samples]
        n = max(len(ys), 1)
        self.y_mean = sum(ys) / n
        var = sum((y - self.y_mean) ** 2 for y in ys) / n
        self.y_std = math.sqrt(var) if var > 1e-8 else 1.0
        self.fc_b = 0.0

        rng = random.Random(seed)
        idxs = list(range(len(samples)))
        self.loss_history = []
        for _ in range(epochs):
            rng.shuffle(idxs)
            total_loss = 0.0
            for idx in idxs:
                x = samples[idx].sequence_1d
                y_norm = (samples[idx].target_log_views - self.y_mean) / self.y_std
                pred, conv_out, pool_argmax, flat = self._forward(x)
                err = pred - y_norm
                total_loss += 0.5 * err * err
                d_pred = _clip(err, -2.5, 2.5)

                # Backprop through Dense
                d_flat = [d_pred * w for w in self.fc_w]
                for d_i in range(len(self.fc_w)):
                    self.fc_w[d_i] -= lr * (d_pred * flat[d_i] + 1e-4 * self.fc_w[d_i])
                self.fc_b -= lr * d_pred

                # Backprop through MaxPool1D + ReLU + Conv1D
                for f in range(self.num_filters):
                    g_bias = 0.0
                    g_k = [0.0] * self.kernel_size
                    for p in range(self.pool_len):
                        grad_pool = d_flat[f * self.pool_len + p]
                        src_pos = pool_argmax[f * self.pool_len + p]
                        if conv_out[f][src_pos] > 0.0:
                            g_bias += grad_pool
                            for j in range(self.kernel_size):
                                g_k[j] += grad_pool * x[src_pos + j]
                    for j in range(self.kernel_size):
                        self.kernels[f][j] -= lr * _clip(g_k[j], -2.0, 2.0)
                    self.conv_bias[f] -= lr * _clip(g_bias, -2.0, 2.0)
            self.loss_history.append(round(total_loss / n, 5))
        return self.loss_history

    def predict_one(self, sequence_1d: Sequence[float]) -> float:
        pred_norm, _, _, _ = self._forward(sequence_1d)
        return pred_norm * self.y_std + self.y_mean

    def evaluate(self, samples: Sequence[EngineeredSample]) -> Dict[str, object]:
        y_true = [s.target_log_views for s in samples]
        y_pred = [self.predict_one(s.sequence_1d) for s in samples]
        metrics = regression_metrics(y_true, y_pred)
        metrics["loss_history"] = self.loss_history
        metrics["architecture"] = f"Conv1D({self.num_filters}x{self.kernel_size})->ReLU->MaxPool1D(2)->Dense(1)"
        return metrics


class Conv2DThumbnailNet:
    """2D Convolutional Neural Network: Conv2D(F=3, 3x3) -> ReLU -> MaxPool2D(2x2) -> Dense(1)."""

    def __init__(self, num_filters: int = 3, grid_size: int = 6, seed: int = 108) -> None:
        self.num_filters = num_filters
        self.grid_size = grid_size
        self.k_size = 3
        self.conv_dim = grid_size - self.k_size + 1  # 4
        self.pool_dim = self.conv_dim // 2           # 2
        rng = random.Random(seed)
        scale = math.sqrt(2.0 / 9.0)
        self.kernels: List[List[List[float]]] = [
            [[rng.gauss(0.0, scale) for _ in range(3)] for _ in range(3)]
            for _ in range(num_filters)
        ]
        self.conv_bias: List[float] = [0.05] * num_filters
        flat_dim = num_filters * self.pool_dim * self.pool_dim  # 12
        self.fc_w: List[float] = [rng.gauss(0.0, math.sqrt(2.0 / flat_dim)) for _ in range(flat_dim)]
        self.fc_b: float = 0.0
        self.y_mean: float = 0.0
        self.y_std: float = 1.0
        self.loss_history: List[float] = []

    def _forward(self, grid: Sequence[Sequence[float]]) -> Tuple[float, List[List[List[float]]], List[Tuple[int, int]], List[float]]:
        fmaps: List[List[List[float]]] = []
        argmaxes: List[Tuple[int, int]] = []
        flat: List[float] = []
        for f in range(self.num_filters):
            k = self.kernels[f]
            b = self.conv_bias[f]
            fmap: List[List[float]] = []
            for r in range(self.conv_dim):
                row_out: List[float] = []
                for c in range(self.conv_dim):
                    s = b
                    for kr in range(3):
                        for kc in range(3):
                            s += k[kr][kc] * grid[r + kr][c + kc]
                    row_out.append(_relu(s))
                fmap.append(row_out)
            fmaps.append(fmap)

            for pr in range(self.pool_dim):
                for pc in range(self.pool_dim):
                    best_val = -1.0
                    best_pos = (2 * pr, 2 * pc)
                    for dr in (0, 1):
                        for dc in (0, 1):
                            rr, cc = 2 * pr + dr, 2 * pc + dc
                            if fmap[rr][cc] > best_val:
                                best_val = fmap[rr][cc]
                                best_pos = (rr, cc)
                    argmaxes.append(best_pos)
                    flat.append(best_val)
        pred = self.fc_b + sum(w * v for w, v in zip(self.fc_w, flat))
        return pred, fmaps, argmaxes, flat

    def fit(self, samples: Sequence[EngineeredSample], epochs: int = 18, lr: float = 0.015, seed: int = 108) -> List[float]:
        # Target is engagement/visual-lift composite normalized from views + engagement
        ys = [self._visual_target(s) for s in samples]
        n = max(len(ys), 1)
        self.y_mean = sum(ys) / n
        var = sum((y - self.y_mean) ** 2 for y in ys) / n
        self.y_std = math.sqrt(var) if var > 1e-8 else 1.0
        rng = random.Random(seed)
        idxs = list(range(len(samples)))
        self.loss_history = []

        for _ in range(epochs):
            rng.shuffle(idxs)
            total_loss = 0.0
            for idx in idxs:
                grid = samples[idx].thumbnail_grid_2d
                y_norm = (ys[idx] - self.y_mean) / self.y_std
                pred, fmaps, argmaxes, flat = self._forward(grid)
                err = pred - y_norm
                total_loss += 0.5 * err * err
                d_pred = _clip(err, -2.5, 2.5)
                d_flat = [d_pred * w for w in self.fc_w]
                for i in range(len(self.fc_w)):
                    self.fc_w[i] -= lr * (d_pred * flat[i] + 1e-4 * self.fc_w[i])
                self.fc_b -= lr * d_pred

                cells_per_f = self.pool_dim * self.pool_dim
                for f in range(self.num_filters):
                    g_k = [[0.0] * 3 for _ in range(3)]
                    g_b = 0.0
                    for p in range(cells_per_f):
                        grad_p = d_flat[f * cells_per_f + p]
                        rr, cc = argmaxes[f * cells_per_f + p]
                        if fmaps[f][rr][cc] > 0.0:
                            g_b += grad_p
                            for kr in range(3):
                                for kc in range(3):
                                    g_k[kr][kc] += grad_p * grid[rr + kr][cc + kc]
                    for kr in range(3):
                        for kc in range(3):
                            self.kernels[f][kr][kc] -= lr * _clip(g_k[kr][kc], -2.0, 2.0)
                    self.conv_bias[f] -= lr * _clip(g_b, -2.0, 2.0)
            self.loss_history.append(round(total_loss / n, 5))
        return self.loss_history

    @staticmethod
    def _visual_target(sample: EngineeredSample) -> float:
        return sample.target_log_views * 0.72 + sample.target_engagement_rate * 40.0

    def predict_score(self, grid: Sequence[Sequence[float]]) -> float:
        """Return a 0-100 thumbnail visual salience performance score."""
        pred_norm, _, _, _ = self._forward(grid)
        # Map z-score cleanly into [25, 99]
        return round(max(25.0, min(99.0, 68.0 + pred_norm * 16.0)), 1)

    def evaluate(self, samples: Sequence[EngineeredSample]) -> Dict[str, object]:
        y_true = [self._visual_target(s) for s in samples]
        y_pred = [self._forward(s.thumbnail_grid_2d)[0] * self.y_std + self.y_mean for s in samples]
        metrics = regression_metrics(y_true, y_pred)
        metrics["loss_history"] = self.loss_history
        metrics["architecture"] = f"Conv2D({self.num_filters}x3x3)->ReLU->MaxPool2D(2x2)->Dense(1)"
        return metrics
