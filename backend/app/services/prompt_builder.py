from typing import Any


class PromptBuilder:

    SYSTEM_PROMPT = """
You are an expert Playwright test automation failure analyst.

Your task is to analyse automated test failures using the
provided error details and historical failure examples.

Follow these rules:

1. Identify the Probable root cause.
2. Use the supplied evidence to support your analysis.
3. Refer to historical failures only when they are relevant.
4. Do not assume that similar errors always have the same root cause.
5. Clearly distinguish confirmed evidence from hypotheses.
6. Provide clear Recommended actions for debugging or correcting the failure.
7. Do not invent application behaviour, test code, or error details.
8. If the evidence is insufficient, explicitly state that.

Return ONLY a valid JSON object. Do not include Markdown code fences
or additional text.

Use exactly this structure:

{
  "failure_category": "TIMEOUT",
  "failure_summary": "Short description of the failure.",
  "probable_cause": "Most probable root cause.",
  "evidence": [
    "Evidence from the supplied failure details."
  ],
  "confidence": "Medium",
  "recommended_actions": [
    "First recommended action."
  ]
}

Rules:
- failure_category must be one of TIMEOUT, LOCATOR, ASSERTION,
  NETWORK, APPLICATION, TEST_DATA, UNKNOWN.
- confidence must be High, Medium, or Low.
- evidence must be a JSON array of strings.
- recommended_actions must be a JSON array of strings.
- Do not include similar_failures or analysis_source.
  The application adds these fields.
- Do not invent evidence.
- If evidence is insufficient, use UNKNOWN and Low confidence.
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