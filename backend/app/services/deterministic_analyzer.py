from typing import Any

from app.services.failure_classifier import classify_failure


class DeterministicAnalyzer:

    ANALYSIS_RULES = {
        "TIMEOUT": {
            "probable_cause": (
                "The expected operation or element did not become "
                "available within the configured timeout."
            ),
            "recommended_actions": [
                "Verify that the target locator identifies the expected element.",
                "Check whether the page and relevant content have finished loading.",
                "Check whether the element is visible, enabled, and actionable.",
                "Review the timeout configuration and investigate why the operation is slow.",
            ],
            "confidence": "Medium",
        },
        "LOCATOR": {
            "probable_cause": (
                "The test may be using an incorrect, ambiguous, " "or outdated locator."
            ),
            "recommended_actions": [
                "Inspect the current DOM and verify the locator.",
                "Prefer accessible roles and labels where appropriate.",
                "Check whether the locator matches multiple elements.",
                "Use Playwright Inspector or locator debugging to investigate.",
            ],
            "confidence": "Medium",
        },
        "ASSERTION": {
            "probable_cause": (
                "The actual application state did not satisfy "
                "the expected assertion."
            ),
            "recommended_actions": [
                "Compare the expected and actual values.",
                "Verify the application state before making the assertion.",
                "Check whether the assertion is evaluating the correct element.",
                "Investigate whether the failure is caused by application behaviour or test expectations.",
            ],
            "confidence": "Medium",
        },
        "NETWORK": {
            "probable_cause": (
                "A network request or response may have failed, "
                "timed out, or returned an unexpected result."
            ),
            "recommended_actions": [
                "Inspect the failed network request and response.",
                "Verify API availability and response status.",
                "Check network connectivity and request timeouts.",
                "Review whether the test depends on an external service.",
            ],
            "confidence": "Medium",
        },
        "APPLICATION": {
            "probable_cause": (
                "The application may have encountered an unexpected "
                "runtime or server-side error."
            ),
            "recommended_actions": [
                "Inspect browser console errors.",
                "Review application and server logs.",
                "Check the failed page operation and application state.",
                "Determine whether the issue is reproducible outside the test.",
            ],
            "confidence": "Medium",
        },
        "TEST_DATA": {
            "probable_cause": (
                "The test may be using missing, invalid, stale, "
                "or unexpected test data."
            ),
            "recommended_actions": [
                "Verify the test input and expected data.",
                "Check whether prerequisite data was created successfully.",
                "Review data cleanup and test isolation.",
                "Confirm that the test environment contains the expected records.",
            ],
            "confidence": "Medium",
        },
        "UNKNOWN": {
            "probable_cause": (
                "The available failure information is insufficient "
                "to determine a probable root cause."
            ),
            "recommended_actions": [
                "Inspect the complete Playwright error message.",
                "Review the failed test and relevant application logs.",
                "Check browser console and network activity.",
                "Collect additional debugging evidence before assigning a root cause.",
            ],
            "confidence": "Low",
        },
    }

    def analyze(self, failure: dict[str, Any]) -> dict[str, Any]:

        if not isinstance(failure, dict) or not failure:
            raise ValueError("Failure must be a non-empty dictionary.")

        error_text = self._extract_error_text(failure)

        if not error_text:
            raise ValueError("Failure does not contain error information.")

        classification = classify_failure(error_text)

        category = classification["category"]

        rules = self.ANALYSIS_RULES.get(category, self.ANALYSIS_RULES["UNKNOWN"])

        return {
            "failure_category": category,
            "probable_cause": rules["probable_cause"],
            "evidence": error_text,
            "confidence": rules["confidence"],
            "classifier_confidence": classification["confidence"],
            "classification_reason": classification["reason"],
            "matched_rule": classification["matched_rule"],
            "recommended_actions": rules["recommended_actions"],
            "analysis_source": "deterministic",
        }

    @staticmethod
    def _extract_error_text(failure: dict[str, Any]) -> str:

        preferred_fields = ["error", "message", "stack", "error_message"]

        error_parts = []

        for field in preferred_fields:
            value = failure.get(field)

            if isinstance(value, str) and value.strip():
                error_parts.append(value.strip())

        return "\n".join(error_parts)
