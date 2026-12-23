"""
PulseGuard AI - Explainable Burnout & Workload Risk Prediction Engine.

Trains a regularized Logistic Regression classifier using NumPy on a
synthetically generated, domain-calibrated team telemetry dataset and provides
additive log-odds feature attributions (SHAP-style) for each prediction.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

FEATURE_SPECS: list[dict[str, Any]] = [
    {
        "key": "weekly_hours",
        "label": "Weekly Work / Study Hours",
        "unit": "hrs/wk",
        "min": 20.0,
        "max": 85.0,
        "step": 1.0,
        "default": 48.0,
        "direction": "higher_risk",
    },
    {
        "key": "late_night_sessions",
        "label": "Late-Night Sessions (after 11 PM)",
        "unit": "sessions/wk",
        "min": 0.0,
        "max": 7.0,
        "step": 1.0,
        "default": 2.0,
        "direction": "higher_risk",
    },
    {
        "key": "meeting_hours",
        "label": "Meeting & Sync Load",
        "unit": "hrs/wk",
        "min": 0.0,
        "max": 35.0,
        "step": 0.5,
        "default": 10.0,
        "direction": "higher_risk",
    },
    {
        "key": "sleep_hours",
        "label": "Average Sleep Duration",
        "unit": "hrs/night",
        "min": 3.5,
        "max": 9.5,
        "step": 0.1,
        "default": 6.8,
        "direction": "protective",
    },
    {
        "key": "context_switches",
        "label": "Daily Context Switches",
        "unit": "switches/day",
        "min": 1.0,
        "max": 20.0,
        "step": 1.0,
        "default": 7.0,
        "direction": "higher_risk",
    },
    {
        "key": "days_since_break",
        "label": "Days Since Full Day Off",
        "unit": "days",
        "min": 0.0,
        "max": 45.0,
        "step": 1.0,
        "default": 9.0,
        "direction": "higher_risk",
    },
]

FEATURE_KEYS = [spec["key"] for spec in FEATURE_SPECS]


def _sigmoid(z: np.ndarray | float) -> np.ndarray | float:
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0)))


def _compute_roc_auc(y_true: np.ndarray, y_prob: np.ndarray) -> float:
    """Compute ROC-AUC using exact rank-based Mann-Whitney U statistic."""
    pos = y_prob[y_true == 1]
    neg = y_prob[y_true == 0]
    if len(pos) == 0 or len(neg) == 0:
        return 0.5
    comparisons = (pos[:, None] > neg[None, :]).astype(float) + 0.5 * (
        pos[:, None] == neg[None, :]
    ).astype(float)
    return float(comparisons.mean())


def generate_synthetic_dataset(n_samples: int = 800, seed: int = 42) -> tuple[np.ndarray, np.ndarray]:
    """Generate realistic team telemetry samples and binary burnout labels."""
    rng = np.random.default_rng(seed)

    weekly_hours = rng.normal(47.0, 11.5, n_samples).clip(20.0, 85.0)
    late_night = rng.poisson(2.1, n_samples).astype(float).clip(0.0, 7.0)
    meeting_hours = rng.normal(11.0, 6.0, n_samples).clip(0.0, 35.0)
    sleep_hours = (7.4 - 0.025 * (weekly_hours - 40.0) - 0.16 * late_night + rng.normal(0.0, 0.65, n_samples)).clip(3.5, 9.5)
    context_switches = rng.normal(7.5, 3.8, n_samples).clip(1.0, 20.0)
    days_since_break = rng.exponential(8.5, n_samples).clip(0.0, 45.0)

    X = np.column_stack([
        weekly_hours,
        late_night,
        meeting_hours,
        sleep_hours,
        context_switches,
        days_since_break,
    ])

    # Ground-truth latent risk score with realistic interactions & calibrated noise
    latent_logit = (
        -1.15
        + 0.12 * (weekly_hours - 45.0)
        + 0.65 * (late_night - 2.0)
        + 0.11 * (meeting_hours - 10.0)
        - 1.35 * (sleep_hours - 6.8)
        + 0.22 * (context_switches - 7.0)
        + 0.11 * (days_since_break - 8.0)
        + rng.normal(0.0, 0.25, n_samples)
    )
    probs = _sigmoid(latent_logit)
    y = (rng.random(n_samples) < probs).astype(int)
    return X, y


@dataclass
class BurnoutModel:
    """Standardized Logistic Regression model with holdout evaluation metrics."""

    weights: np.ndarray
    bias: float
    mean: np.ndarray
    std: np.ndarray
    metrics: dict[str, float]
    dataset_size: int

    @classmethod
    def train_default(cls, seed: int = 42) -> "BurnoutModel":
        X, y = generate_synthetic_dataset(n_samples=800, seed=seed)
        rng = np.random.default_rng(seed)
        indices = rng.permutation(len(X))
        split = int(0.8 * len(X))
        train_idx, test_idx = indices[:split], indices[split:]

        X_train, y_train = X[train_idx], y[train_idx]
        X_test, y_test = X[test_idx], y[test_idx]

        mean = X_train.mean(axis=0)
        std = X_train.std(axis=0) + 1e-8

        X_train_norm = (X_train - mean) / std
        X_test_norm = (X_test - mean) / std

        w = np.zeros(X.shape[1], dtype=float)
        b = 0.0
        lr = 0.15
        l2_reg = 0.01

        for _ in range(900):
            logits = X_train_norm @ w + b
            preds = _sigmoid(logits)
            error = preds - y_train
            grad_w = (X_train_norm.T @ error) / len(X_train_norm) + l2_reg * w
            grad_b = float(error.mean())
            w -= lr * grad_w
            b -= lr * grad_b

        test_probs = _sigmoid(X_test_norm @ w + b)
        test_preds = (test_probs >= 0.5).astype(int)

        tp = int(((test_preds == 1) & (y_test == 1)).sum())
        tn = int(((test_preds == 0) & (y_test == 0)).sum())
        fp = int(((test_preds == 1) & (y_test == 0)).sum())
        fn = int(((test_preds == 0) & (y_test == 1)).sum())

        accuracy = (tp + tn) / max(1, len(y_test))
        precision = tp / max(1, tp + fp)
        recall = tp / max(1, tp + fn)
        f1 = 2 * precision * recall / max(1e-8, precision + recall)
        roc_auc = _compute_roc_auc(y_test, test_probs)

        return cls(
            weights=w,
            bias=b,
            mean=mean,
            std=std,
            metrics={
                "accuracy": round(float(accuracy), 4),
                "precision": round(float(precision), 4),
                "recall": round(float(recall), 4),
                "f1_score": round(float(f1), 4),
                "roc_auc": round(float(roc_auc), 4),
                "train_samples": int(len(X_train)),
                "test_samples": int(len(X_test)),
            },
            dataset_size=len(X),
        )

    def predict_and_explain(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Run inference and return risk score, tier, feature attributions, and actions."""
        vector = np.array([float(payload[key]) for key in FEATURE_KEYS], dtype=float)
        z = (vector - self.mean) / self.std
        contributions = self.weights * z
        logit = float(contributions.sum() + self.bias)
        probability = float(_sigmoid(logit))
        risk_score = round(probability * 100.0, 1)

        if risk_score >= 65.0:
            risk_tier = "High"
        elif risk_score >= 35.0:
            risk_tier = "Moderate"
        else:
            risk_tier = "Low"

        attributions = []
        for idx, spec in enumerate(FEATURE_SPECS):
            contrib = float(contributions[idx])
            attributions.append({
                "key": spec["key"],
                "label": spec["label"],
                "value": round(float(vector[idx]), 2),
                "unit": spec["unit"],
                "log_odds_impact": round(contrib, 3),
                "effect": "Increases Risk" if contrib > 0.05 else ("Protective" if contrib < -0.05 else "Neutral"),
            })

        attributions.sort(key=lambda item: abs(item["log_odds_impact"]), reverse=True)
        recommendations = _build_recommendations(payload, risk_tier)

        return {
            "risk_score": risk_score,
            "probability": round(probability, 4),
            "risk_tier": risk_tier,
            "base_logit": round(float(self.bias), 3),
            "total_logit": round(logit, 3),
            "attributions": attributions,
            "recommendations": recommendations,
        }

    def get_model_summary(self) -> dict[str, Any]:
        """Return model evaluation metrics and normalized global feature importances."""
        abs_weights = np.abs(self.weights)
        total = float(abs_weights.sum()) or 1.0
        importances = [
            {
                "key": FEATURE_SPECS[idx]["key"],
                "label": FEATURE_SPECS[idx]["label"],
                "weight": round(float(self.weights[idx]), 3),
                "importance_pct": round(float(abs_weights[idx] / total * 100.0), 1),
            }
            for idx in range(len(FEATURE_SPECS))
        ]
        importances.sort(key=lambda item: item["importance_pct"], reverse=True)
        return {
            "algorithm": "L2-Regularized Logistic Regression (NumPy)",
            "dataset_size": self.dataset_size,
            "metrics": self.metrics,
            "feature_importances": importances,
            "feature_specs": FEATURE_SPECS,
        }


