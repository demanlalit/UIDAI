from __future__ import annotations

import streamlit as st

from modules.auth_state import get_ctx, init_session_state
from modules.consent import accept_consent, consent_copy
from modules.utils import get_paths, load_css


init_session_state()
load_css()
paths = get_paths()
ctx = get_ctx()

st.title("Consent & Secure Access")
st.caption("Required before report generation / downloads (academic demo gating).")

st.markdown(consent_copy())

st.markdown("### Unlock consent")
ack = st.text_input("Type “I AGREE” to acknowledge (demo-safe)", value="")
checked = st.checkbox("I understand this is anonymized/synthetic data and OTP/validation are simulated.")

can_accept = checked and ack.strip().upper() == "I AGREE"

if st.button("Accept consent", type="primary", disabled=not can_accept):
    accept_consent(session_id=ctx.session_id, role=ctx.role, ack_text=ack)
    st.success("Consent accepted for this session.")

st.markdown("---")
st.markdown("### Status")
st.write(f"- OTP verified: **{ctx.otp_verified}**")
st.write(f"- Consent accepted: **{ctx.consent_accepted}**")
if not ctx.otp_verified:
    st.info("Next: verify OTP in the OTP page to unlock Reports.")

