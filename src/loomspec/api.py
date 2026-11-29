from pathlib import Path
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from .cases import csv_receipt, list_cases, load_case
from .workflow import run_case

app = FastAPI(title="织厂坯布订单找机", version="1.0")
resources = Path(__file__).parent / "web"
app.mount("/static", StaticFiles(directory=resources), name="workbench")


def loom_shift_case(key: str) -> dict:
    try:
        return load_case(key)
    except KeyError as cause:
        raise HTTPException(status_code=404, detail=f"场景 {key} 无效") from cause


Case = Annotated[dict, Depends(loom_shift_case)]


@app.get("/", include_in_schema=False)
def weave_order_index():
    return FileResponse(resources / "index.html")


@app.get("/healthz")
def status_info():
    return {"project": app.title, "status": "ok"}


@app.get("/api/scenarios")
def loom_shift_overview():
    return dict(items=list_cases())


@app.get("/api/scenarios/{key}")
def weave_order_defaults(case: Case):
    return case.get("request")


@app.post("/api/search")
def recalculate_beam_threshold(case: dict):
    try:
        record = run_case(case)
    except ValueError as problem:
        raise HTTPException(status_code=422, detail=str(problem)) from None
    return record


@app.get("/api/replay/{key}")
def machine_load_default(case: Case):
    return recalculate_beam_threshold(case)


@app.post("/api/replay/{key}")
def machine_load_revised(case: Case, request: dict):
    return recalculate_beam_threshold({**case, "request": request})


def mill_dispatch_download(result: dict):
    buffer = iter((csv_receipt(result),))
    return StreamingResponse(
        buffer,
        media_type="text/csv",
        headers={
            "X-Replay-SHA256": result["digest"],
            "Content-Disposition": 'attachment; filename="loomspec-ticket.csv"',
        },
    )


@app.get("/api/evidence/{key}")
def mill_dispatch_fixed(case: Case):
    return mill_dispatch_download(machine_load_default(case))


@app.post("/api/evidence/{key}")
def mill_dispatch_revised(case: Case, request: dict):
    return mill_dispatch_download(machine_load_revised(case, request))
