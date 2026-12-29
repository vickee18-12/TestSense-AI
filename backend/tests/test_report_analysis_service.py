
from app.services.report_analysis_service import ReportAnalysisService


class FakeEmbeddingService:

    def __init__(self):
        self.stored_documents = []

    def store_documents(self, documents):
        self.stored_documents.extend(documents)
        return len(documents)


class FakeRAGPipeline:

    def __init__(self):
        self.received_failures = []

    def analyze_failure(self, current_failure):

        self.received_failures.append(current_failure)

        return {
            "analysis": {
                "failure_category": current_failure["category"],
                "failure_summary": "Test failure detected.",
                "probable_cause": "The locator timed out.",
                "evidence": [current_failure["error"]],
                "confidence": "Medium",
                "recommended_actions": ["Inspect the locator."],
                "similar_failures": [],
                "analysis_source": "deterministic",
            },
            "retrieved_count": 0,
        }


def test_report_analysis_service_processes_actual_sample_report():

    embedding_service = FakeEmbeddingService()
    rag_pipeline = FakeRAGPipeline()

    service = ReportAnalysisService(
        embedding_service=embedding_service,
        rag_pipeline=rag_pipeline,
    )

    result = service.analyze_report(
        "sample-reports/sample-report.json"
    )

    assert result["total_executions"] == 3

    assert result["total_failure_documents"] == 1

    assert result["indexed_document_count"] == 1

    assert result["analysed_failure_count"] == 1

    assert result["skipped_failure_count"] == 0

    assert len(rag_pipeline.received_failures) == 1

    failure = rag_pipeline.received_failures[0]

    assert failure["test_name"] == "should search for a product"

    assert failure["category"] == "TIMEOUT"

    assert "Locator.click" in failure["error"]

    assert result["analyses"][0]["analysis"]["analysis_source"] == (
        "deterministic"
    )


def test_report_analysis_service_preserves_indexed_documents():

    embedding_service = FakeEmbeddingService()
    rag_pipeline = FakeRAGPipeline()

    service = ReportAnalysisService(
        embedding_service=embedding_service,
        rag_pipeline=rag_pipeline,
    )

    result = service.analyze_report(
        "sample-reports/sample-report.json"
    )

    assert len(embedding_service.stored_documents) == 1

    assert result["indexed_document_count"] == 1

    assert "Locator.click" in (
        embedding_service.stored_documents[0]["text"]
    )
