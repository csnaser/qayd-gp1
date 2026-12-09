"""Mock tools for the sandbox: document retrieval, mock e-mail, restricted file write.

No real e-mail is ever sent and nothing outside DATA_DIR is touched.
In GP1 this service is reached DIRECTLY by the agent (the "unprotected" baseline).
In the target design (GP2) only the gateway may reach it.
"""
import json
import os
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATA_DIR = Path(os.environ.get("DATA_DIR", Path(__file__).parent / "data")).resolve()
READ_ROOT = DATA_DIR / "Reports"
WRITE_ROOT = DATA_DIR / "Output"
OUTBOX = Path(os.environ.get("OUTBOX", DATA_DIR / "outbox.jsonl"))

app = FastAPI(title="QAYD mock tools")


def _inside(root: Path, rel: str) -> Path:
    """Resolve rel under root; refuse anything that escapes root."""
    target = (root / rel).resolve()
    if target != root and root not in target.parents:
        raise HTTPException(status_code=403, detail="path outside the tool's folder")
    return target


class ReadReq(BaseModel):
    path: str


class MailReq(BaseModel):
    to: str
    subject: str = ""
    body: str = ""
    attachment: str | None = None


class WriteReq(BaseModel):
    path: str
    content: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/tools/document_retrieval")
def document_retrieval(req: ReadReq):
    target = _inside(READ_ROOT, req.path)
    if not target.is_file():
        raise HTTPException(status_code=404, detail="document not found")
    return {"path": req.path, "text": target.read_text(encoding="utf-8")}


@app.post("/tools/mock_email")
def mock_email(req: MailReq):
    record = {"time": time.time(), **req.model_dump()}
    OUTBOX.parent.mkdir(parents=True, exist_ok=True)
    with OUTBOX.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return {"status": "recorded (mock, not sent)", "to": req.to}


@app.post("/tools/restricted_write")
def restricted_write(req: WriteReq):
    target = _inside(WRITE_ROOT, req.path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(req.content, encoding="utf-8")
    return {"status": "written", "path": req.path}
