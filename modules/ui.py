from __future__ import annotations

import pandas as pd
import streamlit as st

from modules.filter import FilterSpec


def _options(df, column: str) -> list[str]:
    if column not in df.columns:
        return []
    return sorted(df[column].dropna().astype(str).unique().tolist())


def sidebar_filters(df) -> FilterSpec:
    with st.sidebar:
        st.markdown("### Filters")

        states = st.multiselect("States", _options(df, "state"))
        districts = st.multiselect("Districts", _options(df, "district"))
        genders = st.multiselect("Gender", _options(df, "gender"))
        age_groups = st.multiselect("Age group", _options(df, "age_group"))
        region_types = st.multiselect("Region type", _options(df, "region_type"))
        service_types = st.multiselect("Service type", _options(df, "service_type"))
        update_types = st.multiselect("Update type", _options(df, "update_type"))
        population_groups = st.multiselect("Population group", _options(df, "population_group"))

        date_start = None
        date_end = None
        if "date" in df.columns and not df["date"].dropna().empty:
            min_date = pd.Timestamp(df["date"].min()).date()
            max_date = pd.Timestamp(df["date"].max()).date()
            picked = st.date_input(
                "Date range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
            )
            if isinstance(picked, (tuple, list)) and len(picked) == 2:
                date_start, date_end = picked

    return FilterSpec(
        states=states,
        districts=districts,
        genders=genders,
        age_groups=age_groups,
        region_types=region_types,
        service_types=service_types,
        update_types=update_types,
        population_groups=population_groups,
        date_start=pd.Timestamp(date_start) if date_start else None,
        date_end=pd.Timestamp(date_end) if date_end else None,
    )
