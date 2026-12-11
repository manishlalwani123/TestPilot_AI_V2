from datetime import datetime, timezone
from pathlib import Path
import os
from uuid import uuid4
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, HttpUrl, Field
from config import REPORTS_DIR, SCREENSHOTS_DIR
from automation.scanner import scan_website
from services.security import validate_target
from services.link_checker import check_links
from services.reporting import write_reports
from services.ai_service import explain_failures
from store import set_run, update_run, get_run, list_runs

app = FastAPI(title="TestPilot AI API", version="1.0.0", description="Website quality testing API")

origins = [
    item.strip()
    for item in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,"
        "http://127.0.0.1:5173,"
        "https://testpilotaiv2-frontend.vercel.app,"
        "https://testpilotaiv2-frontend-e3gc2n48i-manishlalwani123s-projects.vercel.app"
    ).split(",")
    if item.strip()
]

app.add_middleware(CORSMiddleware, allow_origins=origins,
                   allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["*"])

class ScanRequest(BaseModel):
    url: str = Field(min_length=4, max_length=2048)


def execute_scan(run_id: str, url: str):
    try:
        update_run(run_id, status="running", stage="Opening website")
        scan = scan_website(url, run_id, SCREENSHOTS_DIR)
        update_run(run_id, stage="Checking links")
        links = check_links(scan["links"])
        passed = sum(1 for item in links if item["status"] == "PASS")
        failed = sum(1 for item in links if item["status"] in {"FAIL", "ERROR"})
        summary = {"total_links": len(links), "passed": passed, "failed": failed,
                   "skipped": sum(1 for item in links if item["status"] == "SKIPPED"),
                   "buttons": len(scan["buttons"]), "forms": len(scan["forms"])}
        result = {"run_id": run_id, "url": url, "scan": scan, "link_results": links,
                  "summary": summary, "created_at": get_run(run_id)["created_at"]}
        update_run(run_id, stage="Generating reports")
        result["reports"] = write_reports(run_id, result, REPORTS_DIR)
        update_run(run_id, stage="AI analysis")
        result["ai_analysis"] = explain_failures(summary, [x for x in links if x["status"] in {"FAIL", "ERROR"}])
        update_run(run_id, status="completed", stage="Completed", result=result)
    except Exception as exc:
        update_run(run_id, status="failed", stage="Failed", error=str(exc)[:500])

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "TestPilot AI"}

@app.post("/api/scans", status_code=202)
def start_scan(payload: ScanRequest, background_tasks: BackgroundTasks):
    try:
        url = validate_target(payload.url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    run_id = uuid4().hex[:12]
    set_run(run_id, {"run_id": run_id, "url": url, "status": "queued", "stage": "Queued",
                     "created_at": datetime.now(timezone.utc).isoformat(), "result": None})
    background_tasks.add_task(execute_scan, run_id, url)
    return {"run_id": run_id, "status": "queued"}

@app.get("/api/scans")
def scans():
    return list_runs()

@app.get("/api/scans/{run_id}")
def scan_detail(run_id: str):
    item = get_run(run_id)
    if not item:
        raise HTTPException(status_code=404, detail="Scan not found")
    return item

@app.get("/api/reports/{filename}")
def download_report(filename: str):
    safe_name = Path(filename).name
    path = REPORTS_DIR / safe_name
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Report not found")
    media = "text/html" if path.suffix == ".html" else "application/json" if path.suffix == ".json" else "text/csv"
    return FileResponse(path, media_type=media, filename=safe_name)

@app.get("/api/screenshots/{filename}")
def screenshot(filename: str):
    path = SCREENSHOTS_DIR / Path(filename).name
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Screenshot not found")
    return FileResponse(path, media_type="image/png")
