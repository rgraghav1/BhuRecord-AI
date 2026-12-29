from app.adapters.up_bhulekh import get_adapter_status


def test_up_bhulekh_adapter_is_not_claimed_as_automated():
    status = get_adapter_status()
    assert status["status"] == "discovery_only"
    assert status["supported_automation"] is False
    assert status["manual_verification_required"] is True
    assert status["pilot_district"] == "Mathura"