def _build_recommendations(payload: dict[str, Any], risk_tier: str) -> list[str]:
    actions: list[str] = []
    if float(payload["sleep_hours"]) < 6.5:
        actions.append("Prioritize a +1.0 hr sleep buffer this week; sleep deficit is a primary burnout multiplier.")
    if float(payload["late_night_sessions"]) >= 3:
        actions.append("Enforce an 11 PM commit/work cutoff to reduce late-night cognitive fatigue.")
    if float(payload["weekly_hours"]) > 52:
        actions.append("Rebalance sprint scope or defer non-critical tasks to bring weekly load below 48 hrs.")
    if float(payload["meeting_hours"]) > 14:
        actions.append("Convert status syncs to async updates to reclaim deep-work blocks.")
    if float(payload["context_switches"]) >= 10:
        actions.append("Batch notifications and code reviews into two daily windows to cut context switching.")
    if float(payload["days_since_break"]) >= 12:
        actions.append("Schedule a full 24-hour disconnect day within the next 72 hours.")

    if not actions:
        if risk_tier == "Low":
            actions.append("Workload cadence is sustainable. Maintain current recovery habits and sprint boundaries.")
        else:
            actions.append("Monitor sprint velocity and protect existing focus blocks from ad-hoc meetings.")
    return actions[:4]


