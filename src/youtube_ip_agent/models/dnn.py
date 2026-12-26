"""Multi-Task Deep Neural Network (MLP) with Adam optimizer, L2 decay, and dual output heads.

Architecture:
  Input(24) -> Dense(36, ReLU) -> Dense(20, ReLU) -> [
      Head 1 (Regression):  log_views prediction (MSE loss)
      Head 2 (Classification): 4-class IP Valuation Tier (Cross-Entropy Softmax loss)
  ]
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Sequence, Tuple

from youtube_ip_agent.data.features import EngineeredSample
from youtube_ip_agent.models.metrics import classification_metrics, regression_metrics


def _relu(x: float) -> float:
    return x if x > 0.0 else 0.0


def _softmax(logits: Sequence[float]) -> List[float]:
    m = max(logits)
    exps = [math.exp(max(-30.0, min(30.0, v - m))) for v in logits]
    z = sum(exps) or 1.0
    return [e / z for e in exps]


class MultiTaskDNN:
    """Pure-Python Multi-Task Deep Neural Network trained with Adam optimizer."""

    def __init__(
        self,
        in_dim: int = 24,
        h1: int = 36,
        h2: int = 20,
        num_classes: int = 4,
        l2_lambda: float = 2e-4,
        seed: int = 42,
    ) -> None:
        self.in_dim = in_dim
        self.h1 = h1
        self.h2 = h2
        self.num_classes = num_classes
        self.l2_lambda = l2_lambda
        rng = random.Random(seed)

        # He initialization
        def init_mat(rows: int, cols: int) -> List[List[float]]:
            s = math.sqrt(2.0 / cols)
            return [[rng.gauss(0.0, s) for _ in range(cols)] for _ in range(rows)]

        self.W1 = init_mat(h1, in_dim)
        self.b1 = [0.0] * h1
        self.W2 = init_mat(h2, h1)
        self.b2 = [0.0] * h2
        self.Wr = [rng.gauss(0.0, math.sqrt(1.0 / h2)) for _ in range(h2)]
        self.br = 0.0
        self.Wc = init_mat(num_classes, h2)
        self.bc = [0.0] * num_classes

        # Adam moments
        self._t = 0
        self.mW1 = [[0.0] * in_dim for _ in range(h1)]
        self.vW1 = [[0.0] * in_dim for _ in range(h1)]
        self.mb1 = [0.0] * h1
        self.vb1 = [0.0] * h1
        self.mW2 = [[0.0] * h1 for _ in range(h2)]
        self.vW2 = [[0.0] * h1 for _ in range(h2)]
        self.mb2 = [0.0] * h2
        self.vb2 = [0.0] * h2
        self.mWr = [0.0] * h2
        self.vWr = [0.0] * h2
        self.mbr = 0.0
        self.vbr = 0.0
        self.mWc = [[0.0] * h2 for _ in range(num_classes)]
        self.vWc = [[0.0] * h2 for _ in range(num_classes)]
        self.mbc = [0.0] * num_classes
        self.vbc = [0.0] * num_classes

        self.y_mean = 0.0
        self.y_std = 1.0
        self.loss_history: List[float] = []

    def _forward(self, x: Sequence[float]) -> Tuple[List[float], List[float], float, List[float]]:
        a1 = [
            _relu(self.b1[i] + sum(self.W1[i][j] * x[j] for j in range(self.in_dim)))
            for i in range(self.h1)
        ]
        a2 = [
            _relu(self.b2[i] + sum(self.W2[i][j] * a1[j] for j in range(self.h1)))
            for i in range(self.h2)
        ]
        y_reg = self.br + sum(self.Wr[j] * a2[j] for j in range(self.h2))
        logits = [
            self.bc[c] + sum(self.Wc[c][j] * a2[j] for j in range(self.h2))
            for c in range(self.num_classes)
        ]
        probs = _softmax(logits)
        return a1, a2, y_reg, probs

    def _adam_step(self, param: float, grad: float, m: float, v: float, lr: float, beta1: float = 0.9, beta2: float = 0.999) -> Tuple[float, float, float]:
        eps = 1e-8
        m = beta1 * m + (1.0 - beta1) * grad
        v = beta2 * v + (1.0 - beta2) * (grad * grad)
        m_hat = m / (1.0 - beta1 ** self._t)
        v_hat = v / (1.0 - beta2 ** self._t)
        param -= lr * m_hat / (math.sqrt(v_hat) + eps)
        return param, m, v

    def fit(self, samples: Sequence[EngineeredSample], epochs: int = 32, lr: float = 0.012, batch_size: int = 32, seed: int = 42) -> List[float]:
        ys = [s.target_log_views for s in samples]
        n = max(len(ys), 1)
        self.y_mean = sum(ys) / n
        var = sum((y - self.y_mean) ** 2 for y in ys) / n
        self.y_std = math.sqrt(var) if var > 1e-8 else 1.0

        rng = random.Random(seed)
        idxs = list(range(n))
        self.loss_history = []

        for _ in range(epochs):
            rng.shuffle(idxs)
            epoch_loss = 0.0
            for start in range(0, n, batch_size):
                batch = idxs[start : start + batch_size]
                bs = len(batch)
                inv_bs = 1.0 / bs

                gW1 = [[0.0] * self.in_dim for _ in range(self.h1)]
                gb1 = [0.0] * self.h1
                gW2 = [[0.0] * self.h1 for _ in range(self.h2)]
                gb2 = [0.0] * self.h2
                gWr = [0.0] * self.h2
                gbr = 0.0
                gWc = [[0.0] * self.h2 for _ in range(self.num_classes)]
                gbc = [0.0] * self.num_classes

                for idx in batch:
                    s = samples[idx]
                    x = s.tabular_norm
                    y_norm = (s.target_log_views - self.y_mean) / self.y_std
                    y_cls = s.target_tier

                    a1, a2, y_reg, probs = self._forward(x)
                    err = y_reg - y_norm
                    mse_loss = 0.5 * err * err
                    ce_loss = -math.log(max(probs[y_cls], 1e-9))
                    epoch_loss += mse_loss + 0.35 * ce_loss

                    # Output gradients
                    d_reg = err * inv_bs
                    gbr += d_reg
                    d_a2 = [0.0] * self.h2
                    for j in range(self.h2):
                        gWr[j] += d_reg * a2[j]
                        d_a2[j] += d_reg * self.Wr[j]

                    for c in range(self.num_classes):
                        d_log = (probs[c] - (1.0 if c == y_cls else 0.0)) * 0.35 * inv_bs
                        gbc[c] += d_log
                        for j in range(self.h2):
                            gWc[c][j] += d_log * a2[j]
                            d_a2[j] += d_log * self.Wc[c][j]

                    # Backprop layer 2
                    d_a1 = [0.0] * self.h1
                    for i in range(self.h2):
                        if a2[i] <= 0.0:
                            continue
                        d = d_a2[i]
                        gb2[i] += d
                        for j in range(self.h1):
                            gW2[i][j] += d * a1[j]
                            d_a1[j] += d * self.W2[i][j]

                    # Backprop layer 1
                    for i in range(self.h1):
                        if a1[i] <= 0.0:
                            continue
                        d = d_a1[i]
                        gb1[i] += d
                        for j in range(self.in_dim):
                            gW1[i][j] += d * x[j]

                # Adam update
                self._t += 1
                for i in range(self.h1):
                    self.b1[i], self.mb1[i], self.vb1[i] = self._adam_step(self.b1[i], gb1[i], self.mb1[i], self.vb1[i], lr)
                    for j in range(self.in_dim):
                        g = gW1[i][j] + self.l2_lambda * self.W1[i][j]
                        self.W1[i][j], self.mW1[i][j], self.vW1[i][j] = self._adam_step(self.W1[i][j], g, self.mW1[i][j], self.vW1[i][j], lr)
                for i in range(self.h2):
                    self.b2[i], self.mb2[i], self.vb2[i] = self._adam_step(self.b2[i], gb2[i], self.mb2[i], self.vb2[i], lr)
                    for j in range(self.h1):
                        g = gW2[i][j] + self.l2_lambda * self.W2[i][j]
                        self.W2[i][j], self.mW2[i][j], self.vW2[i][j] = self._adam_step(self.W2[i][j], g, self.mW2[i][j], self.vW2[i][j], lr)
                self.br, self.mbr, self.vbr = self._adam_step(self.br, gbr, self.mbr, self.vbr, lr)
                for j in range(self.h2):
                    g = gWr[j] + self.l2_lambda * self.Wr[j]
                    self.Wr[j], self.mWr[j], self.vWr[j] = self._adam_step(self.Wr[j], g, self.mWr[j], self.vWr[j], lr)
                for c in range(self.num_classes):
                    self.bc[c], self.mbc[c], self.vbc[c] = self._adam_step(self.bc[c], gbc[c], self.mbc[c], self.vbc[c], lr)
                    for j in range(self.h2):
                        g = gWc[c][j] + self.l2_lambda * self.Wc[c][j]
                        self.Wc[c][j], self.mWc[c][j], self.vWc[c][j] = self._adam_step(self.Wc[c][j], g, self.mWc[c][j], self.vWc[c][j], lr)

            self.loss_history.append(round(epoch_loss / n, 5))
        return self.loss_history

    def predict_one(self, x: Sequence[float]) -> Tuple[float, int, List[float]]:
        _, _, y_reg_norm, probs = self._forward(x)
        log_views = y_reg_norm * self.y_std + self.y_mean
        cls = max(range(self.num_classes), key=lambda c: probs[c])
        return log_views, cls, probs

    def feature_importance(self, feature_names: Sequence[str]) -> List[Dict[str, object]]:
        """Input-layer L2 weight magnitude proxy for feature attribution."""
        raw_imp = []
        for j, name in enumerate(feature_names):
            score = math.sqrt(sum(self.W1[i][j] ** 2 for i in range(self.h1)))
            raw_imp.append((name, score))
        total = sum(s for _, s in raw_imp) or 1.0
        raw_imp.sort(key=lambda x: x[1], reverse=True)
        return [
            {"feature": name, "importance": round((score / total) * 100.0, 2)}
            for name, score in raw_imp[:12]
        ]

    def evaluate(self, test_samples: Sequence[EngineeredSample]) -> Dict[str, object]:
        y_true_v, y_pred_v = [], []
        y_true_c, y_pred_c = [], []
        for s in test_samples:
            pv, pc, _ = self.predict_one(s.tabular_norm)
            y_true_v.append(s.target_log_views)
            y_pred_v.append(pv)
            y_true_c.append(s.target_tier)
            y_pred_c.append(pc)
        reg = regression_metrics(y_true_v, y_pred_v)
        cls = classification_metrics(y_true_c, y_pred_c, num_classes=self.num_classes)
        return {
            **reg,
            "accuracy": cls["accuracy"],
            "macro_f1": cls["macro_f1"],
            "confusion_matrix": cls["confusion_matrix"],
            "loss_history": self.loss_history,
            "architecture": f"Input({self.in_dim})->Dense({self.h1},ReLU)->Dense({self.h2},ReLU)->[Reg(1)+Cls({self.num_classes})]",
        }
