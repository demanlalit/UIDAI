from __future__ import annotations

import streamlit as st

from modules.anomaly_detection import AnomalyConfig, detect_spike_anomalies
from modules.audit_logger import AuditEvent, log_event
from modules.auth_state import get_ctx, init_session_state
from modules.charts import top_bar
from modules.data_loader import load_dataset
from modules.filters import apply_filters, summarize_filters
from modules.ui import sidebar_filters
from modules.utils import DISCLAIMER, get_paths, load_css


init_session_state()
load_css()
paths = get_paths()
ctx = get_ctx()

st.title("Anomaly Detection")
st.caption("Detect unusual spikes/drops using simple, explainable methods (academic demo).")
st.warning(DISCLAIMER)

df = load_dataset(paths.data_csv)
f = sidebar_filters(df)
df_f = apply_filters(df, f)

st.subheader("Configuration")
col1, col2, col3 = st.columns(3)
with col1:
    method = st.selectbox("Method", ["zscore", "iqr", "iforest"], help="IsolationForest requires scikit-learn.")
with col2:
    group_col = st.selectbox("Group by", ["district", "state"])
with col3:
    metric = st.selectbox("Metric", ["total_activity", "enrollment_count", "update_count"])

cfg = AnomalyConfig(method=method, group_col=group_col, metric=metric)

if st.button("Run detection", type="primary"):
    log_event(
        paths.db_path,
        AuditEvent(
            session_id=ctx.session_id,
            role=ctx.role,
            action="anomaly_run",
            status="start",
            context={"cfg": cfg.__dict__, "filters": summarize_filters(f)},
        ),
    )
    anom = detect_spike_anomalies(df_f, cfg)
    log_event(
        paths.db_path,
        AuditEvent(
            session_id=ctx.session_id,
            role=ctx.role,
            action="anomaly_run",
            status="ok",
            context={"rows": int(len(anom))},
        ),
    )

    if anom.empty:
        st.success("No significant anomalies detected for the current filter view.")
    else:
        st.markdown("### Flagged groups")
        st.dataframe(anom.head(200), use_container_width=True, height=360)

        st.markdown("### Visual: largest spikes")
        # chart expects a numeric column; use spike_abs
        plot_df = anom.rename(columns={"group": group_col, "spike_abs": "value"})
        st.plotly_chart(
            top_bar(plot_df, group_col, "value", n=12, title="Top spike magnitude (abs)"),
            use_container_width=True,
        )

