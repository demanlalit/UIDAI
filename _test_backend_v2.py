"""Backend test script — tests all modules one by one. Writes results to file."""
from __future__ import annotations
import traceback, sys, io

PASS = []
FAIL = []
output = []

def log(msg):
    output.append(msg)

def section(name):
    log(f"\n{'='*60}")
    log(f"  TEST: {name}")
    log(f"{'='*60}")

def ok(name):
    log(f"  [PASS] {name}")
    PASS.append(name)

def fail(name, err):
    log(f"  [FAIL] {name}")
    buf = io.StringIO()
    traceback.print_exc(file=buf)
    log(buf.getvalue())
    FAIL.append((name, str(err)))

# ----------------------------------------------------------------
section("modules/utils.py")
try:
    from modules.utils import get_paths, format_int, env_flag, DISCLAIMER
    paths = get_paths()
    assert paths.data_csv.exists()
    assert paths.css_path.exists()
    assert format_int(12345) == "12,345"
    assert format_int("bad") == "0"
    assert env_flag("NONEXISTENT_FLAG", False) is False
    ok("utils")
except Exception as e:
    fail("utils", e)

# ----------------------------------------------------------------
section("modules/validator.py")
try:
    from modules.validator import validate, validate_number
    assert validate("123456789012", "aadhaar").ok is True
    assert validate("12345", "aadhaar").ok is False
    assert validate("1234567890123456", "vid").ok is True
    assert validate("XXXX XXXX 1234", "masked").ok is True
    assert validate("test", "unknown_type").ok is False
    assert validate_number("123456789012") is True
    assert validate_number("123") is False
    ok("validator")
except Exception as e:
    fail("validator", e)

# ----------------------------------------------------------------
section("modules/audit_logger.py")
try:
    from modules.audit_logger import AuditEvent, log_event, read_audit_logs
    import os
    from pathlib import Path
    tmp_db = Path(os.path.join(os.path.dirname(__file__), "_test_audit.db"))
    ev = AuditEvent(session_id="test-sess", role="Admin", action="test_action", status="ok", context={"key": "val"})
    log_event(tmp_db, ev)
    df = read_audit_logs(tmp_db)
    assert len(df) >= 1
    assert "test_action" in df["action"].values
    tmp_db.unlink(missing_ok=True)
    ok("audit_logger")
except Exception as e:
    fail("audit_logger", e)

# ----------------------------------------------------------------
section("modules/data_loader.py")
try:
    from modules.data_loader import load_dataset, get_value_lists
    df = load_dataset(paths.data_csv)
    assert len(df) > 0
    required_cols = ["date", "state", "district", "gender", "age_group", "enrollment_count",
                     "update_count", "total_activity", "service_type", "region_type"]
    for col in required_cols:
        assert col in df.columns, f"Missing column: {col}"
    vals = get_value_lists(df)
    assert len(vals["states"]) > 0
    log(f"  Dataset: {len(df):,} rows, {len(df.columns)} cols, states={vals['states']}")
    ok("data_loader")
except Exception as e:
    fail("data_loader", e)

# ----------------------------------------------------------------
section("modules/filter.py")
try:
    from modules.filter import FilterSpec, apply_filters, smart_search, suggest_matches, summarize_filters
    spec = FilterSpec(states=["Rajasthan"])
    filtered = apply_filters(df, spec)
    assert len(filtered) > 0
    assert set(filtered["state"].unique()) == {"Rajasthan"}
    filtered2 = apply_filters(df, {"states": ["Maharashtra"]})
    assert set(filtered2["state"].unique()) == {"Maharashtra"}
    filtered3 = apply_filters(df, FilterSpec())
    assert len(filtered3) == len(df)
    results = smart_search(df, "Jaipur")
    assert len(results) > 0
    sugg = suggest_matches("Rajasthaan", vals["states"])
    log(f"  Suggestions for 'Rajasthaan': {sugg}")
    summary = summarize_filters(spec)
    assert "Rajasthan" in summary
    ok("filter")
except Exception as e:
    fail("filter", e)

# ----------------------------------------------------------------
section("modules/ai_search.py")
try:
    from modules.ai_search import summarize_results, SummaryResult
    result = summarize_results(df, filters_used="test")
    assert isinstance(result, SummaryResult)
    assert result.ok is True
    assert result.provider == "demo"
    assert len(result.text) > 0
    ok("ai_search")
except Exception as e:
    fail("ai_search", e)

