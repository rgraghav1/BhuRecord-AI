"""UP Bhulekh adapter readiness and workflow metadata.

This adapter deliberately does not automate the live portal yet. The current
portal journey and download mechanism need a validated, permitted end-to-end
test before Playwright selectors are implemented.
"""
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class AdapterStatus:
    portal: str = "UP Bhulekh"
    state: str = "Uttar Pradesh"
    pilot_district: str = "Mathura"
    status: str = "discovery_only"
    supported_automation: bool = False
    manual_verification_required: bool = True
    detail: str = (
        "Portal journey has been observed, but Mathura selectors and the "
        "official PDF download/print path are not yet validated."
    )
    official_url: str = "https://upbhulekh.gov.in/"


def get_adapter_status() -> dict:
    """Return truthful readiness metadata; never imply downloads are enabled."""
    return asdict(AdapterStatus())
