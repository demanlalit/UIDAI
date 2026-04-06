from __future__ import annotations

import os
from pathlib import Path

import streamlit as st

DISCLAIMER = (
    "This is an academic demo using anonymized or synthetic UIDAI-inspired data only. "
    "It does not connect to official UIDAI systems, does not verify real identities, "
    "and all OTP/validation flows are simulation-only."
)


class Paths:
    def __init__(self) -> None:
        self.base = Path(__file__).resolve().parent.parent
        self.data_csv = self.base / "data" / "anonymized_uidai_data.csv"
        self.db_path = self.base / "database" / "audit.db"
        self.css_path = self.base / "assets" / "styles.css"


def get_paths() -> Paths:
    return Paths()


def format_int(value: object) -> str:
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return "0"


def env_flag(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def load_css() -> None:
    paths = get_paths()
    css = ""
    if paths.css_path.exists():
        css = paths.css_path.read_text(encoding="utf-8")

    if not css.strip():
        css = ".hero{padding:20px;background:#111;border-radius:12px}"

    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
