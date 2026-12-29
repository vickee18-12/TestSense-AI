
import json
from pathlib import Path
from app.services.failure_classifier import classify_failure

def load_report(report_path: str | Path) -> dict:
    """
    Load a Playwright JSON report from disk.

    Args:
        report_path: Path to the Playwright JSON report.

    Returns:
        The parsed report as a Python dictionary.

    Raises:
        FileNotFoundError: If the report file does not exist.
        ValueError: If the JSON is invalid or has an unexpected structure.
    """

    path = Path(report_path)

    if not path.exists():
        raise FileNotFoundError(f"Report file not found: {path}")

    if not path.is_file():
        raise ValueError(f"Report path is not a file: {path}")

    try:
        with path.open("r", encoding="utf-8") as file:
            report = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON in report file: {path}"
        ) from exc

    if not isinstance(report, dict):
        raise ValueError("Invalid Playwright report: expected a JSON object.")

    if not isinstance(report.get("suites"), list):
        raise ValueError(
            "Invalid Playwright report: 'suites' must be a list."
        )

    return report

def collect_specs(suites: list, parent_file: str | None = None) -> list:
    """
    Recursively collect test specs while preserving their source file.
    """

    all_specs = []

    for suite in suites:
        if not isinstance(suite, dict):
            continue

        # Use the current suite's file, or inherit from its parent.
        current_file = suite.get("file") or parent_file

        specs = suite.get("specs", [])

        if isinstance(specs, list):
            for spec in specs:
                if isinstance(spec, dict):
                    spec_with_file = {
                        **spec,
                        "file": spec.get("file") or current_file,
                    }
                    all_specs.append(spec_with_file)

        nested_suites = suite.get("suites", [])

        if isinstance(nested_suites, list):
            all_specs.extend(
                collect_specs(
                    nested_suites,
                    parent_file=current_file,
                )
            )

    return all_specs


def extract_test_executions(specs: list) -> list:
    """
    Extract test executions and their individual attempts
    from collected Playwright specs.

    Args:
        specs: Flat list of Playwright spec objects.

    Returns:
        A list of normalized test execution records.
    """

    executions = []

    for spec in specs:
        if not isinstance(spec, dict):
            continue

        test_entries = spec.get("tests", [])

        if not isinstance(test_entries, list):
            continue

        for test in test_entries:
            if not isinstance(test, dict):
                continue

            attempts = test.get("results", [])

            if not isinstance(attempts, list):
                attempts = []

            execution = {
                "test_title": spec.get("title"),
                "test_file": spec.get("file"),
                "project": test.get("projectName"),
                "expected_status": test.get("expectedStatus"),
                "overall_status": test.get("status"),
                "attempts": []
            }

            
            for attempt in attempts:
                if not isinstance(attempt, dict):
                    continue

                # Support both Playwright's singular "error" object
                # and the existing "errors" list format.

                raw_errors = attempt.get("errors", [])

                if not isinstance(raw_errors, list):
                    raw_errors = []

                single_error = attempt.get("error")

                if isinstance(single_error, (dict, str)):
                    raw_errors = [single_error, *raw_errors]

                normalized_errors = extract_errors(raw_errors)

                failure_analysis = [
                    classify_failure(error.get("message"))
                    for error in normalized_errors
                ]

                execution["attempts"].append({
                    "status": attempt.get("status"),
                    "retry": attempt.get("retry", 0),
                    "duration_ms": attempt.get("duration", 0),
                    "errors": normalized_errors,
                    "failure_analysis": failure_analysis,
                })


            executions.append(execution)

    return executions


def extract_errors(errors: list) -> list:
    """
    Normalize error information from a Playwright test attempt.

    Returns:
        A list of dictionaries containing available error details.
    """

    extracted_errors = []

    if not isinstance(errors, list):
        return extracted_errors

    for error in errors:
        if isinstance(error, dict):
            error_details = {
                "message": error.get("message"),
                "stack": error.get("stack"),
                "location": error.get("location"),
                "snippet": error.get("snippet"),
                "value": error.get("value"),
            }

            extracted_errors.append(error_details)

        elif isinstance(error, str):
            extracted_errors.append({
                "message": error,
                "stack": None,
                "location": None,
                "snippet": None,
                "value": None,
            })

    return extracted_errors


def parse_report(report_path: str | Path) -> dict:
    """
    Parse a Playwright JSON report into a normalized structure.

    Returns:
        A dictionary containing report metadata, summary,
        and normalized test executions.
    """

    report = load_report(report_path)

    config = report.get("config", {})
    if not isinstance(config, dict):
        config = {}

    stats = report.get("stats", {})
    if not isinstance(stats, dict):
        stats = {}

    specs = collect_specs(report["suites"])
    executions = extract_test_executions(specs)

    return {
        "metadata": {
            "playwright_version": config.get("version"),
        },
        "summary": stats,
        "total_specs": len(specs),
        "total_executions": len(executions),
        "tests": executions,
    }
