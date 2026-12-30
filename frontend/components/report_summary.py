
import streamlit as st


def render_report_summary(result: dict) -> None:
    """Display high-level Playwright report execution metrics."""

    summary = result.get("report_summary", {})

    st.subheader("Execution Summary")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Executions",
        result.get("total_executions", 0),
    )

    col2.metric(
        "Expected",
        summary.get("expected", 0),
    )

    col3.metric(
        "Unexpected",
        summary.get("unexpected", 0),
    )

    col4.metric(
        "Flaky",
        summary.get("flaky", 0),
    )

    col5, col6, col7 = st.columns(3)

    col5.metric(
        "Failure Documents",
        result.get("total_failure_documents", 0),
    )

    col6.metric(
        "Analysed",
        result.get("analysed_failure_count", 0),
    )

    col7.metric(
        "Skipped",
        result.get("skipped_failure_count", 0),
    )

    duration = summary.get("duration")

    if duration is not None:
        st.caption(f"Total execution duration: {duration:,.2f} ms")
