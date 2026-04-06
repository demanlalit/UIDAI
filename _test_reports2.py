"""Focused test for reports module - writes output to file."""
import traceback, io
from modules.data_loader import load_dataset
from modules.utils import get_paths
from modules.reports import ReportSpec, build_pdf_report

output_lines = []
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
    output_lines.append(f"SUCCESS: {len(pdf)} bytes")
except Exception:
    buf = io.StringIO()
    traceback.print_exc(file=buf)
    output_lines.append(buf.getvalue())

with open("_test_reports_result.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(output_lines))
print("Done - check _test_reports_result.txt")
