
import re



NORMALIZATION_RULES = [
    # UUIDs
    (
        r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-"
        r"[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
        r"[0-9a-fA-F]{12}\b",
        "{UUID}",
    ),

    # ISO 8601 timestamps
    (
        r"\b\d{4}-\d{2}-\d{2}T"
        r"\d{2}:\d{2}:\d{2}"
        r"(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?\b",
        "{TIMESTAMP}",
    ),

    # Numeric IDs in URL paths
    (
        r"(?<=/)\d+(?=/|$)",
        "{ID}",
    ),

    # Windows absolute paths
    (
        r"\b[A-Za-z]:\\(?:[^\\\s]+\\)*[^\\\s]*",
        "{PATH}",
    ),

    # Unix absolute paths beginning at a whitespace boundary
    # This avoids accidentally matching URL paths.
    (
        r"(?<!\S)/(?:[^/\s]+/)*[^/\s]+",
        "{PATH}",
    ),
]

ANSI_ESCAPE_PATTERN = re.compile(
    r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])"
)

# Handles ANSI sequences whose ESC character was replaced
# with the Unicode replacement character (�).
CORRUPTED_ANSI_PATTERN = re.compile(
    r"\uFFFD\[[0-?]*[ -/]*[@-~]"
)

def normalize_text(text: str | None) -> str:
    """
    Normalize dynamic values in failure text.

    The function preserves diagnostic information such as
    locator names, assertion messages, status codes and
    timeout durations.
    """

    if not isinstance(text, str) or not text.strip():
        return ""

    normalized_text = strip_ansi_codes(text)

    for pattern, replacement in NORMALIZATION_RULES:
        normalized_text = re.sub(
            pattern,
            replacement,
            normalized_text,
        )

    return normalized_text


def strip_ansi_codes(text: str) -> str:
    """Remove actual and corrupted ANSI formatting sequences."""
    text = ANSI_ESCAPE_PATTERN.sub("", text)
    text = CORRUPTED_ANSI_PATTERN.sub("", text)
    return text