from __future__ import annotations

import random
import time
from dataclasses import dataclass

import streamlit as st

from modules.audit_logger import AuditEvent, log_event
from modules.utils import get_paths


@dataclass
class OtpPolicy:
    otp_length: int = 6
    expiry_seconds: int = 180
    resend_cooldown_seconds: int = 30
    max_attempts: int = 3


def _otp_state() -> dict:
    return st.session_state.get("otp", {})


def _log(session_id: str | None, role: str | None, action: str, status: str, context: dict | None = None) -> None:
    if not session_id or not role:
        return
    log_event(get_paths().db_path, AuditEvent(session_id=session_id, role=role, action=action, status=status, context=context))


def send_otp(mobile: str, policy: OtpPolicy | None = None, session_id: str | None = None, role: str | None = None) -> str:
    policy = policy or OtpPolicy()
    digits = "".join(ch for ch in (mobile or "") if ch.isdigit())
    if len(digits) != 10:
        raise ValueError("Please enter a valid 10-digit mobile number.")

    state = _otp_state()
    now = time.time()
    last_sent_at = float(state.get("sent_at", 0))
    if last_sent_at and now - last_sent_at < policy.resend_cooldown_seconds:
        remaining = int(policy.resend_cooldown_seconds - (now - last_sent_at))
        raise ValueError(f"Please wait {remaining}s before requesting another OTP.")

    code = "".join(str(random.randint(0, 9)) for _ in range(policy.otp_length))
    st.session_state.otp = {
        "mobile": digits,
        "code": code,
        "sent_at": now,
        "expires_at": now + policy.expiry_seconds,
        "attempts": 0,
        "verified": False,
    }
    st.session_state.otp_verified = False

    _log(
        session_id,
        role,
        "otp_sent",
        "ok",
        {"mobile_suffix": digits[-2:], "expiry_seconds": policy.expiry_seconds},
    )
    return code


def verify_otp(otp_input: str, policy: OtpPolicy | None = None, session_id: str | None = None, role: str | None = None) -> bool:
    policy = policy or OtpPolicy()
    state = _otp_state()
    if not state:
        raise ValueError("Send OTP first.")

    now = time.time()
    if now > float(state.get("expires_at", 0)):
        st.session_state.otp_verified = False
        _log(session_id, role, "otp_verify", "expired", {"mobile_suffix": state.get("mobile", "")[-2:]})
        raise ValueError("OTP has expired. Please resend OTP.")

    attempts = int(state.get("attempts", 0))
    if attempts >= policy.max_attempts:
        raise ValueError("Maximum OTP attempts reached. Please resend OTP.")

    normalized = "".join(ch for ch in (otp_input or "") if ch.isdigit())
    if normalized == state.get("code"):
        st.session_state.otp["verified"] = True
        st.session_state.otp_verified = True
        _log(session_id, role, "otp_verify", "ok", {"attempts": attempts + 1})
        return True

    st.session_state.otp["attempts"] = attempts + 1
    st.session_state.otp_verified = False
    _log(session_id, role, "otp_verify", "invalid", {"attempts": attempts + 1})
    return False
