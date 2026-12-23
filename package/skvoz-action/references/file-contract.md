# File operations

This contract describes [skvoz_files.py](../scripts/skvoz_files.py), helper version 0.1.1, schema 1. It requires Python 3.9+ and macOS/Linux (fcntl). Use one cooperating writer. The helper does not read user permissions or current.md, so the agent must enforce the selected scope first.

## Choose the storage path

Read current and the exact existing record. Keep ordinary Markdown on its existing authorised file-tool route. Do not silently migrate it. An already selected records/versions/operations store uses the helper's conditional operations. Direct patches of managed records bypass its history and are not a fallback for conflicts. General permission, provenance and preservation rules apply to both routes.

<a id="plan-and-views"></a>
## Plans and derived views

Resolve the exact canonical records, view pages, IDs and authorised pointers from the existing personal entry. Reuse those links rather than making another plan. For ordinary Markdown read actual versions and check concurrency before writes. For helper stores use conditional operations and receipts. Update only authorised canonical records, views and pointers, then verify the affected targets/anchors. Partial updates remain partial. Multiple writes are not a single transaction or background synchronisation. A conflict requires reconciliation rather than forced overwrite.

## Before access

Read current permissions, prohibitions, revocations and current.md in the explicitly chosen home before dependent access and after a new session or rights change. Use targeted get rather than a full export. Missing mandatory data blocks the dependent operation.

Store(permitted_root, home, *, view_root=None, writable=True, permitted_view_root=None) takes explicit absolute paths. permitted_root must exist and home must be strictly inside it. The skill folder, author's home or an arbitrary working directory are not personal memory defaults. By default view_root stays in the root. For a separate view folder, permitted_view_root must equal view_root exactly, with a real existing parent, no traversal/symlinks and no overlap with home. Only the chosen folder can be created, not a chain of parents. The personal root is not widened. A read-only Store uses writable=False, needs existing records/ and operations/, and creates nothing. Path checks do not constrain other host tools or hostile concurrent writers.

## Stored records and exact API

records/ID.md starts with bytes ---\n, one-line compact sorted-key UTF-8 JSON, then \n---\n and the exact UTF-8 body. Preserve body line endings, negations, emoji and final newlines.

| Header field | Meaning |
|---|---|
| id | Stable record ID |
| type | Value of the kind argument, not a header named kind |
| schema_version | Integer 1 |
| version | Positive integer, starts at 1 and increments on update |
| status | String, default active |
| source | String up to 4096 characters, default empty |
| links | Relation name → destination ID |
| link_versions | Relation name → destination version at write time |
| dependencies | ID → {version: int, hash: str} |

get(record_id, *, version=None, check_dependencies=True) returns those fields plus body, content_hash (lowercase SHA-256 of the entire file), stale and sorted stale_dependencies. version=None reads current, a version number reads history. Dependency checking compares declared file hashes and missing files. It does not traverse all links or refresh downstream summaries.

Identifiers, kind, status and relation names match [A-Za-z0-9][A-Za-z0-9_-]{0,95}. Values are not repaired. There is no closed kind/status enum. Examples include task, diary-original, correction, analysis, review, active and partial. Only diary-original has a special immutable-update restriction. Links require existing records. parent/source/correction are relation names, not separate special fields. Meaning and cycles are not validated.

put(operation_id, record_id, body, *, kind='task', source='', expected_version=None, expected_hash=None, status='active', links=None, dependencies=None) returns {status: 'applied', record: ...}. Input dependencies use ID → positive version, unlike stored headers. Current dependency bytes must match that historical version. Updates replace the full record, so supply all desired source/status/links/dependencies. Body limit is 16 MiB UTF-8, a managed file 17 MiB, CLI input 16 MiB.

## Writes, retries and recovery

- For a new task choose unused record/operation IDs and verify the returned result with a targeted get.
- For an update get the current record, then use a new operation ID and expected_version and/or expected_hash. Both supplied guards must match. Versions are positive integers excluding bool. Hashes are exact lowercase SHA-256. A guard for a missing object conflicts. Existing record kind cannot change.
- Current bytes must also match versions/ID/N.md. A manual edit cannot become a trusted baseline merely by obtaining fresh tokens. On conflict stop, preserve a draft in permitted scope and reconcile without resetting control files or direct writes.
- Repeating an operation with identical parameters returns its verified receipt without a second effect. A different payload under the same ID raises ValueError. An old operation after a later update returns its historical result. Use get for the current version.
- On an uncertain outcome use recover(operation_id) with the same home and view_root before any new write. applied confirms its result, not_applied means the target effect has not occurred, and conflict requires reconciliation. A retry after not_applied needs a decision and a new ID. A missing receipt is FileNotFoundError, not proof of no effect.

