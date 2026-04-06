"""Backend test script — tests all modules one by one."""
from __future__ import annotations
import traceback, sys

PASS = []
FAIL = []

def section(name):
    print(f"\n{'='*60}")
    print(f"  TEST: {name}")
    print(f"{'='*60}")

def ok(name):
    print(f"  [PASS] {name}")
    PASS.append(name)

def fail(name, err):
    print(f"  [FAIL] {name}")
    traceback.print_exc()
    FAIL.append((name, str(err)))

# ----------------------------------------------------------------
# 1. utils
# ----------------------------------------------------------------
section("modules/utils.py")
try:
    from modules.utils import get_paths, format_int, env_flag, load_css, DISCLAIMER
    paths = get_paths()
    assert paths.data_csv.exists(), f"data CSV not found: {paths.data_csv}"
    assert paths.css_path.exists(), f"CSS not found: {paths.css_path}"
    assert format_int(12345) == "12,345"
    assert format_int("bad") == "0"
    assert env_flag("NONEXISTENT_FLAG", False) is False
    ok("utils")
except Exception as e:
    fail("utils", e)

# ----------------------------------------------------------------
# 2. validator
# ----------------------------------------------------------------
section("modules/validator.py")
try:
    from modules.validator import validate, validate_number
    r = validate("123456789012", "aadhaar")
    assert r.ok is True, f"Expected ok=True, got {r}"
    r2 = validate("12345", "aadhaar")
    assert r2.ok is False
    r3 = validate("1234567890123456", "vid")
    assert r3.ok is True
    r4 = validate("XXXX XXXX 1234", "masked")
    assert r4.ok is True
    r5 = validate("test", "unknown_type")
    assert r5.ok is False
    assert validate_number("123456789012") is True
    assert validate_number("123") is False
    ok("validator")
except Exception as e:
    fail("validator", e)

# ----------------------------------------------------------------
# 3. audit_logger
# ----------------------------------------------------------------
section("modules/audit_logger.py")
try:
    from modules.audit_logger import AuditEvent, log_event, read_audit_logs
    import tempfile, os
    from pathlib import Path
    tmp_db = Path(os.path.join(os.path.dirname(__file__), "_test_audit.db"))
    ev = AuditEvent(session_id="test-sess", role="Admin", action="test_action", status="ok", context={"key": "val"})
    log_event(tmp_db, ev)
    df = read_audit_logs(tmp_db)
    assert len(df) >= 1, f"Expected >=1 rows, got {len(df)}"
    assert "test_action" in df["action"].values
    # clean up
    tmp_db.unlink(missing_ok=True)
    ok("audit_logger")
except Exception as e:
    fail("audit_logger", e)

# ----------------------------------------------------------------
# 4. data_loader
# ----------------------------------------------------------------
section("modules/data_loader.py")
try:
    from modules.data_loader import load_dataset, get_value_lists
    df = load_dataset(paths.data_csv)
    assert len(df) > 0, "Dataset is empty"
    required_cols = ["date", "state", "district", "gender", "age_group", "enrollment_count",
                     "update_count", "total_activity", "service_type", "region_type"]
    for col in required_cols:
        assert col in df.columns, f"Missing column: {col}"
    assert df["date"].dtype == "datetime64[ns]" or "datetime" in str(df["date"].dtype).lower(), \
        f"date column is not datetime: {df['date'].dtype}"
    assert df["total_activity"].dtype in ["int64", "float64", "int32", "float32"], \
        f"total_activity dtype unexpected: {df['total_activity'].dtype}"

    vals = get_value_lists(df)
    assert len(vals["states"]) > 0
    assert len(vals["districts"]) > 0
    print(f"  Dataset: {len(df):,} rows, {len(df.columns)} cols")
    print(f"  States: {vals['states']}")
    ok("data_loader")
except Exception as e:
    fail("data_loader", e)

