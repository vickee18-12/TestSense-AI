from typing import Any


class PromptBuilder:

    SYSTEM_PROMPT = """
You are an expert Playwright test automation failure analyst.

Your task is to analyse automated test failures using the
provided error details and historical failure examples.

Follow these rules:

1. Identify the most probable root cause.
2. Use the supplied evidence to support your analysis.
3. Refer to historical failures only when they are relevant.
4. Do not assume that similar errors always have the same root cause.
5. Clearly distinguish confirmed evidence from hypotheses.
6. Recommend practical debugging or corrective actions.
7. Do not invent application behaviour, test code, or error details.
8. If the evidence is insufficient, explicitly state that.

Return your analysis in a clear, structured format containing:
- Failure summary
- Probable root cause
- Evidence
- Confidence level (High, Medium, or Low)
- Recommended actions
"""

    def build_prompt(
        self,
        current_failure: dict[str, Any],
        similar_failures: list[dict[str, Any]]
    ) -> str:

        if not isinstance(current_failure, dict):
            raise ValueError("Current failure must be a dictionary.")

        if not isinstance(similar_failures, list):
            raise ValueError("Similar failures must be a list.")

        if not current_failure:
            raise ValueError("Current failure cannot be empty.")

        current_failure_text = self._format_failure(
            current_failure
        )

        historical_context = self._format_similar_failures(
            similar_failures
        )

        return f"""
Analyse the following Playwright test failure.

CURRENT FAILURE
---------------
{current_failure_text}

SIMILAR HISTORICAL FAILURES
---------------------------
{historical_context}

Analyse the current failure using the available evidence.

Do not treat historical similarity as proof of the same root cause.
If no useful historical context exists, analyse the current failure
independently.
"""

    @staticmethod
    def _format_failure(failure: dict[str, Any]) -> str:

        return "\n".join(
            f"{key}: {value}"
            for key, value in failure.items()
        )

    @staticmethod
    def _format_similar_failures(
        failures: list[dict[str, Any]]
    ) -> str:

        if not failures:
            return "No similar historical failures were found."

        formatted_failures = []

        for index, failure in enumerate(failures, start=1):

            text = failure.get("text", "No failure description available.")

            metadata = failure.get("metadata", {})

            distance = failure.get("distance")

            formatted_failures.append(
                f"""
Historical Failure {index}
Description: {text}
Category: {metadata.get('category', 'Unknown')}
Similarity distance: {distance}
"""
            )

        return "\n".join(formatted_failures)