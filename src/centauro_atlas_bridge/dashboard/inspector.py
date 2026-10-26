"""Read-only, ledger-scoped canonical document inspection for the dashboard."""

from bson import ObjectId, json_util

from centauro_atlas_bridge.application.connections import explicit_atlas_client
from centauro_atlas_bridge.reading.canonical import (
    ReadingError,
    reconstruct,
    validate_selection,
)


def safe_document(document):
    """A named projection, not an unrestricted database or unknown-field export."""
    allowed = (
        "_id",
        "source",
        "extracted_at",
        "payload_hash",
        "original_payload_hash",
        "ingestion_key",
    )
    result = {key: document[key] for key in allowed if key in document}
    for key, names in {
        "parameters": ("ticker", "start_date", "end_date", "adjusted", "sort", "limit"),
        "pagination": (
            "extraction_id",
            "page_number",
            "chunk_number",
            "total_chunks",
            "storage_mode",
        ),
        "payload": ("ticker", "status", "adjusted", "resultsCount", "queryCount"),
    }.items():
        result[key] = {
            name: document.get(key, {})[name]
            for name in names
            if name in document.get(key, {})
        }
    result["payload"]["results"] = [
        {
            key: value
            for key, value in row.items()
            if key in {"o", "h", "l", "c", "v", "t", "vw", "n", "otc"}
            and isinstance(value, (int, float, bool))
        }
        for row in document.get("payload", {}).get("results", [])
    ]
    return result


def inspect_document(profile, job, snapshot, document_id):
    validate_selection(profile, job)
    ids = [value for capture in snapshot.captures for value in capture.document_ids]
    if (
        document_id not in ids
        or snapshot.extraction_id != job["extraction_id"]
        or snapshot.destination_fingerprint
        != profile.public()["destination_fingerprint"]
    ):
        raise ReadingError("selection_mismatch")
    try:
        with explicit_atlas_client(profile) as client:
            database = client[profile.database]
            query = {"extraction_id": job["extraction_id"]}
            run = database["ingestion_runs"].find_one(query)
            ledgers = list(
                database["ingestion_page_ledger"].find(query).sort("page_number", 1)
            )
            mongo_ids = [
                ObjectId(value) if ObjectId.is_valid(value) else value for value in ids
            ]
            docs = list(
                database["raw_ingestion"].find(
                    {
                        "_id": {"$in": mongo_ids},
                        "pagination.extraction_id": job["extraction_id"],
                    }
                )
            )
            current = reconstruct(profile, job, run, ledgers, docs)
            if (
                current.snapshot_id != snapshot.snapshot_id
                or current.bars != snapshot.bars
            ):
                raise ReadingError("evidence_changed")
            if run != database["ingestion_runs"].find_one(query) or ledgers != list(
                database["ingestion_page_ledger"].find(query).sort("page_number", 1)
            ):
                raise ReadingError("evidence_changed")
            document = next(doc for doc in docs if str(doc["_id"]) == document_id)
            return json_util.dumps(
                safe_document(document), indent=2, ensure_ascii=False
            )
    except ReadingError:
        raise
    except Exception:  # noqa: BLE001 -- database exceptions may contain credentials
        raise ReadingError("read_failed") from None
