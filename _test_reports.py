"""Focused test for reports module."""
import traceback
from modules.data_loader import load_dataset
from modules.utils import get_paths
from modules.reports import ReportSpec, build_pdf_report

try:
    df = load_dataset(get_paths().data_csv)
    spec = ReportSpec(
        report_type="state",
        title="Test Report",
        filters_used="None",
        role="Admin",
        session_id="test",
        ai_text="Test AI text.",
    )
    pdf = build_pdf_report(df, spec)
    print(f"SUCCESS: {len(pdf)} bytes")
except Exception:
    traceback.print_exc()
