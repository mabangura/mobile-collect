from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import pandas as pd, io, base64, json

app = FastAPI(title="DataCollect Pro Cleaner", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class ZScoreOutliers(BaseModel):
    columns: list[str]
    threshold: float = 3.0

class BoundsRule(BaseModel):
    column: str
    min: float | None = None
    max: float | None = None

class Ruleset(BaseModel):
    drop_duplicates: list[str] | None = None
    fillna: dict[str, str | float | int] | None = None
    zscore_outliers: ZScoreOutliers | None = None
    bounds_check: list[BoundsRule] | None = None

def decode_to_df(file_bytes: bytes) -> pd.DataFrame:
    try:
        return pd.read_csv(io.BytesIO(file_bytes))
    except Exception:
        return pd.read_json(io.BytesIO(file_bytes))

@app.get("/health")
def health(): return {"ok": True}

@app.get("/rulesets")
def rulesets_example():
    return {"example": {"drop_duplicates":["submission_id"],"fillna":{"village":"UNKNOWN"},"zscore_outliers":{"columns":["age","plot_size_ha"],"threshold":3.0},"bounds_check":[{"column":"gps_lat","min":-90,"max":90},{"column":"gps_lon","min":-180,"max":180}]}}

@app.post("/clean/run")
async def clean_run(file: UploadFile = File(...), rules: str = Form("{}"), preview_only: str = Form("true")):
    content = await file.read()
    df = decode_to_df(content)
    try:
        ruleset = Ruleset(**json.loads(rules or "{}"))
    except Exception as e:
        return JSONResponse({"error": f"Invalid rules JSON: {e}"}, status_code=400)

    before = len(df); report = {"before_rows": int(before), "actions": []}

    if ruleset.drop_duplicates:
        dupe = df.duplicated(subset=ruleset.drop_duplicates).sum()
        df = df.drop_duplicates(subset=ruleset.drop_duplicates)
        report["actions"].append({"drop_duplicates": int(dupe)})

    if ruleset.fillna:
        for col, val in ruleset.fillna.items():
            if col in df.columns:
                n = df[col].isna().sum()
                df[col] = df[col].fillna(val)
                report["actions"].append({"fillna": {col: int(n)}})

    if ruleset.zscore_outliers and ruleset.zscore_outliers.columns:
        flagged = {}
        for c in [c for c in ruleset.zscore_outliers.columns if c in df.columns]:
            s = pd.to_numeric(df[c], errors="coerce")
            z = (s - s.mean()) / s.std(ddof=0) if s.std(ddof=0) != 0 else (s*0)
            mask = z.abs() > ruleset.zscore_outliers.threshold
            flagged[c] = int(mask.sum())
            if preview_only.lower() != "true":
                df = df[~mask]
        report["actions"].append({"zscore_outliers": flagged})

    if ruleset.bounds_check:
        total = 0
        for r in ruleset.bounds_check:
            if r.column in df.columns:
                s = pd.to_numeric(df[r.column], errors="coerce")
                ok = (s >= (r.min if r.min is not None else s.min())) & (s <= (r.max if r.max is not None else s.max()))
                total += int((~ok).sum())
                if preview_only.lower() != "true":
                    df = df[ok]
        report["actions"].append({"bounds_check_flagged": total})

    after = len(df); report["after_rows"] = int(after); report["rows_changed"] = int(before - after)
    out_b64 = base64.b64encode(df.to_csv(index=False).encode("utf-8")).decode("utf-8")
    return {"report": report, "cleaned_csv_base64": out_b64}
