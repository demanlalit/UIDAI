from __future__ import annotations

import uuid

import streamlit as st

ROLES = ["Analyst", "Policy Reviewer", "Researcher", "Admin"]
_LEGACY_ROLE_MAP = {"Reviewer": "Policy Reviewer"}


def init_session_state() -> None:
    if "role" not in st.session_state:
        st.session_state.role = ROLES[0]
    elif st.session_state.role in _LEGACY_ROLE_MAP:
        st.session_state.role = _LEGACY_ROLE_MAP[st.session_state.role]

    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())

    if "otp_verified" not in st.session_state:
        st.session_state.otp_verified = False

    if "consent_accepted" not in st.session_state:
        st.session_state.consent_accepted = False

    if "otp" not in st.session_state:
        st.session_state.otp = {}


def get_ctx():
    return st.session_state


def reset_secure_state() -> None:
    st.session_state.otp_verified = False
    st.session_state.consent_accepted = False
    st.session_state.otp = {}


def set_role(role: str) -> None:
    st.session_state.role = _LEGACY_ROLE_MAP.get(role, role)
