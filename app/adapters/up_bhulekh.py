"""UP Bhulekh adapter scaffold; no portal automation is enabled yet."""
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class AdapterStatus:
    portal: str = "UP Bhulekh"
    state: str = "Uttar Pradesh"
    district: str = "Mathura"
    status: str = "needs_setup"
    detail: str = (
        "Validate the live portal journey, permitted download path, and selectors "
        "before implementing automation."
    )


def get_adapter_status() -> dict:
    return asdict(AdapterStatus())
