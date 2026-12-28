
import json

import pytest

from app.services.rag_pipeline import RAGPipeline


VALID_LLM_RESPONSE = {
    "failure_category": "TIMEOUT",
    "failure_summary": "Login test failed because the locator timed out.",
    "probable_cause": "The login button did not become actionable in time.",
    "evidence": [
        "TimeoutError: locator.click timed out"
    ],
    "confidence": "Medium",
    "recommended_actions": [
        "Verify the login button locator.",
        "Check page loading and element visibility."
    ]
}


class FakeEmbeddingService:

    def __init__(self, results=None):
        self.results = results if results is not None else []
        self.received_query = None
        self.received_n_results = None

    def search_similar_failures(self, query, n_results=5):
        self.received_query = query
        self.received_n_results = n_results
        return self.results


class FakePromptBuilder:

    SYSTEM_PROMPT = "You are a test automation failure analyst."

    def __init__(self):
        self.received_failure = None
        self.received_similar_failures = None

    def build_prompt(self, current_failure, similar_failures):
        self.received_failure = current_failure
        self.received_similar_failures = similar_failures
        return "Analyse the supplied Playwright failure."


class FakeLLMProvider:

    def __init__(self, output=None, error=None):
        self.output = (
            json.dumps(VALID_LLM_RESPONSE)
            if output is None
            else output
        )
        self.error = error
        self.received_prompt = None
        self.received_system_prompt = None

    def generate(self, prompt, system_prompt=None):
        self.received_prompt = prompt
        self.received_system_prompt = system_prompt

        if self.error:
            raise self.error

        return self.output


@pytest.fixture
def pipeline_components():
    similar_failures = [
        {
            "id": "failure-001",
            "text": "Login button locator timed out.",
            "metadata": {"category": "TIMEOUT"},
            "distance": 0.12
        }
    ]

    embedding_service = FakeEmbeddingService(similar_failures)
    prompt_builder = FakePromptBuilder()
    llm_provider = FakeLLMProvider()

    return embedding_service, prompt_builder, llm_provider


def test_pipeline_retrieves_failures_and_generates_analysis(
    pipeline_components
):
    embedding_service, prompt_builder, llm_provider = pipeline_components

    pipeline = RAGPipeline(
        embedding_service=embedding_service,
        prompt_builder=prompt_builder,
        llm_provider=llm_provider,
        top_k=3
    )

    current_failure = {
        "test_name": "Login should succeed",
        "error": "TimeoutError: locator.click timed out",
        "category": "TIMEOUT"
    }

    result = pipeline.analyze_failure(current_failure)

    assert result["analysis"]["failure_category"] == "TIMEOUT"
    assert result["analysis"]["analysis_source"] == "llm"
    assert result["analysis"]["probable_cause"] == (
        VALID_LLM_RESPONSE["probable_cause"]
    )

    assert result["retrieved_count"] == 1
    assert result["similar_failures"] == embedding_service.results
    assert result["analysis"]["similar_failures"] == (
        embedding_service.results
    )

    assert embedding_service.received_n_results == 3
    assert "Login should succeed" in embedding_service.received_query
    assert "TimeoutError" in embedding_service.received_query

    assert prompt_builder.received_failure == current_failure
    assert prompt_builder.received_similar_failures == (
        embedding_service.results
    )

    assert llm_provider.received_prompt == (
        "Analyse the supplied Playwright failure."
    )
    assert llm_provider.received_system_prompt == (
        FakePromptBuilder.SYSTEM_PROMPT
    )


def test_pipeline_handles_no_similar_failures():

    embedding_service = FakeEmbeddingService([])
    prompt_builder = FakePromptBuilder()
    llm_provider = FakeLLMProvider()

    pipeline = RAGPipeline(
        embedding_service=embedding_service,
        prompt_builder=prompt_builder,
        llm_provider=llm_provider
    )

    result = pipeline.analyze_failure({
        "test_name": "Checkout test",
        "error": "Assertion failed"
    })

    assert result["retrieved_count"] == 0
    assert result["similar_failures"] == []
    assert result["analysis"]["analysis_source"] == "llm"
    assert result["analysis"]["similar_failures"] == []


def test_pipeline_uses_deterministic_fallback_when_llm_fails():

    embedding_service = FakeEmbeddingService()
    prompt_builder = FakePromptBuilder()
    llm_provider = FakeLLMProvider(
        error=RuntimeError("Ollama is unavailable.")
    )

    pipeline = RAGPipeline(
        embedding_service=embedding_service,
        prompt_builder=prompt_builder,
        llm_provider=llm_provider
    )

    result = pipeline.analyze_failure({
        "test_name": "Login should succeed",
        "error": "TimeoutError: locator.click timed out"
    })

    assert result["analysis"]["analysis_source"] == "deterministic"
    assert result["analysis"]["failure_category"] == "TIMEOUT"
    assert result["analysis"]["probable_cause"]
    assert result["analysis"]["recommended_actions"]


