from __future__ import annotations

import streamlit as st

from modules.audit_logger import AuditEvent, log_event
from modules.utils import get_paths


def consent_copy() -> str:
    return (
        "By continuing, you confirm that this session is using anonymized or synthetic data only, "
        "that OTP and Aadhaar validation in this project are simulated for academic purposes, "
        "and that any exported report will be used only as a demo artifact."
    )


def accept_consent(session_id: str, role: str, ack_text: str) -> None:
    if ack_text.strip().upper() != "I AGREE":
        raise ValueError("Type I AGREE to accept consent.")

    st.session_state.consent_accepted = True
    log_event(
        get_paths().db_path,
        AuditEvent(
            session_id=session_id,
            role=role,
            action="consent_accept",
            status="ok",
            context={"acknowledged": True},
        ),
    )


def check_consent() -> bool:
    return bool(st.session_state.get("consent_accepted", False))
