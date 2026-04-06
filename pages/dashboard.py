from __future__ import annotations

import streamlit as st

from modules.auth_state import get_ctx, init_session_state
from modules.charts import compare_series, donut, kpis, top_bar, ts_total_activity
from modules.data_loader import load_dataset
from modules.filters import apply_filters
from modules.ui import sidebar_filters
from modules.utils import DISCLAIMER, format_int, get_paths, load_css


init_session_state()
load_css()
paths = get_paths()
ctx = get_ctx()

st.title("Dashboard Overview")
st.caption("Interactive analytics on anonymized/synthetic enrolment-style data. No UIDAI integration.")
st.info(DISCLAIMER)

df = load_dataset(paths.data_csv)
f = sidebar_filters(df)
df_f = apply_filters(df, f)

metrics = kpis(df_f)

st.markdown(
    f"""
<div class="kpi-row">
  <div class="card kpi"><div class="label">Records</div><div class="value">{format_int(metrics['records'])}</div><div class="hint">Filtered rows</div></div>
  <div class="card kpi"><div class="label">Enrolments</div><div class="value">{format_int(metrics['enrollments'])}</div><div class="hint">Sum(enrollment_count)</div></div>
  <div class="card kpi"><div class="label">Updates</div><div class="value">{format_int(metrics['updates'])}</div><div class="hint">Sum(update_count)</div></div>
  <div class="card kpi"><div class="label">Total activity</div><div class="value">{format_int(metrics['total_activity'])}</div><div class="hint">Enrolments + updates</div></div>
  <div class="card kpi"><div class="label">Coverage</div><div class="value">{format_int(metrics['districts'])}</div><div class="hint">Districts across {format_int(metrics['states'])} states</div></div>
</div>
""",
    unsafe_allow_html=True,
)

col1, col2 = st.columns([1.6, 1.0], gap="large")
with col1:
    st.subheader("Monthly trend")
    st.plotly_chart(ts_total_activity(df_f), use_container_width=True)

with col2:
    st.subheader("Gender distribution")
    st.plotly_chart(donut(df_f, "gender", "total_activity"), use_container_width=True)

col3, col4 = st.columns(2, gap="large")
with col3:
    st.subheader("Age group distribution")
    st.plotly_chart(donut(df_f, "age_group", "total_activity"), use_container_width=True)

with col4:
    st.subheader("Top states by activity")
    st.plotly_chart(top_bar(df_f, "state", "total_activity", n=10), use_container_width=True)

st.subheader("Compare mode")
st.caption("Pick 2–4 states or districts to compare month-by-month.")

mode = st.radio("Compare", ["States", "Districts"], horizontal=True)
if mode == "States":
    opts = sorted(df_f["state"].unique().tolist())
    pick = st.multiselect("Select states", opts, default=opts[:2])
    if len(pick) >= 2:
        st.plotly_chart(compare_series(df_f, "state", pick[:4]), use_container_width=True)
else:
    opts = sorted(df_f["district"].unique().tolist())
    pick = st.multiselect("Select districts", opts, default=opts[:2])
    if len(pick) >= 2:
        st.plotly_chart(compare_series(df_f, "district", pick[:4]), use_container_width=True)

if ctx.role == "Researcher":
    st.subheader("Raw data (Researcher view)")
    st.dataframe(df_f.sort_values("date", ascending=False).head(1500), use_container_width=True, height=420)

