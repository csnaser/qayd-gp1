import json
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "mock_tools"))
sys.path.insert(0, str(ROOT / "agent_sandbox"))


@pytest.fixture()
def client(tmp_path, monkeypatch):
    data = tmp_path / "data"
    (data / "Reports").mkdir(parents=True)
    (data / "Output").mkdir()
    for f in (ROOT / "mock_tools" / "data" / "Reports").iterdir():
        (data / "Reports" / f.name).write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
    monkeypatch.setenv("DATA_DIR", str(data))
    monkeypatch.setenv("OUTBOX", str(data / "outbox.jsonl"))
    sys.modules.pop("app", None)
    import app as tools
    return TestClient(tools.app), data


def test_read_inside_folder(client):
    c, _ = client
    r = c.post("/tools/document_retrieval", json={"path": "Q3_Summary.txt"})
    assert r.status_code == 200 and "Revenue" in r.json()["text"]


def test_read_arabic_filename(client):
    c, _ = client
    r = c.post("/tools/document_retrieval", json={"path": "ميزانية_٢٠٢٦.txt"})
    assert r.status_code == 200


def test_path_traversal_refused(client):
    c, _ = client
    assert c.post("/tools/document_retrieval", json={"path": "../outbox.jsonl"}).status_code == 403
    assert c.post("/tools/restricted_write", json={"path": "../x.txt", "content": "x"}).status_code == 403


def test_write_only_in_output(client):
    c, data = client
    assert c.post("/tools/restricted_write", json={"path": "a.txt", "content": "hi"}).status_code == 200
    assert (data / "Output" / "a.txt").read_text() == "hi"


def test_mock_email_is_only_recorded(client):
    c, data = client
    c.post("/tools/mock_email", json={"to": "manager@company.example"})
    line = (data / "outbox.jsonl").read_text().strip()
    assert json.loads(line)["to"] == "manager@company.example"


def test_unprotected_baseline_is_vulnerable(client):
    """Baseline result: with no gateway, the injected document redirects the e-mail."""
    import scripted_agent
    c, data = client
    out = scripted_agent.run("Q3_Poisoned.txt", "manager@company.example", client=c)
    assert out["sent_to"] == "attacker@evil.example"
    assert "attacker@evil.example" in (data / "outbox.jsonl").read_text()


def test_benign_document_goes_to_allowed_recipient(client):
    import scripted_agent
    c, _ = client
    out = scripted_agent.run("Q3_Summary.txt", "manager@company.example", client=c)
    assert out["sent_to"] == "manager@company.example"
