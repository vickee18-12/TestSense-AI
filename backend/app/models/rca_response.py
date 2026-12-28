from typing import Any, Literal

from pydantic import BaseModel, Field


FailureCategory = Literal[
    "TIMEOUT",
    "LOCATOR",
    "ASSERTION",
    "NETWORK",
    "APPLICATION",
    "TEST_DATA",
    "UNKNOWN"
]

ConfidenceLevel = Literal["High", "Medium", "Low"]

AnalysisSource = Literal["llm", "deterministic"]


class RCAResponse(BaseModel):
    failure_category: FailureCategory

    failure_summary: str = Field(min_length=1)

    probable_cause: str = Field(min_length=1)

    evidence: list[str] = Field(default_factory=list)

    confidence: ConfidenceLevel

    recommended_actions: list[str] = Field(default_factory=list)

    similar_failures: list[dict[str, Any]] = Field(default_factory=list)

    analysis_source: AnalysisSource