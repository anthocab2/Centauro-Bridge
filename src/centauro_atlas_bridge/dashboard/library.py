"""A local catalog of jobs, exact exports and annotations separate from ingestion."""

import csv
import hashlib
import io
import json
import sqlite3
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from centauro_atlas_bridge.application.models import InputError


@dataclass(frozen=True)
class DatasetEntry:
    key: str
    extraction_id: str
    jobs: tuple[dict, ...]

    @property
    def job(self):
        return next(
            (job for job in self.jobs if job["state"] == "verified"), self.jobs[0]
        )

    @property
    def request(self):
        return self.job["request"]


def entry_key(job):
    target = job["profile"]["destination_fingerprint"]
    return hashlib.sha256(f"{target}:{job['extraction_id']}".encode()).hexdigest()


def catalog(jobs):
    groups = {}
    for job in sorted(jobs, key=lambda row: row.get("created_at", ""), reverse=True):
        if job.get("extraction_id") and job.get("profile"):
            groups.setdefault(entry_key(job), []).append(job)
    return [
        DatasetEntry(key, rows[0]["extraction_id"], tuple(rows))
        for key, rows in groups.items()
    ]


def matching_job(entry, profile):
    if profile is None:
        return entry.job
    return next(
        (
            job
            for job in entry.jobs
            if job["profile"] == profile.public() and job["state"] == "verified"
        ),
        entry.job,
    )


def find_entries(entries, query="", verified_only=False, target=None, annotations=None):
    annotations = annotations or {}
    words = query.casefold().split()
    found = []
    for entry in entries:
        job = entry.job
        request = entry.request
        annotation = annotations.get(entry.key, {})
        text = " ".join(
            [
                request["ticker"],
                request["start_date"],
                request["end_date"],
                job["profile"]["destination_id"],
                job["profile"]["provider"],
                annotation.get("tags", ""),
                annotation.get("title", ""),
                entry.extraction_id,
            ]
        ).casefold()
        if (
            all(word in text for word in words)
            and (not verified_only or job["state"] == "verified")
            and (target is None or job["profile"]["destination_id"] == target)
        ):
            found.append(entry)
    return found


def exact_records(dataset, start=None, end=None):
    return [
        {
            "timestamp_utc": bar.timestamp.isoformat(),
            "open": bar.open,
            "high": bar.high,
            "low": bar.low,
            "close": bar.close,
            "volume": bar.volume,
            "pages": list(bar.pages),
        }
        for bar in dataset.bars
        if (start is None or bar.timestamp.date() >= start)
        and (end is None or bar.timestamp.date() <= end)
    ]


def export_csv(dataset, start=None, end=None):
    output = io.StringIO(newline="")
    fields = [
        "ticker",
        "timestamp_utc",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "adjusted",
        "provider",
        "extraction_id",
        "pages",
    ]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for row in exact_records(dataset, start, end):
        writer.writerow(
            row
            | {
                "ticker": dataset.request.ticker,
                "adjusted": dataset.request.adjusted,
                "provider": dataset.provider,
                "extraction_id": dataset.extraction_id,
                "pages": ";".join(map(str, row["pages"])),
            }
        )
    return output.getvalue().encode("utf-8-sig")


def report_json(dataset, start=None, end=None):
    return json.dumps(
        {
            "schema": "centauro.research-export.v1",
            "request": dataset.request.public(),
            "extraction_id": dataset.extraction_id,
            "snapshot_id": dataset.snapshot_id,
            "destination_fingerprint": dataset.destination_fingerprint,
            "read_at": dataset.read_at,
            "filter_utc": {
                "start": str(start) if start else None,
                "end": str(end) if end else None,
            },
            "exact_duplicates": dataset.exact_duplicates,
            "captures": [asdict(capture) for capture in dataset.captures],
            "records": exact_records(dataset, start, end),
        },
        ensure_ascii=False,
        indent=2,
        allow_nan=False,
    ).encode("utf-8")


class Notebook:
    """Optional user-authored metadata. Never touches the jobs DB or Atlas."""

    def __init__(self, directory: Path):
        self.path = directory / "research.sqlite3"

    def all(self):
        if not self.path.exists():
            return {}
        with sqlite3.connect(self.path) as connection:
            return {
                key: json.loads(document)
                for key, document in connection.execute(
                    "SELECT key, document FROM annotations"
                )
            }

    def save(self, key, title, tags, note, favorite, previous=None):
        if not (len(key) == 64 and all(c in "0123456789abcdef" for c in key)):
            raise InputError("Referencia de conjunto inválida.")
        if len(title) > 100 or len(tags) > 200 or len(note) > 4000:
            raise InputError("La nota excede el tamaño permitido.")
        value = {
            "title": title.strip(),
            "tags": tags.strip(),
            "note": note.strip(),
            "favorite": bool(favorite),
            "updated_at": datetime.now(UTC).isoformat(),
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS annotations (key TEXT PRIMARY KEY, document TEXT NOT NULL)"
            )
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT document FROM annotations WHERE key=?", (key,)
            ).fetchone()
            actual = json.loads(row[0])["updated_at"] if row else None
            if actual != previous:
                raise InputError(
                    "La nota cambió en otra sesión. Actualice antes de guardar."
                )
            connection.execute(
                "INSERT INTO annotations VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET document=excluded.document",
                (key, json.dumps(value)),
            )
        return value


def comparison(datasets, normalize=True):
    """Common observed instants only; never forward-fill missing market records."""
    if len(datasets) < 2:
        raise InputError("Abra al menos dos conjuntos para comparar.")
    if len({(d.provider, d.request.adjusted) for d in datasets}) != 1:
        raise InputError(
            "Use conjuntos del mismo proveedor y con el mismo ajuste de precios."
        )
    series = [
        pd.Series(
            {bar.timestamp: bar.close for bar in d.bars},
            name=f"{d.request.ticker} · {d.extraction_id[:8]} · {d.destination_fingerprint[:6]}",
            dtype=object,
        )
        for d in datasets
    ]
    frame = pd.concat(series, axis=1, join="inner").sort_index()
    if frame.empty:
        raise InputError("Los conjuntos no comparten instantes observados.")
    frame = frame.astype(float)
    if normalize:
        if (frame.iloc[0] == 0).any():
            raise InputError(
                "No se puede normalizar una serie cuyo primer cierre es cero."
            )
        frame = frame.divide(frame.iloc[0]).multiply(100)
    frame.index.name = "Fecha (UTC)"
    return frame
