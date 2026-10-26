"""Actionable connection evidence must stay bounded and free of private content."""

import json
import ssl

import httpx
import pytest
from pymongo.errors import (
    AutoReconnect,
    ConfigurationError,
    ConnectionFailure,
    NetworkTimeout,
    OperationFailure,
    ServerSelectionTimeoutError,
)

from centauro_atlas_bridge.application.diagnostics import (
    EXCEPTION_TYPES,
    MESSAGE_SIGNALS,
    STAGES,
    classify_error,
    diagnostic_stage,
)

SECRET = "password-sentinel-private"
HOST = "private-host-sentinel.invalid"
URI = f"mongodb+srv://user:{SECRET}@{HOST}/private-db"


def assert_safe(result):
    serialized = json.dumps(result)
    assert SECRET not in serialized and HOST not in serialized and URI not in serialized
    assert result["exception_type"] in EXCEPTION_TYPES
    assert set(result["cause_types"]) <= EXCEPTION_TYPES
    assert set(result["signals"]) <= MESSAGE_SIGNALS
    assert result["stage"] is None or result["stage"] in STAGES


def test_nested_driver_errors_and_cycles_preserve_only_safe_evidence():
    ssl_error = ssl.SSLError(1, f"[SSL: TLSV1_ALERT_INTERNAL_ERROR] {URI}")
    nested = AutoReconnect(URI)
    nested.__cause__ = ssl_error
    error = ServerSelectionTimeoutError(URI, errors={HOST: nested})
    ssl_error.__context__ = error  # A cycle cannot hang diagnostic serialization.
    nested.details = {URI: [error, {SECRET: nested}]}

    result = classify_error(error, stage="atlas_checkpoint_read")

    assert result["code"] == "connection"
    assert result["stage"] == "atlas_checkpoint_read"
    assert result["exception_type"] == "ServerSelectionTimeoutError"
    assert result["cause_types"] == ["AutoReconnect", "SSLError"]
    assert result["timeout"] is True
    assert result["signals"] == ["ssl_tlsv1_alert_internal_error"]
    assert "root_cause" not in result
    assert_safe(result)


def test_unknown_class_names_and_argument_objects_are_not_rendered():
    class PrivateArgument:
        def __str__(self):
            raise AssertionError("An argument must not be rendered.")

        __repr__ = __str__

    private_error_type = type(SECRET, (RuntimeError,), {})
    error = private_error_type(PrivateArgument(), URI)
    error._centauro_diagnostic_stage = URI
    result = classify_error(error, stage=SECRET)

    assert result["code"] == "engine_failed"
    assert result["exception_type"] == "unknown"
    assert result["stage"] is None
    assert result["timeout"] is None
    assert_safe(result)


def test_unknown_text_cannot_infer_credentials_a_plan_or_tls_cause():
    error = RuntimeError(f"403 [SSL: TLSV1_ALERT_INTERNAL_ERROR] {URI}")
    result = classify_error(error)
    assert result["code"] == "engine_failed"
    assert result["signals"] == []
    assert "plan" not in result and "root_cause" not in result
    assert_safe(result)


@pytest.mark.parametrize(
    "error,code,kind,timeout",
    [
        (ConnectionFailure(URI), "connection", "ConnectionFailure", False),
        (NetworkTimeout(URI), "connection", "NetworkTimeout", True),
        (OperationFailure(URI, code=18), "credentials", "OperationFailure", False),
        (
            OperationFailure(URI, code=13),
            "access_restricted",
            "OperationFailure",
            False,
        ),
        (ConfigurationError(URI), "engine_failed", "ConfigurationError", False),
        (httpx.ConnectTimeout(URI), "connection", "ConnectTimeout", True),
    ],
)
def test_existing_codes_survive_added_type_and_timeout_evidence(
    error, code, kind, timeout
):
    result = classify_error(error)
    assert result["code"] == code
    assert result["exception_type"] == kind
    assert result["timeout"] is timeout
    assert_safe(result)


@pytest.mark.parametrize(
    "status,code",
    [(401, "credentials"), (403, "access_restricted"), (429, "rate_limited")],
)
def test_http_status_still_uses_status_not_private_url_or_response(status, code):
    response = httpx.Response(
        status,
        text=SECRET,
        request=httpx.Request("GET", f"https://{HOST}/?apiKey={SECRET}"),
    )
    with pytest.raises(httpx.HTTPStatusError) as caught:
        response.raise_for_status()
    result = classify_error(caught.value, stage="massive_probe")
    assert result["code"] == code and result["http_status"] == status
    assert result["stage"] == "massive_probe"
    assert_safe(result)


def test_operation_context_preserves_original_exception_and_innermost_stage():
    error = ConfigurationError(URI)
    with (
        pytest.raises(ConfigurationError) as caught,
        diagnostic_stage("atlas_ping"),
        diagnostic_stage("atlas_client_create"),
    ):
        raise error
    assert caught.value is error
    result = classify_error(error)
    assert result["stage"] == "atlas_client_create"
    assert_safe(result)


def test_large_cyclic_error_containers_are_bounded_and_not_exported():
    error = ConnectionFailure(URI)
    container = {SECRET: []}
    container[SECRET].extend([container, error] * 100)
    error.details = container
    result = classify_error(error)
    assert result["cause_types"] == []
    assert_safe(result)


def test_deep_cause_chain_has_a_finite_evidence_budget():
    root = ConnectionFailure(URI)
    current = root
    for _ in range(100):
        child = ConnectionFailure(URI)
        current.__cause__ = child
        current = child
    current.__cause__ = ssl.SSLError(1, "[SSL: CERTIFICATE_VERIFY_FAILED] " + URI)
    result = classify_error(root)
    assert result["cause_types"] == ["ConnectionFailure"]
    assert result["signals"] == []  # Evidence beyond the bounded walk is not claimed.
    assert_safe(result)
