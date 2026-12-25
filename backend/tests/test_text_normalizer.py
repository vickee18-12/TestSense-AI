
import pytest

from app.services.text_normalizer import normalize_text


@pytest.mark.parametrize(
    "input_text, expected",
    [
        (
            "Order URL: https://example.com/orders/12345",
            "Order URL: https://example.com/orders/{ID}",
        ),
        (
            "Request ID: 550e8400-e29b-41d4-a716-446655440000",
            "Request ID: {UUID}",
        ),
        (
            "Created at 2026-12-25T10:30:45Z",
            "Created at {TIMESTAMP}",
        ),
        (
            "Timeout 30000ms exceeded",
            "Timeout 30000ms exceeded",
        ),
        (
            "Expected status 500 but received 404",
            "Expected status 500 but received 404",
        ),
        (
            "locator('#login-button') not found",
            "locator('#login-button') not found",
        ),
    ],
)
def test_normalize_text(input_text, expected):
    assert normalize_text(input_text) == expected


def test_normalize_none():
    assert normalize_text(None) == ""


def test_normalize_empty_string():
    assert normalize_text("") == ""


def test_normalize_preserves_assertion_message():
    message = "Expected 5 items but received 3"

    assert normalize_text(message) == message
