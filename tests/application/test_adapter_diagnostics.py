"""A preparation failure must identify its operation without reaching Massive."""

import json

import httpx
import pytest
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

from centauro_atlas_bridge.application.adapter import MassiveAtlasAdapter
from centauro_atlas_bridge.application.diagnostics import classify_error
from centauro_atlas_bridge.application.models import Request
from centauro_atlas_bridge.ingestion import checkpoints, runs, verification
from centauro_atlas_bridge.sources import massive

SECRET = "private-credential-sentinel"


@pytest.mark.parametrize(
    "operation,stage,expected_calls",
    [
        ("checkpoint", "atlas_checkpoint_read", ["checkpoint"]),
        ("run", "atlas_run_read", ["checkpoint", "run"]),
    ],
)
def test_each_preparation_read_has_its_own_safe_stage(
    monkeypatch, operation, stage, expected_calls
):
    calls, progress = [], []
    failure = ServerSelectionTimeoutError(
        f"mongodb+srv://user:{SECRET}@private-host.invalid"
    )

    def checkpoint(*args):
        calls.append("checkpoint")
        if operation == "checkpoint":
            raise failure

    def run(*args):
        calls.append("run")
        if operation == "run":
            raise failure

    monkeypatch.setattr(checkpoints, "get_checkpoint", checkpoint)
    monkeypatch.setattr(runs, "get_run", run)
    monkeypatch.setattr(
        massive,
        "extract_daily_aggs",
        lambda **kwargs: pytest.fail("Massive was called."),
    )
    monkeypatch.setattr(
        verification,
        "verify_extraction",
        lambda *args: pytest.fail("Verifier was called."),
    )
    request = Request("AAPL", "2026-10-22", "2026-10-22")
    with pytest.raises(ServerSelectionTimeoutError) as caught:
        MassiveAtlasAdapter().execute(request, lambda **change: progress.append(change))

    assert caught.value is failure
    assert calls == expected_calls and progress == []
    diagnostic = classify_error(caught.value)
    assert diagnostic["code"] == "connection" and diagnostic["stage"] == stage
    assert SECRET not in json.dumps(diagnostic)
    assert "private-host.invalid" not in json.dumps(diagnostic)


@pytest.mark.parametrize(
    "operation,stage,error_type",
    [
        ("extract", "extractor", httpx.ConnectError),
        ("verify", "atlas_verification", ConnectionFailure),
    ],
)
def test_later_failures_keep_their_stage_and_original_type(
    monkeypatch, operation, stage, error_type
):
    monkeypatch.setattr(checkpoints, "get_checkpoint", lambda *args: None)
    monkeypatch.setattr(runs, "get_run", lambda *args: None)

    def extract(**kwargs):
        if operation == "extract":
            raise error_type(SECRET)

    def verify(*args):
        raise error_type(SECRET)

    monkeypatch.setattr(massive, "extract_daily_aggs", extract)
    monkeypatch.setattr(verification, "verify_extraction", verify)
    events = []
    with pytest.raises(error_type) as caught:
        MassiveAtlasAdapter().execute(
            Request("AAPL", "2026-10-22", "2026-10-22"),
            lambda **change: events.append(change),
        )

    assert [event["state"] for event in events] == (
        ["executing"] if operation == "extract" else ["executing", "verifying"]
    )
    result = classify_error(caught.value)
    assert result["stage"] == stage and result["code"] == "connection"
    assert SECRET not in json.dumps(result)
