# Local API and Data Reference

**HBT-FINAL-001 · static source extraction · 8 November 2026**

This inventory was extracted through Python AST inspection of the local source.
It does not import the application, generate requests, use credentials, or open
databases. The listed APIs are not claimed to exist in public commit 58dfb964.
For security, deployment, errors and story context, read the
[current baseline](CURRENT_LOCAL_BASELINE.md).

## Actual route declarations

The private beta and legacy read API are distinct application factories.
These are actual decorators, not proposed routes or a live endpoint probe.

| App source | Method | Path | Handler |
| --- | --- | --- | --- |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/runtime` | `runtime` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/health` | `health` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/connections` | `connections` |
| [beta.py — local reference](../holberton-local-references.md#l044) | POST | `/api/v1/connections/{connection_id}/check` | `connection_check` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/extractions` | `extraction_history` |
| [beta.py — local reference](../holberton-local-references.md#l044) | POST | `/api/v1/extractions/preview` | `extraction_preview` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/extractions/{operation_id}` | `extraction_detail` |
| [beta.py — local reference](../holberton-local-references.md#l044) | POST | `/api/v1/extractions/{operation_id}/start` | `extraction_start` |
| [beta.py — local reference](../holberton-local-references.md#l044) | POST | `/api/v1/extractions/{operation_id}/publish` | `extraction_publish` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/auth/csrf` | `csrf_token` |
| [beta.py — local reference](../holberton-local-references.md#l044) | POST | `/api/v1/auth/login` | `login` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/auth/me` | `me` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/auth/session` | `session_status` |
| [beta.py — local reference](../holberton-local-references.md#l044) | PATCH | `/api/v1/auth/session` | `remember_session` |
| [beta.py — local reference](../holberton-local-references.md#l044) | POST | `/api/v1/auth/logout` | `logout` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/preferences` | `get_preferences` |
| [beta.py — local reference](../holberton-local-references.md#l044) | PATCH | `/api/v1/preferences` | `save_preferences` |
| [beta.py — local reference](../holberton-local-references.md#l044) | POST | `/api/v1/cases/{case_id}/laboratory/calculate` | `laboratory_calculate` |
| [beta.py — local reference](../holberton-local-references.md#l044) | POST | `/api/v1/cases/{case_id}/laboratory/runs` | `laboratory_save` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/cases/{case_id}/laboratory/runs` | `laboratory_history` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/cases/{case_id}/laboratory/runs/{run_id}` | `laboratory_detail` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/activity` | `list_activity` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/assistant/status` | `assistant_status` |
| [beta.py — local reference](../holberton-local-references.md#l044) | POST | `/api/v1/cases/{case_id}/assistant/preview` | `assistant_preview` |
| [beta.py — local reference](../holberton-local-references.md#l044) | POST | `/api/v1/cases/{case_id}/assistant` | `assistant_answer` |
| [beta.py — local reference](../holberton-local-references.md#l044) | POST | `/api/v1/cases/{case_id}/assistant/cancel` | `assistant_cancel` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/activity/{activity_id}` | `activity_detail` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/cases` | `list_cases` |
| [beta.py — local reference](../holberton-local-references.md#l044) | POST | `/api/v1/cases` | `create_case` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/cases/{case_id}` | `get_case` |
| [beta.py — local reference](../holberton-local-references.md#l044) | PATCH | `/api/v1/cases/{case_id}` | `update_case` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/datasets` | `list_datasets` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/datasets/{library_dataset_id}` | `open_dataset` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/datasets/{library_dataset_id}/bars` | `dataset_bars` |
| [beta.py — local reference](../holberton-local-references.md#l044) | POST | `/api/v1/cases/{case_id}/datasets` | `link_dataset` |
| [beta.py — local reference](../holberton-local-references.md#l044) | DELETE | `/api/v1/cases/{case_id}/datasets/{library_dataset_id}` | `unlink_dataset` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/api/v1/cases/{case_id}/export` | `export` |
| [beta.py — local reference](../holberton-local-references.md#l044) | GET | `/` | `home` |
| [app.py — local reference](../holberton-local-references.md#l043) | GET | `/api/v1/health` | `health` |
| [app.py — local reference](../holberton-local-references.md#l043) | GET | `/api/v1/runtime` | `runtime` |
| [app.py — local reference](../holberton-local-references.md#l043) | GET | `/api/v1/datasets` | `datasets` |
| [app.py — local reference](../holberton-local-references.md#l043) | GET | `/api/v1/datasets/{extraction_id}/bars` | `bars` |
| [app.py — local reference](../holberton-local-references.md#l043) | GET | `/` | `home` |

## Request model declarations

Fields below are copied from static declarations. Inherited model constraints
and service-level validation still apply. StrictBody forbids extra fields and
uses strict typing. This is a reference, not a substitute for the full source.

### LoginBody

Source: [beta.py — local reference](../holberton-local-references.md#l044).

```python
email: str = Field(min_length=1, max_length=254)
password: str = Field(min_length=1, max_length=128, repr=False)
remember: bool = False
```

### SessionBody

Source: [beta.py — local reference](../holberton-local-references.md#l044).

```python
remember: bool
```

### CreateCaseBody

Source: [beta.py — local reference](../holberton-local-references.md#l044).

```python
title: str = Field(min_length=1, max_length=100)
objective: str = Field(min_length=1, max_length=1200)
notes: str = Field(default='', max_length=4000)
```

### UpdateCaseBody

Source: [beta.py — local reference](../holberton-local-references.md#l044).

```python
expected_revision: int = Field(ge=1)
status: Literal['active', 'archived']
```

### RevisionBody

Source: [beta.py — local reference](../holberton-local-references.md#l044).

```python
expected_revision: int = Field(ge=1)
```

### PreferenceBody

Source: [beta.py — local reference](../holberton-local-references.md#l044).

```python
locale: Literal['es', 'en']
```

### LinkDatasetBody

Source: [beta.py — local reference](../holberton-local-references.md#l044).

```python
library_dataset_id: str = Field(pattern='^[a-f0-9]{32}$')
```

### ExtractionPreviewBody

Source: [beta.py — local reference](../holberton-local-references.md#l044).

```python
connection_id: str = Field(pattern='^[A-Za-z0-9][A-Za-z0-9_.-]{0,47}$')
ticker: str = Field(pattern='^[A-Z0-9][A-Z0-9.:-]{0,31}$')
start_date: str = Field(pattern='^\\d{4}-\\d{2}-\\d{2}$')
end_date: str = Field(pattern='^\\d{4}-\\d{2}-\\d{2}$')
adjusted: bool = True
```

### ExecutionConfirmation

Source: [beta.py — local reference](../holberton-local-references.md#l044).

```python
confirmed: Literal[True]
```

## SQLite declarations

The following CREATE TABLE statements exist in the inspected web modules.
They describe declared structures, not an inspection of private live records.
Indexes, migration ordering and transaction invariants remain in the linked
source. Original jobs/Atlas contracts are in [data-design.md](data-design.md).

Source: [accounts.py — local reference](../holberton-local-references.md#l040).

```sql
CREATE TABLE IF NOT EXISTS web_remembered_sessions (session_hash TEXT PRIMARY KEY REFERENCES sessions(session_hash) ON DELETE CASCADE)
```

Source: [accounts.py — local reference](../holberton-local-references.md#l040).

```sql
CREATE TABLE users (user_id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, enabled INTEGER NOT NULL DEFAULT 1, created_at REAL NOT NULL)
```

Source: [accounts.py — local reference](../holberton-local-references.md#l040).

```sql
CREATE TABLE workspaces (workspace_id TEXT PRIMARY KEY, owner_user_id TEXT UNIQUE NOT NULL REFERENCES users(user_id), kind TEXT NOT NULL CHECK(kind='personal'))
```

Source: [accounts.py — local reference](../holberton-local-references.md#l040).

```sql
CREATE TABLE memberships (workspace_id TEXT REFERENCES workspaces(workspace_id), user_id TEXT REFERENCES users(user_id), role TEXT CHECK(role='owner'), PRIMARY KEY(workspace_id,user_id))
```

Source: [accounts.py — local reference](../holberton-local-references.md#l040).

```sql
CREATE TABLE sessions (session_hash TEXT PRIMARY KEY, user_id TEXT REFERENCES users(user_id), csrf TEXT NOT NULL, issued_at REAL NOT NULL, expires_at REAL NOT NULL, last_seen REAL NOT NULL, revoked_at REAL)
```

Source: [accounts.py — local reference](../holberton-local-references.md#l040).

```sql
CREATE TABLE login_limits (key TEXT PRIMARY KEY, started REAL NOT NULL, attempts INTEGER NOT NULL)
```

Source: [accounts.py — local reference](../holberton-local-references.md#l040).

```sql
CREATE TABLE web_cases (case_id TEXT PRIMARY KEY, workspace_id TEXT NOT NULL REFERENCES workspaces(workspace_id), title TEXT NOT NULL, objective TEXT NOT NULL, notes TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('active','archived')), revision INTEGER NOT NULL CHECK(revision>0), created_at TEXT NOT NULL, updated_at TEXT NOT NULL)
```

Source: [activity_schema.py — local reference](../holberton-local-references.md#l041).

```sql
CREATE TABLE activity_grants (activity_id TEXT PRIMARY KEY, workspace_id TEXT NOT NULL REFERENCES workspaces(workspace_id), source_id TEXT NOT NULL, source_stamp TEXT NOT NULL, job_id TEXT NOT NULL, job_stamp TEXT NOT NULL, active INTEGER NOT NULL CHECK(active IN (0,1)), revision INTEGER NOT NULL CHECK(revision>0), granted_at TEXT NOT NULL, revoked_at TEXT, UNIQUE(workspace_id,source_id,job_id))
```

Source: [activity_schema.py — local reference](../holberton-local-references.md#l041).

```sql
CREATE TABLE activity_audit (event_id TEXT PRIMARY KEY, workspace_id TEXT NOT NULL, activity_id TEXT NOT NULL, action TEXT NOT NULL CHECK(action IN ('grant','revoke')), permission_revision INTEGER NOT NULL, at TEXT NOT NULL, actor TEXT NOT NULL CHECK(actor='local_operator'))
```

Source: [ai_ledger.py — local reference](../holberton-local-references.md#l042).

```sql
CREATE TABLE IF NOT EXISTS ai_schema (version INTEGER PRIMARY KEY CHECK(version=1))
```

Source: [ai_ledger.py — local reference](../holberton-local-references.md#l042).

```sql
CREATE TABLE IF NOT EXISTS ai_runs (run_id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(user_id), started REAL NOT NULL, state TEXT NOT NULL, reserved INTEGER NOT NULL, charged INTEGER, input_tokens INTEGER, output_tokens INTEGER, model_calls INTEGER NOT NULL DEFAULT 0, tool_calls INTEGER NOT NULL DEFAULT 0, duration_ms INTEGER, model TEXT NOT NULL, prompt_version TEXT NOT NULL)
```

Source: [dataset_schema.py — local reference](../holberton-local-references.md#l046).

```sql
CREATE TABLE dataset_grants (library_dataset_id TEXT PRIMARY KEY, workspace_id TEXT NOT NULL REFERENCES workspaces(workspace_id), destination_fingerprint TEXT NOT NULL, extraction_id TEXT NOT NULL, source_id TEXT NOT NULL, source_stamp TEXT NOT NULL, job_stamp TEXT NOT NULL, request_json TEXT NOT NULL, active INTEGER NOT NULL CHECK(active IN (0,1)), revision INTEGER NOT NULL CHECK(revision>0), granted_at TEXT NOT NULL, revoked_at TEXT, UNIQUE(workspace_id,destination_fingerprint,extraction_id), UNIQUE(workspace_id,library_dataset_id))
```

Source: [dataset_schema.py — local reference](../holberton-local-references.md#l046).

```sql
CREATE TABLE case_datasets (workspace_id TEXT NOT NULL, case_id TEXT NOT NULL, library_dataset_id TEXT NOT NULL, reference_json TEXT NOT NULL, grant_revision INTEGER NOT NULL, PRIMARY KEY(case_id,library_dataset_id), FOREIGN KEY(workspace_id,case_id) REFERENCES web_cases(workspace_id,case_id), FOREIGN KEY(workspace_id,library_dataset_id) REFERENCES dataset_grants(workspace_id,library_dataset_id))
```

Source: [dataset_schema.py — local reference](../holberton-local-references.md#l046).

```sql
CREATE TABLE dataset_audit (event_id TEXT PRIMARY KEY, workspace_id TEXT NOT NULL, library_dataset_id TEXT NOT NULL, action TEXT NOT NULL CHECK(action IN ('grant','revoke')), permission_revision INTEGER NOT NULL, at TEXT NOT NULL, actor TEXT NOT NULL CHECK(actor='local_operator'))
```

Source: [extraction_store.py — local reference](../holberton-local-references.md#l047).

```sql
CREATE TABLE IF NOT EXISTS web_execution_schema (version INTEGER PRIMARY KEY CHECK(version=1))
```

Source: [extraction_store.py — local reference](../holberton-local-references.md#l047).

```sql
CREATE TABLE IF NOT EXISTS web_executions (operation_id TEXT PRIMARY KEY, workspace_id TEXT NOT NULL REFERENCES workspaces(workspace_id), user_id TEXT NOT NULL REFERENCES users(user_id), session_hash TEXT NOT NULL, connection_id TEXT NOT NULL, binding_stamp TEXT NOT NULL, request_json TEXT NOT NULL, extraction_id TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('preview','submitting','accepted','busy','unknown','reused','published')), created_at REAL NOT NULL, submitted_at REAL, job_id TEXT, library_dataset_id TEXT, activity_id TEXT, UNIQUE(connection_id,job_id))
```

Source: [extraction_store.py — local reference](../holberton-local-references.md#l047).

```sql
CREATE TABLE IF NOT EXISTS web_execution_events (event_id TEXT PRIMARY KEY, operation_id TEXT NOT NULL REFERENCES web_executions(operation_id), workspace_id TEXT NOT NULL, user_id TEXT NOT NULL, action TEXT NOT NULL, at REAL NOT NULL)
```

Source: [laboratory_store.py — local reference](../holberton-local-references.md#l048).

```sql
CREATE TABLE IF NOT EXISTS web_lab_schema (version INTEGER PRIMARY KEY CHECK(version=1))
```

Source: [laboratory_store.py — local reference](../holberton-local-references.md#l048).

```sql
CREATE TABLE IF NOT EXISTS web_lab_runs (run_id TEXT PRIMARY KEY, workspace_id TEXT NOT NULL REFERENCES workspaces(workspace_id), user_id TEXT NOT NULL REFERENCES users(user_id), case_id TEXT NOT NULL REFERENCES web_cases(case_id), saved_at TEXT NOT NULL, document TEXT NOT NULL, document_hash TEXT NOT NULL)
```

Source: [preferences_schema.py — local reference](../holberton-local-references.md#l049).

```sql
CREATE TABLE user_preferences (user_id TEXT PRIMARY KEY REFERENCES users(user_id), locale TEXT NOT NULL CHECK(locale IN ('es','en')))
```
