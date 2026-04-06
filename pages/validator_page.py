from __future__ import annotations

import streamlit as st

from modules.audit_logger import AuditEvent, log_event
from modules.auth_state import get_ctx, init_session_state
from modules.utils import DISCLAIMER, get_paths, load_css
from modules.validator import validate


init_session_state()
load_css()
paths = get_paths()
ctx = get_ctx()

st.title("Aadhaar / VID Validator (Simulation)")
st.caption("Format validation only. No UIDAI authentication.")
st.warning(DISCLAIMER)

kind = st.selectbox("Validation type", ["aadhaar", "masked", "vid"])
value = st.text_input("Input", placeholder="Enter Aadhaar/Masked Aadhaar/VID")

if st.button("Validate", type="primary"):
    res = validate(value, kind)
    log_event(
        paths.db_path,
        AuditEvent(
            session_id=ctx.session_id,
            role=ctx.role,
            action="validation_attempt",
            status="ok" if res.ok else "invalid",
            masked_actor=None,
            context={"kind": kind, "value_len": len(value or ""), "reason": res.reason},
        ),
    )

    if res.ok:
        st.success(f"✅ {res.kind}: {res.reason}")
    else:
        st.error(f"❌ {res.kind}: {res.reason}")

st.info(
    "This is a **format validation simulator** for academic/demo use. "
    "It does **not** perform official UIDAI authentication or identity verification."
)

