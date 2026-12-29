from app.models.rca_response import RCAResponse


class RCAFormatter:

    @staticmethod
    def format_deterministic(
        failure: dict,
        analysis: dict,
        similar_failures: list[dict] | None = None
    ) -> RCAResponse:

        if not isinstance(failure, dict):
            raise ValueError("Failure must be a dictionary.")

        if not isinstance(analysis, dict):
            raise ValueError("Analysis must be a dictionary.")

        error_text = analysis.get("evidence", "")

        failure_summary = (
            failure.get("test_name")
            or failure.get("title")
            or "Playwright test failure"
        )

        if error_text:
            failure_summary = f"{failure_summary}: {error_text}"

        return RCAResponse(
            failure_category=analysis["failure_category"],
            failure_summary=failure_summary,
            probable_cause=analysis["probable_cause"],
            evidence=[error_text] if error_text else [],
            confidence=analysis["confidence"],
            recommended_actions=analysis["recommended_actions"],
            similar_failures=similar_failures or [],
            analysis_source="deterministic"
        )