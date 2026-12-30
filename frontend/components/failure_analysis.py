
import streamlit as st

from components.rca_details import render_rca_details


def render_failure_analysis(analyses: list[dict]) -> None:
    """Display individual failed test analyses."""

    st.subheader("Failure Analysis")

    if not analyses:
        st.info("No failures were available for analysis.")
        return

    for index, item in enumerate(analyses, start=1):
        test_name = item.get("test_name", f"Failure {index}")
        test_file = item.get("test_file", "Unknown file")
        project = item.get("project", "Unknown project")
        attempt_status = item.get("attempt_status", "Unknown")
        retry = item.get("retry", 0)

        analysis = item.get("analysis", {})
        category = analysis.get("failure_category", "UNKNOWN")
        source = analysis.get("analysis_source", "unknown")

        title = f"{index}. {test_name}"

        with st.expander(title, expanded=(index == 1)):
            col1, col2, col3 = st.columns(3)

            col1.metric("Category", category)
            col2.metric("Attempt Status", attempt_status)
            col3.metric("Retry", retry)

            st.caption(f"File: {test_file} | Project: {project}")

            if source == "llm":
                st.success("LLM-generated analysis")
            elif source == "deterministic":
                st.info("Deterministic fallback analysis")
            else:
                st.warning(f"Analysis source: {source}")

            st.markdown("---")

            render_rca_details(analysis)

            st.caption(
                f"Historical failures retrieved: "
                f"{item.get('retrieved_count', 0)}"
            )

    skipped = analyses  # Skipped failures are rendered separately in app.py.
