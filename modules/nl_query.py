from __future__ import annotations

import re
from dataclasses import dataclass, field

import pandas as pd

from modules.filter import FilterSpec


@dataclass
class ParsedQuery:
    ok: bool
    intent: str
    metric: str
    chart: str
    filters: FilterSpec = field(default_factory=FilterSpec)
    explanation: str = ""
    raw: dict | None = None


def _find_mentions(query_lower: str, values: list[str]) -> list[str]:
    matches = []
    for value in values:
        if value.lower() in query_lower:
            matches.append(value)
    return matches


def parse_query(query: str, df: pd.DataFrame) -> ParsedQuery:
    query = (query or "").strip()
    query_lower = query.lower()

    metric = "total_activity"
    if "update" in query_lower:
        metric = "update_count"
    elif "enrol" in query_lower or "enroll" in query_lower:
        metric = "enrollment_count"

    intent = "trend"
    chart = "line"
    if any(word in query_lower for word in ["compare", "between", "versus", " vs "]):
        intent = "compare"
        chart = "compare_line"
    elif "top" in query_lower or "highest" in query_lower:
        intent = "ranking"
        chart = "bar"

    filters = FilterSpec()
    explanations: list[str] = []

    if "state" in df.columns:
        filters.states = _find_mentions(query_lower, sorted(df["state"].dropna().astype(str).unique().tolist()))
        if filters.states:
            explanations.append(f"matched states: {', '.join(filters.states)}")

    if "district" in df.columns:
        filters.districts = _find_mentions(query_lower, sorted(df["district"].dropna().astype(str).unique().tolist()))
        if filters.districts:
            explanations.append(f"matched districts: {', '.join(filters.districts)}")

    if "female" in query_lower:
        filters.genders = ["Female"]
        explanations.append("matched gender: Female")
    elif "male" in query_lower:
        filters.genders = ["Male"]
        explanations.append("matched gender: Male")

    if "urban" in query_lower:
        filters.region_types = ["Urban"]
        explanations.append("matched region: Urban")
    elif "rural" in query_lower:
        filters.region_types = ["Rural"]
        explanations.append("matched region: Rural")

    if "student" in query_lower:
        filters.population_groups = ["Student"]
        explanations.append("matched population group: Student")
    elif "senior" in query_lower:
        filters.population_groups = ["Senior Citizen"]
        explanations.append("matched population group: Senior Citizen")
    elif "general" in query_lower:
        filters.population_groups = ["General"]
        explanations.append("matched population group: General")

    if "child" in query_lower:
        filters.age_groups = ["0-5", "5-17"]
        explanations.append("matched age groups: 0-5, 5-17")
    elif "adult" in query_lower or "18+" in query_lower:
        filters.age_groups = ["18+"]
        explanations.append("matched age group: 18+")

    month_match = re.search(r"last\s+(\d+)\s+months?", query_lower)
    if month_match and "date" in df.columns and not df.empty:
        months = int(month_match.group(1))
        date_end = pd.Timestamp(df["date"].max()).normalize()
        filters.date_end = date_end
        filters.date_start = date_end - pd.DateOffset(months=months)
        explanations.append(f"matched time window: last {months} months")

    explanation = "; ".join(explanations) if explanations else "Using rule-based parsing with default trend view."
    raw = {
        "query": query,
        "states": filters.states,
        "districts": filters.districts,
        "metric": metric,
        "chart": chart,
    }

    return ParsedQuery(
        ok=True,
        intent=intent,
        metric=metric,
        chart=chart,
        filters=filters,
        explanation=explanation,
        raw=raw,
    )
