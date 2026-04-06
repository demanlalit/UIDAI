from __future__ import annotations

from dataclasses import dataclass
import pandas as pd


@dataclass
class ReportSpec:
    report_type: str
    title: str
    filters_used: str
    role: str
    session_id: str
    ai_text: str


def _safe_pdf_text(text: str) -> str:
    return str(text).encode("latin-1", errors="replace").decode("latin-1")


def build_pdf_report(df, spec: ReportSpec) -> bytes:
    from fpdf import FPDF

    total_activity = int(df["total_activity"].sum()) if "total_activity" in df.columns else len(df)
    total_enrollment = int(df["enrollment_count"].sum()) if "enrollment_count" in df.columns else 0
    total_updates = int(df["update_count"].sum()) if "update_count" in df.columns else 0

    date_range = "N/A"
    if not df.empty and "date" in df.columns:
        try:
            df["date"] = pd.to_datetime(df["date"], errors="coerce")
            date_range = f"{df['date'].min().date()} to {df['date'].max().date()}"
        except:
            pass

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()

    WIDTH = 180  # ✅ FIX (no 0 width)

    pdf.set_font("Arial", "B", 16)
    pdf.multi_cell(WIDTH, 10, _safe_pdf_text(spec.title))

    pdf.set_font("Arial", "", 10)
    pdf.multi_cell(WIDTH, 7, _safe_pdf_text(f"Report type: {spec.report_type}"))
    pdf.multi_cell(WIDTH, 7, _safe_pdf_text(f"Generated for role: {spec.role}"))
    pdf.multi_cell(WIDTH, 7, _safe_pdf_text(f"Session ID: {spec.session_id}"))
    pdf.multi_cell(WIDTH, 7, _safe_pdf_text(f"Filters used: {spec.filters_used}"))
    pdf.multi_cell(WIDTH, 7, _safe_pdf_text(f"Date range: {date_range}"))
    pdf.ln(3)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Summary", ln=True)

    pdf.set_font("Arial", "", 10)

    # ✅ FIX: break long text
    ai_text = _safe_pdf_text(spec.ai_text)
    ai_text = ai_text.replace("\n", " ")

    pdf.multi_cell(WIDTH, 7, ai_text)
    pdf.ln(2)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Metrics", ln=True)

    pdf.set_font("Arial", "", 10)
    pdf.multi_cell(WIDTH, 7, f"Rows in scope: {len(df):,}")
    pdf.multi_cell(WIDTH, 7, f"Total activity: {total_activity:,}")
    pdf.multi_cell(WIDTH, 7, f"Enrollments: {total_enrollment:,}")
    pdf.multi_cell(WIDTH, 7, f"Updates: {total_updates:,}")

    if not df.empty and "state" in df.columns and "total_activity" in df.columns:
        pdf.ln(2)
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 8, "Top States", ln=True)

        pdf.set_font("Arial", "", 10)
        top_states = (
            df.groupby("state")["total_activity"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
        )

        for state, value in top_states.items():
            line = f"{state}: {int(value):,}"
            pdf.multi_cell(WIDTH, 7, line)

    output = pdf.output(dest="S")

    if isinstance(output, bytes):
        return output
    elif isinstance(output, bytearray):
        return bytes(output)
    elif isinstance(output, str):
        return output.encode("latin-1", errors="replace")

    return bytes(output)


def generate_report(df):
    return build_pdf_report(
        df,
        ReportSpec(
            report_type="custom",
            title="UIDAI Smart Data Analyzer Report",
            filters_used="No structured filters",
            role="System",
            session_id="system",
            ai_text=f"Report generated on {len(df):,} rows.",
        ),
    )