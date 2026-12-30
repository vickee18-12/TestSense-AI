
import streamlit as st


def render_rca_details(analysis: dict) -> None:
    """Render structured root-cause analysis details."""

    st.markdown("#### Root Cause Analysis")

    source = analysis.get("analysis_source", "unknown")

    if source == "llm":
        st.success("Analysis source: LLM-generated")
    elif source == "deterministic":
        st.info("Analysis source: Deterministic fallback")
    else:
        st.warning(f"Analysis source: {source}")

    st.markdown(
        f"**Failure category:** `{analysis.get('failure_category', 'UNKNOWN')}`"
    )

    st.markdown("**Failure summary**")
    st.write(analysis.get("failure_summary", "Not available."))

    st.markdown("**Probable cause**")
    st.write(analysis.get("probable_cause", "Not available."))

    st.markdown("**Confidence**")
    st.write(analysis.get("confidence", "Not available."))

    st.markdown("**Evidence**")

    evidence = analysis.get("evidence", [])

    if evidence:
        for item in evidence:
            st.markdown(f"- {item}")
    else:
        st.caption("No evidence provided.")

    st.markdown("**Recommended actions**")

    actions = analysis.get("recommended_actions", [])

    if actions:
        for action in actions:
            st.markdown(f"- {action}")
    else:
        st.caption("No recommendations provided.")

    similar_failures = analysis.get("similar_failures", [])

    with st.expander(
        f"Similar historical failures ({len(similar_failures)})"
    ):
        if similar_failures:
            for index, failure in enumerate(similar_failures, start=1):
                metadata = failure.get("metadata", {})

                st.markdown(
                    f"**{index}. {metadata.get('test_title', 'Historical failure')}**"
                )

                st.caption(
                    f"Category: {metadata.get('failure_categories', 'Unknown')} "
                    f"| Project: {metadata.get('project', 'Unknown')}"
                )

                st.write(failure.get("text", "No historical failure text."))
                st.caption(
                    f"Cosine distance: {failure.get('distance', 'N/A')}"
                )
        else:
            st.caption("No similar historical failures retrieved.")
