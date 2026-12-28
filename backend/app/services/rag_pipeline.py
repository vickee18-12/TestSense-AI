
from typing import Any

import httpx
from openai import OpenAIError

from app.models.rca_response import RCAResponse
from app.providers.llm_provider_factory import get_llm_provider
from app.services.deterministic_analyzer import DeterministicAnalyzer
from app.services.embedding_service import EmbeddingService
from app.services.llm_response_parser import LLMResponseParser
from app.services.prompt_builder import PromptBuilder
from app.services.rca_formatter import RCAFormatter


class RAGPipeline:

    def __init__(
        self,
        embedding_service: EmbeddingService | None = None,
        prompt_builder: PromptBuilder | None = None,
        llm_provider=None,
        deterministic_analyzer: DeterministicAnalyzer | None = None,
        rca_formatter: RCAFormatter | None = None,
        top_k: int = 5
    ):
        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        self.embedding_service = (
            embedding_service or EmbeddingService()
        )

        self.prompt_builder = prompt_builder or PromptBuilder()
        self.llm_provider = llm_provider or get_llm_provider()

        self.deterministic_analyzer = (
            deterministic_analyzer or DeterministicAnalyzer()
        )

        self.rca_formatter = rca_formatter or RCAFormatter()

        self.top_k = top_k

    def analyze_failure(
        self,
        current_failure: dict[str, Any]
    ) -> dict[str, Any]:

        if not isinstance(current_failure, dict) or not current_failure:
            raise ValueError(
                "Current failure must be a non-empty dictionary."
            )

        search_query = self._build_search_query(current_failure)

        current_document_id = current_failure.get("document_id")

        # Fetch one additional candidate when self-exclusion is required.
        retrieval_limit = (
            self.top_k + 1
            if current_document_id
            else self.top_k
        )

        similar_failures = (
            self.embedding_service.search_similar_failures(
                query=search_query,
                n_results=retrieval_limit
            )
        )

        # Never use the current failure as its own historical reference.
        if current_document_id:
            similar_failures = [
                failure
                for failure in similar_failures
                if failure.get("id") != current_document_id
            ][:self.top_k]

        prompt = self.prompt_builder.build_prompt(
            current_failure=current_failure,
            similar_failures=similar_failures
        )

        try:
            llm_output = self.llm_provider.generate(
                prompt=prompt,
                system_prompt=self.prompt_builder.SYSTEM_PROMPT
            )

        except (httpx.HTTPError, OpenAIError, RuntimeError):
            rca_response = self._generate_deterministic_response(
                current_failure,
                similar_failures
            )

        else:
            try:
                rca_response = LLMResponseParser.parse(
                    llm_output,
                    similar_failures=similar_failures
                )

            except ValueError:
                rca_response = self._generate_deterministic_response(
                    current_failure,
                    similar_failures
                )

        return {
            "analysis": rca_response.model_dump(),
            "search_query": search_query,
            "similar_failures": similar_failures,
            "retrieved_count": len(similar_failures)
        }

    def _generate_deterministic_response(
        self,
        failure: dict[str, Any],
        similar_failures: list[dict[str, Any]]
    ) -> RCAResponse:

        deterministic_analysis = self.deterministic_analyzer.analyze(
            failure
        )

        return self.rca_formatter.format_deterministic(
            failure=failure,
            analysis=deterministic_analysis,
            similar_failures=similar_failures
        )

    @staticmethod
    def _build_search_query(
        failure: dict[str, Any]
    ) -> str:

        preferred_fields = [
            "test_name",
            "title",
            "error",
            "message",
            "category"
        ]

        query_parts = []

        for field in preferred_fields:
            value = failure.get(field)

            if value is not None and str(value).strip():
                query_parts.append(f"{field}: {value}")

        if not query_parts:
            query_parts = [
                str(value)
                for value in failure.values()
                if value is not None and str(value).strip()
            ]

        query = "\n".join(query_parts)

        if not query.strip():
            raise ValueError(
                "Current failure does not contain searchable information."
            )

        return query
