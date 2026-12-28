import json
import re
from typing import Any

from pydantic import ValidationError

from app.models.rca_response import RCAResponse


class LLMResponseParser:

    @staticmethod
    def parse(
        llm_output: str,
        similar_failures: list[dict[str, Any]] | None = None
    ) -> RCAResponse:

        if not isinstance(llm_output, str) or not llm_output.strip():
            raise ValueError("LLM output must be a non-empty string.")

        cleaned_output = LLMResponseParser._extract_json(llm_output)

        try:
            parsed_data = json.loads(cleaned_output)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"LLM returned invalid JSON: {exc.msg}"
            ) from exc

        if not isinstance(parsed_data, dict):
            raise ValueError("LLM response must be a JSON object.")

        parsed_data["analysis_source"] = "llm"
        parsed_data["similar_failures"] = similar_failures or []

        try:
            return RCAResponse(**parsed_data)
        except ValidationError as exc:
            raise ValueError(
                f"LLM response failed RCA validation: {exc}"
            ) from exc

    @staticmethod
    def _extract_json(output: str) -> str:

        output = output.strip()

        # Handle Markdown code fences.
        fenced_match = re.fullmatch(
            r"```(?:json)?\s*(.*?)\s*```",
            output,
            flags=re.IGNORECASE | re.DOTALL
        )

        if fenced_match:
            return fenced_match.group(1).strip()

        return output