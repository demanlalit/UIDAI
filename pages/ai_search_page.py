from __future__ import annotations

import streamlit as st

from modules.ai_search import summarize_results
from modules.audit_logger import AuditEvent, log_event
from modules.auth_state import get_ctx, init_session_state
from modules.charts import top_bar, ts_total_activity
from modules.data_loader import get_value_lists, load_dataset
from modules.filters import FilterSpec, apply_filters, smart_search, suggest_matches, summarize_filters
from modules.ui import sidebar_filters
from modules.utils import DISCLAIMER, get_paths, load_css


init_session_state()
load_css()
paths = get_paths()
ctx = get_ctx()

st.title("AI Search")
st.caption("Filter + smart search on anonymized/synthetic data. AI summary is optional.")
st.warning(DISCLAIMER)

df = load_dataset(paths.data_csv)
f = sidebar_filters(df)
df_f = apply_filters(df, f)

st.subheader("Smart search (typo-tolerant suggestions)")
vals = get_value_lists(df)
q = st.text_input("Search (state/district/region/service)", placeholder="e.g., Rajastan, Jaipur, rural, update")

if q:
    sugg_state = suggest_matches(q, vals["states"])
    sugg_dist = suggest_matches(q, vals["districts"])
    if sugg_state or sugg_dist:
        st.caption(f"Suggestions — State: {sugg_state[:3]} · District: {sugg_dist[:3]}")

df_s = smart_search(df_f, text=q, columns=["state", "district", "region_type", "service_type", "update_type", "population_group"])

st.markdown("### Results")
st.write(f"Rows shown: **{len(df_s):,}** (table is capped for performance)")
st.dataframe(df_s.sort_values("date", ascending=False).head(500), use_container_width=True, height=380)

col1, col2 = st.columns([1.3, 1.0], gap="large")
with col1:
    st.subheader("Trend for current results")
    st.plotly_chart(ts_total_activity(df_s), use_container_width=True)
with col2:
    st.subheader("Top districts (activity)")
    st.plotly_chart(top_bar(df_s, "district", "total_activity", n=12), use_container_width=True)

st.subheader("AI summary (optional)")
filters_used = summarize_filters(f)
if st.button("Generate summary", type="primary"):
    log_event(
        paths.db_path,
        AuditEvent(
            session_id=ctx.session_id,
            role=ctx.role,
            action="ai_search_summary",
            status="start",
            context={"query": q[:120], "filters": filters_used},
        ),
    )
    summary = summarize_results(df_s, filters_used=filters_used)
    log_event(
        paths.db_path,
        AuditEvent(
            session_id=ctx.session_id,
            role=ctx.role,
            action="ai_search_summary",
            status="ok" if summary.ok else "fallback",
            context={"provider": summary.provider},
        ),
    )
    st.markdown(summary.text)

