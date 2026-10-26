"""Additive SQLite storage sharing Notebook's file, never the jobs database."""

import json
import sqlite3
from contextlib import contextmanager
from dataclasses import asdict, replace
from pathlib import Path
from uuid import uuid4

from .models import (
    CaseConflict,
    CaseDatasetRef,
    CaseError,
    ResearchCase,
    hex_id,
    now,
    revision_number,
)


class CaseStore:
    def __init__(self, directory):
        self.path = Path(directory) / "research.sqlite3"

    @staticmethod
    def _version(connection):
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
        if "research_schema" not in tables:
            if tables & {"research_cases", "research_case_datasets", "analysis_runs"}:
                raise CaseError(
                    "Esquema de expedientes sin versión. No se modificó la base."
                )
            return 0
        rows = connection.execute("SELECT version FROM research_schema").fetchall()
        if rows not in ([(1,)], [(2,)]):
            raise CaseError(
                "Versión de expedientes no compatible. No se modificó la base."
            )
        version = rows[0][0]
        required = {"annotations", "research_cases", "research_case_datasets"}
        if not required <= tables or ("analysis_runs" in tables) != (version == 2):
            raise CaseError("Esquema local incoherente. No se modificó la base.")
        if version == 2:
            columns = {
                row[1] for row in connection.execute("PRAGMA table_info(analysis_runs)")
            }
            if columns != {
                "analysis_run_id",
                "case_id",
                "analysis_fingerprint",
                "created_at",
                "document",
                "document_hash",
            }:
                raise CaseError(
                    "Esquema de análisis incompatible. No se modificó la base."
                )
        return version

    def _migrate(self, connection):
        if self._version(connection) in (1, 2):
            return
        connection.execute(
            "CREATE TABLE IF NOT EXISTS annotations (key TEXT PRIMARY KEY, document TEXT NOT NULL)"
        )
        connection.execute(
            "CREATE TABLE research_schema (singleton INTEGER PRIMARY KEY CHECK(singleton=1), version INTEGER NOT NULL)"
        )
        connection.execute("INSERT INTO research_schema VALUES (1,1)")
        connection.execute(
            "CREATE TABLE research_cases (case_id TEXT PRIMARY KEY, title TEXT NOT NULL, "
            "objective TEXT NOT NULL, notes TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('active','archived')), "
            "revision INTEGER NOT NULL CHECK(revision>0), created_at TEXT NOT NULL, updated_at TEXT NOT NULL)"
        )
        connection.execute(
            "CREATE TABLE research_case_datasets (case_id TEXT NOT NULL REFERENCES research_cases(case_id), "
            "destination_fingerprint TEXT NOT NULL, extraction_id TEXT NOT NULL, position INTEGER NOT NULL CHECK(position>=0), "
            "document TEXT NOT NULL, PRIMARY KEY(case_id,destination_fingerprint,extraction_id), UNIQUE(case_id,position))"
        )

    @contextmanager
    def _connection(self, write=False):
        connection = None
        try:
            if write:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                connection = sqlite3.connect(self.path, timeout=5, isolation_level=None)
            else:
                connection = sqlite3.connect(
                    self.path.resolve().as_uri() + "?mode=ro",
                    uri=True,
                    timeout=5,
                    isolation_level=None,
                )
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys=ON")
            connection.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            # Version tuples must not depend on Row's comparison semantics.
            connection.row_factory = None
            if write:
                self._migrate(connection)
            else:
                self._version(connection)
            connection.row_factory = sqlite3.Row
            yield connection
            connection.commit()
        except (sqlite3.Error, OSError):
            raise CaseError(
                "No se pudo acceder al cuaderno local. Reintenta o revisa su disponibilidad."
            ) from None
        finally:
            if connection is not None:
                connection.close()  # Also rolls back any failed write transaction.

    @staticmethod
    def _load(connection, case_id):
        row = connection.execute(
            "SELECT * FROM research_cases WHERE case_id=?", (case_id,)
        ).fetchone()
        if row is None:
            return None
        try:
            refs = []
            for ref_row in connection.execute(
                "SELECT * FROM research_case_datasets WHERE case_id=? ORDER BY position",
                (case_id,),
            ):
                ref = CaseDatasetRef(**json.loads(ref_row["document"]))
                if ref.identity != (
                    ref_row["destination_fingerprint"],
                    ref_row["extraction_id"],
                ):
                    raise CaseError(
                        "Referencia local incoherente. No se declara verificada."
                    )
                refs.append(ref)
            return ResearchCase(**dict(row), datasets=tuple(refs))
        except (TypeError, ValueError, KeyError):
            raise CaseError(
                "El expediente local contiene datos inválidos. No se modificó."
            ) from None

    def list(self):
        if not self.path.exists():
            return []
        with self._connection() as connection:
            if not connection.execute(
                "SELECT 1 FROM sqlite_master WHERE name='research_cases' AND type='table'"
            ).fetchone():
                return []
            ids = [
                row[0]
                for row in connection.execute(
                    "SELECT case_id FROM research_cases ORDER BY updated_at DESC,case_id"
                )
            ]
            return [self._load(connection, case_id) for case_id in ids]

    def get(self, case_id):
        hex_id(case_id, 32)
        return next((case for case in self.list() if case.case_id == case_id), None)

    def create(self, title, objective, notes=""):
        instant = now()
        case = ResearchCase(
            uuid4().hex, title, objective, notes, "active", 1, instant, instant
        )
        with self._connection(write=True) as connection:
            values = asdict(case)
            values.pop("datasets")
            values.pop("schema_version")
            connection.execute(
                "INSERT INTO research_cases VALUES (:case_id,:title,:objective,:notes,:status,:revision,:created_at,:updated_at)",
                values,
            )
        return case

    def _current(self, connection, case_id, revision):
        case = self._load(connection, case_id)
        if case is None:
            raise CaseError("El expediente ya no está disponible.")
        if case.revision != revision:
            raise CaseConflict()
        return case

    def _require_existing(self):
        if not self.path.exists():
            raise CaseError("El expediente ya no está disponible.")

    def update(self, case_id, expected_revision, *, title, objective, notes, status):
        hex_id(case_id, 32)
        revision_number(expected_revision)
        self._require_existing()
        with self._connection(write=True) as connection:
            case = self._current(connection, case_id, expected_revision)
            updated = replace(
                case,
                title=title,
                objective=objective,
                notes=notes,
                status=status,
                revision=case.revision + 1,
                updated_at=now(),
            )
            connection.execute(
                "UPDATE research_cases SET title=?,objective=?,notes=?,status=?,revision=?,updated_at=? WHERE case_id=?",
                (
                    updated.title,
                    updated.objective,
                    updated.notes,
                    updated.status,
                    updated.revision,
                    updated.updated_at,
                    case_id,
                ),
            )
        return updated

    def _link_verified(self, case_id, expected_revision, ref):
        """Internal persistence primitive. Public callers use CaseService.link."""
        hex_id(case_id, 32)
        revision_number(expected_revision)
        if type(ref) is not CaseDatasetRef:
            raise CaseError("Referencia no admitida.")
        self._require_existing()
        with self._connection(write=True) as connection:
            case = self._current(connection, case_id, expected_revision)
            if case.status != "active":
                raise CaseError("Reactiva el expediente antes de añadir datasets.")
            if ref.identity in {item.identity for item in case.datasets}:
                return case
            if len(case.datasets) >= 4:
                raise CaseError(
                    "El expediente ya contiene cuatro datasets. Desvincula uno antes de añadir otro."
                )
            position = connection.execute(
                "SELECT COALESCE(MAX(position),-1)+1 FROM research_case_datasets WHERE case_id=?",
                (case_id,),
            ).fetchone()[0]
            connection.execute(
                "INSERT INTO research_case_datasets VALUES (?,?,?,?,?)",
                (
                    case_id,
                    *ref.identity,
                    position,
                    json.dumps(asdict(ref), sort_keys=True),
                ),
            )
            connection.execute(
                "UPDATE research_cases SET revision=revision+1,updated_at=? WHERE case_id=?",
                (now(), case_id),
            )
            return self._load(connection, case_id)

    def unlink(
        self, case_id, expected_revision, destination_fingerprint, extraction_id
    ):
        hex_id(case_id, 32)
        revision_number(expected_revision)
        identity = hex_id(destination_fingerprint), hex_id(extraction_id)
        self._require_existing()
        with self._connection(write=True) as connection:
            case = self._current(connection, case_id, expected_revision)
            if identity not in {item.identity for item in case.datasets}:
                return case
            connection.execute(
                "DELETE FROM research_case_datasets WHERE case_id=? AND destination_fingerprint=? AND extraction_id=?",
                (case_id, *identity),
            )
            connection.execute(
                "UPDATE research_cases SET revision=revision+1,updated_at=? WHERE case_id=?",
                (now(), case_id),
            )
            return self._load(connection, case_id)
