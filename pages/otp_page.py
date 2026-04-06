from __future__ import annotations

import streamlit as st

from modules.audit_logger import AuditEvent, log_event
from modules.auth_state import get_ctx, init_session_state
from modules.otp_module import OtpPolicy, send_otp, verify_otp
from modules.utils import DISCLAIMER, env_flag, get_paths, load_css


init_session_state()
load_css()
paths = get_paths()
ctx = get_ctx()

st.title("OTP Verification (Simulated)")
st.caption("Demo-safe secure access gate. No UIDAI OTP integration.")
st.warning(DISCLAIMER)

policy = OtpPolicy()

st.markdown("### Step 1: Send OTP")
mobile = st.text_input("Mobile number", placeholder="10-digit mobile number", max_chars=10)

col1, col2 = st.columns([1, 1])
otp_code = None
with col1:
    if st.button("Send OTP", type="primary"):
        try:
            otp_code = send_otp(mobile, policy=policy, session_id=ctx.session_id, role=ctx.role)
            st.success("OTP generated (simulated).")
        except Exception as e:
            st.error(str(e))
with col2:
    if st.button("Resend OTP"):
        try:
            otp_code = send_otp(mobile, policy=policy, session_id=ctx.session_id, role=ctx.role)
            st.success("OTP resent (simulated).")
        except Exception as e:
            st.error(str(e))

show_otp = env_flag("DEMO_SHOW_OTP_IN_UI", True)
if show_otp and st.session_state.get("otp", {}).get("code"):
    st.info(f"Demo OTP (shown only for academic demo): **{st.session_state['otp']['code']}**")

st.markdown("### Step 2: Verify OTP")
otp_input = st.text_input("Enter OTP", placeholder="6-digit OTP", max_chars=6)
if st.button("Verify OTP"):
    try:
        ok = verify_otp(otp_input, policy=policy, session_id=ctx.session_id, role=ctx.role)
        if ok:
            st.success("✅ OTP verified. Secure sections are unlocked for this session.")
        else:
            st.error("❌ Incorrect OTP.")
    except Exception as e:
        st.error(str(e))

st.markdown("---")
st.markdown("### Current session status")
st.write(f"- OTP verified: **{ctx.otp_verified}**")

