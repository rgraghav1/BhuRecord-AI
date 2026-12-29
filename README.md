# BhuRecord AI

**Discover. Download. Verify. Organise.**

BhuRecord AI is a cloud-first project for organising and verifying land-record PDFs obtained from official, publicly accessible portals.

## Initial scope
- State: Uttar Pradesh
- Pilot area: Mathura district
- Initial portal: [UP Bhulekh](https://upbhulekh.gov.in/)
- First milestone: establish a reliable, auditable download and PDF-verification workflow.

## Current status
The repository contains the API foundation, PDF verification utility, portal discovery notes, and a persistent human-verification checkpoint API. **Portal-specific downloading is not implemented yet.** The UP Bhulekh adapter remains in discovery-only mode until the live Mathura journey and permitted download method are validated.

## Human verification (CAPTCHA/manual checkpoint)
When a portal requires CAPTCHA or another manual check, the future worker should pause and create a checkpoint. An authorised operator completes the check directly on the official portal, then signals the API to resume. The project does not solve, evade, or bypass CAPTCHA, OTP, login, or other access controls.

Checkpoint API endpoints require the `X-API-Token` header:
- `POST /api/v1/checkpoints` — create a waiting checkpoint.
- `GET /api/v1/checkpoints?status=waiting_for_human` — list pending checkpoints.
- `POST /api/v1/checkpoints/{id}/resume` — signal manual completion.

Example request body:
```json
{"task_id":"task-123","reason":"Official portal requires manual CAPTCHA"}
```

## Principles
1. Use only records and functions that the official portal makes publicly and lawfully accessible.
2. Respect portal terms, rate limits, and access controls.
3. Never bypass CAPTCHA, OTP, login, or manual verification.
4. A record is complete only after its PDF has been saved and validated.
5. Keep an audit trail: source, record identifiers, timestamps, file hash, and errors.
6. Never commit credentials, cookies, tokens, or personal data.

## Run locally
Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set BOT_API_TOKEN to a long random secret in .env before using checkpoint endpoints.
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for API docs and `http://127.0.0.1:8000/health` for the health check.

## Docker
```bash
docker compose up --build
```

## PDF verification
The verification utility checks the PDF signature, EOF marker, parseability, page count, and SHA-256 hash. It does not prove that the document is an authentic government record.

## Security
The repository is public. Keep all secrets, session data, downloaded records, and real user information out of Git. Use private storage with access controls for downloaded PDFs. Do not expose the API publicly until a strong token is configured and HTTPS/network restrictions are in place.

## Roadmap
1. Foundation — API, configuration, container setup, and PDF validation.
2. Portal discovery — document the real Mathura workflow and confirm what downloads are permitted.
3. UP Bhulekh adapter — implement and test the supported journey with human checkpoints.
4. Reliable jobs — persistent queue, retries, deduplication, and progress reporting.
5. Storage and dashboard — organised PDF storage, metadata, search, and download history.
6. Cloud deployment — deploy to a cost-controlled cloud host with persistent storage and monitoring.
7. Expansion — add other UP districts and portals only after each source is validated.
