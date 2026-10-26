"""Canonical orchestration and immutable analysis history in research.sqlite3."""

import json
from dataclasses import asdict, dataclass
from uuid import uuid4

from centauro_atlas_bridge.ingestion.identity import calculate_payload_hash

from .analysis import (
    MAX_RESULT_BYTES,
    METHOD,
    AnalysisError,
    AnalysisResult,
    AnalysisSpec,
    DatasetInputRef,
    InputSeries,
    Observation,
    canonical_json,
    compute,
    day,
    digest,
    result_from_dict,
)
from .models import CaseConflict, hex_id, now, revision_number, timestamp
from .store import CaseStore

MAX_RUNS_PER_CASE = 100


def input_ref(ref):
    return DatasetInputRef(
        **{name: getattr(ref, name) for name in DatasetInputRef.__dataclass_fields__}
    )


@dataclass(frozen=True)
class AnalysisDraft:
    analysis_run_id: str
    result: AnalysisResult
    computed_at: str
    verified_at: tuple[str, ...]

    def __post_init__(self):
        hex_id(self.analysis_run_id, 32)
        timestamp(self.computed_at)
        if (
            type(self.result) is not AnalysisResult
            or self.result.spec.source_kind != "canonical"
        ):
            raise AnalysisError("Sólo se guardan análisis canónicos de un expediente.")
        if not isinstance(self.verified_at, tuple) or len(self.verified_at) != len(
            self.result.spec.inputs
        ):
            raise AnalysisError("Falta evidencia temporal de las lecturas.")
        for instant in self.verified_at:
            timestamp(instant)
            if instant > self.computed_at:
                raise AnalysisError("La lectura no puede ser posterior al cálculo.")


@dataclass(frozen=True)
class AnalysisRun:
    draft: AnalysisDraft
    case_revision_at_save: int
    saved_at: str
    status: str = "saved"

    def __post_init__(self):
        if type(self.draft) is not AnalysisDraft or self.status != "saved":
            raise AnalysisError("Registro de análisis inválido.")
        revision_number(self.case_revision_at_save)
        if self.case_revision_at_save != self.draft.result.spec.case_revision_at_start:
            raise AnalysisError("Revisión guardada incoherente.")
        timestamp(self.saved_at)


def run_from_dict(value):
    try:
        value = dict(value)
        draft = dict(value.pop("draft"))
        draft["result"] = result_from_dict(draft["result"])
        draft["verified_at"] = tuple(draft["verified_at"])
        return AnalysisRun(AnalysisDraft(**draft), **value)
    except (KeyError, TypeError, ValueError, AttributeError):
        raise AnalysisError(
            "Análisis histórico inválido; no se declara verificado."
        ) from None


def _check_case(case, expected_revision, identities):
    if case is None:
        raise AnalysisError("El expediente no está disponible.")
    if case.revision != expected_revision:
        raise CaseConflict()
    if case.status != "active":
        raise AnalysisError(
            "El expediente está archivado; reactívalo para calcular o guardar."
        )
    if (
        not isinstance(identities, tuple)
        or not 1 <= len(identities) <= 4
        or any(not isinstance(item, tuple) or len(item) != 2 for item in identities)
    ):
        raise AnalysisError("Selecciona entre uno y cuatro datasets distintos.")
    for identity in identities:
        for value in identity:
            hex_id(value)
    if len(set(identities)) != len(identities):
        raise AnalysisError("Selecciona entre uno y cuatro datasets distintos.")
    refs = {ref.identity: ref for ref in case.datasets}
    if any(identity not in refs for identity in identities):
        raise AnalysisError("Una referencia ya no pertenece al expediente.")
    return tuple(refs[identity] for identity in identities)


def execution_json(execution):
    """Export allowlisted run identity/times, alongside reproducible results."""
    if type(execution) is AnalysisRun:
        value = asdict(run_from_dict(asdict(execution)))
    elif type(execution) is AnalysisDraft:
        value = asdict(
            run_from_dict(
                asdict(
                    AnalysisRun(
                        execution,
                        execution.result.spec.case_revision_at_start,
                        execution.computed_at,
                    )
                )
            )
        )
        value.pop("saved_at")
        value.pop("case_revision_at_save")
        value["status"] = "computed_not_saved"
    else:
        raise AnalysisError("Ejecución no admitida para exportar.")
    return canonical_json(
        {
            "execution": value,
            "methodology": METHOD,
            "notice": "Evidencia histórica del cálculo; requiere revalidar. Sin notas, credenciales ni barras OHLCV.",
        }
    )


