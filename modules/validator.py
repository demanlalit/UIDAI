from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class ValidationResult:
    kind: str
    ok: bool
    reason: str


def _digits(value: str) -> str:
    return "".join(ch for ch in (value or "") if ch.isdigit())


def validate(value: str, kind: str) -> ValidationResult:
    normalized_kind = (kind or "aadhaar").lower()
    raw = (value or "").strip()
    digits = _digits(raw)

    if normalized_kind == "aadhaar":
        ok = bool(re.fullmatch(r"\d{12}", digits)) and len(set(digits)) > 1
        reason = "12-digit Aadhaar-like format looks valid." if ok else "Aadhaar must be 12 digits."
        return ValidationResult(kind="aadhaar", ok=ok, reason=reason)

    if normalized_kind == "masked":
        ok = bool(re.fullmatch(r"(?i)[x]{4}[\s-]?[x]{4}[\s-]?\d{4}", raw))
        reason = "Masked Aadhaar format looks valid." if ok else "Use a masked pattern like XXXX XXXX 1234."
        return ValidationResult(kind="masked", ok=ok, reason=reason)

    if normalized_kind == "vid":
        ok = bool(re.fullmatch(r"\d{16}", digits)) and len(set(digits)) > 1
        reason = "16-digit VID-like format looks valid." if ok else "VID must be 16 digits."
        return ValidationResult(kind="vid", ok=ok, reason=reason)

    return ValidationResult(kind=normalized_kind, ok=False, reason="Unsupported validation type.")


def validate_number(value: str) -> bool:
    return validate(value, "aadhaar").ok