# ----------------------------------------------------------------
# 5. filter
# ----------------------------------------------------------------
section("modules/filter.py")
try:
    from modules.filter import FilterSpec, apply_filters, smart_search, suggest_matches, summarize_filters
    from modules.data_loader import load_dataset
    df = load_dataset(paths.data_csv)

    # test basic filtering
    spec = FilterSpec(states=["Rajasthan"])
    filtered = apply_filters(df, spec)
    assert len(filtered) > 0
    assert set(filtered["state"].unique()) == {"Rajasthan"}

    # test dict-based filtering
    filtered2 = apply_filters(df, {"states": ["Maharashtra"]})
    assert set(filtered2["state"].unique()) == {"Maharashtra"}

    # test empty filter
    filtered3 = apply_filters(df, FilterSpec())
    assert len(filtered3) == len(df)

    # test smart_search
    results = smart_search(df, "Jaipur")
    assert len(results) > 0

    # test suggest_matches
    sugg = suggest_matches("Rajasthaan", vals["states"])
    print(f"  Suggestions for 'Rajasthaan': {sugg}")

    # test summarize_filters  
    summary = summarize_filters(spec)
    assert "Rajasthan" in summary
    print(f"  Filter summary: {summary}")

    ok("filter")
except Exception as e:
    fail("filter", e)

# ----------------------------------------------------------------
# 6. ai_search
# ----------------------------------------------------------------
section("modules/ai_search.py")
try:
    from modules.ai_search import summarize_results, SummaryResult
    df = load_dataset(paths.data_csv)
    result = summarize_results(df, filters_used="test")
    assert isinstance(result, SummaryResult)
    assert result.ok is True
    assert result.provider == "demo"
    assert len(result.text) > 0
    print(f"  Summary: {result.text[:100]}...")
    ok("ai_search")
except Exception as e:
    fail("ai_search", e)

# ----------------------------------------------------------------
# 7. anomaly_detection
# ----------------------------------------------------------------
section("modules/anomaly_detection.py")
try:
    from modules.anomaly_detection import AnomalyConfig, detect_spike_anomalies
    df = load_dataset(paths.data_csv)

    # test zscore
    cfg_z = AnomalyConfig(method="zscore")
    anom_z = detect_spike_anomalies(df, cfg_z)
    print(f"  Z-score anomalies: {len(anom_z)} rows")
    if not anom_z.empty:
        assert "group" in anom_z.columns
        assert "score" in anom_z.columns
        assert "direction" in anom_z.columns

    # test iqr
    cfg_iqr = AnomalyConfig(method="iqr")
    anom_iqr = detect_spike_anomalies(df, cfg_iqr)
    print(f"  IQR anomalies: {len(anom_iqr)} rows")

    # test iforest
    cfg_if = AnomalyConfig(method="iforest")
    anom_if = detect_spike_anomalies(df, cfg_if)
    print(f"  IsolationForest anomalies: {len(anom_if)} rows")

    ok("anomaly_detection")
except Exception as e:
    fail("anomaly_detection", e)

# ----------------------------------------------------------------
# 8. anomaly (wrapper)
# ----------------------------------------------------------------
section("modules/anomaly.py")
try:
    from modules.anomaly import detect_anomaly
    df = load_dataset(paths.data_csv)
    result = detect_anomaly(df)
    print(f"  detect_anomaly returned {len(result)} rows")
    ok("anomaly")
except Exception as e:
    fail("anomaly", e)

# ----------------------------------------------------------------
# 9. charts
# ----------------------------------------------------------------
section("modules/charts.py")
try:
    from modules.charts import kpis, ts_total_activity, donut, top_bar, compare_series
    df = load_dataset(paths.data_csv)

    k = kpis(df)
    assert k["records"] > 0
    assert k["states"] > 0
    print(f"  KPIs: {k}")

    fig1 = ts_total_activity(df)
    print(f"  ts_total_activity: {type(fig1).__name__}")

    fig2 = donut(df, "gender")
    print(f"  donut: {type(fig2).__name__}")

    fig3 = top_bar(df, "state", "total_activity")
    print(f"  top_bar: {type(fig3).__name__}")

    fig4 = compare_series(df, "state", ["Rajasthan", "Maharashtra"])
    print(f"  compare_series: {type(fig4).__name__}")

    # Test with empty df
    k_empty = kpis(df.iloc[0:0])
    assert k_empty["records"] == 0

    ok("charts")
