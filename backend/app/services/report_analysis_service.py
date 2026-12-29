from pathlib import Path
from typing import Any

from app.services.document_processor import (
    FAILURE_STATUSES,
    create_failure_documents,
)
from app.services.embedding_service import EmbeddingService
from app.services.rag_pipeline import RAGPipeline
from app.services.report_parser import parse_report


class ReportAnalysisService:

    def __init__(
        self,
        embedding_service: EmbeddingService | None = None,
        rag_pipeline: RAGPipeline | None = None,
    ):

        self.embedding_service = embedding_service or EmbeddingService()

        self.rag_pipeline = rag_pipeline or RAGPipeline(
            embedding_service=self.embedding_service
        )

    def analyze_report(self, report_path: str | Path) -> dict[str, Any]:

        # 1. Parse the Playwright report.
        parsed_report = parse_report(report_path)

        executions = parsed_report["tests"]

        # 2. Convert failed attempts into searchable documents.
        documents = create_failure_documents(executions)

        # 3. Generate embeddings and index the documents.
        indexed_count = self.embedding_service.store_documents(documents)

        # 4. Analyze individual failed attempts.
        analyses = []
        skipped_failures = []

        # Documents are generated in the same order as failed attempts.
        failure_document_index = 0

        for execution in executions:

            attempts = execution.get("attempts", [])

            for attempt in attempts:

                status = attempt.get("status")
                errors = attempt.get("errors", [])

                is_failure = status in FAILURE_STATUSES or bool(errors)

                if not is_failure:
                    continue
                # Retrieve the matching document generated earlier.
                failure_document = documents[failure_document_index]
                failure_document_index += 1

                error_messages = [
                    error["message"].strip()
                    for error in errors
                    if isinstance(error, dict)
                    and isinstance(error.get("message"), str)
                    and error["message"].strip()
                ]

                stack_messages = [
                    error["stack"].strip()
                    for error in errors
                    if isinstance(error, dict)
                    and isinstance(error.get("stack"), str)
                    and error["stack"].strip()
                ]

                if not error_messages and not stack_messages:

                    skipped_failures.append(
                        {
                            "test_name": execution.get("test_title"),
                            "attempt_status": status,
                            "retry": attempt.get("retry", 0),
                            "reason": "No usable error message or stack.",
                        }
                    )

                    continue

                failure_analysis = attempt.get("failure_analysis", [])

                category = (
                    failure_analysis[0].get("category", "UNKNOWN")
                    if failure_analysis and isinstance(failure_analysis[0], dict)
                    else "UNKNOWN"
                )

                current_failure = {
                    "document_id": failure_document["id"],
                    "test_name": execution.get("test_title"),
                    "title": execution.get("test_title"),
                    "test_file": execution.get("test_file"),
                    "project": execution.get("project"),
                    "attempt_status": status,
                    "retry": attempt.get("retry", 0),
                    "category": category,
                    "error": "\n".join(error_messages),
                    "stack": "\n".join(stack_messages),
                }

                # 5. Retrieve historical failures and generate RCA.
                result = self.rag_pipeline.analyze_failure(current_failure)

                analyses.append(
                    {
                        "test_name": execution.get("test_title"),
                        "test_file": execution.get("test_file"),
                        "project": execution.get("project"),
                        "attempt_status": status,
                        "retry": attempt.get("retry", 0),
                        "analysis": result["analysis"],
                        "retrieved_count": result["retrieved_count"],
                    }
                )

        # 6. Return the consolidated report analysis.
        return {
            "report_metadata": parsed_report["metadata"],
            "report_summary": parsed_report["summary"],
            "total_executions": parsed_report["total_executions"],
            "total_failure_documents": len(documents),
            "indexed_document_count": indexed_count,
            "analysed_failure_count": len(analyses),
            "skipped_failure_count": len(skipped_failures),
            "analyses": analyses,
            "skipped_failures": skipped_failures,
        }
