
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


VALID_REPORT = {
    "suites": [],
}


class FakeReportAnalysisService:
    """Fake service that avoids loading real AI and vector-store dependencies."""

    def __init__(self, error=None):
        self.error = error
        self.call_count = 0
        self.received_path = None
        self.received_content = None

    def analyze_report(self, report_path):
        self.call_count += 1
        self.received_path = Path(report_path)
        self.received_content = self.received_path.read_bytes()

        if self.error is not None:
            raise self.error

        return {
            "total_executions": 2,
            "total_failure_documents": 1,
            "indexed_document_count": 1,
            "analysed_failure_count": 1,
            "skipped_failure_count": 0,
            "analyses": [],
            "skipped_failures": [],
        }


@pytest.fixture
def api_client():
    service = FakeReportAnalysisService()
    app = create_app(analysis_service=service)

    with TestClient(app) as client:
        yield client, service


def test_analyze_report_accepts_valid_json(api_client):
    client, service = api_client

    response = client.post(
        "/api/v1/reports/analyze",
        files={
            "file": (
                "playwright-report.json",
                b'{"suites": []}',
                "application/json",
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["total_executions"] == 2
    assert service.call_count == 1
    assert service.received_content == b'{"suites": []}'


def test_analyze_report_deletes_temporary_file_after_success(api_client):
    client, service = api_client

    response = client.post(
        "/api/v1/reports/analyze",
        files={
            "file": (
                "playwright-report.json",
                b'{"suites": []}',
                "application/json",
            )
        },
    )

    assert response.status_code == 200
    assert service.received_path is not None
    assert not service.received_path.exists()


def test_analyze_report_rejects_non_json_extension(api_client):
    client, service = api_client

    response = client.post(
        "/api/v1/reports/analyze",
        files={
            "file": (
                "playwright-report.txt",
                b'{"suites": []}',
                "application/json",
            )
        },
    )

    assert response.status_code == 400
    assert service.call_count == 0


def test_analyze_report_rejects_invalid_json(api_client):
    client, service = api_client

    response = client.post(
        "/api/v1/reports/analyze",
        files={
            "file": (
                "playwright-report.json",
                b'{"suites": ',
                "application/json",
            )
        },
    )

    assert response.status_code == 400
    assert service.call_count == 0


def test_analyze_report_rejects_non_object_json(api_client):
    client, service = api_client

    response = client.post(
        "/api/v1/reports/analyze",
        files={
            "file": (
                "playwright-report.json",
                b'[]',
                "application/json",
            )
        },
    )

    assert response.status_code == 400
    assert service.call_count == 0


def test_analyze_report_rejects_missing_suites(api_client):
    client, service = api_client

    response = client.post(
        "/api/v1/reports/analyze",
        files={
            "file": (
                "playwright-report.json",
                b'{"metadata": {}}',
                "application/json",
            )
        },
    )

    assert response.status_code == 400
    assert service.call_count == 0


def test_analyze_report_rejects_empty_file(api_client):
    client, service = api_client

    response = client.post(
        "/api/v1/reports/analyze",
        files={
            "file": (
                "playwright-report.json",
                b"",
                "application/json",
            )
        },
    )

    assert response.status_code == 400
    assert service.call_count == 0


def test_analyze_report_rejects_oversized_file(api_client):
    client, service = api_client

    oversized_content = b" " * (10 * 1024 * 1024 + 1)

    response = client.post(
        "/api/v1/reports/analyze",
        files={
            "file": (
                "playwright-report.json",
                oversized_content,
                "application/json",
            )
        },
    )

    assert response.status_code == 413
    assert service.call_count == 0


def test_analyze_report_returns_400_for_service_value_error():
    service = FakeReportAnalysisService(
        error=ValueError("Invalid Playwright report.")
    )
    app = create_app(analysis_service=service)

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/reports/analyze",
            files={
                "file": (
                    "playwright-report.json",
                    b'{"suites": []}',
                    "application/json",
                )
            },
        )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid Playwright report."


def test_analyze_report_returns_500_for_unexpected_service_error():
    service = FakeReportAnalysisService(
        error=RuntimeError("Internal service failure.")
    )
    app = create_app(analysis_service=service)

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/reports/analyze",
            files={
                "file": (
                    "playwright-report.json",
                    b'{"suites": []}',
                    "application/json",
                )
            },
        )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "An internal error occurred while analysing the report."
    )