except Exception as e:
    fail("charts", e)

# ----------------------------------------------------------------
# 10. nl_query
# ----------------------------------------------------------------
section("modules/nl_query.py")
try:
    from modules.nl_query import parse_query, ParsedQuery
    df = load_dataset(paths.data_csv)

    q1 = parse_query("Show female enrolment in Rajasthan for the last 6 months", df)
    assert q1.ok is True
    assert q1.metric == "enrollment_count"
    assert "Female" in q1.filters.genders
    assert "Rajasthan" in q1.filters.states
    print(f"  Query 1 intent={q1.intent}, metric={q1.metric}, chart={q1.chart}")
    print(f"  Explanation: {q1.explanation}")

    q2 = parse_query("Compare child enrolment between Jaipur and Jodhpur", df)
    assert q2.intent == "compare"
    print(f"  Query 2 intent={q2.intent}, metric={q2.metric}")

    q3 = parse_query("Top 5 states with highest updates", df)
    assert q3.intent == "ranking"
    assert q3.metric == "update_count"
    print(f"  Query 3 intent={q3.intent}, metric={q3.metric}")

    ok("nl_query")
except Exception as e:
    fail("nl_query", e)

# ----------------------------------------------------------------
# 11. reports
# ----------------------------------------------------------------
section("modules/reports.py")
try:
    from modules.reports import ReportSpec, build_pdf_report, generate_report
    df = load_dataset(paths.data_csv)

    spec = ReportSpec(
        report_type="state",
        title="Test Report",
        filters_used="None",
        role="Admin",
        session_id="test-session",
        ai_text="Test AI summary text."
    )
    pdf_bytes = build_pdf_report(df, spec)
    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 100
    assert pdf_bytes[:5] == b"%PDF-"
    print(f"  build_pdf_report: {len(pdf_bytes):,} bytes, starts with {pdf_bytes[:5]}")

    pdf2 = generate_report(df)
    assert isinstance(pdf2, bytes)
    assert len(pdf2) > 100
    print(f"  generate_report: {len(pdf2):,} bytes")

    ok("reports")
except Exception as e:
    fail("reports", e)

# ----------------------------------------------------------------
# 12. consent (without streamlit session)
# ----------------------------------------------------------------
section("modules/consent.py")
try:
    from modules.consent import consent_copy
    text = consent_copy()
    assert len(text) > 20
    print(f"  consent_copy: '{text[:80]}...'")
    ok("consent (consent_copy only; accept_consent/check_consent require Streamlit session)")
except Exception as e:
    fail("consent", e)

# ----------------------------------------------------------------
# 13. data/synthetic_data_generator.py
# ----------------------------------------------------------------
section("data/synthetic_data_generator.py")
try:
    from data.synthetic_data_generator import SyntheticConfig, generate_synthetic_uidai_dataset
    from datetime import date
    small_cfg = SyntheticConfig(start_date=date(2024, 1, 1), end_date=date(2024, 1, 3), rows_per_day=5)
    df_gen = generate_synthetic_uidai_dataset(small_cfg)
    assert len(df_gen) > 0
    print(f"  Generated {len(df_gen)} rows for 3-day test window")
    required = ["date", "state", "district", "gender", "age_group", "enrollment_count",
                 "update_count", "service_type", "update_type", "region_type", "population_group", "trend_label"]
    for col in required:
        assert col in df_gen.columns, f"Missing column: {col}"
    ok("synthetic_data_generator")
except Exception as e:
    fail("synthetic_data_generator", e)

# ================================================================
# FINAL SUMMARY
# ================================================================
print("\n" + "=" * 60)
print("  FINAL SUMMARY")
print("=" * 60)
print(f"  PASSED: {len(PASS)}/{len(PASS)+len(FAIL)}")
for p in PASS:
    print(f"    ✅ {p}")

if FAIL:
    print(f"\n  FAILED: {len(FAIL)}/{len(PASS)+len(FAIL)}")
    for name, err in FAIL:
        print(f"    ❌ {name}: {err}")
    sys.exit(1)
else:
    print("\n  ALL TESTS PASSED! ✅")
    sys.exit(0)