def test_pipeline_uses_deterministic_fallback_for_invalid_json():

    embedding_service = FakeEmbeddingService()
    prompt_builder = FakePromptBuilder()
    llm_provider = FakeLLMProvider(
        output="This is not valid JSON."
    )

    pipeline = RAGPipeline(
        embedding_service=embedding_service,
        prompt_builder=prompt_builder,
        llm_provider=llm_provider
    )

    result = pipeline.analyze_failure({
        "test_name": "Login should succeed",
        "error": "TimeoutError: locator.click timed out"
    })

    assert result["analysis"]["analysis_source"] == "deterministic"
    assert result["analysis"]["failure_category"] == "TIMEOUT"


def test_pipeline_preserves_similar_failures_during_fallback():

    similar_failures = [
        {
            "id": "failure-001",
            "text": "Previous login timeout.",
            "metadata": {"category": "TIMEOUT"},
            "distance": 0.15
        }
    ]

    pipeline = RAGPipeline(
        embedding_service=FakeEmbeddingService(similar_failures),
        prompt_builder=FakePromptBuilder(),
        llm_provider=FakeLLMProvider(
            error=RuntimeError("LLM unavailable.")
        )
    )

    result = pipeline.analyze_failure({
        "test_name": "Login should succeed",
        "error": "TimeoutError: locator.click timed out"
    })

    assert result["analysis"]["analysis_source"] == "deterministic"
    assert result["analysis"]["similar_failures"] == similar_failures
    assert result["similar_failures"] == similar_failures
    assert result["retrieved_count"] == 1


def test_pipeline_rejects_empty_failure():

    pipeline = RAGPipeline(
        embedding_service=FakeEmbeddingService(),
        prompt_builder=FakePromptBuilder(),
        llm_provider=FakeLLMProvider()
    )

    with pytest.raises(ValueError, match="non-empty dictionary"):
        pipeline.analyze_failure({})


def test_pipeline_rejects_failure_without_searchable_information():

    pipeline = RAGPipeline(
        embedding_service=FakeEmbeddingService(),
        prompt_builder=FakePromptBuilder(),
        llm_provider=FakeLLMProvider()
    )

    with pytest.raises(ValueError, match="searchable information"):
        pipeline.analyze_failure({
            "test_name": "",
            "error": None
        })


def test_pipeline_rejects_invalid_top_k():

    with pytest.raises(ValueError, match="top_k"):
        RAGPipeline(
            embedding_service=FakeEmbeddingService(),
            prompt_builder=FakePromptBuilder(),
            llm_provider=FakeLLMProvider(),
            top_k=0
        )

def test_pipeline_excludes_current_failure_from_similar_results():

    current_failure_id = "current-failure-001"

    similar_failures = [
        {
            "id": current_failure_id,
            "text": "Current failure.",
            "metadata": {},
            "distance": 0.01,
        },
        {
            "id": "historical-failure-001",
            "text": "Previous timeout failure.",
            "metadata": {},
            "distance": 0.12,
        },
        {
            "id": "historical-failure-002",
            "text": "Another timeout failure.",
            "metadata": {},
            "distance": 0.18,
        },
    ]

    embedding_service = FakeEmbeddingService(similar_failures)

    pipeline = RAGPipeline(
        embedding_service=embedding_service,
        prompt_builder=FakePromptBuilder(),
        llm_provider=FakeLLMProvider(),
        top_k=2,
    )

    result = pipeline.analyze_failure({
        "document_id": current_failure_id,
        "test_name": "Login test",
        "error": "TimeoutError: locator.click timed out",
    })

    assert result["retrieved_count"] == 2

    retrieved_ids = [
        failure["id"]
        for failure in result["similar_failures"]
    ]

    assert current_failure_id not in retrieved_ids
    assert retrieved_ids == [
        "historical-failure-001",
        "historical-failure-002",
    ]

    assert embedding_service.received_n_results == 3


def test_pipeline_preserves_top_k_without_current_document_id():

    embedding_service = FakeEmbeddingService([
        {
            "id": "historical-failure-001",
            "text": "Previous timeout failure.",
            "metadata": {},
            "distance": 0.12,
        }
    ])

    pipeline = RAGPipeline(
        embedding_service=embedding_service,
        prompt_builder=FakePromptBuilder(),
        llm_provider=FakeLLMProvider(),
        top_k=3,
    )

    result = pipeline.analyze_failure({
        "test_name": "Login test",
        "error": "TimeoutError: locator.click timed out",
    })

    assert result["retrieved_count"] == 1
    assert embedding_service.received_n_results == 3
