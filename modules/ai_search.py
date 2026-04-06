from __future__ import annotations


class SummaryResult:
    def __init__(self, text, ok: bool = True, provider: str = "demo"):
        self.text = text
        self.ok = ok
        self.provider = provider


def summarize_results(df, filters_used=None) -> SummaryResult:
    rows = len(df)
    total_activity = int(df["total_activity"].sum()) if "total_activity" in df.columns else rows
    top_state = "N/A"
    if not df.empty and "state" in df.columns and "total_activity" in df.columns:
        top_state = (
            df.groupby("state")["total_activity"]
            .sum()
            .sort_values(ascending=False)
            .index[0]
        )

    text = (
        f"Summary generated on {rows:,} rows. "
        f"Total activity in scope is {total_activity:,}. "
        f"Top contributing state: {top_state}. "
        f"Filters: {filters_used or 'No structured filters'}."
    )
    return SummaryResult(text=text, ok=True, provider="demo")
