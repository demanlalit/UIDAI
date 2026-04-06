from __future__ import annotations

import pandas as pd


def load_dataset(path) -> pd.DataFrame:
    df = pd.read_csv(path)

    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["date"]).sort_values("date")

    for col in ["enrollment_count", "update_count", "total_activity"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    if "total_activity" not in df.columns:
        enrollments = df["enrollment_count"] if "enrollment_count" in df.columns else 0
        updates = df["update_count"] if "update_count" in df.columns else 0
        df["total_activity"] = enrollments + updates

    for col in [
        "state",
        "district",
        "gender",
        "age_group",
        "service_type",
        "update_type",
        "region_type",
        "population_group",
        "trend_label",
    ]:
        if col in df.columns:
            df[col] = df[col].fillna("Unknown").astype(str)

    return df.reset_index(drop=True)


def _sorted_unique(df: pd.DataFrame, column: str) -> list[str]:
    if column not in df.columns:
        return []
    values = [value for value in df[column].dropna().astype(str).unique().tolist() if value]
    return sorted(values)


def get_value_lists(df: pd.DataFrame) -> dict[str, list[str]]:
    return {
        "states": _sorted_unique(df, "state"),
        "districts": _sorted_unique(df, "district"),
        "genders": _sorted_unique(df, "gender"),
        "age_groups": _sorted_unique(df, "age_group"),
        "region_types": _sorted_unique(df, "region_type"),
        "service_types": _sorted_unique(df, "service_type"),
        "update_types": _sorted_unique(df, "update_type"),
        "population_groups": _sorted_unique(df, "population_group"),
    }
