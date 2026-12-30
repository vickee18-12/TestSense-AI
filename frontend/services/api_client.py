
import os

import requests


DEFAULT_API_URL = "http://127.0.0.1:8000"
REQUEST_TIMEOUT = 180


class APIClientError(Exception):
    """Raised when the FastAPI backend request fails."""


def get_api_base_url() -> str:
    return os.getenv("TESTSENSE_API_URL", DEFAULT_API_URL).rstrip("/")


def analyze_report(
    file_name: str,
    file_content: bytes,
) -> dict:
    """
    Upload a Playwright JSON report and return its analysis.

    Args:
        file_name: Name of the uploaded JSON report.
        file_content: Raw bytes of the report.

    Returns:
        Structured report analysis returned by FastAPI.

    Raises:
        APIClientError: If the backend request fails or returns invalid data.
    """

    if not file_content:
        raise APIClientError("The uploaded report is empty.")

    api_url = f"{get_api_base_url()}/api/v1/reports/analyze"

    files = {
        "file": (
            file_name,
            file_content,
            "application/json",
        )
    }

    try:
        response = requests.post(
            api_url,
            files=files,
            timeout=REQUEST_TIMEOUT,
        )

    except requests.exceptions.Timeout as exc:
        raise APIClientError(
            "The analysis request timed out. Please try again."
        ) from exc

    except requests.exceptions.ConnectionError as exc:
        raise APIClientError(
            "Unable to connect to the TestSense AI backend. "
            "Make sure FastAPI is running."
        ) from exc

    except requests.exceptions.RequestException as exc:
        raise APIClientError(
            f"An error occurred while communicating with the backend: {exc}"
        ) from exc

    # Handle HTTP errors returned by FastAPI.
    if not response.ok:
        try:
            error_data = response.json()
            error_message = error_data.get(
                "detail",
                "The backend request failed.",
            )
        except (ValueError, AttributeError):
            error_message = "The backend returned an unexpected error."

        raise APIClientError(
            f"Backend error ({response.status_code}): {error_message}"
        )

    # Validate the successful response.
    try:
        result = response.json()
    except ValueError as exc:
        raise APIClientError(
            "The backend returned an invalid JSON response."
        ) from exc

    if not isinstance(result, dict):
        raise APIClientError(
            "The backend response has an unexpected format."
        )

    return result
