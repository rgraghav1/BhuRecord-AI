import hmac
import os

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from app.adapters.up_bhulekh import get_adapter_status
from app.checkpoints import create_checkpoint, list_checkpoints, resume_checkpoint

app = FastAPI(
    title="BhuRecord AI",
    description="Cloud-first land-record PDF workflow and verification service.",
    version="0.3.0",
)


def require_api_token(x_api_token: str | None = Header(default=None)) -> None:
    expected = os.getenv("BOT_API_TOKEN", "")
    if not expected or expected == "change-me-to-a-long-random-secret":
        raise HTTPException(status_code=503, detail="API token is not configured")
    if not x_api_token or not hmac.compare_digest(x_api_token, expected):
        raise HTTPException(status_code=401, detail="Invalid or missing API token")


class CheckpointCreate(BaseModel):
    task_id: str = Field(min_length=1, max_length=128)
    reason: str = Field(
        default="Official portal requires human verification",
        min_length=1,
        max_length=500,
    )


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok", "service": "bhurecord-ai"}


@app.get("/dashboard", response_class=HTMLResponse, include_in_schema=False)
def dashboard():
    """Serve a lightweight operator dashboard; the API token stays in page memory."""
    return HTMLResponse(DASHBOARD_HTML)


@app.get("/api/v1/adapters/up-bhulekh", tags=["adapters"])
def up_bhulekh_status():
    """Show adapter readiness; this endpoint does not download records."""
    return get_adapter_status()


@app.post(
    "/api/v1/checkpoints",
    tags=["human verification"],
    dependencies=[Depends(require_api_token)],
)
def create_human_checkpoint(payload: CheckpointCreate):
    """Pause a task for a human to complete official portal verification."""
    return create_checkpoint(payload.task_id, payload.reason)


@app.get(
    "/api/v1/checkpoints",
    tags=["human verification"],
    dependencies=[Depends(require_api_token)],
)
def get_human_checkpoints(status: str | None = None):
    """List human checkpoints; optionally filter by status."""
    allowed = {"waiting_for_human", "resumed", "cancelled"}
    if status is not None and status not in allowed:
        raise HTTPException(status_code=422, detail="Unsupported checkpoint status")
    return {"items": list_checkpoints(status)}


@app.post(
    "/api/v1/checkpoints/{checkpoint_id}/resume",
    tags=["human verification"],
    dependencies=[Depends(require_api_token)],
)
def resume_human_checkpoint(checkpoint_id: str):
    """Signal that the operator completed the manual checkpoint."""
    result = resume_checkpoint(checkpoint_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Pending checkpoint not found")
    return result


DASHBOARD_HTML = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>BhuRecord AI — Operator Dashboard</title>
<style>
:root{color-scheme:light dark;font-family:Inter,system-ui,sans-serif}
body{max-width:900px;margin:40px auto;padding:0 18px;line-height:1.5}
h1{margin-bottom:4px}.muted{opacity:.7}
.panel{border:1px solid #8886;border-radius:12px;padding:18px;margin:18px 0}
input,button{font:inherit;padding:10px;border-radius:8px;border:1px solid #8888}
input{box-sizing:border-box;width:100%;margin:6px 0 12px}
button{cursor:pointer}button:disabled{opacity:.5;cursor:wait}
.item{padding:12px 0;border-top:1px solid #8885;overflow-wrap:anywhere}
.status{font-weight:700}.error{color:#d55}.success{color:#198754}
</style>
</head>
<body>
<h1>BhuRecord AI</h1>
<p class="muted">Operator dashboard · Mathura pilot · Portal automation is not enabled yet</p>
<section class="panel">
<h2>API connection</h2>
<label for="token">API token</label>
<input id="token" type="password" autocomplete="off" placeholder="Paste BOT_API_TOKEN">
<button id="connect">Connect</button>
<p id="message" class="muted" role="status">Token is kept only in this page's memory and is not saved.</p>
</section>
<section class="panel">
<h2>New manual checkpoint</h2>
<label for="task">Task ID</label>
<input id="task" maxlength="128" placeholder="e.g. mathura-village-check-001">
<label for="reason">Reason</label>
<input id="reason" maxlength="500" value="Official portal requires manual CAPTCHA verification">
<button id="create">Create checkpoint</button>
</section>
<section class="panel">
<h2>Pending human verification</h2>
<button id="refresh">Refresh list</button>
<div id="items" class="muted">Connect with your API token to load checkpoints.</div>
</section>
<script>
(() => {
 let token = "";
 const el = id => document.getElementById(id);
 const message = (text, kind="muted") => {
   el("message").textContent = text;
   el("message").className = kind;
 };
 async function api(path, options={}) {
   const response = await fetch(path, {
     ...options,
     headers: {"X-API-Token": token, "Content-Type":"application/json", ...(options.headers||{})}
   });
   const data = await response.json().catch(() => ({}));
   if (!response.ok) throw new Error(data.detail || "Request failed");
   return data;
 }
 async function refresh() {
   const data = await api("/api/v1/checkpoints?status=waiting_for_human");
   const root = el("items");
   root.replaceChildren();
   if (!data.items.length) {
     root.textContent = "No pending checkpoints.";
     return;
   }
   for (const item of data.items) {
     const row = document.createElement("div");
     row.className = "item";
     const title = document.createElement("div");
     title.className = "status";
     title.textContent = item.task_id + " · Waiting for human";
     const reason = document.createElement("p");
     reason.textContent = item.reason;
     const time = document.createElement("p");
     time.className = "muted";
     time.textContent = "Created: " + item.created_at;
     const button = document.createElement("button");
     button.textContent = "Mark manual check complete & resume";
     button.addEventListener("click", async () => {
       if (!confirm("Confirm you completed the verification directly on the official portal?")) return;
       button.disabled = true;
       try {
         await api("/api/v1/checkpoints/" + encodeURIComponent(item.id) + "/resume", {method:"POST"});
         await refresh();
         message("Checkpoint marked as resumed.", "success");
       } catch (error) {
         message(error.message, "error");
         button.disabled = false;
       }
     });
     row.append(title, reason, time, button);
     root.append(row);
   }
 }
 el("connect").addEventListener("click", async () => {
   token = el("token").value.trim();
   try { await refresh(); message("Connected.", "success"); }
   catch(error) { token = ""; message(error.message, "error"); }
 });
 el("refresh").addEventListener("click", async () => {
   try { await refresh(); message("List refreshed.", "success"); }
   catch(error) { message(error.message, "error"); }
 });
 el("create").addEventListener("click", async () => {
   if (!token) return message("Connect first.", "error");
   try {
     await api("/api/v1/checkpoints", {method:"POST", body:JSON.stringify({
       task_id:el("task").value.trim(), reason:el("reason").value.trim()
     })});
     await refresh();
     message("Checkpoint created.", "success");
   } catch(error) { message(error.message, "error"); }
 });
})();
</script>
</body>
</html>
"""
