
import json
import logging
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from starlette.concurrency import run_in_threadpool

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/reports",
    tags=["Reports"],
)

MAX_REPORT_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


def get_analysis_service(request: Request):
    return request.app.state.report_analysis_service


@router.post("/analyze")
async def analyze_report(
    request: Request,
    file: UploadFile = File(...),
):
    """
    Analyse an uploaded Playwright JSON report.
    """

    # 1. Validate the uploaded filename.
    if not file.filename or Path(file.filename).suffix.lower() != ".json":
        raise HTTPException(
            status_code=400,
            detail="Only .json Playwright report files are accepted.",
        )

    # 2. Read at most 10 MB + 1 byte to detect oversized uploads.
    contents = await file.read(MAX_REPORT_SIZE_BYTES + 1)

    if len(contents) > MAX_REPORT_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Report exceeds the maximum allowed size of 10 MB.",
        )

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="Uploaded report is empty.",
        )

    # 3. Validate JSON syntax and basic Playwright report structure.
    try:
        report_data = json.loads(contents)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(
            status_code=400,
            detail="Uploaded file does not contain valid JSON.",
        )

    if not isinstance(report_data, dict):
        raise HTTPException(
            status_code=400,
            detail="Invalid Playwright report: root JSON value must be an object.",
        )

    if not isinstance(report_data.get("suites"), list):
        raise HTTPException(
            status_code=400,
            detail="Invalid Playwright report: 'suites' must be a list.",
        )

    # 4. Save the report temporarily and invoke the analysis service.
    # TemporaryDirectory removes the report after analysis, including on errors.
    with TemporaryDirectory(prefix="testsense-report-") as temp_dir:
        report_path = Path(temp_dir) / "report.json"
        report_path.write_bytes(contents)

        analysis_service = get_analysis_service(request)

        try:
            result = await run_in_threadpool(
                analysis_service.analyze_report,
                report_path,
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=400,
                detail=str(exc),
            ) from exc
        except Exception:
            logger.exception("Unexpected error while analysing Playwright report.")
            raise HTTPException(
                status_code=500,
                detail="An internal error occurred while analysing the report.",
            )

    return result