DEFAULT_COHORT: list[dict[str, Any]] = [
    {
        "id": "mem-1",
        "name": "Gurucharan V",
        "role": "ML & Backend Lead",
        "weekly_hours": 58.0,
        "late_night_sessions": 4.0,
        "meeting_hours": 14.0,
        "sleep_hours": 5.6,
        "context_switches": 12.0,
        "days_since_break": 16.0,
    },
    {
        "id": "mem-2",
        "name": "Dhruv Joshi R",
        "role": "Full-Stack Architect",
        "weekly_hours": 46.0,
        "late_night_sessions": 2.0,
        "meeting_hours": 11.0,
        "sleep_hours": 6.9,
        "context_switches": 8.0,
        "days_since_break": 7.0,
    },
    {
        "id": "mem-3",
        "name": "Gokul Karthik S",
        "role": "UI/UX & Analytics Engineer",
        "weekly_hours": 42.0,
        "late_night_sessions": 1.0,
        "meeting_hours": 9.0,
        "sleep_hours": 7.4,
        "context_switches": 5.0,
        "days_since_break": 4.0,
    },
    {
        "id": "mem-4",
        "name": "Ananya Iyer",
        "role": "DevOps & Cloud Engineer",
        "weekly_hours": 62.0,
        "late_night_sessions": 5.0,
        "meeting_hours": 16.5,
        "sleep_hours": 5.2,
        "context_switches": 14.0,
        "days_since_break": 21.0,
    },
    {
        "id": "mem-5",
        "name": "Rohan Kulkarni",
        "role": "QA & Automation Lead",
        "weekly_hours": 49.0,
        "late_night_sessions": 2.0,
        "meeting_hours": 13.0,
        "sleep_hours": 6.4,
        "context_switches": 9.0,
        "days_since_break": 10.0,
    },
    {
        "id": "mem-6",
        "name": "Meera Nair",
        "role": "Data Engineer",
        "weekly_hours": 39.0,
        "late_night_sessions": 0.0,
        "meeting_hours": 7.5,
        "sleep_hours": 7.8,
        "context_switches": 4.0,
        "days_since_break": 3.0,
    },
]
