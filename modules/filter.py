from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from difflib import get_close_matches

import pandas as pd


@dataclass
class FilterSpec:
    states: list[str] = field(default_factory=list)
    districts: list[str] = field(default_factory=list)
    genders: list[str] = field(default_factory=list)
    age_groups: list[str] = field(default_factory=list)
    region_types: list[str] = field(default_factory=list)
    service_types: list[str] = field(default_factory=list)
    update_types: list[str] = field(default_factory=list)
    population_groups: list[str] = field(default_factory=list)
    trend_labels: list[str] = field(default_factory=list)
    date_start: pd.Timestamp | None = None
    date_end: pd.Timestamp | None = None


def _coerce_filter_spec(filters) -> FilterSpec:
    if isinstance(filters, FilterSpec):
        return filters
    if isinstance(filters, dict):
        data = {key: value for key, value in filters.items() if key in FilterSpec.__dataclass_fields__}
        return FilterSpec(**data)
    return FilterSpec()


def _apply_list_filter(df: pd.DataFrame, column: str, values: list[str]) -> pd.DataFrame:
    if not values or column not in df.columns:
        return df
    return df[df[column].isin(values)]


def apply_filters(df: pd.DataFrame, filters) -> pd.DataFrame:
    spec = _coerce_filter_spec(filters)
    result = df.copy()

    result = _apply_list_filter(result, "state", spec.states)
    result = _apply_list_filter(result, "district", spec.districts)
    result = _apply_list_filter(result, "gender", spec.genders)
    result = _apply_list_filter(result, "age_group", spec.age_groups)
    result = _apply_list_filter(result, "region_type", spec.region_types)
    result = _apply_list_filter(result, "service_type", spec.service_types)
    result = _apply_list_filter(result, "update_type", spec.update_types)
    result = _apply_list_filter(result, "population_group", spec.population_groups)
    result = _apply_list_filter(result, "trend_label", spec.trend_labels)

    if spec.date_start is not None and "date" in result.columns:
        result = result[result["date"] >= pd.Timestamp(spec.date_start)]
    if spec.date_end is not None and "date" in result.columns:
        result = result[result["date"] <= pd.Timestamp(spec.date_end)]

    return result.reset_index(drop=True)


def smart_search(df: pd.DataFrame, text: str = "", columns: list[str] | None = None) -> pd.DataFrame:
    if not text or df.empty:
        return df

    search_columns = columns or [col for col in df.columns if df[col].dtype == "object"]
    tokens = [token for token in re.split(r"\s+", text.lower().strip()) if token]
    if not tokens:
        return df

    mask = pd.Series(False, index=df.index)
    for column in search_columns:
        if column not in df.columns:
            continue
        text_values = df[column].astype(str).str.lower()
        col_mask = pd.Series(False, index=df.index)
        for token in tokens:
            col_mask = col_mask | text_values.str.contains(re.escape(token), na=False)
        mask = mask | col_mask

    return df[mask].reset_index(drop=True)


def suggest_matches(query: str, values: list[str], limit: int = 5) -> list[str]:
    if not query:
        return []

    lowered = query.lower().strip()
    exact_substrings = [value for value in values if lowered in value.lower()]
    fuzzy = get_close_matches(query, values, n=limit, cutoff=0.55)

    merged: list[str] = []
    for value in exact_substrings + fuzzy:
        if value not in merged:
            merged.append(value)
    return merged[:limit]


def summarize_filters(filters) -> str:
    spec = _coerce_filter_spec(filters)
    active_parts: list[str] = []

    for key, value in asdict(spec).items():
        if not value:
            continue
        if isinstance(value, list):
            active_parts.append(f"{key}={', '.join(value)}")
        else:
            active_parts.append(f"{key}={pd.Timestamp(value).date()}")

    return "; ".join(active_parts) if active_parts else "No structured filters"
