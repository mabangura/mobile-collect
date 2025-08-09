from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import pandas as pd, io, base64, json

app = FastAPI(title="DataCollect Pro Importer", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class DryRunResponse(BaseModel):
    rows: int; cols: int; columns: list[str]; missing_required: list[str]; sample: list[dict] | None = None

@app.get("/health")
def health(): return {"ok": True}

@app.post("/import/dryrun")
async def import_dryrun(file: UploadFile = File(...), required_columns: str = Form("[]")):
    content = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(content))
    except Exception:
        try:
            df = pd.read_json(io.BytesIO(content))
        except Exception:
            return JSONResponse({"error": "Unsupported file (CSV/JSON)"}, status_code=400)
    try:
        req = json.loads(required_columns or "[]")
        if not isinstance(req, list): req = []
    except Exception: req = []
    missing = [c for c in req if c not in df.columns]
    sample = df.head(5).to_dict(orient="records")
    return DryRunResponse(rows=int(len(df)), cols=int(len(df.columns)), columns=list(df.columns), missing_required=missing, sample=sample)

@app.post("/import/commit")
async def import_commit(file: UploadFile = File(...), form_id: str = Form(...), mapping: str = Form("{}")):
    _ = await file.read()
    try: mapping_obj = json.loads(mapping or "{}")
    except Exception: mapping_obj = {}
    return {"jobId": "job_mock_001", "formId": form_id, "mapping": mapping_obj, "status": "queued"}

@app.post("/merge/run")
async def merge_run(left: UploadFile = File(...), right: UploadFile = File(...), left_key: str = Form(...), right_key: str = Form(...), how: str = Form("left")):
    lb, rb = await left.read(), await right.read()
    def to_df(b):
        try: return pd.read_csv(io.BytesIO(b))
        except Exception: return pd.read_json(io.BytesIO(b))
    ldf, rdf = to_df(lb), to_df(rb)
    if left_key not in ldf.columns or right_key not in rdf.columns:
        return JSONResponse({"error": "Join keys not found"}, status_code=400)
    merged = ldf.merge(rdf, left_on=left_key, right_on=right_key, how=how)
    out_b64 = base64.b64encode(merged.to_csv(index=False).encode("utf-8")).decode("utf-8")
    lineage = {"left_columns": list(ldf.columns), "right_columns": list(rdf.columns), "merged_columns": list(merged.columns), "how": how, "left_key": left_key, "right_key": right_key, "rows": int(len(merged))}
    return {"report": lineage, "merged_csv_base64": out_b64}
