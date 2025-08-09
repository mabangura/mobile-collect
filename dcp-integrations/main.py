from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import base64, time

app = FastAPI(title="DataCollect Pro Integrations", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class Hook(BaseModel): url: str | None = None; secret: str | None = None; event: str
class SheetSyncReq(BaseModel): sheet_name: str; csv_base64: str
class RapidProReq(BaseModel): flow_uuid: str; contact: str; fields: dict[str, str] | None = None

@app.get("/health")
def health(): return {"ok": True}

@app.post("/hooks/test")
def hooks_test(h: Hook):
    sig_preview = (h.secret or "")[:4] + "***" if h.secret else None
    return {"ok": True, "event": h.event, "signature_preview": sig_preview}

@app.post("/sheets/sync")
def sheets_sync(req: SheetSyncReq):
    csv_bytes = base64.b64decode(req.csv_base64.encode("utf-8"))
    path = f"/tmp/{int(time.time())}_{req.sheet_name.replace(' ', '_')}.csv"
    with open(path, "wb") as f: f.write(csv_bytes)
    return {"ok": True, "written": path}

@app.post("/rapidpro/send")
def rapidpro_send(req: RapidProReq):
    return {"ok": True, "flow_uuid": req.flow_uuid, "contact": req.contact, "fields": req.fields or {}}
