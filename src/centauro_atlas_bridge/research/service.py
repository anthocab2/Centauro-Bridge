"""Resolve trusted local jobs and revalidate through the existing canonical reader."""

from dataclasses import dataclass

from centauro_atlas_bridge.application.models import Request
from centauro_atlas_bridge.reading import canonical

from .models import (
    CaseConflict,
    CaseDatasetRef,
    CaseError,
    hex_id,
    now,
    revision_number,
)


@dataclass(frozen=True)
class Resolution:
    state: str
    message: str
    job: dict | None = None


class CaseUnavailable(CaseError):
    def __init__(self, state, message):
        self.state = state
        super().__init__(message)


class CaseService:
    def __init__(self, store, jobs, reader=None):
        self.store = store
        self.jobs = jobs
        self.reader = reader or canonical.read_extraction

    def resolve(self, destination_fingerprint, extraction_id, profile):
        identity = hex_id(destination_fingerprint), hex_id(extraction_id)
        jobs = [
            job
            for job in self.jobs()
            if (
                job.get("profile", {}).get("destination_fingerprint"),
                job.get("extraction_id"),
            )
            == identity
        ]
        if not jobs:
            return Resolution(
                "missing",
                "No disponible: la referencia ya no está en el catálogo local.",
            )
        if profile is None:
            return Resolution(
                "not_verified",
                "No verificado: activa el perfil original para comprobar los datos.",
            )
        if profile.public()["destination_fingerprint"] != destination_fingerprint:
            return Resolution(
                "other_destination",
                "Otro destino: el perfil activo no corresponde a esta referencia.",
            )
        candidates = [
            job
            for job in jobs
            if job.get("state") == "verified" and job.get("profile") == profile.public()
        ]
        if not candidates:
            return Resolution(
                "not_verified",
                "No verificado: falta un trabajo verificado compatible con el perfil original.",
            )
        return Resolution(
            "not_verified",
            "Disponible · no verificado en esta apertura. Usa Abrir y verificar datos.",
            candidates[0],
        )

    def open(self, destination_fingerprint, extraction_id, profile):
        resolution = self.resolve(destination_fingerprint, extraction_id, profile)
        if resolution.job is None:
            raise CaseUnavailable(resolution.state, resolution.message)
        try:
            dataset = self.reader(profile, resolution.job)
            if (
                type(dataset) is not canonical.CanonicalDataset
                or dataset.destination_fingerprint != destination_fingerprint
                or dataset.extraction_id != extraction_id
                or dataset.request != Request(**resolution.job["request"])
                or dataset.provider != profile.provider
            ):
                raise canonical.ReadingError("selection_mismatch")
            # Validate only the reader's allowlisted provenance, never UI-supplied metadata.
            self._reference(dataset)
            return dataset, resolution.job
        except canonical.ReadingError as error:
            inaccessible = error.code == "read_failed"
            raise CaseUnavailable(
                "inaccessible" if inaccessible else "not_verified",
                "Inaccesible: no se pudo consultar el origen. La asociación se conserva."
                if inaccessible
                else "No verificado: el lector no confirmó la integridad o identidad. La asociación se conserva.",
            ) from None
        except Exception:  # noqa: BLE001 -- provider/driver exceptions may contain credentials
            raise CaseUnavailable(
                "not_verified",
                "No verificado: la lectura no terminó de forma válida. Reintenta sin cambiar la asociación.",
            ) from None

    @staticmethod
    def _reference(dataset):
        return CaseDatasetRef(
            dataset.destination_fingerprint,
            dataset.extraction_id,
            dataset.request.ticker,
            dataset.provider,
            dataset.request.start_date,
            dataset.request.end_date,
            dataset.request.adjusted,
            "1day",
            dataset.snapshot_id,
            dataset.read_at,
            now(),
        )

    def link(
        self,
        case_id,
        expected_revision,
        destination_fingerprint,
        extraction_id,
        profile,
    ):
        hex_id(case_id, 32)
        revision_number(expected_revision)
        identity = hex_id(destination_fingerprint), hex_id(extraction_id)
        case = self.store.get(case_id)
        if case is None:
            raise CaseError("El expediente ya no está disponible.")
        if case.revision != expected_revision:
            raise CaseConflict()
        if case.status != "active":
            raise CaseError("Reactiva el expediente antes de añadir datasets.")
        if identity in {ref.identity for ref in case.datasets}:
            return case
        if len(case.datasets) >= 4:
            raise CaseError(
                "El expediente ya contiene cuatro datasets. Desvincula uno antes de añadir otro."
            )
        dataset, _ = self.open(*identity, profile)
        # The store checks the revision again, after the potentially slow network read.
        return self.store._link_verified(
            case_id, expected_revision, self._reference(dataset)
        )
