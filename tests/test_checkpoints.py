import pytest

from app.checkpoints import create_checkpoint, list_checkpoints, resume_checkpoint


def test_checkpoint_waits_for_human_then_resumes(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "checkpoints.sqlite3"))

    checkpoint = create_checkpoint("task-123", "CAPTCHA requires manual completion")
    assert checkpoint["status"] == "waiting_for_human"
    assert list_checkpoints("waiting_for_human")[0]["id"] == checkpoint["id"]

    resumed = resume_checkpoint(checkpoint["id"])
    assert resumed is not None
    assert resumed["status"] == "resumed"
    assert resumed["resumed_at"] is not None
    assert resume_checkpoint(checkpoint["id"]) is None


def test_checkpoint_resume_rejects_unknown_id(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "checkpoints.sqlite3"))
    assert resume_checkpoint("missing-id") is None