# ----------------------------------------------------------------
section("modules/anomaly_detection.py")
try:
    from modules.anomaly_detection import AnomalyConfig, detect_spike_anomalies
    anom_z = detect_spike_anomalies(df, AnomalyConfig(method="zscore"))
    log(f"  Z-score: {len(anom_z)} anomalies")
    anom_iqr = detect_spike_anomalies(df, AnomalyConfig(method="iqr"))
    log(f"  IQR: {len(anom_iqr)} anomalies")
    anom_if = detect_spike_anomalies(df, AnomalyConfig(method="iforest"))
    log(f"  IsolationForest: {len(anom_if)} anomalies")
    ok("anomaly_detection")
except Exception as e:
    fail("anomaly_detection", e)

# ----------------------------------------------------------------
section("modules/anomaly.py")
try:
    from modules.anomaly import detect_anomaly
    result = detect_anomaly(df)
    log(f"  detect_anomaly: {len(result)} rows")
    ok("anomaly")
except Exception as e:
    fail("anomaly", e)

# ----------------------------------------------------------------
section("modules/charts.py")
try:
    from modules.charts import kpis, ts_total_activity, donut, top_bar, compare_series
    k = kpis(df)
    assert k["records"] > 0
    fig1 = ts_total_activity(df)
    fig2 = donut(df, "gender")
    fig3 = top_bar(df, "state", "total_activity")
    fig4 = compare_series(df, "state", ["Rajasthan", "Maharashtra"])
    k_empty = kpis(df.iloc[0:0])
    assert k_empty["records"] == 0
    ok("charts")
except Exception as e:
    fail("charts", e)

# ----------------------------------------------------------------
section("modules/nl_query.py")
try:
    from modules.nl_query import parse_query
    q1 = parse_query("Show female enrolment in Rajasthan for the last 6 months", df)
    assert q1.ok is True
    assert q1.metric == "enrollment_count"
    assert "Female" in q1.filters.genders
    q2 = parse_query("Compare child enrolment between Jaipur and Jodhpur", df)
    assert q2.intent == "compare"
    q3 = parse_query("Top 5 states with highest updates", df)
    assert q3.intent == "ranking"
    assert q3.metric == "update_count"
    ok("nl_query")
except Exception as e:
    fail("nl_query", e)

# ----------------------------------------------------------------
section("modules/reports.py")
try:
    from modules.reports import ReportSpec, build_pdf_report, generate_report
    spec = ReportSpec(report_type="state", title="Test Report", filters_used="None",
                      role="Admin", session_id="test-session", ai_text="Test AI summary text.")
    pdf_bytes = build_pdf_report(df, spec)
    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 100
    assert pdf_bytes[:5] == b"%PDF-"
    log(f"  build_pdf_report: {len(pdf_bytes):,} bytes")
    pdf2 = generate_report(df)
    assert isinstance(pdf2, bytes) and len(pdf2) > 100
    log(f"  generate_report: {len(pdf2):,} bytes")
    ok("reports")
except Exception as e:
    fail("reports", e)

# ----------------------------------------------------------------
section("modules/consent.py")
try:
    from modules.consent import consent_copy
    text = consent_copy()
    assert len(text) > 20
    ok("consent")
except Exception as e:
    fail("consent", e)

# ----------------------------------------------------------------
section("data/synthetic_data_generator.py")
try:
    from data.synthetic_data_generator import SyntheticConfig, generate_synthetic_uidai_dataset
    from datetime import date
    small_cfg = SyntheticConfig(start_date=date(2024, 1, 1), end_date=date(2024, 1, 3), rows_per_day=5)
    df_gen = generate_synthetic_uidai_dataset(small_cfg)
    assert len(df_gen) > 0
    log(f"  Generated {len(df_gen)} rows for 3-day test window")
    ok("synthetic_data_generator")
except Exception as e:
    fail("synthetic_data_generator", e)

# ================================================================
log(f"\n{'='*60}")
log("  FINAL SUMMARY")
log(f"{'='*60}")
log(f"  PASSED: {len(PASS)}/{len(PASS)+len(FAIL)}")
for p in PASS:
    log(f"    [OK] {p}")
if FAIL:
    log(f"\n  FAILED: {len(FAIL)}/{len(PASS)+len(FAIL)}")
    for name, err in FAIL:
        log(f"    [!!] {name}: {err}")

with open("_test_results_final.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(output))

print(f"Done. {len(PASS)} passed, {len(FAIL)} failed. See _test_results_final.txt")
sys.exit(1 if FAIL else 0)
