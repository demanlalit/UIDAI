from __future__ import annotations

import streamlit as st

from modules.audit_logger import read_audit_logs
from modules.auth_state import get_ctx, init_session_state
from modules.utils import get_paths, load_css


init_session_state()
load_css()
paths = get_paths()
ctx = get_ctx()

st.title("Audit Trail")
st.caption("SQLite-backed audit logs for sensitive actions (OTP, consent, reports, queries).")

if ctx.role != "Admin":
    st.warning("Audit Trail is intended for the Admin role. Switch role on the Home page sidebar.")

with st.sidebar:
    st.markdown("### Audit filters")
    actions = st.multiselect(
        "Action type",
        [
            "otp_sent",
            "otp_verify",
            "consent_accept",
            "report_generate",
            "validation_attempt",
            "nl_query_execute",
            "anomaly_run",
            "ai_search_summary",
            "role_change",
        ],
    )
    limit = st.slider("Max rows", 100, 5000, 2000, step=100)

df = read_audit_logs(paths.db_path, actions=actions or None, limit=limit)

st.subheader("Recent events")
st.dataframe(df, use_container_width=True, height=520)

st.download_button(
    "Export logs as CSV",
    data=df.to_csv(index=False).encode("utf-8"),
    file_name="audit_logs.csv",
    mime="text/csv",
)