versions/ID/N.md is an immutable byte-preserving archive. Use it or get with an explicit version for historical references. records/ID.md and current.md are mutable. Resolve links with link_versions to the corresponding historical object and verify ID/version/hash as needed.

operations/OP.json contains state (intent/applied), payload_hash, target, before_hash (string/null), after_hash, result, archive (path/null), extra (object/null). Projection receipts bind view_root. A different root conflicts before target reads or receipt changes, including applied operations. Repeat exact external-folder permission on recovery. Legacy unbound receipts only work inside the old root. Intent precedes archive/target writes. Projection extra holds path, before_hash and value. Per-file writes use a nearby temporary file, fsync, os.replace, directory fsync and byte check. There is no atomic multi-file operation.

## Diary and stale dependencies

Store exact originals under a separate ID and kind='diary-original'. A correction uses another ID, kind='correction', links={'source': original_id}. Analysis uses a third ID, kind='analysis', links to source/correction and conditional updates. Declare dependencies on actual used versions, not just links. A changed declared dependency marks its consumer stale. A correction added beside an unchanged original does not change its hash, so explicitly invalidate affected conclusions and update authorised analysis. Follow relevant dependency chains instead of treating unchanged intermediate bytes as proof of freshness. Ordinary Markdown needs equivalent explicit stale markers.

## Derived pages

sync_projection(operation_id, page, body, *, mode) accepts only these exact API identifiers: Сегодня, Неделя, Мой курс, Опоры, Как мне помогать. They are storage keys, not instructions to reply in Russian. Their content uses the selected primary language. Modes are init, auto and explicit_refresh.

- init creates a missing authorised page. Existing untracked pages are not adopted.
- auto changes only Сегодня/Неделя. Others return skipped. Eligible pages without a baseline need init.
- explicit_refresh is an explicit update, not permission to overwrite manual edits, and also needs initialisation.
- home/projections/PAGE.json stores hash, page and operation_id. Baseline mismatch or repeated init returns a conflict with page, proposed, actual_hash and baseline_hash. The proposal is home/proposals/OP.md and the source page stays intact. A returned conflict need not be an exception. Authorise proposal locations before live use.
- Success returns status, page and content_hash and archives projection-versions/OP.md. Skipped auto creates outcomes/OP.json. Page and baseline are separate effects. recover can finish the control mark after verifying the target. Later manual edits cause conflicts rather than automatic merging.

## CLI and export

Use the actual installed skill path:

    python3 -B /ABS/SKILL/scripts/skvoz_files.py --root ABS_ROOT --home ABS_HOME [--views ABS_VIEWS] [--view-scope ABS_EXACT_FOLDER] ACTION

For external views, --view-scope must exactly equal --views, including on recover. Actions are put, get, recover, project and export. put/project receive JSON stdin using the API parameter names. get takes --id ID and optional --version N. recover takes --op OP. project requires --views.

Exit 0 covers applied/skipped/reads. Exit 2 covers conflict/not_applied/errors. Ordinary outcomes are JSON stdout. Exceptions are JSON stderr with status, error and message. Conflict subclasses ValueError. PermissionError and FileNotFoundError describe scope/missing-file failures. An error is not rollback evidence. Reconcile by operation ID. get/export are read-only and --read-only blocks writes, including recover.

Store.export() and export_home(permitted_root, home) return schema_version, helper_version, records and versions. export_home creates no home. Export is an authorised full read, not routine entry. It excludes permissions/current, views, receipts, proposals and baselines and therefore is not a recovery backup. Pause cooperating writers for export. There is no atomic full snapshot or import/migration API.

The advisory .lock coordinates cooperating writers only. Path validation does not isolate a malicious editor, forged receipt, synchroniser or second machine. There is no guaranteed cleanup after killed processes or complete crash/power-loss recovery.

<a id="operational-client"></a>
## Everyday writes

Follow the [preview order](adaptation.md#presentation) when the user requested preview before saving. Keep status pending notification until actual delivery. Pass JSON in memory to the existing helper with subprocess.run and separate arguments. Avoid extra request files or a new program merely to save personal data. Choose IDs/guards from targeted get, inspect the returned object/receipt and use recover before retrying uncertain effects. Do not run engineering tests for every ordinary record write. For a code change run the relevant permitted check. [Executable examples](file-examples.md) are separate, explicit engineering work.
