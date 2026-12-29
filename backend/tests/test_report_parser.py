
import json

import pytest

from pathlib import Path

from app.services.report_parser import parse_report

from app.services.report_parser import (
    load_report,
    collect_specs,
    extract_test_executions,
)


def test_load_report_success(tmp_path):
    report_data = {
        "config": {"version": "1.66.1"},
        "suites": [],
        "stats": {"expected": 2, "unexpected": 0},
    }

    report_file = tmp_path / "report.json"
    report_file.write_text(json.dumps(report_data), encoding="utf-8")

    report = load_report(report_file)

    assert report["config"]["version"] == "1.66.1"
    assert isinstance(report["suites"], list)


def test_load_report_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_report("non-existent-report.json")


def test_load_report_invalid_json(tmp_path):
    report_file = tmp_path / "invalid.json"
    report_file.write_text("{ invalid json }", encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid JSON"):
        load_report(report_file)


def test_load_report_invalid_structure(tmp_path):
    report_file = tmp_path / "invalid-structure.json"
    report_file.write_text(json.dumps(["not", "a", "report"]), encoding="utf-8")

    with pytest.raises(ValueError, match="expected a JSON object"):
        load_report(report_file)


def test_collect_specs_from_nested_suites():
    suites = [
        {
            "title": "UI Tests",
            "specs": [{"title": "Login Test"}],
            "suites": [
                {
                    "title": "Search Tests",
                    "specs": [{"title": "Search Test"}],
                    "suites": [],
                }
            ],
        }
    ]

    specs = collect_specs(suites)

    assert len(specs) == 2
    assert specs[0]["title"] == "Login Test"
    assert specs[1]["title"] == "Search Test"


def test_extract_test_executions_preserves_retry_attempts():
    specs = [
        {
            "title": "Search Test",
            "file": "tests/search.spec.js",
            "tests": [
                {
                    "projectName": "chromium",
                    "expectedStatus": "passed",
                    "status": "flaky",
                    "results": [
                        {
                            "status": "failed",
                            "retry": 0,
                            "duration": 30000,
                            "errors": [{"message": "Timeout"}],
                        },
                        {
                            "status": "passed",
                            "retry": 1,
                            "duration": 4500,
                            "errors": [],
                        },
                    ],
                }
            ],
        }
    ]

    executions = extract_test_executions(specs)

    assert len(executions) == 1

    execution = executions[0]

    assert execution["test_title"] == "Search Test"
    assert execution["project"] == "chromium"
    assert execution["overall_status"] == "flaky"
    assert len(execution["attempts"]) == 2
    assert execution["attempts"][0]["status"] == "failed"
    assert execution["attempts"][1]["status"] == "passed"



def test_extract_errors_with_multiple_errors():
    from app.services.report_parser import extract_errors

    errors = [
        {
            "message": "TimeoutError: locator.click timed out",
            "stack": "at tests/search.spec.js:45",
            "location": {"file": "tests/search.spec.js", "line": 45},
        },
        {
            "message": "Expected element to be visible",
        },
    ]

    extracted = extract_errors(errors)

    assert len(extracted) == 2
    assert extracted[0]["message"] == "TimeoutError: locator.click timed out"
    assert extracted[0]["location"]["line"] == 45
    assert extracted[1]["message"] == "Expected element to be visible"
    assert extracted[1]["stack"] is None


def test_extract_errors_with_string_error():
    from app.services.report_parser import extract_errors

    extracted = extract_errors(["Unexpected test failure"])

    assert len(extracted) == 1
    assert extracted[0]["message"] == "Unexpected test failure"


def test_parse_report_returns_normalized_report(tmp_path):

    report_data = {
        "config": {"version": "1.66.1"},
        "stats": {
            "expected": 0,
            "unexpected": 1,
            "skipped": 0,
            "flaky": 0,
            "duration": 30000,
        },
        "suites": [
            {
                "title": "Search Tests",
                "file": "tests/search.spec.js",
                "specs": [
                    {
                        "title": "Search product",
                        "file": "tests/search.spec.js",
                        "tests": [
                            {
                                "projectName": "chromium",
                                "expectedStatus": "passed",
                                "status": "unexpected",
                                "results": [
                                    {
                                        "status": "failed",
                                        "retry": 0,
                                        "duration": 30000,
                                        "errors": [
                                            {
                                                "message": "TimeoutError",
                                                "stack": "at search.spec.js:45",
                                            }
                                        ],
                                    }
                                ],
                            }
                        ],
                    }
                ],
                "suites": [],
            }
        ],
    }

    report_file = tmp_path / "report.json"
    report_file.write_text(json.dumps(report_data), encoding="utf-8")

    result = parse_report(report_file)

    assert result["metadata"]["playwright_version"] == "1.66.1"
    assert result["summary"]["unexpected"] == 1
    assert result["total_specs"] == 1
    assert result["total_executions"] == 1

    test = result["tests"][0]

    assert test["test_title"] == "Search product"
    assert test["overall_status"] == "unexpected"
    assert test["attempts"][0]["status"] == "failed"
    assert test["attempts"][0]["errors"][0]["message"] == "TimeoutError"



def test_collect_specs_from_empty_suites():
    from app.services.report_parser import collect_specs

    assert collect_specs([]) == []


def test_extract_execution_without_results():
    from app.services.report_parser import extract_test_executions

    specs = [
        {
            "title": "Login Test",
            "file": "tests/login.spec.js",
            "tests": [
                {
                    "projectName": "chromium",
                    "expectedStatus": "passed",
                    "status": "unexpected",
                    "results": [],
                }
            ],
        }
    ]

    executions = extract_test_executions(specs)

    assert len(executions) == 1
    assert executions[0]["test_title"] == "Login Test"
    assert executions[0]["attempts"] == []


def test_extract_errors_with_missing_or_invalid_data():
    from app.services.report_parser import extract_errors

    assert extract_errors([]) == []
    assert extract_errors(None) == []
    assert extract_errors("invalid error data") == []



def test_parse_actual_baseline_report():
    project_root = Path(__file__).resolve().parents[2]
    report_path = project_root / "sample-reports" / "sample-report.json"

    result = parse_report(report_path)

    assert result["metadata"]["playwright_version"] is not None
    assert result["total_specs"] > 0
    assert result["total_executions"] > 0
    assert isinstance(result["tests"], list)
    assert isinstance(result["summary"], dict)


def test_parser_classifies_failure_errors():
    from app.services.report_parser import parse_report

    report_data = {
        "config": {"version": "1.66.1"},
        "stats": {"unexpected": 1},
        "suites": [
            {
                "title": "Search Tests",
                "specs": [
                    {
                        "title": "Search product",
                        "file": "tests/search.spec.js",
                        "tests": [
                            {
                                "projectName": "chromium",
                                "expectedStatus": "passed",
                                "status": "unexpected",
                                "results": [
                                    {
                                        "status": "failed",
                                        "retry": 0,
                                        "duration": 30000,
                                        "errors": [
                                            {
                                                "message": (
                                                    "TimeoutError: locator.click: "
                                                    "Timeout 30000ms exceeded."
                                                )
                                            }
                                        ],
                                    }
                                ],
                            }
                        ],
                    }
                ],
                "suites": [],
            }
        ],
    }

    import json
    from pathlib import Path

    import tempfile

    with tempfile.TemporaryDirectory() as temp_dir:
        report_path = Path(temp_dir) / "report.json"
        report_path.write_text(
            json.dumps(report_data),
            encoding="utf-8",
        )

        result = parse_report(report_path)

    attempt = result["tests"][0]["attempts"][0]

    assert attempt["status"] == "failed"
    assert len(attempt["errors"]) == 1
    assert len(attempt["failure_analysis"]) == 1
    assert attempt["failure_analysis"][0]["category"] == "TIMEOUT"


def test_extract_test_executions_supports_singular_error_object():

    specs = [
        {
            "title": "Search product",
            "file": "tests/search.spec.js",
            "tests": [
                {
                    "projectName": "chromium",
                    "expectedStatus": "passed",
                    "status": "unexpected",
                    "results": [
                        {
                            "status": "failed",
                            "retry": 0,
                            "duration": 30000,
                            "error": {
                                "message": (
                                    "Test timeout of 30000ms exceeded. "
                                    "Locator.click: Timeout 30000ms exceeded."
                                ),
                                "stack": (
                                    "Error: Test timeout exceeded\n"
                                    "at tests/search.spec.js:24:35"
                                )
                            }
                        }
                    ]
                }
            ]
        }
    ]

    executions = extract_test_executions(specs)

    attempt = executions[0]["attempts"][0]

    assert len(attempt["errors"]) == 1

    assert "Locator.click" in attempt["errors"][0]["message"]

    assert "tests/search.spec.js" in attempt["errors"][0]["stack"]

    assert len(attempt["failure_analysis"]) == 1

    assert attempt["failure_analysis"][0]["category"] == "TIMEOUT"



def test_collect_specs_inherits_file_from_parent_suite():

    from app.services.report_parser import collect_specs

    suites = [
        {
            "title": "Root Suite",
            "file": "tests/ecommerce.spec.js",
            "suites": [
                {
                    "title": "Login Suite",
                    "specs": [
                        {
                            "title": "should login",
                            "tests": [],
                        }
                    ],
                }
            ],
        }
    ]

    specs = collect_specs(suites)

    assert len(specs) == 1
    assert specs[0]["file"] == "tests/ecommerce.spec.js"


def test_collect_specs_prefers_nearest_parent_file():

    from app.services.report_parser import collect_specs

    suites = [
        {
            "file": "tests/ecommerce.spec.js",
            "suites": [
                {
                    "file": "tests/cart.spec.js",
                    "specs": [
                        {
                            "title": "should add product",
                            "tests": [],
                        }
                    ],
                }
            ],
        }
    ]

    specs = collect_specs(suites)

    assert specs[0]["file"] == "tests/cart.spec.js"
