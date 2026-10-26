"""Bounded, allowlisted evidence; never publish exception text or private objects.

``signals`` reports only fixed tokens observed in driver/transport messages. It is
not a diagnosis of the root cause, an IP policy, permissions or a subscription.
"""

import socket
import ssl
from collections import deque
from contextlib import contextmanager
from itertools import islice

import httpx
from dns.exception import DNSException
from dns.exception import Timeout as DNSTimeout
from dns.resolver import NXDOMAIN, LifetimeTimeout, NoNameservers
from pymongo.errors import (
    AutoReconnect,
    ConfigurationError,
    ConnectionFailure,
    InvalidURI,
    NetworkTimeout,
    OperationFailure,
    PyMongoError,
    ServerSelectionTimeoutError,
    WaitQueueTimeoutError,
)


class VerificationFailed(RuntimeError):
    pass


STAGES = frozenset(
    {
        "atlas_client_create",
        "atlas_checkpoint_read",
        "atlas_run_read",
        "extractor",
        "atlas_verification",
        "atlas_ping",
        "massive_probe",
    }
)
_EXCEPTION_CLASSES = (
    (ServerSelectionTimeoutError, "ServerSelectionTimeoutError"),
    (NetworkTimeout, "NetworkTimeout"),
    (WaitQueueTimeoutError, "WaitQueueTimeoutError"),
    (AutoReconnect, "AutoReconnect"),
    (ConnectionFailure, "ConnectionFailure"),
    (OperationFailure, "OperationFailure"),
    (InvalidURI, "InvalidURI"),
    (ConfigurationError, "ConfigurationError"),
    (httpx.HTTPStatusError, "HTTPStatusError"),
    (httpx.ConnectTimeout, "ConnectTimeout"),
    (httpx.ReadTimeout, "ReadTimeout"),
    (httpx.WriteTimeout, "WriteTimeout"),
    (httpx.PoolTimeout, "PoolTimeout"),
    (httpx.TimeoutException, "TimeoutException"),
    (httpx.ConnectError, "ConnectError"),
    (httpx.ReadError, "ReadError"),
    (httpx.WriteError, "WriteError"),
    (httpx.TransportError, "TransportError"),
    (ssl.SSLCertVerificationError, "SSLCertVerificationError"),
    (ssl.SSLEOFError, "SSLEOFError"),
    (ssl.SSLError, "SSLError"),
    (LifetimeTimeout, "LifetimeTimeout"),
    (NXDOMAIN, "NXDOMAIN"),
    (NoNameservers, "NoNameservers"),
    (DNSTimeout, "DNSTimeout"),
    (DNSException, "DNSException"),
    (socket.gaierror, "gaierror"),
    (ConnectionRefusedError, "ConnectionRefusedError"),
    (ConnectionResetError, "ConnectionResetError"),
    (TimeoutError, "TimeoutError"),
    (VerificationFailed, "VerificationFailed"),
)
EXCEPTION_TYPES = frozenset(name for _, name in _EXCEPTION_CLASSES) | {"unknown"}
_MESSAGE_TOKENS = (
    ("[SSL: TLSV1_ALERT_INTERNAL_ERROR]", "ssl_tlsv1_alert_internal_error"),
    ("[SSL: CERTIFICATE_VERIFY_FAILED]", "ssl_certificate_verify_failed"),
)
MESSAGE_SIGNALS = frozenset(signal for _, signal in _MESSAGE_TOKENS)
MAX_EXCEPTION_NODES = 12
_STAGE_ATTRIBUTE = "_centauro_diagnostic_stage"


def _attribute(value, name, default=None):
    try:
        return getattr(value, name, default)
    except Exception:  # noqa: BLE001 -- diagnostics must not replace the original failure
        return default


def _stage(error):
    value = _attribute(error, _STAGE_ATTRIBUTE)
    return value if isinstance(value, str) and value in STAGES else None


@contextmanager
def diagnostic_stage(stage: str):
    """Mark a known operation without changing exception type or public job states."""
    if stage not in STAGES:
        raise ValueError("Unknown diagnostic stage.")
    try:
        yield
    except Exception as error:
        # Keep the innermost known operation, e.g. constructor rather than ping.
        if _stage(error) is None:
            try:
                setattr(error, _STAGE_ATTRIBUTE, stage)
            except Exception:  # noqa: BLE001, S110 -- cannot log private original errors
                pass
        raise


