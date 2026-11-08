# Historical Stage 1 — Preservation and Retirement Record

**HBT-CENTAUR-ALL-STAGES-001 · 8 November 2026 · Pre-existing state exception**

The former `anthocab2/holberton-stage_1` repository contained Frost & Scoop
Stock Flow, not Centauro Bridge. Its one-commit history ended at
`fac178a7cdd7ea99b26bc8f68f6a6183d23c34d0`. The six Markdown files were the
README and Tasks 0–4. They preserve the original inventory concept, roles,
brainstorming, evaluation and scope; they are historical records only.

## Actual sequence

1. HBT-STAGES-PUBLISH-001 prepared an independent full-history Git bundle,
   original files, SHA-256 manifest, recovery instructions and verification logs.
2. A restore clone with `core.autocrlf=false` passed Git object validation and
   reproduced all six original file hashes. The mirror was not shallow.
3. Publication of the new academic material was blocked by unpublished local
   dependencies. No successful academic publication is inferred from the backup.
4. The owner subsequently gave a separate instruction to delete only the old
   repository and completed GitHub sign-in. GitHub confirmed deletion on
   8 November 2026; both authenticated and unauthenticated readbacks returned 404.
5. This consolidation began after that deletion. It does not delete, recreate,
   or publish any repository. Original local files and the backup are retained.

The new assignment's criterion “the old repository remains intact” therefore
cannot pass for the remote repository. This is a pre-existing exception, not a
deletion performed under this assignment. The earlier backup manifest's
“NOT ATTEMPTED” field describes its creation time; the later deletion record
supersedes that status. No academic deliverable depends on the deleted URL.

## Independent recovery artifact

The owner review package includes `historical-backup.zip`, an unchanged copy of
`HBT-STAGES-PUBLISH-001-historical-backup.zip` from the owner's deliverables.
The archive is independent of Centauro Bridge and contains:

- `holberton-stage_1-full-history.bundle` (14,040 bytes).
- The six original Markdown files and their manifest.
- `RESTORE.txt` and the original verification records.

Bundle SHA-256:

```text
415422601f9123f5d2987910e15bf3a309b24e914078d9ba15e23337a7d1b99d
```

To recover locally, extract the backup into a new directory, locate the bundle,
and run the following from its containing directory. These instructions do not
authorize a new remote or publication.

```text
git bundle verify holberton-stage_1-full-history.bundle
git clone --config core.autocrlf=false holberton-stage_1-full-history.bundle holberton-stage_1-restored
git -C holberton-stage_1-restored fsck --full --strict
git -C holberton-stage_1-restored rev-parse HEAD
```

Expected HEAD is `fac178a7cdd7ea99b26bc8f68f6a6183d23c34d0`. Compare the
restored files with the included SHA-256 manifest. The consolidation review
rechecks the retained bundle and restored files without changing the originals.

**Recommendation:** retain the independent backup and this chronology. No
further retirement operation is needed. Any restoration to GitHub would require
a separate owner decision. Review and publication of Centauro's Stages remain
separate from this historical deletion.
