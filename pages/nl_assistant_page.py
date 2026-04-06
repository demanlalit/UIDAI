from __future__ import annotations

import streamlit as st

from modules.audit_logger import AuditEvent, log_event
from modules.auth_state import get_ctx, init_session_state
from modules.charts import compare_series, top_bar, ts_total_activity
from modules.data_loader import load_dataset
from modules.filters import apply_filters, summarize_filters
from modules.nl_query import parse_query
from modules.utils import DISCLAIMER, get_paths, load_css


init_session_state()
load_css()
paths = get_paths()
ctx = get_ctx()

st.title("Natural Language Assistant")
st.caption("Ask questions like: “Show female enrolment in Rajasthan for the last 6 months”.")
st.warning(DISCLAIMER)

df = load_dataset(paths.data_csv)

examples = [
    "Show female enrolment in Rajasthan for the last 6 months",
    "Compare child enrolment between Jaipur and Jodhpur",
    "Which districts show a decline in update activity?",
    "Top 5 states with highest growth in the last 12 months",
]

with st.expander("Examples", expanded=True):
    cols = st.columns(2)
    for i, ex in enumerate(examples):
        if cols[i % 2].button(ex, key=f"ex_{i}"):
            st.session_state.setdefault("nl_chat", []).append({"role": "user", "content": ex})
            st.rerun()

if "nl_chat" not in st.session_state:
    st.session_state["nl_chat"] = []

for msg in st.session_state["nl_chat"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_q = st.chat_input("Type your analytics question…")
if user_q:
    st.session_state["nl_chat"].append({"role": "user", "content": user_q})
    st.rerun()

if st.session_state["nl_chat"] and st.session_state["nl_chat"][-1]["role"] == "user":
    q = st.session_state["nl_chat"][-1]["content"]
    parsed = parse_query(q, df)

    log_event(
        paths.db_path,
        AuditEvent(
            session_id=ctx.session_id,
            role=ctx.role,
            action="nl_query_execute",
            status="ok" if parsed.ok else "failed",
            context={"query": q[:200], "parsed": parsed.raw},
        ),
    )

    df_f = apply_filters(df, parsed.filters)

    with st.chat_message("assistant"):
        st.markdown(
            f"**Intent:** `{parsed.intent}`  \n"
            f"**Metric:** `{parsed.metric}`  \n"
            f"**Chart:** `{parsed.chart}`  \n"
            f"**Notes:** {parsed.explanation}"
        )
        st.caption(f"Filters used: {summarize_filters(parsed.filters)}")

        if df_f.empty:
            st.warning("No data matched the interpreted filters.")
        else:
            if parsed.chart == "bar":
                st.plotly_chart(top_bar(df_f, "district", parsed.metric, n=10, title="Top districts"), use_container_width=True)
            elif parsed.chart == "compare_line":
                # pick groups from filters, fall back to top items
                if parsed.filters.districts and len(parsed.filters.districts) >= 2:
                    st.plotly_chart(compare_series(df_f, "district", parsed.filters.districts[:4], metric=parsed.metric), use_container_width=True)
                elif parsed.filters.states and len(parsed.filters.states) >= 2:
                    st.plotly_chart(compare_series(df_f, "state", parsed.filters.states[:4], metric=parsed.metric), use_container_width=True)
                else:
                    st.plotly_chart(ts_total_activity(df_f), use_container_width=True)
            else:
                st.plotly_chart(ts_total_activity(df_f), use_container_width=True)

            st.dataframe(df_f.sort_values("date", ascending=False).head(300), use_container_width=True, height=280)

    st.session_state["nl_chat"].append({"role": "assistant", "content": "Query executed and results rendered above."})

