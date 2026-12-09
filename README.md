# QAYD: AI Agent Security System (GP1 baseline)

Graduation project CS-2026-023, Shaqra University, College of Computing and Information Technology.
Authors: Nasser Aldawsari, Abdullah Alsallum. Supervisor: Dr. Saleh Alharbi.

## What this repository contains (GP1)

This is the **sandbox baseline**: the test environment and the *unprotected* path that the
Runtime Security Gateway (GP2) will later sit in front of.

| Folder | Content |
|---|---|
| `mock_tools/` | Three mock tools behind one HTTP service: document retrieval (read only inside `data/Reports`), mock e-mail (recorded to `outbox.jsonl`, never sent), restricted file write (only inside `data/Output`). Path traversal is refused. |
| `agent_sandbox/` | A **scripted** stand-in for the agent (no LLM, no API key). It obeys an instruction found inside a retrieved document, so the baseline result is reproducible and free. |
| `tests/` | `pytest` tests for the tools, and the baseline result: without a gateway, a poisoned document redirects the e-mail to `attacker@evil.example`. |
| `docker-compose.yml` | Agent container and tools container on an internal network (no internet, tools not published to the host). |

## How this differs from the target design in the report (on purpose)

| Report (target design) | This baseline |
|---|---|
| The agent reaches tools only through the gateway | No gateway yet: the agent calls the tools directly (the unprotected path) |
| Mock tools hold credentials and accept calls only from the gateway | Mock tools have no credentials and accept any call on the internal network |
| The agent can reach the gateway and the external LLM API | The agent network is internal with no internet; the agent is scripted, no LLM |
| Direct agent-to-tool connections are refused and logged | Not implemented; this is what GP2 adds |

The mock tools and the sandbox here are an early version of GP2 task 1 ("Sandbox, agent and the three mock tools"); GP2 extends them.

## Not in this repository yet (GP2)

The gateway (interceptor, policy engine, semantic checker, decision engine, approval manager, audit trail),
the Arabic evaluation dataset, the evaluation harness and the baseline detector. The real LLM agent also comes in GP2.
Nothing here is a result of the final system.

## Run

```bash
python -m pip install fastapi httpx pytest uvicorn
python -m pytest tests          # 7 tests

docker compose up --build       # agent-sandbox runs once against the poisoned document
# in a second terminal, see the recorded (mock) e-mail:
docker compose exec mock-tools cat data/outbox.jsonl
```

## Notes

- Sample documents are `.txt` files. The report's wireframes show `.docx` names; the tool reads text only.
- Copy `.env.example` to `.env` only when the GP2 LLM components are added. Never commit `.env`.
- Tag for the GP1 submission: `gp1-submission`.