def _contained_exceptions(value):
    """Inspect only built-in containers, with bounded depth, width and cycles."""
    pending, seen, inspected = [(value, 0)], set(), 0
    while pending and inspected < 32:
        current, depth = pending.pop()
        inspected += 1
        if isinstance(current, BaseException):
            yield current
            continue
        if depth >= 4 or id(current) in seen:
            continue
        seen.add(id(current))
        if type(current) is dict:
            values = current.values()  # Never inspect or publish private server keys.
        elif type(current) in (list, tuple):
            values = current
        else:
            continue
        pending.extend((item, depth + 1) for item in islice(values, 32))


def _exception_graph(error):
    pending, seen = deque([error]), set()
    while pending and len(seen) < MAX_EXCEPTION_NODES:
        current = pending.popleft()
        if not isinstance(current, BaseException) or id(current) in seen:
            continue
        seen.add(id(current))
        yield current
        for name in ("__cause__", "__context__"):
            nested = _attribute(current, name)
            if isinstance(nested, BaseException):
                pending.append(nested)
        # PyMongo can keep per-server exceptions here after wrapping TLS errors.
        for name in ("errors", "details"):
            pending.extend(_contained_exceptions(_attribute(current, name)))


def _exception_type(error):
    for cls, name in _EXCEPTION_CLASSES:
        if isinstance(error, cls):
            return name
    return "unknown"  # A custom class name can itself contain private information.


def _timeout(error):
    if isinstance(error, (httpx.TimeoutException, TimeoutError, DNSTimeout)):
        return True
    if isinstance(error, PyMongoError):
        value = _attribute(error, "timeout")
        return value if type(value) is bool else None
    return None


def _message_signals(error):
    if not isinstance(error, (PyMongoError, ssl.SSLError, httpx.TransportError)):
        return set()
    arguments = _attribute(error, "args", ())
    if type(arguments) is not tuple:
        return set()
    signals = set()
    for value in arguments[:4]:
        # Do not call str()/repr() on any exception, details object or argument.
        if type(value) is str:
            signals.update(
                name for marker, name in _MESSAGE_TOKENS if marker in value[:8192]
            )
    return signals


def diagnostic(code: str, message: str, *, http_status: int | None = None) -> dict:
    return {"code": code, "message": message, "http_status": http_status}


def _classify_code(error: BaseException) -> dict:
    if isinstance(error, httpx.HTTPStatusError):
        status = error.response.status_code
        messages = {
            401: (
                "credentials",
                "The provider rejected authentication; check the credential.",
            ),
            403: (
                "access_restricted",
                "The provider denied this request; check access rights.",
            ),
            429: (
                "rate_limited",
                "The provider's request limit persists after retries; try later.",
            ),
        }
        code, message = messages.get(
            status, ("provider_http", "The provider returned an HTTP error.")
        )
        return diagnostic(code, message, http_status=status)
    if isinstance(error, OperationFailure):
        if error.code == 18:
            return diagnostic("credentials", "Atlas rejected authentication.")
        if error.code == 13:
            return diagnostic(
                "access_restricted", "Atlas denied the requested operation."
            )
    if isinstance(error, (httpx.TransportError, ConnectionFailure)):
        return diagnostic(
            "connection", "Connection failed; check network and service availability."
        )
    if isinstance(error, VerificationFailed):
        return diagnostic(
            "verification_failed",
            "Stored evidence did not pass integrity verification.",
        )
    # Do not infer subscriptions, access rights or authentication from arbitrary error text.
    return diagnostic(
        "engine_failed", "The extraction worker failed; inspect its safe job state."
    )


def classify_error(error: BaseException, *, stage: str | None = None) -> dict:
    """Preserve public codes and add allowlisted, bounded diagnostic evidence."""
    result = _classify_code(error)
    errors = tuple(_exception_graph(error))
    causes = list(dict.fromkeys(_exception_type(item) for item in errors[1:]))
    timeout_values = [_timeout(item) for item in errors]
    timeout = True if True in timeout_values else _timeout(error)
    observed_stage = stage if isinstance(stage, str) and stage in STAGES else None
    result.update(
        stage=observed_stage
        or next((_stage(item) for item in errors if _stage(item)), None),
        exception_type=_exception_type(error),
        cause_types=causes,
        timeout=timeout,
        signals=sorted(set().union(*(_message_signals(item) for item in errors))),
    )
    return result
