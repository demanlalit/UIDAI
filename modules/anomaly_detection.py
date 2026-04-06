from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class AnomalyConfig:
    method: str = "zscore"
    group_col: str = "district"
    metric: str = "total_activity"
    z_threshold: float = 2.0
    iqr_multiplier: float = 1.5
    contamination: float = 0.08


def _prepare(df: pd.DataFrame, cfg: AnomalyConfig) -> pd.DataFrame:
    if df.empty or cfg.group_col not in df.columns or cfg.metric not in df.columns:
        return pd.DataFrame(columns=["group", "value", "score", "direction", "spike_abs", "method"])
    grouped = df.groupby(cfg.group_col, as_index=False)[cfg.metric].sum()
    grouped = grouped.rename(columns={cfg.group_col: "group", cfg.metric: "value"})
    return grouped


def _zscore(grouped: pd.DataFrame, cfg: AnomalyConfig) -> pd.DataFrame:
    std = grouped["value"].std(ddof=0)
    if std == 0 or pd.isna(std):
        return grouped.iloc[0:0]

    mean = grouped["value"].mean()
    result = grouped.copy()
    result["score"] = (result["value"] - mean) / std
    result = result[result["score"].abs() >= cfg.z_threshold]
    return result


def _iqr(grouped: pd.DataFrame, cfg: AnomalyConfig) -> pd.DataFrame:
    q1 = grouped["value"].quantile(0.25)
    q3 = grouped["value"].quantile(0.75)
    iqr = q3 - q1
    if iqr == 0 or pd.isna(iqr):
        return grouped.iloc[0:0]

    lower = q1 - cfg.iqr_multiplier * iqr
    upper = q3 + cfg.iqr_multiplier * iqr
    result = grouped[(grouped["value"] < lower) | (grouped["value"] > upper)].copy()
    result["score"] = result["value"].apply(
        lambda value: (value - upper) if value > upper else (lower - value)
    )
    return result


def _iforest(grouped: pd.DataFrame, cfg: AnomalyConfig) -> pd.DataFrame:
    try:
        from sklearn.ensemble import IsolationForest
    except Exception:
        return _zscore(grouped, cfg)

    model = IsolationForest(contamination=cfg.contamination, random_state=42)
    values = grouped[["value"]]
    predictions = model.fit_predict(values)
    scores = -model.decision_function(values)
    result = grouped[predictions == -1].copy()
    result["score"] = scores[predictions == -1]
    return result


def detect_spike_anomalies(df: pd.DataFrame, cfg: AnomalyConfig) -> pd.DataFrame:
    grouped = _prepare(df, cfg)
    if grouped.empty:
        return grouped

    method = cfg.method.lower()
    if method == "iqr":
        result = _iqr(grouped, cfg)
    elif method == "iforest":
        result = _iforest(grouped, cfg)
    else:
        result = _zscore(grouped, cfg)

    if result.empty:
        return pd.DataFrame(columns=["group", "value", "score", "direction", "spike_abs", "method"])

    result["direction"] = result["score"].apply(lambda value: "spike" if value >= 0 else "drop")
    result["spike_abs"] = result["score"].abs()
    result["method"] = method
    return result.sort_values("spike_abs", ascending=False).reset_index(drop=True)
