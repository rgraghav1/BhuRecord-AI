from fastapi import FastAPI

from app.adapters.up_bhulekh import get_adapter_status

app = FastAPI(
    title="BhuRecord AI",
    description="Cloud-first land-record PDF workflow and verification service.",
    version="0.1.0",
)


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok", "service": "bhurecord-ai"}


@app.get("/api/v1/adapters/up-bhulekh", tags=["adapters"])
def up_bhulekh_status():
    """Show adapter readiness; this endpoint does not download records."""
    return get_adapter_status()
