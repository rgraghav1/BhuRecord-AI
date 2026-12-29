import hmac
import os

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from app.adapters.up_bhulekh import get_adapter_status
from app.checkpoints import create_checkpoint, list_checkpoints, resume_checkpoint

app = FastAPI(
    title="BhuRecord AI",
    description="Cloud-first land-record PDF workflow and verification service.",
    version="0.2.0",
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
