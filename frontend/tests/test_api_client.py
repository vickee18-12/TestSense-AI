
import requests
import pytest

from services.api_client import (
    APIClientError,
    analyze_report,
)


class FakeResponse:
    def __init__(self, status_code=200, data=None):
        self.status_code = status_code
        self._data = data or {}
        self.ok = 200 <= status_code < 400

    def json(self):
        return self._data


def test_analyze_report_returns_successful_response(monkeypatch):
    expected_result = {
        "total_executions": 3,
        "analysed_failure_count": 1,
    }

    def fake_post(url, files, timeout):
        assert url.endswith("/api/v1/reports/analyze")
        assert timeout == 180
        assert files["file"][0] == "report.json"
        return FakeResponse(data=expected_result)

    monkeypatch.setattr(requests, "post", fake_post)

    result = analyze_report(
        file_name="report.json",
        file_content=b'{"suites": []}',
    )

    assert result == expected_result


def test_analyze_report_rejects_empty_file():
    with pytest.raises(APIClientError, match="empty"):
        analyze_report(
            file_name="report.json",
            file_content=b"",
        )


def test_analyze_report_handles_backend_http_error(monkeypatch):
    def fake_post(url, files, timeout):
        return FakeResponse(
            status_code=400,
            data={"detail": "Invalid Playwright report."},
        )

    monkeypatch.setattr(requests, "post", fake_post)

    with pytest.raises(APIClientError, match="400"):
        analyze_report("report.json", b'{"suites": []}')


def test_analyze_report_handles_connection_error(monkeypatch):
    def fake_post(url, files, timeout):
        raise requests.exceptions.ConnectionError()

    monkeypatch.setattr(requests, "post", fake_post)

    with pytest.raises(APIClientError, match="Unable to connect"):
        analyze_report("report.json", b'{"suites": []}')


def test_analyze_report_handles_timeout(monkeypatch):
    def fake_post(url, files, timeout):
        raise requests.exceptions.Timeout()

    monkeypatch.setattr(requests, "post", fake_post)

    with pytest.raises(APIClientError, match="timed out"):
        analyze_report("report.json", b'{"suites": []}')


def test_analyze_report_handles_invalid_response_json(monkeypatch):
    class InvalidJSONResponse:
        ok = True

        def json(self):
            raise ValueError("Invalid JSON")

    monkeypatch.setattr(
        requests,
        "post",
        lambda *args, **kwargs: InvalidJSONResponse(),
    )

    with pytest.raises(APIClientError, match="invalid JSON"):
        analyze_report("report.json", b'{"suites": []}')


def test_analyze_report_rejects_non_dictionary_response(monkeypatch):
    monkeypatch.setattr(
        requests,
        "post",
        lambda *args, **kwargs: FakeResponse(data=["unexpected"]),
    )

    with pytest.raises(APIClientError, match="unexpected format"):
        analyze_report("report.json", b'{"suites": []}')
