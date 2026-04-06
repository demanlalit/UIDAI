from __future__ import annotations

import pandas as pd
import plotly.express as px


def _empty_line(title: str | None = None):
    return px.line(pd.DataFrame({"x": [], "y": []}), x="x", y="y", title=title)


def _empty_bar(title: str | None = None):
    return px.bar(pd.DataFrame({"x": [], "y": []}), x="x", y="y", title=title)


def kpis(df) -> dict[str, int]:
    if df.empty:
        return {
            "records": 0,
            "enrollments": 0,
            "updates": 0,
            "total_activity": 0,
            "states": 0,
            "districts": 0,
        }

    return {
        "records": int(len(df)),
        "enrollments": int(df["enrollment_count"].sum()) if "enrollment_count" in df.columns else 0,
        "updates": int(df["update_count"].sum()) if "update_count" in df.columns else 0,
        "total_activity": int(df["total_activity"].sum()) if "total_activity" in df.columns else 0,
        "states": int(df["state"].nunique()) if "state" in df.columns else 0,
        "districts": int(df["district"].nunique()) if "district" in df.columns else 0,
    }


def ts_total_activity(df, metric: str = "total_activity", title: str | None = None):
    if df.empty or "date" not in df.columns or metric not in df.columns:
        return _empty_line(title)

    data = df.groupby("date", as_index=False)[metric].sum()
    return px.line(data, x="date", y=metric, markers=True, title=title)


def donut(df, group_col: str, metric: str = "total_activity", title: str | None = None):
    if df.empty or group_col not in df.columns or metric not in df.columns:
        return px.pie(pd.DataFrame({"label": [], "value": []}), names="label", values="value", hole=0.55, title=title)

    data = df.groupby(group_col, as_index=False)[metric].sum()
    return px.pie(data, names=group_col, values=metric, hole=0.55, title=title)


def top_bar(df, group_col: str, metric: str, n: int = 10, title: str | None = None):
    if df.empty or group_col not in df.columns or metric not in df.columns:
        return _empty_bar(title)

    data = (
        df.groupby(group_col, as_index=False)[metric]
        .sum()
        .sort_values(metric, ascending=False)
        .head(n)
    )
    return px.bar(data, x=group_col, y=metric, title=title)


def compare_series(df, group_col: str, picks: list[str], metric: str = "total_activity", title: str | None = None):
    if df.empty or "date" not in df.columns or group_col not in df.columns or metric not in df.columns:
        return _empty_line(title)

    chosen = [value for value in picks if value in set(df[group_col].astype(str))]
    if not chosen:
        return _empty_line(title)

    data = (
        df[df[group_col].isin(chosen)]
        .groupby(["date", group_col], as_index=False)[metric]
        .sum()
    )
    return px.line(data, x="date", y=metric, color=group_col, markers=True, title=title)
