from __future__ import annotations

import streamlit as st

from modules.auth_state import ROLES, get_ctx, init_session_state, reset_secure_state, set_role
from modules.audit_logger import AuditEvent, log_event
from modules.data_loader import load_dataset
from modules.utils import DISCLAIMER, get_paths, load_css


st.set_page_config(
    page_title="UIDAI Smart Data Analyzer (Academic Demo)",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state()
load_css()

paths = get_paths()
df = load_dataset(paths.data_csv)
ctx = get_ctx()


with st.sidebar:
    st.markdown("### Role")
    role = st.selectbox("Select role", ROLES, index=ROLES.index(ctx.role))
    if role != ctx.role:
        set_role(role)
        reset_secure_state()
        log_event(paths.db_path, AuditEvent(session_id=ctx.session_id, role=role, action="role_change", status="ok"))
        st.rerun()

    st.markdown("---")
    st.markdown("### Secure access status")
    st.write(f"- OTP verified: **{ctx.otp_verified}**")
    st.write(f"- Consent accepted: **{ctx.consent_accepted}**")
    st.caption("Secure pages (Reports) require OTP + consent.")

    st.markdown("---")
    st.caption("Academic demo only. No UIDAI integration.")


st.markdown(
    """
<div class="hero">
  <div class="tag">Academic / Demo · Privacy-safe analytics · No official UIDAI integration</div>
  <h1>UIDAI Smart Data Analyzer</h1>
  <div class="sub">AI-powered demographic analytics on anonymized/synthetic enrolment-style datasets.</div>
</div>
""",
    unsafe_allow_html=True,
)

st.warning(DISCLAIMER)

col1, col2, col3 = st.columns([1.2, 1.2, 1.6], gap="large")

with col1:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("### What this project demonstrates")
    st.markdown(
        "- Modern Streamlit dashboard UX\n"
        "- Simulated OTP + consent gating\n"
        "- SQLite audit trail\n"
        "- Anomaly detection + trends\n"
        "- Optional AI/NLP query interface"
    )
    st.markdown("</div>", unsafe_allow_html=True)

with col2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("### Demo safety guarantees")
    st.markdown(
        "- No real Aadhaar personal data\n"
        "- No UIDAI authentication calls\n"
        "- OTP shown only for demo (optional)\n"
        "- Validator checks format only"
    )
    st.markdown("</div>", unsafe_allow_html=True)

with col3:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("### Quick stats")
    st.markdown(
        f"- Records: **{len(df):,}**\n"
        f"- States: **{df['state'].nunique():,}**\n"
        f"- Districts: **{df['district'].nunique():,}**\n"
        f"- Date range: **{df['date'].min().date()} → {df['date'].max().date()}**"
    )
    st.caption("This comes from `data/anonymized_uidai_data.csv` (synthetic by default).")
    st.markdown("</div>", unsafe_allow_html=True)


st.markdown("### Pages")
st.markdown(
    "Use the left sidebar to navigate:\n"
    "- Dashboard Overview\n"
    "- AI Search\n"
    "- Natural Language Assistant\n"
    "- Aadhaar / VID Validator\n"
    "- OTP Verification\n"
    "- Consent & Secure Access\n"
    "- Anomaly Detection\n"
    "- Reports (locked)\n"
    "- Audit Trail (Admin)"
)

