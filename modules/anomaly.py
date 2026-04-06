from __future__ import annotations

from modules.anomaly_detection import AnomalyConfig, detect_spike_anomalies


def detect_anomaly(df):
    return detect_spike_anomalies(df, AnomalyConfig())
