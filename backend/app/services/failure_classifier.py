import re

FAILURE_RULES = [
    {
        "category": "TIMEOUT",
        "patterns": [
            r"timeouterror",
            r"timeout exceeded",
            r"timed out",
            r"exceeded.*timeout",
            r"timeout.*exceeded",
        ],
        "confidence": 0.95,
        "reason": "The error contains a timeout signature.",
    },
    {
        "category": "LOCATOR",
        "patterns": [
            r"strict mode violation",
            r"locator.*not found",
            r"resolved to 0 elements",
            r"no element matches",
            r"element not found",
            r"failed to find element",
        ],
        "confidence": 0.95,
        "reason": "The error indicates a locator or element resolution problem.",
    },
    {
        "category": "ASSERTION",
        "patterns": [
            r"assertionerror",
            r"assertion failed",
            r"expect\(.*\)",
            r"tohave(text|value|count|attribute)",
            r"tobe(visible|hidden|enabled|disabled|checked)",
            r"toequal",
            r"tobe",
        ],
        "confidence": 0.90,
        "reason": "The error indicates that an assertion did not pass.",
    },
    {
        "category": "NETWORK",
        "patterns": [
            r"net::err_",
            r"econnrefused",
            r"econnreset",
            r"enotfound",
            r"err_connection",
            r"network error",
            r"request failed",
            r"socket hang up",
        ],
        "confidence": 0.95,
        "reason": "The error indicates a network or connection failure.",
    },
    {
        "category": "APPLICATION",
        "patterns": [
            r"internal server error",
            r"application error",
            r"application crashed",
            r"application.*unexpected exception",
            r"http[/ ]5\d\d",
            r"status code 5\d\d",
            r"unhandled exception",
            r"server error",
        ],
        "confidence": 0.90,
        "reason": "The error indicates a server-side or application failure.",
    },
    {
        "category": "TEST_DATA",
        "patterns": [
            r"invalid test data",
            r"missing test data",
            r"test data not found",
            r"invalid credentials",
            r"missing required test field",
        ],
        "confidence": 0.85,
        "reason": "The error indicates missing or invalid test data.",
    },
]


def classify_failure(error_message: str | None) -> dict:
    """
    Classify a Playwright failure using deterministic rules.

    Confidence is a heuristic score, not a statistically
    calibrated probability.
    """

    if not isinstance(error_message, str) or not error_message.strip():
        return {
            "category": "UNKNOWN",
            "confidence": 0.0,
            "reason": "No usable error message was provided.",
            "matched_rule": None,
        }

    normalized_message = error_message.lower()

    for rule in FAILURE_RULES:
        for pattern in rule["patterns"]:
            if re.search(pattern, normalized_message):
                return {
                    "category": rule["category"],
                    "confidence": rule["confidence"],
                    "reason": rule["reason"],
                    "matched_rule": pattern,
                }

    return {
        "category": "UNKNOWN",
        "confidence": 0.0,
        "reason": "No known failure pattern matched the error message.",
        "matched_rule": None,
    }