class AnalysisStore(CaseStore):
    def _migrate(self, connection):
        super()._migrate(connection)
        if self._version(connection) == 2:
            return
        connection.execute(
            "CREATE TABLE analysis_runs (analysis_run_id TEXT PRIMARY KEY, case_id TEXT NOT NULL REFERENCES research_cases(case_id), "
            "analysis_fingerprint TEXT NOT NULL, created_at TEXT NOT NULL, document TEXT NOT NULL, document_hash TEXT NOT NULL)"
        )
        connection.execute(
            "CREATE INDEX analysis_case_created ON analysis_runs(case_id,created_at)"
        )
        connection.execute("UPDATE research_schema SET version=2 WHERE singleton=1")

    @staticmethod
    def _decode(row):
        try:
            if len(row["document"].encode("utf-8")) > MAX_RESULT_BYTES:
                raise AnalysisError("Resultado guardado demasiado grande.")
            value = json.loads(row["document"])
            if digest(value) != row["document_hash"]:
                raise AnalysisError(
                    "El análisis histórico no coincide con su huella local."
                )
            run = run_from_dict(value)
            if (
                run.draft.analysis_run_id != row["analysis_run_id"]
                or run.draft.result.spec.case_id != row["case_id"]
                or run.draft.result.analysis_fingerprint != row["analysis_fingerprint"]
                or run.saved_at != row["created_at"]
            ):
                raise AnalysisError("Identidades del histórico incoherentes.")
            return run
        except (TypeError, ValueError, KeyError, OverflowError):
            raise AnalysisError(
                "Análisis histórico inválido; no se declara verificado."
            ) from None

    def history(self, case_id):
        hex_id(case_id, 32)
        if not self.path.exists():
            return []
        with self._connection() as connection:
            if not connection.execute(
                "SELECT 1 FROM sqlite_master WHERE name='analysis_runs'"
            ).fetchone():
                return []
            return [
                self._decode(row)
                for row in connection.execute(
                    "SELECT * FROM analysis_runs WHERE case_id=? ORDER BY created_at DESC,analysis_run_id",
                    (case_id,),
                )
            ]

    def save(self, draft):
        if type(draft) is not AnalysisDraft:
            raise AnalysisError("Calcula el análisis antes de guardarlo.")
        # Roundtrip strict types before opening a write transaction.
        run = run_from_dict(
            asdict(AnalysisRun(draft, draft.result.spec.case_revision_at_start, now()))
        )
        raw = canonical_json(asdict(run))
        if len(raw) > MAX_RESULT_BYTES:
            raise AnalysisError("Resultado demasiado grande; reduce el rango.")
        self._require_existing()
        spec = draft.result.spec
        with self._connection(write=True) as connection:
            refs = _check_case(
                self._load(connection, spec.case_id),
                spec.case_revision_at_start,
                tuple(ref.identity for ref in spec.inputs),
            )
            if tuple(input_ref(ref) for ref in refs) != spec.inputs:
                raise CaseConflict()
            previous = connection.execute(
                "SELECT * FROM analysis_runs WHERE analysis_run_id=?",
                (draft.analysis_run_id,),
            ).fetchone()
            if previous:
                saved = self._decode(previous)
                if saved.draft != draft:
                    raise AnalysisError(
                        "La identidad de ejecución ya tiene otro contenido."
                    )
                return saved  # Same compute event: no duplicate on repeated Save.
            count = connection.execute(
                "SELECT COUNT(*) FROM analysis_runs WHERE case_id=?", (spec.case_id,)
            ).fetchone()[0]
            if count >= MAX_RUNS_PER_CASE:
                raise AnalysisError(
                    "Límite de 100 análisis por expediente; se conservan todos los anteriores."
                )
            connection.execute(
                "INSERT INTO analysis_runs VALUES (?,?,?,?,?,?)",
                (
                    draft.analysis_run_id,
                    spec.case_id,
                    spec.fingerprint,
                    run.saved_at,
                    raw.decode("utf-8"),
                    digest(asdict(run)),
                ),
            )
        return run


class LaboratoryService:
    def __init__(self, cases, store=None):
        self.cases = cases
        self.store = store or AnalysisStore(cases.store.path.parent)

    def calculate(
        self, case_id, expected_revision, identities, date_from, date_to, profile
    ):
        hex_id(case_id, 32)
        revision_number(expected_revision)
        if profile is None:
            raise AnalysisError(
                "Activa el perfil original en Conexiones antes de calcular."
            )
        if day(date_from) > day(date_to):
            raise AnalysisError("El inicio no puede ser posterior al final.")
        case = self.cases.store.get(case_id)
        refs = _check_case(case, expected_revision, identities)
        spec = AnalysisSpec(
            case_id,
            expected_revision,
            tuple(input_ref(ref) for ref in refs),
            date_from,
            date_to,
        )
        series, verified = [], []
        for ref, expected in zip(refs, spec.inputs, strict=True):
            dataset, _ = self.cases.open(*ref.identity, profile)
            actual = DatasetInputRef(
                dataset.destination_fingerprint,
                dataset.extraction_id,
                dataset.snapshot_id,
                dataset.provider,
                dataset.request.ticker,
                dataset.request.adjusted,
                "1day",
                dataset.request.start_date,
                dataset.request.end_date,
            )
            snapshot = calculate_payload_hash(
                [
                    {"page": c.page, "hash": c.payload_hash, "ids": c.document_ids}
                    for c in dataset.captures
                ]
            )
            if actual != expected or snapshot != dataset.snapshot_id:
                raise AnalysisError(
                    "La identidad o snapshot cambió respecto a la referencia. Revísala en Mis datos y vuelve a vincularla explícitamente."
                )
            series.append(
                InputSeries(
                    actual,
                    tuple(Observation(b.timestamp, b.close) for b in dataset.bars),
                )
            )
            verified.append(dataset.read_at)
        result = compute(spec, tuple(series))
        _check_case(self.cases.store.get(case_id), expected_revision, identities)
        return AnalysisDraft(uuid4().hex, result, now(), tuple(verified))

    def save(self, draft):
        return self.store.save(draft)
