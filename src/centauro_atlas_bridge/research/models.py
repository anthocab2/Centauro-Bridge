"""Validated immutable case metadata. No credentials, clients or market bars."""

import json
import re
import unicodedata
from dataclasses import asdict, dataclass
from datetime import UTC, datetime

from centauro_atlas_bridge.application.models import InputError, Request


class CaseError(InputError):
    """Locally authored messages never include rejected input or driver errors."""


class CaseConflict(CaseError):
    def __init__(self):
        super().__init__(
            "El expediente cambió en otra sesión. Conserva tu texto, vuelve a abrirlo y combina los cambios."
        )


class CaseValidationError(CaseError):
    def __init__(self, field, message):
        self.field = field
        super().__init__(message)


def hex_id(value, length=64):
    if not isinstance(value, str) or not re.fullmatch(rf"[0-9a-f]{{{length}}}", value):
        raise CaseError("Identidad de expediente o dataset inválida.")
    return value


def revision_number(value):
    if type(value) is not int or value < 1:
        raise CaseError("Revisión inválida. Vuelve a abrir el expediente.")
    return value


def timestamp(value):
    try:
        if not isinstance(value, str) or len(value) > 40:
            raise ValueError
        instant = datetime.fromisoformat(value)
        if instant.tzinfo is None or instant.utcoffset().total_seconds() != 0:
            raise ValueError
    except (ValueError, TypeError):
        raise CaseError("Fecha de procedencia inválida.") from None
    return value


def now():
    return datetime.now(UTC).isoformat()


def case_text(value, field, minimum, maximum):
    labels = {"title": "Nombre", "objective": "Objetivo", "notes": "Notas"}
    label = labels[field]
    if not isinstance(value, str) or len(value) > maximum:
        raise CaseValidationError(field, f"{label}: máximo {maximum} caracteres.")
    value = unicodedata.normalize("NFC", value).strip()
    if not minimum <= len(value) <= maximum:
        raise CaseValidationError(
            field, f"{label}: usa entre {minimum} y {maximum} caracteres."
        )
    controls = any(
        unicodedata.category(char).startswith("C")
        and not (field != "title" and char in "\n\t")
        for char in value
    )
    unsafe = re.search(
        r"[a-z][a-z0-9+.-]*://|(?:javascript|data):|<[/!]?\w|-----BEGIN "
        r"|(?:api[_ -]?key|password|contrase[nñ]a|secret|token|clave)\s*[:=]"
        r"|\b(?:sk-|ghp_|AIza|eyJ)[A-Za-z0-9_-]{12,}",
        value,
        re.IGNORECASE,
    )
    opaque = any(
        any(c.islower() for c in token) and any(c.isupper() for c in token)
        for token in re.findall(r"\b[A-Za-z0-9_-]{28,}\b", value)
    )
    if controls or unsafe or opaque:
        raise CaseValidationError(
            field,
            f"{label}: usa texto simple, sin URLs, claves, credenciales ni contenido ejecutable.",
        )
    return value


@dataclass(frozen=True)
class CaseDatasetRef:
    destination_fingerprint: str
    extraction_id: str
    ticker: str
    provider: str
    start_date: str
    end_date: str
    adjusted: bool
    interval: str
    snapshot_id: str
    read_at: str
    linked_at: str

    def __post_init__(self):
        for value in (
            self.destination_fingerprint,
            self.extraction_id,
            self.snapshot_id,
        ):
            hex_id(value)
        Request(self.ticker, self.start_date, self.end_date, self.adjusted)
        if self.provider != "massive" or self.interval != "1day":
            raise CaseError("Proveedor o frecuencia de referencia no admitidos.")
        timestamp(self.read_at)
        timestamp(self.linked_at)

    @property
    def identity(self):
        return self.destination_fingerprint, self.extraction_id


@dataclass(frozen=True)
class ResearchCase:
    case_id: str
    title: str
    objective: str
    notes: str
    status: str
    revision: int
    created_at: str
    updated_at: str
    datasets: tuple[CaseDatasetRef, ...] = ()
    schema_version: int = 1

    def __post_init__(self):
        hex_id(self.case_id, 32)
        revision_number(self.revision)
        if (
            type(self.schema_version) is not int
            or self.schema_version != 1
            or not isinstance(self.status, str)
            or self.status not in {"active", "archived"}
        ):
            raise CaseError("Versión o estado de expediente no admitido.")
        for name, low, high in (
            ("title", 1, 100),
            ("objective", 1, 1200),
            ("notes", 0, 4000),
        ):
            object.__setattr__(
                self, name, case_text(getattr(self, name), name, low, high)
            )
        timestamp(self.created_at)
        timestamp(self.updated_at)
        if not isinstance(self.datasets, tuple) or any(
            type(ref) is not CaseDatasetRef for ref in self.datasets
        ):
            raise CaseError("Referencias de expediente inválidas.")
        if len(self.datasets) > 4 or len(
            {ref.identity for ref in self.datasets}
        ) != len(self.datasets):
            raise CaseError("El expediente admite hasta cuatro referencias distintas.")


def export_case(case):
    """Stable technical export, deliberately omitting all user-authored text."""
    return json.dumps(
        {
            "schema_version": case.schema_version,
            "case_id": case.case_id,
            "status": case.status,
            "revision": case.revision,
            "created_at": case.created_at,
            "updated_at": case.updated_at,
            "datasets": [asdict(ref) for ref in case.datasets],
            "verification": "References are not a current integrity certificate. Revalidate through the canonical reader.",
            "omitted": [
                "title",
                "objective",
                "notes",
                "bars",
                "credentials",
                "local_environment",
            ],
        },
        sort_keys=True,
        ensure_ascii=False,
        indent=2,
        allow_nan=False,
    ).encode("utf-8")
