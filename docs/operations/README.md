# Operations for the initial slice

[日本語](README-jp.md) | [Project README](../../README.md) | [Current contract](../STATUS.md)

**Not a production runbook or a verified disaster-recovery procedure.**
Use approved, sanitized, disposable test data for this initial release.
Destructive operations—including purge drills, schema resets, and restore
experiments—must run only against disposable test databases, never business
databases or real user histories.

## M5 operational foundations

Development identity: **0.4.0.dev1 / API v1 / schema 23**, stage
`m5-production-candidate`. This is not M5 completion or production qualification.
The foundations supply read-only operator/replication evidence, a SQL-only
physical PITR lab and an explicitly fenced owned HA rehearsal.
Published v0.3.0/M4 evidence retains its original identity.

### Schema-23 English projections

Migration `023_english_fts.sql` adds the opt-in `en-snowball-v1` profile and
backfills English lexical projections for canonical episodes and assertion
revisions, excluding tombstoned objects. New writes maintain both English and
Japanese projections transactionally. This increases projection storage and
write/migration work even when callers retain `simple-v1`; its production cost
and migration duration are not qualified. No model calls or external effects
are part of migration.

Stop/drain API, workers and administrator writers, reconcile uncertain COMMITs,
and back up before `pg-agmemory migrate` with matching schema-23 components.
Failure rolls back the profile constraints, projections, AGE guard and ledger
together. Existing simple/Japanese matching, RLS and temporal/source/deletion
checks are not relaxed. Do not serve with old code against the new schema.
There is no in-place downgrade; use an isolated schema-22 backup and matching
components for rollback, subject to latest deletion/source authority.

Schema-20/21/22 graph generations and receipts remain history, not current
serving authority. Disable any old AGE projection and explicitly rebuild,
record and publish schema-23 artifacts before re-enabling it. Generate matching
schema-23 recovery snapshots/bundles and manifests; old evidence is not relabeled.
The current graph resource recipe is v7/schema23 with unchanged workload and
thresholds; the v6/schema22 recipe is retained separately without new qualification.

### Schema-22 revision validation

Migration `022_bounded_revision_checks.sql` replaces the invoker functions
used by deferred assertion-history and relation-shape constraints. It avoids
repeated history/evidence/target scans at the existing 1,000-revision limit.
Contiguous system-time history, exact heads, evidence, typed targets and
caller-visible rows are still checked. Existing migrations, trigger deferral,
RLS, privileges and the five-second COMMIT budget remain unchanged.
COMMIT-time deferred validation is inside that budget, not an exempt phase.
The AGE receipt guard additionally requires schema 22 for new enabled
publications while retaining disabled schema-20/21 history.

Stop and drain API, workers and administrator writers before running
`pg-agmemory migrate` with matching schema-22 code. Reconcile any unconfirmed
COMMIT first; migration is not permission to retry or restart uncertain work.
Do not connect schema-21 components to the upgraded database. Before enabling
AGE again, explicitly disable the old projection and rebuild/record/publish
matching schema-22 artifacts: old receipts remain history, not serving authority.
Recovery evidence must likewise match the selected schema and authoritative
source/deletion state. There is no in-place downgrade; rollback requires an
isolated schema-21 backup and matching components, not deletion of migration
ledger rows. The published schema-21 M4 qualification does not qualify schema 22.

The upgrade regression checks rollback and successful replacement of both the
canonical validators and the AGE projection guard/captured-schema constraint,
including function identity, invoker security, grants, RLS and triggers.
The physical PITR preflight additionally requires contiguous WAL from the
manifest-backed backup interval through the named target, not just two endpoint
files. It measures the lab's 16 MiB segment size, handles timeline/segment
boundaries, and cannot substitute bundled backup WAL for post-backup bytes.
PostgreSQL's actual recovery remains the final replay check.

These checks are not backup retention enforcement. Before implementing expiry
against a deployment, specify its storage backend/inventory, recovery window,
legal holds and independently protected latest deletion/source authority.
Deleting WAL from an otherwise valid backup can make its recovery window
unusable; file age or a metadata receipt alone cannot establish safe deletion.

### Embedding-space migration readiness

```bash
pg-agmemory embedding-migration \
  --tenant-id "$TENANT_ID" --principal-id "$PRINCIPAL_ID" --scope-id "$SCOPE_ID" \
  --source-name "$SOURCE_MODEL" --source-revision "$SOURCE_REVISION" \
  --target-name "$TARGET_MODEL" --target-revision "$TARGET_REVISION"
```

This administrator-only, read-only assessment uses `PGAG_ADMIN_DATABASE_URL`
and evaluates the explicitly selected principal/scopes under runtime RLS.
It does not generate vectors, call a provider, register/delete a model, switch
application configuration or authorize cutover. Existing embedding upload and
recall already select exact model identities; no global model pointer is added.

The `pgag-embedding-migration-v1` report compares exact eligible revision and
input-digest coverage in both spaces. It accounts for temporal selection,
current authorization, epochs, model capacity and target write access, rather
than treating equal embedding counts as equivalent coverage. Use repeated
`--scope-id` values for the intended scope set; optional `--as-of`, `--known-at`
and expected-epoch pairs make the requested snapshot explicit. Input formats
are declared independently for source/target. Revision work is bounded to at
most 10,000 and issue samples to at most 100.

`ready` requires a nonempty eligible set and complete exact coverage in both
spaces; `incomplete` means projections are missing, `blocked` identifies
unsupported/stale or non-writable conditions, and `empty` never means ready.
Exit 0 means the assessment was produced, not approval to change serving.
Output may include bounded authorized reference IDs and must remain private.
An unavailable database fails explicitly, never as zero/complete coverage.

For migration, preserve the old model identity and projections, obtain approved
target embeddings using the existing explicit upload path, then assess the same
principal/scope/temporal selection again. Switch caller configuration only after
current authorization, coverage and model behavior have been reviewed. Keep old
configuration/projections for an explicitly controlled reversal; an old report
cannot authorize rollback after revocation, deletion or revision/epoch changes.
Model quality, provider attestation, inference cost, retirement and production
deployment acceptance remain separately owned decisions.

### One-shot monitoring export

`pg-agmemory monitoring-export` composes the existing read-only operations and
replication observations into a Prometheus textfile. It neither installs a
daemon/HTTP endpoint nor holds the tenant admission barrier. The two snapshots
are **not atomic together**, and replication statistics retain their existing
observational limitations.

Create an operator-owned private working directory and an explicit JSON policy,
for example this **collection-only** policy, which defines no alert thresholds:

```json
{"format":"pgag-monitoring-policy-v1","rules":[]}
```

```bash
pg-agmemory monitoring-export --tenant-id "$TENANT_ID" \
  --policy-file monitoring-policy.json --output metrics/tenant.prom
```

Use `PGAG_ADMIN_DATABASE_URL`; keep it outside model/planner environments.
The policy and output are local relative paths without traversal or symlinks.
The output directory must already exist, be privately owned, and permit secure
atomic replacement. The published file is mode `0600`; explicitly arrange
authorized collector access instead of making operator metadata world-readable.
Nonempty policy rules specify a supported fixed code, comparison operator,
numeric threshold and severity. There are no fabricated production thresholds.
Unknown observations remain unknown rather than zero or a healthy alert.

Successful collection publishes atomically and exits 0, including when an alert
is firing or unknown. Policy/database failures publish a failure-only file with
`pgag_collection_success=0`, omit observation/alert samples, and exit 1.
Publication failure exits 1 and can leave the previous file; argument errors
or a missing administrator URL exit 2 and can also leave previous output.
The caller must monitor exit status, collection success **and freshness**.
Do not interpret an old successful file as current health.

Use a nonoverlapping external scheduler. The deployment owns collector history,
retention, unknown/freshness alerts, routing and incident response. The exporter
does not acknowledge external side effects, change grants, retry jobs, promote
a replica, authorize service restart or prove backup expiration.

### Read-only operations status

```bash
pg-agmemory operations-status --tenant-id "$TENANT_ID"
```

This command uses `PGAG_ADMIN_DATABASE_URL`, not an agent token. Keep that
administrator credential outside planners, readers and source messages.
The connection starts with `default_transaction_read_only=on`, enters one
repeatable-read/read-only transaction, validates the current schema/pgvector
pins and uses UTC plus a single database clock value for lease evaluation.
After the tenant/epoch lookup, one aggregate statement returns fixed-size
metadata. Connection, statement and lock timeouts are five seconds. The
connection closes before returning or printing the report.

There is **no tenant advisory barrier, row lock, claim, renewal, purge or
mutation**. Concurrent operations are not paused for polling; the report is a
consistent snapshot, not a real-time admission decision. Counts are exact for
that MVCC snapshot, not sampled/truncated estimates. A timed-out or unavailable
database returns the usual redacted administrative error, never zero-valued
success. The current command requires the existing administrator role; it does
not install a new observer role or expose a public HTTP monitoring endpoint.

| Report section | Meaning and limits |
|---|---|
| `jobs` | Fixed state counts, due pending work, expired running leases, active epoch drift and oldest due age. It does not claim/retry jobs |
| `calls` | Durable unknown/success/failure outcomes, billing unknowns and reserved input/output bounds, even after a job is purged. These are not actual billed cost/tokens |
| `source` | Stored decisions, terminal/expired states and exact live read leases. Unexpired membership configurations that do not match the recorded lease are counted separately; no source/dataset/subject labels are emitted |
| `deletions` | Purged/blocked receipts, legacy manifests and target rows. `backup_retention_verified` stays false |
| `graph` | Registry enabled state and captured epoch/schema equality only. `serving_verified` stays false; canonical/physical AGE completeness is not checked |

The requested tenant ID and service/schema identity are included, but not memory
text, payloads, credentials, job/principal/scope IDs, source labels, signing keys
or graph names/digests. Warnings use a fixed vocabulary and return exit 0:
`standby_snapshot`, `job_lease_expired`, `job_epoch_drift`, `billing_unknown`,
`source_lease_expired`, `source_grant_mismatch`, `legacy_deletion_manifest`,
`graph_registry_stale`. They are facts for operator review, not a health verdict.
Command errors exit 1; malformed arguments or missing administrator URL exit 2.
`unexpected_grants` is a configuration-mismatch count, including an unexpected
empty permission array; it is not proof that an unauthorized read occurred.

`primary_snapshot` means only that this PostgreSQL instance was not in recovery
when queried. It does not prove leader fencing, quorum, current source ACLs or
safe startup. On a standby, `in_recovery:true` and `primary_snapshot:false`
make the weaker observation explicit. `restore_authorized`,
`source_authorization_verified` and `production_qualified` are always false.
This on-demand report does not persist a metrics history or replace `/readyz`;
automated collection/retention and production alert policies remain separate work.

### Read-only replication observations

```bash
pg-agmemory replication-status
```

This administrator-only, **cluster-global** command uses
`PGAG_ADMIN_DATABASE_URL` and the same read-only connection guard as
`operations-status`. It reports the local recovery role, observer-session
`synchronous_commit`, whether synchronous standby names are configured, role-safe
WAL positions, sender/receiver counts and slot counts. Logical senders are
separated from physical standbys. It does not emit peer addresses, usernames,
application/slot names or connection strings, and closes the connection before
returning the report.

Live PostgreSQL replication statistics are **not an atomic MVCC snapshot**.
An observer setting does not verify every writer's policy, and a streaming
sender does not prove leader fencing, quorum or a loss bound. Consequently,
`statistics_atomic`, `writer_policy_verified`, `fencing_verified`,
`promotion_authorized` and `production_qualified` remain false.
No lag estimate, healthy/leader verdict or promotion recommendation is inferred.
Warnings (`standby_replay_paused`, `standby_receiver_not_streaming`,
`synchronous_standby_missing`, `session_commit_not_remote_apply`,
`inactive_replication_slots`) still return exit 0; command failures remain
explicit redacted errors. This command changes no replication configuration,
slots, replay state or admission policy.

### Paused physical PITR lab

```bash
mkdir -p .review-artifacts
bash scripts/test-pitr-containers.sh .review-artifacts/m5-pitr-local container
# On a native Linux Docker host, use docker instead of container.
```

The output must be a **new, private, project-relative directory** with an
existing non-symlink parent. External database connection settings are rejected.
The runner creates only disposable named resources, generates private
credentials and uses the pinned PostgreSQL 18.6 / pgvector 0.8.6 image.
`PGAG_PITR_RUNTIME_IMAGE` can select a caller-owned matching runtime image;
the runner never deletes that image. Otherwise it builds its own runtime.
All Python and database operations run in Linux containers, not a host venv.

The drill performs `pg_basebackup` and `pg_verifybackup`, writes another
acknowledged Native episode **after the basebackup**, then creates the named
restore point. A later episode and terminal source notice intentionally differ
from that point. It forces a WAL switch and verifies actual archive completion,
copies/hashes the private physical files, destroys the source primary and starts
a fresh restore from those files. Recovery must stop at the named point with
`recovery_target_action=pause`, remain in recovery/read-only, and reject an
actual write attempt. No Memory API or worker is started and no server is promoted.

Verification requires the older episode/checkpoint and post-backup target
episode to survive, the post-target episode to be absent, cluster/timeline
identity and fingerprints to match the target, and the source cursor to differ
from the later reference. The new operations-status command is also exercised
against the real paused standby. A historical physical match deliberately keeps
`restore_authorized:false`: latest source/deletion obligations must be
reconciled separately before any explicitly approved restart.

Bounds are 512 MiB for the basebackup, 16 WAL segments / 256 MiB for the archive,
and 90-second archive/target waits. The terminal `pgag-pitr-drill-v1` report
distinguishes measured success from failure; an unmeasured
`latest_state_matches` is null, not an invented mismatch. Elapsed phase seconds
are observations, **not an RTO guarantee**. SQL-only PostgreSQL recovery is the
scope; physical AGE recovery, promotion, failover/partition fencing and HA are
not exercised.

The backup and WAL contain database roles, private keys/state and synthetic
payloads. Keep the whole output directory private; it is **not a release asset**
or an external metrics upload. The runner removes temporary credential files
and owned containers/images, but intentionally retains private evidence and
physical copies for the operator. Their expiration/destruction is not automated.
Backup, archive and restored server share a host/failure domain in this lab:
`production_qualified:false` and `host_failure_domain_independent:false` remain
mandatory. This does not establish production storage durability, RPO/RTO or
backup-retention enforcement.

### Explicitly fenced owned HA rehearsal

```bash
mkdir -p .review-artifacts
bash scripts/test-ha-containers.sh .review-artifacts/m5-ha-local \
  --allow-owned-promotion container
```

The opt-in is mandatory **before resource creation**. It authorizes only the
disposable standby created by this invocation, not a production promotion API.
External database targets, unsafe/existing output paths and unowned candidates
are refused. `PGAG_HA_RUNTIME_IMAGE` may select a matching caller-owned runtime;
that image is preserved. The same pinned SQL-only PostgreSQL/pgvector image,
private physical-copy rules and owned-resource cleanup apply as in the PITR lab.
Neither lab qualifies physical AGE recovery.

The harness creates a physical standby with separate administrator, Native
writer and replication credentials, verifies the basebackup manifest and
establishes a single physical streaming peer without replication slots.
It configures the owned primary for `remote_apply` and checks the policy on the
**actual restricted writer connections**, not merely the observer.
Two ordinary writes and one controlled replay-pause write are acknowledged.
During the sub-second pause it observes the writer's `SyncRep` wait and absence
of acknowledgement, then resumes replay without canceling or retrying COMMIT.
The replicas' acknowledged state is compared before the quiescent transition.

The v2 drill then pauses replay for a separate synthetic write using the shared
production COMMIT guard. It observes actual `SyncRep` and requires the fixed
five-second acknowledgement watchdog to return `commit_outcome_unknown`, with
the client connection closed and no success receipt released. The measured client
exit must occur **before replay resumes**; backend cancellation or termination
cannot manufacture that result. The existing query/lock/COMMIT limits remain.
While `SyncRep` is waiting, PostgreSQL has not yet removed the transaction from
the active-transaction array: another normal snapshot need not see its receipt.
The pre-exit evidence therefore records the wait and a local WAL-flush lower
bound, not MVCC receipt visibility or a commit-record/replication watermark.
Receipt visibility and exact contents are checked only after replay resumes.

After that observation, the harness resumes replay and performs read-only
reconciliation of the exact primary/standby state. The uncertain write has its
own identity, separate from the three acknowledged writes. No same-key replay,
retry, compensating mutation or effect execution is used to establish agreement.
`reconciled.json` records this later observation; it does not retroactively turn
the original unknown outcome into an acknowledged receipt. Only after agreement
does the existing fence/promotion sequence proceed.

An actual call to the promotion guard must first be refused while the original
primary exists. Only after targeted primary destruction, unsuccessful inspection/
execution of that exact primary, and a still-responsive container engine may
the gate open. It rechecks the candidate's physical system identity, timeline
and read-only recovery role before issuing `pg_promote`. Fencing is a live
owned-harness fact, not an accepted JSON assertion or a `replication-status`
recommendation.

After timeline advancement, exact reconciled content/processing fingerprints,
source cursor and the dispatched tool-effect state must survive. No effect is
executed or retried. One named Native service read/write probe is then allowed;
no HTTP service, agent or worker daemon starts. The promoted node has **no new
synchronous standby** and is explicitly degraded, so `serving_authorized` stays
false. This is an isolated test transition, not a generally reusable automatic
failover controller or a continued zero-loss deployment.

The v3 drill subsequently rebuilds a **fresh asynchronous replacement standby**
from a new basebackup of the promoted node. It verifies the manifest before
archiving and again after extraction into the new owned container. The original
primary's directory and the original-timeline backup are never reused as a
rejoin shortcut. Exact post-probe canonical/processing fingerprints, source
cursor and dispatched-effect state must match under read-only recovery, with
the same physical identity, promoted timeline and original uncertainty evidence.

After the replacement starts streaming, a bounded WAL switch on the owned
promoted node supplies an explicit catch-up target beyond the new backup.
Replaying through that target is an observation of physical streaming, not a
new memory mutation, a replayed tool effect or proof of future remote durability.
The host then rechecks the original primary's absence with a responsive engine.
In this replacement stage no synchronous policy is restored: the new sender is
asynchronous, the promoted writer policy stays `on`, and `serving_authorized`
remains false.
This does not qualify `pg_rewind`, stale-directory reuse, partitioned-primary
rejoin, automatic failback or cross-host/storage failure independence.

The v4 drill adds a separate **explicit owned synchronous-renewal phase** after
replacement verification and the host's fence recheck. It first rechecks the
exact replacement baseline, physical identity, promoted timeline and expected
asynchronous sender; missing or changed evidence must fail before configuration.
Only the owned promoted node is then configured with
`FIRST 1 (pgag_m5_replacement)` and `synchronous_commit=remote_apply`.

The test verifies that policy on a new restricted writer connection, not just
an administrator snapshot. One uniquely identified synthetic observation uses
the production COMMIT guard and unchanged five-second query/lock/COMMIT limits.
A sub-second replay pause on the replacement must produce actual `SyncRep`
without acknowledgement; replay resumes before successful guarded COMMIT.
Exact primary/replica state and the single declared write delta are compared,
preserving prior uncertain-outcome evidence, source decisions, checkpoint and
dispatched effects. The original primary's absence is checked again afterward.

The earlier asynchronous replacement evidence remains an earlier observation,
not rewritten as synchronous. Renewal does not retry the uncertain mutation,
start service/workers, execute effects or authorize production operation.
Unexpected cancellation, COMMIT uncertainty, a failed partial configuration or
state mismatch stops the lab without a passing renewal receipt.

The v5 drill then tests **controlled replication connection loss** on the owned
pair. The host saves the promoted node's HBA file and prepends rejection rules
only for physical replication by `pgag_ha_replication`, leaving administrator and
Native access unchanged. After reload/rule checks, it terminates exactly the
sender belonging to `pgag_m5_replacement`. No host firewall, shared cluster,
replay pause, synchronous-policy downgrade or automatic promotion is involved.
The standby remains running read-only while its reconnect attempts are refused.

After verifying the renewed baseline, role/lineage and absence of streaming,
one distinct restricted-writer observation must enter real `SyncRep` and exhaust
the unchanged five-second COMMIT watchdog. Client exit, connection closure and
`commit_outcome_unknown` are observed **before admission is restored**. Neither
backend cancellation nor a pre-exit MVCC receipt is used as evidence of that
outcome. `disconnect-pending.json` is private incomplete evidence, not a success
receipt, retry instruction or passing report.

The host restores the original HBA file byte-for-byte and reloads it. Only then
does read-only reconciliation wait for the same synchronous peer and compare
the exact private receipt and complete state on both nodes, allowing only the
single declared observation delta. Both unknown outcomes remain distinct from
acknowledged writes. No same-key replay, compensating write or effect execution
occurs. Another live original-primary fence check is required at the end.
A failed stage stops the harness and cleans up its owned resources; it cannot
overwrite a failed attempt as passed.

This is a deliberately rejected replication connection, **not a network
blackhole, arbitrary partition, primary rejoin or production loss bound**.
Restoring replication connectivity never authorizes service or worker restart.

The terminal `pgag-ha-drill-v5` report distinguishes measured facts from
unmeasured nulls. Backup size is bounded to 512 MiB, readiness waits to 90 seconds,
and promotion wait to 30 seconds. Phase timings are observations, not RTO.
`uncertain_commit_reconciled` requires the corresponding measured uncertainty
and replica evidence; a missing stage cannot produce a passing report.
Replacement backup verification, exact state evidence and the final live fence
recheck are also mandatory for a passing report. Renewal requires its own
measured writer/wait/state evidence and final live fence check.
Connection-loss reconciliation and its final live fence check are mandatory;
pending-only evidence cannot produce a pass.
References use `pgag-ha-reference-v5`; historical v1/v2/v3/v4 reports do not qualify
the added cases.
`production_qualified`, `host_failure_domain_independent`,
`network_partition_qualified`, `commit_timeout_qualified`, `automatic_failover`,
`automatic_service_start`, `serving_authorized` and `effect_reexecution` remain
false. Physical copies/reference files remain private and are not release assets.

**General synchronous wait cancellation remains a production gate.** PostgreSQL
18.6's [`SyncRepWaitForLSN`](https://github.com/postgres/postgres/blob/REL_18_6/src/backend/replication/syncrep.c)
can stop waiting with a warning after the transaction has already committed
locally. A timeout/cancellation therefore cannot be treated as proof of rollback
or remote durability. The short acknowledged pause and the separate
watchdog-expiry/reconciliation case do not qualify all application-wide
timeout/cancel, network partition, lost-acknowledgement or rejoin semantics. In
particular, replay is resumed and agreement checked before fencing: this is not
promotion of a replica with unknown catch-up or recovery of a partitioned primary.
Do not infer a
production RPO-zero contract from `remote_apply` or from this passing drill.

### Unconfirmed COMMIT outcomes

All application write boundaries use a shared synchronous/asynchronous COMMIT
guard, including Native mutations, worker claim/reservation/heartbeat/publication,
administrative changes, recovery apply, migrations, lexical rebuild and
provisioning. The guard records safe diagnostic fields during COMMIT rather
than raising from psycopg's notice callback. It enables transaction-local WARNING
delivery immediately before COMMIT, so warning-suppressing session defaults
cannot bypass detection. PostgreSQL 18's cancellation warning can use generic
SQLSTATE `01000`; generic COMMIT warnings conservatively fail closed rather
than relying on localized message matching. A canceled synchronous wait can
return a warning **after local commit**; it must not release a success receipt.
Normal transaction-body errors still roll back. Task cancellation still
propagates cancellation, not a success or a promise of rollback.
Nested savepoints are not independent durability boundaries. Guarded connections
must not be shared concurrently or committed manually; pipeline mode is rejected
because queued diagnostics cannot be attributed safely to COMMIT.

Native API suppresses its buffered response and returns
`503 {"code":"commit_outcome_unknown","request_id":"...","retryable":false}`.
SDK/MCP/other Native mutation adapters report `outcome_unknown:true` and
`retryable:false`, without echoing SQL, notice text or connection details.
Administrative mutation CLIs exit 1 with
`{"error":{"code":"commit_outcome_unknown","outcome_unknown":true}}`.
Read-only snapshots remain observations, not uncertain mutations.

Workers stop on an unconfirmed commit: they do not dispatch a provider after
an uncertain claim/reservation, record a compensating job failure after uncertain
publication, or continue the daemon retry loop. A provider already in flight
when its heartbeat fails is canceled locally; this does **not** prove external
execution or billing stopped. No lease, source permission or service restart
is automatically authorized by this error. Keep any external supervisor's
automatic restart disabled until reconciliation is complete.

Keep the original operation identity, exact payload and idempotency key for
operator reconciliation. Inspect the authoritative primary's receipt/job/source
cursor before deciding on any explicit recovery. A local row or same-key replay
only proves local state: a read-only replay may generate no WAL and does not
re-establish synchronous durability for an earlier canceled commit. Do not
change keys, blindly rerun migrations/provisioning, execute effects again, or
infer that promotion is safe. Replication policy, fencing and the chosen recovery
target require separate evidence. This guard does not establish production
RPO/RTO or change the HA lab's `commit_timeout_qualified:false`.
Statement timeout alone is not a reliable bound on PostgreSQL's synchronous
COMMIT wait. The explicit-cancellation regression observes `SyncRep` before
canceling its target backend; the acknowledgement deadline below does not need
server cancellation. No existing production timeout is increased or disabled.

### COMMIT acknowledgement deadline

Every guarded outer COMMIT has a fixed **5-second application acknowledgement
budget**, separate from PostgreSQL's statement and lock timeouts. It starts
immediately before COMMIT, after transaction-body work and warning-visibility
preparation. It is not a five-second request, transaction-body, migration or
provider deadline. Nested savepoints are not separate commits.
If deadline setup fails before COMMIT, the guard rolls back and reports the
existing dependency failure, not an attempted or unknown commit.

Expiry interrupts the exact client connection without requiring a cancellation
request to reach the server. It returns the existing `commit_outcome_unknown`,
never an ordinary retryable dependency failure or an asserted rollback. An
acknowledgement processed after expiry cannot turn that result into success.
Only the owning thread/task disposes of libpq state; deadline cleanup must finish
before connection reuse. Successful commits do not leave a watchdog capable of
interrupting a later transaction.

Disconnecting does not prove that the PostgreSQL backend stopped, released its
locks, rolled back or replicated. The local change may already be committed.
Keep the same operator-reconciliation procedure and leave automatic worker
restart disabled. The API does not install a cluster-wide circuit breaker:
operators must separately control admission and the authoritative recovery target.
The isolated SyncRep regression measures the client deadline first, then tears
down its named test backend to inspect persisted rows. That teardown is not a
product action or part of the measured five-second exit.

This is a best-effort local wait budget under a responsive host, not a hard
real-time guarantee during process suspension, resource starvation or OS failure.
External task cancellation remains cancellation, and the driver's separate
cancel-channel cleanup may have its own wait. Request-body reads, connection/
admission waits, transaction statements and response delivery retain their
existing separate limits, additionally bounded for Native HTTP by the request
deadline below. Partition/rejoin qualification remains open. No
`synchronous_commit` downgrade, failover, effect
reexecution or service restart is performed.

### Native request deadline

Every `/v1/` HTTP request has a fixed **30-second application lifecycle budget**
starting at middleware entry. **The first 29 seconds** cover authentication,
body reception, connection/principal lookup, the tenant admission barrier,
handler queries, guarded COMMIT and successful response delivery. The final
**one second is reserved for a sanitized error response**, with the same
absolute endpoint; no phase resets the budget. Existing ten-second body/send
limits and five-second database/COMMIT limits remain shorter independent caps.
`/healthz`, `/readyz`, startup, administrative commands and workers do not gain
this HTTP deadline. Capabilities advertise the request budget and reserve.

On expiry the owning event-loop thread closes only that request's registered
database connection before cancelling its task. It does not wait for a separate
PostgreSQL cancel connection or leave a background request running. Registration
starts immediately after connection establishment, before principal lookup or
admission. Cleanup removes the timer and connection association; a completed
request cannot interrupt the next request. Checks before COMMIT and each send
also reject late continuations when the timer has not yet been dispatched.
A connection-disposal failure is logged explicitly; timely driver cleanup
cannot then be guaranteed.

Before COMMIT is attempted, expiry can return `503 request_deadline_exceeded`
with `retryable:true`. During COMMIT, or after acknowledgement but before any
response attempt, it returns `503 commit_outcome_unknown`, `retryable:false`.
This prevents a locally committed mutation from looking like a retryable
pre-commit failure. Native mutation adapters remain conservatively
`outcome_unknown:true` on 5xx and never automatically retry. Read adapters do
not claim a mutation occurred. External task cancellation still propagates
as cancellation, not a manufactured timeout response.

Once any response send has started, expiry aborts delivery without writing a
second status or replacement body. Even ordinary authentication/error responses
are bounded; the reserved error send cannot extend past the absolute endpoint.
An unavailable or stalled transport may receive no complete error body.
Logs use fixed codes/request IDs, not SQL, credentials or memory payloads.
Commit timing is recorded only after acknowledgement, independently of whether
the complete HTTP response reaches the caller.

This is a cooperative application bound on a responsive event loop, **not an
end-to-end network SLA or hard real-time guarantee**. Reverse-proxy queues,
client-side deadlines and synchronous blocking code/telemetry remain outside
that guarantee. Native SDK transport limits may expire earlier and still mean
an uncertain mutation. Disconnect never proves backend termination, lock
release, rollback, replication or safe failover. Continue operator reconciliation;
do not automatically restart workers, promote replicas or replay effects.
For example, an admission backend may still be waiting for its advisory lock
after the client deadline has returned; its later cleanup is a separate observation.

M5 still needs a declared production topology/load profile, independent media,
production partition/failover and commit-outcome handling, monitoring/alert retention,
embedding-space migration, upgrade rehearsal and verified backup expiration.
The current v7 graph recipe uses schema 23 without changing workload or
thresholds. `examples/graph-resource-profile-m5-v6.json` preserves schema 22,
`examples/graph-resource-profile-m5-v5.json` preserves the schema-21
development recipe, and `examples/graph-resource-profile-m4-v4.1.json` and
`examples/graph-resource-profile-m4-v4.json` preserve the published M4
`v0.3.1` and `v0.3.0` recipes. Historical measurements do not qualify v7.

## M4 durable source-access coordinator

The release identity is **0.3.1 / API v1 / schema 21**, stage
`m4-integration-pilot` (`v0.3.1` is qualified at `b2fa023` as a
schema-preserving dependency-security patch over the explicit-retention pilot
qualified at `a869629`; see
[release evidence](../STATUS.md#m4-integration-pilot-v031)).
`pg-agmemory source-access` is an administrator-only, local command for a
**trusted upstream coordinator**. It accepts already-authenticated source
decisions; it is not a public webhook, signature verifier, source-query client
or grant inferred from snapshot metadata. Keep the admin DSN and target
tenant/scope/principal mapping outside source messages, readers and planners.

Migration 021 stores an immutable source binding, a monotonic notification
cursor and append-only application records in private `memory_ops` tables.
Runtime roles cannot read or write them. A binding manages one reader principal
in one scope; it does not revoke other members or discover every principal
using the same external dataset. A separate restricted maintenance identity
retains capture/deletion access. Audit that identity and any other grants:
this is not a substitute for the dedicated-scope deployment boundary.

```bash
# Trusted administrative configuration, never values selected by source text.
pg-agmemory source-access bind \
  --tenant-id "$TENANT_ID" --scope-id "$SOURCE_SCOPE_ID" --principal-id "$READER_ID" \
  --expected-access-epoch "$ACCESS_EPOCH" \
  --source-system "$SOURCE_SYSTEM" --dataset-id "$DATASET_ID" \
  --source-subject "$SOURCE_SUBJECT"
pg-agmemory source-access get \
  --tenant-id "$TENANT_ID" --scope-id "$SOURCE_SCOPE_ID" --principal-id "$READER_ID"
pg-agmemory source-access apply \
  --tenant-id "$TENANT_ID" --scope-id "$SOURCE_SCOPE_ID" --principal-id "$READER_ID" \
  --expected-access-epoch "$ACCESS_EPOCH" --notice-file "$VERIFIED_NOTICE_FILE"
```

Binding starts denied and removes an existing read-only grant atomically.
It refuses to repurpose a principal with write/delete/admin permissions.
Binding the same identity again neither resets the cursor nor revokes a newer
valid grant; changing that identity is refused. Once bound, ordinary
`scope-access set` refuses the managed target. `get` and emergency `revoke`
remain available. Notifications and administrative grants for unrelated scopes
are unaffected.

The bounded JSON notice format is `pgag-source-access-notice-v1`. It contains
`source` (`source_system`, `dataset_id`, `source_subject`), positive integer
`sequence`, `decision` (`allow`/`deny`), `reason`, and optional `acl_version`,
`verified_at`, `valid_until`. An allow requires reason `authorized` and all
three authorization fields. A denial uses `revoked`, `unavailable` or `deleted`
and no lease timestamps. The notice's source identity must match the binding.
The source connector must maintain the per-binding sequence durably; it must
not generate a fresh sequence merely to retry a failed delivery.

For an allow, database time must satisfy
`verified_at <= now < valid_until <= verified_at + 300 seconds`.
The resulting membership is **read only**, with exactly that expiry. Invalid
lease times fail closed by recording a denial, not by leaving a previous grant
active. A sequence gap similarly records a denial and advances the cursor;
missing notifications are never presumed to authorize access. A later,
contiguous, freshly verified allow can explicitly reopen a non-deleted binding.
Source deletion is terminal for the binding, even across gaps or later denial
messages. It blocks reads but does **not** claim physical payload purge; retain
the source-to-memory mapping and use the existing Native deletion workflow.

An exact repeat of the latest normalized notice is a no-op: no grant, lease
extension, epoch bump or second audit record. It reports current effective
permissions, including expiry or an emergency manual revocation. An older
sequence, changed payload under the same sequence, mismatched identity or stale
new-event access-epoch CAS is refused. Membership, ordinary access audit,
source state and source audit commit in one transaction under the tenant
barrier. A failed transaction cannot publish half an authorization change.
On uncertain commit results, inspect state and resend only the same verified
notice; never assume delivery failed or blindly obtain a new cursor.

Effective membership changes use the existing tenant access epoch. They can
invalidate epoch-bound processing, working snapshots and AGE projections just
like ordinary ACL edits; this command does not silently refresh or reexecute
them. Metadata-only notices need not allocate another access epoch.

`source_authorization_verified:false` is intentional: pg_agmemory verifies its
local contract, ordering and lease bounds, not the source system's credentials
or signatures. Grant expiry bounds coordinator outages; it does not make an
undelivered upstream revocation instantaneous. Do not automatically retain
shared business data until the real upstream authentication/notification path
and its target mapping have been connected and qualified.

### Signed source-notice receiver

`pg-agmemory source-notice apply` accepts a bounded **local signed delivery**,
verifies it without database access, and passes its notice to the existing
coordinator exactly once. It reuses core PyJWT/cryptography dependencies and
schema 21. There is no HTTP listener, remote key discovery, signing service,
implicit binding creation or automatic delivery/retry. A source-specific
authenticator must still make the real ACL decision and maintain its sequence;
an operator-owned relay is responsible for bringing its signed file here.

```bash
pg-agmemory source-notice apply \
  --profile "$TRUSTED_SOURCE_PROFILE" --delivery-file "$SIGNED_DELIVERY_FILE" \
  --expected-access-epoch "$ACCESS_EPOCH"
```

The administrator DSN remains in `PGAG_ADMIN_DATABASE_URL`, not the profile or
message. `--profile` is a regular JSON file, at most 32,768 bytes, with this
shape (replace the illustrative identifiers and public-key placeholder):

```json
{
  "format": "pgag-source-notice-profile-v1",
  "issuer": "https://source-issuer.example.invalid",
  "audience": "pgag-source-notices",
  "subject": "trusted-source-coordinator",
  "key_id": "source-signing-v1",
  "public_key": "<PEM-encoded RSA public key>",
  "tenant_id": "00000000-0000-0000-0000-000000000001",
  "scope_id": "00000000-0000-0000-0000-000000000002",
  "principal_id": "00000000-0000-0000-0000-000000000003",
  "source": {
    "source_system": "synthetic-source",
    "dataset_id": "dataset",
    "source_subject": "upstream-reader"
  }
}
```

Only an RSA **public** key of at least 2,048 bits is accepted. Protect profile
integrity even though the key is public: changing it changes who can authorize
the configured reader. Use a dedicated signer/audience, not the Native API's
end-user credentials. The signer subject identifies the trusted coordinator;
`source_subject` identifies the source reader. Tenant/scope/principal and source
mapping come only from this trusted profile and an already-established binding,
never from a token-selected URL or routing claim. Pin one key ID per profile;
key rotation/removal is an explicit operator action, with no JWKS fetching.
Raw `source-access` remains a privileged administrative path, not a requirement
that every database administrator use signatures.

The delivery file is strict JSON of at most 32,768 bytes:
`{"format":"pgag-signed-source-notice-v1","token":"<compact JWT>"}`.
The token is untrimmed ASCII, at most 16,384 bytes. Its protected header contains
**exactly** `alg:"RS256"`, `typ:"pgag-source-notice+jwt"` and the pinned `kid`.
Its payload contains **exactly** `iss`, `aud`, `sub`, `iat`, `exp` and `notice`.
`notice` has the existing `pgag-source-access-notice-v1` shape and must match the
configured source. `iss`/`aud`/`sub` match the profile exactly; audience arrays
are not accepted. `iat` and `exp` are integer NumericDates, with
`iat <= now < exp` and `0 < exp - iat <= 300` seconds, without clock leeway.
Duplicate JSON keys, non-finite values, unrecognized headers/claims, remote-key
hints, private keys and algorithm substitution are rejected. Do not place SQL,
business payloads, URLs for key retrieval or credentials in either envelope.

The trusted producer can sign its already-validated claims with the existing
PyJWT interface; private-key management is outside pg_agmemory:

```python
token = jwt.encode(
    {
        "iss": profile.issuer, "aud": profile.audience, "sub": profile.subject,
        "iat": issued_at_integer, "exp": issued_at_integer + 60,
        "notice": durable_notice.model_dump(mode="json"),
    },
    source_private_key,
    algorithm="RS256",
    headers={"typ": "pgag-source-notice+jwt", "kid": profile.key_id},
)
delivery = {"format": "pgag-signed-source-notice-v1", "token": token}
```

Here `durable_notice` is the producer's persisted decision, not a sequence
allocated by delivery code. Keep the private key on the producer side and use
restricted regular files for delivery; no private-key file is needed by the
receiver. Never copy source signing credentials into the Memory database.

The result distinguishes `notification_signature_verified:true` from
`source_authorization_verified:false`; `access` contains the usual coordinator
result. Authentication proves the pinned signer made the assertion, not that
pg_agmemory independently queried an upstream entitlement service. The outer
token lifetime is checked on receipt; database time independently enforces the
notice's original verification time and lease expiry when applying it. Waiting
for the database does not refresh either timestamp. Invalid signatures or
misrouted messages never reach the database and do **not** revoke an existing
lease; that lease still expires normally. A valid typed notice can atomically
deny for a sequence gap or invalid lease, returning its result with exit 1.
An explicitly requested denial succeeds normally.

Keep producer sequence and notice content durable across delivery failures.
Re-signing the **same** notice with a new delivery lifetime does not renew its
lease, consume another sequence, or undo an emergency revocation. An expired
delivery itself is rejected, including for a duplicate notice. A fresh notice
requires an actual new source decision, not an invented retry cursor.
Commit-unknown errors retain their existing classification; inspect state and
explicitly retry only a still-valid authenticated delivery. There is no second
receipt table or distributed transaction. Existing database audit records the
administrator role and normalized notice digest, not the signing key or JWT.
Secure transport, private delivery-file retention and signer audit are the
operator's responsibility; signatures do not encrypt files.

This receiver closes the local signature/routing boundary. Source-specific
production connectors and reliable transport/outbox operation are not supplied.
The supported explicit-retention pilot uses the bounded source-purge path below,
not arbitrary global source discovery. Automatic shared-business retention stays off.

### Registered dataset readers

`pg-agmemory source-dataset` provides bounded **administrator-only** discovery
and emergency revocation for an exact tenant/source-system/dataset. It uses
existing schema-21 bindings and grants; there is no new migration, background
fanout, source authenticator or Native reader endpoint.

```bash
pg-agmemory source-dataset get \
  --tenant-id "$TENANT_ID" --source-system "$SOURCE_SYSTEM" --dataset-id "$DATASET_ID"
# Inspect all targets; copy access_epoch and target_digest from that result.
pg-agmemory source-dataset revoke \
  --tenant-id "$TENANT_ID" --source-system "$SOURCE_SYSTEM" --dataset-id "$DATASET_ID" \
  --expected-access-epoch "$ACCESS_EPOCH" --expected-target-digest "$TARGET_DIGEST"
```

Use `PGAG_ADMIN_DATABASE_URL` and trusted configuration, never routing values
chosen by a prompt or unverified source message. Identifiers retain the binding's
whitespace normalization and case-sensitive equality. Discovery includes every
registered subject/scope for that dataset, ordered by scope/principal, up to
**100 bindings**. An empty match reports `source_dataset_not_bound`; more than
100 reports `source_dataset_target_limit`, without truncation or partial writes.
This is not a claim to discover unregistered readers or every retained snapshot.

The target digest binds the tenant, dataset and complete ordered binding
identities, not a wall-clock time or permission snapshot. New denied bindings
can change that set without changing the access epoch, so **both** the digest
and epoch must match before any revocation. A mismatch requires a fresh
inspection, not an automatic retry. The digest is a consistency token, not a
signature or authorization credential. Membership removal, per-target access
audit and epoch changes share one transaction and tenant response barrier.
Each removed membership advances the epoch once; absent memberships do not.
An expired but still configured grant is removed. A failure on a later target,
including epoch exhaustion, rolls back earlier changes too.

Only registered reader memberships are affected; maintenance identities,
unregistered members and other datasets/tenants remain untouched. Audit those
other grants separately. Source decision/cursor/event history is **unchanged**:
an old stored `allow` may coexist with empty current effective permissions.
The result explicitly reports `coverage:"registered_readers_only"`,
`source_notices_changed:false`, `physical_purge:false`,
`durable_dataset_block:false` and `source_authorization_verified:false`.
An exact replay of the last source notice cannot restore the removed grant,
but a later valid contiguous allow **can**, including an already in-flight
notice with an unexpired lease. Pause upstream coordinators if the emergency
denial must persist. This command does not pause them or fabricate a terminal
source-deletion notice. New bindings are not blocked.

On an uncertain commit, inspect current memberships and ordinary access audit
before deciding on another explicit operation. There is no batch receipt/retry
protocol or cross-database transaction. Physical source-to-memory discovery,
terminal dataset deletion/purge fanout and authenticated upstream notification
transport remain separate work; automatic shared-business retention stays off.

### Planned source snapshot purge

`source-purge` closes the **explicit-retention pilot's** deletion path without
inventing source events or interpreting a dataset revocation as permission to
delete arbitrary task memory. It is an administrator command using existing
schema-21 canonical rows, capture policies, source bindings and Native deletion.
It does not require a new migration or an SDK dependency in the core package.

Before planning, apply genuine terminal `deleted` source notices to every
registered reader in the dataset. Stop the source producer and explicitly set
each dedicated scope's capture policy to `enabled:false` with `scope-capture`;
retain its other policy fields. Ordinary dataset emergency `revoke` is not a
substitute for terminal source deletion. These preparation steps are separate
transactions: if one fails, keep clients stopped and reconcile it; no command
pretends the preparation is a cross-database atomic operation.

```bash
umask 077
pg-agmemory source-purge plan \
  --tenant-id "$TENANT_ID" --source-system "$SOURCE_SYSTEM" --dataset-id "$DATASET_ID" \
  --maintenance-principal-id "$MAINTENANCE_ID" > "$PRIVATE_PLAN_RESULT"
jq '.plan' "$PRIVATE_PLAN_RESULT" > "$PRIVATE_PLAN"
pg-agmemory source-purge apply \
  --tenant-id "$TENANT_ID" --source-system "$SOURCE_SYSTEM" --dataset-id "$DATASET_ID" \
  --maintenance-principal-id "$MAINTENANCE_ID" --plan-file "$PRIVATE_PLAN"
```

Use private regular files and `PGAG_ADMIN_DATABASE_URL`; plans contain memory
identifiers and digests, not snapshot text. The maintenance principal must
currently have read/delete permission on every selected scope. Administrative
discovery does not bypass that deletion boundary: execution switches the same
connection to the actual `pgag_runtime` role and binds the maintenance identity
before using `MemoryService.forget`. The tenant response barrier spans discovery,
runtime-role checks, deletion, commit and result delivery.

The entire operation is bounded to **100 registered reader bindings, 32 scopes
and 100 snapshot roots**. Each scope must represent one exact source identity
and have an explicitly disabled capture policy. Every canonical episode in
those scopes must be an `external-snapshot-v1` snapshot whose envelope agrees
with its physical scope, source identity, observation time and content digest.
Mixed, malformed or unrelated episodes cause an explicit refusal; they are not
silently skipped or deleted. This physical-scope check is stronger than
`ExternalSourceMemory.read_snapshot`, whose Native explanation alone cannot
prove scope. Too many targets fail without partial application. An empty set
of registered scopes is an error; registered scopes with no remaining episodes
produce an explicit empty plan, not a fabricated deletion receipt.

Application requires the exact deterministic plan, both tenant epochs and its
binding/root inventory to match current state. Capture stays disabled, so normal
Native observe cannot race a new snapshot into a completed inventory. Changes
to grants, source bindings, deletion state or payload identity require a fresh
plan. Existing Native provenance closure removes dependent assertions, graph
evidence, checkpoints, working state and effects within its own bounded deletion
contract. It retains object identities, tombstones, source-event fences, audit
and the Native deletion receipt; it does not execute a tool or a model.

The plan digest derives a stable Native idempotency key. After an uncertain
commit, explicitly retry the **same plan** to reconcile the original receipt;
do not synthesize a new plan/key and treat it as the missing operation. A replay
reports the historical planned roots, not proof that every possible future
dataset scope is empty. The result reports `coverage:"planned_source_snapshot_roots"`,
`capture_reenabled:false` and `backup_status:"operator_managed"`.
No path automatically reopens capture, source grants, clients or restored
checkpoints. New dataset scopes outside the registered inventory are not
globally prohibited; the trusted source producer must honor terminal deletion.

Backup expiration, copied/exported payloads and upstream storage remain operator
responsibilities. Recovery still requires exact source-binding/history equality:
an older backup whose source authority differs from the signed latest reference
is refused, not repaired by replaying notifications. An authenticated Native
deletion manifest handles the supported unchanged-authority purge history before
any explicit service restart. This is the bounded pilot, not arbitrary
source-system disaster recovery or automatic shared-business retention.

The composed pilot keeps the **trusted publishing harness** separate from the
lease-bound reader. Maintenance may author source-scope checkpoints for readers;
its SDK client/credentials must never be exposed to those readers or an
untrusted planner. Reader grants remain read only. Independent agent task
checkpoints use that agent's own task scope. Native checkpoint references and
the LangGraph bridge remain single-scope; the pilot does not weaken this
boundary or claim arbitrary cross-scope checkpoint composition.

### Schema 21 upgrade and recovery boundary

Build from tag `v0.3.1` and use matching service, SDK, CLI, MCP, hook and worker
components. The default runtime remains framework-free; install `[langgraph]`
only in the trusted harness. The supported pins remain Python 3.12.14,
PostgreSQL 18.6, pgvector 0.8.6 and optional patched AGE `72707aa`.
This is a source release, not a hosted service or a published PyPI/registry image.

Stop/drain API, workers and coordinators before migration and retain the old
source/component identity with protected backups. Apply the complete 1–21
ledger using the new administrator CLI, then use matching new components.
Source rollback alone cannot downgrade the database. SQL remains default.
Existing schema-19/20 graph-generation history remains readable but stale;
schema-20 AGE projection receipts/artifacts cannot authorize serving under
schema 21. Explicitly disable the old projection and build/record/publish a
current schema-21 artifact before opting back into AGE. Never modify the
published M3 tag, old migration files or historical qualification artifacts.

Processing/recovery fingerprints include both source-access tables. This first
increment treats their complete state/history as exact canonical recovery
content: **changed source authority since a backup is not imported by
`recovery-apply`**. An old backup with a different cursor, binding or application
record is refused rather than regressing an authorization sequence. Unchanged
state can round-trip with existing isolated recovery, but does not authorize
automatic startup or upstream lease renewal. Keep serving stopped until current
source authorization and deletion obligations have been independently
reconciled. General source-authority history replay remains separate work.

The schema-21 graph resource recipe has a new release identity and no
historical measurements are relabeled. The `v0.3.1` release recipe is
`M4-bounded-native-graph-v4.1`, retained as
`examples/graph-resource-profile-m4-v4.1.json` (digest
`f6385353f5364cc3db6a2d2a688f0356533e077de9e999271d364535bd86fa16`);
its workloads and thresholds are unchanged. The `v0.3.0` (`a869629`) recipe is
retained separately as `examples/graph-resource-profile-m4-v4.json` (digest
`cba4b77ce48090e5e675406fd3a26d6d1f4be1a8efbaa7837f4a1cd76f0aff55`), and the
frozen M3 v2 recipe as `examples/graph-resource-profile-m3-v2.json`; old
measurements still belong to their old commit/schema/profile, not the new
release build.

For rollback, the feature checkpoint is `2ef4539`, the versioned candidate
`dfe5d47`, the `v0.3.0` qualified implementation `a869629` (tag `v0.3.0`), and
the `v0.3.1` qualified implementation `b2fa023`. Keep protected pre-upgrade
backups and their matching components, but never serve an old backup until
current deletion/source obligations are reconciled. Schema-20 components must
not be pointed at schema 21. Roll forward with matching components after a
schema upgrade; source checkout alone is not a database downgrade or restored
authorization. No release command resumes clients or replays external effects.

## M4 external-source snapshot pilot

The optional Python SDK adapter `pg_agmemory.external_source` stores **explicit,
historical observations**, not current business values. It needs only the
existing `[sdk]` extra; there is no new service endpoint, migration, source
provider, credential store, background collector or automatic model call.
The source integration is caller-owned and is not a postgresem connector.

Use one dedicated scope for a trusted `(source_system, dataset_id,
source_subject)` binding. `SourceBinding` is startup configuration, never
selected by a prompt or source result. `ExternalSnapshot` records semantic
revision, query ID, observation time, ACL version, sanitized snapshot text and
its SHA-256 digest. Text whitespace is significant. The versioned
`pgag-external-snapshot-v1` envelope is stored as canonical JSON in an ordinary
episode, so existing provenance, deletion and logical-backup rules apply.
Evidence quotes must match that stored JSON, including escaping, rather than a
reconstructed unescaped text value. This is not a new server-side metadata index.
The digest detects inconsistent
payloads; it is **not** a signature, proof of source authority, grant, or proof
that an upstream ACL check happened. Callers must supply opaque, non-secret
identifiers and perform consent checks and secret/PII removal before capture.

Every snapshot has `requires_refresh:true` and authority `external_observation`.
A current answer requires a fresh source query under the current source
principal, even while a Memory read lease is valid. `read_snapshot` validates
the declared envelope/binding/digest after Native authorization, not an
independent upstream permission check. Native episode explanation has no
scope field; self-described envelope scope is not proof of its physical scope.
Restrict the token itself to the dedicated scope. Ordinary Native recall
continues to return the historical JSON as untrusted episode content.

### Source authorization leases and revocation

The snapshot-only deployment profile reuses **server-enforced, expiring scope
membership**, not a client-only check. A trusted coordinator validates source
authorization and maps it to a read-only Memory principal grant. Use a separate,
restricted maintenance identity for capture/deletion; never give that identity's
token or the administrator DSN to the serving reader or planner. Audit every
grant in this dedicated scope and remove permanent/broader reader grants.
Do not mix unrelated task memory into a source-bound scope.

For an **unbound** snapshot-only target, the existing manual procedure is:

```bash
# Privileged coordinator only; all IDs/epoch/expiry come from trusted configuration.
pg-agmemory scope-access get \
  --tenant-id "$TENANT_ID" --scope-id "$SOURCE_SCOPE_ID" --principal-id "$READER_ID"
pg-agmemory scope-access set \
  --tenant-id "$TENANT_ID" --scope-id "$SOURCE_SCOPE_ID" --principal-id "$READER_ID" \
  --expected-access-epoch "$ACCESS_EPOCH" --permissions read \
  --expires-at "$SOURCE_LEASE_END"
```

For a schema-21 managed binding, use `source-access apply` above instead;
ordinary `scope-access set` is deliberately refused.

Choose `SOURCE_LEASE_END` no later than the verified source authorization's
expiry and the operator's short freshness bound. This adapter does not enforce
a global TTL, authenticate source ACL versions, renew grants, or accept source
notifications. The coordinator must not renew from cached/unverified ACL data.
On source denial, revocation or inability to confirm authorization, explicitly
`scope-access revoke` with the current `--expected-access-epoch`. CAS conflicts
require a fresh inspection/source check, not an unconditional retry.
If the coordinator itself is unavailable, access ends at the existing lease's
expiry. This is bounded staleness, **not immediate upstream synchronization**.
Direct Native SDK/MCP/hook reads and dependent memories use the same RLS grants.
Already-delivered context must still be discarded by the host after revocation.

Source deletion uses a recorded successful capture's `memory_id` with Native
`forget` under the maintenance identity. Keep the authoritative notification and
target mapping until the deletion receipt confirms completion. Do not guess
missing targets, bypass receipt/closure limits, or report completion on timeout.
Native provenance links must reference that original episode so deletion reaches
assertions and checkpoints; copied text with no provenance is not protected by
association. A scope revocation hides all its memories without pretending it
purged them. Do not reactivate restored source scopes until the coordinator has
revalidated current source authority and reconciled required deletions.

### Capture outcomes and retries

`ExternalSourceMemory.capture` accepts an already-successful, caller-validated
source observation; it does not execute or certify the business query.
It returns `source_query_status:"succeeded"` separately from
`memory_capture_status:"stored"`, `"failed"` or `"outcome_unknown"`.
Only `stored` contains a Native observation receipt. Other outcomes include the
SDK's redacted error metadata and are not memory success or a business-query
failure. Invalid local contracts raise before network I/O; unrelated exceptions
are not swallowed. There are no automatic retries, extraction or embeddings.

Retain the exact snapshot, consent reference and idempotency key for an explicit
retry/reconciliation. The source event identity binds source system, dataset,
subject and query ID; changing a snapshot while reusing that query ID conflicts.
Use a new query ID for a genuinely new observation, not to bypass an unknown
capture outcome. A digest/ACL version is not permission to republish a purged
source. If capture is down, the business result can still be returned as a source
result, with its memory outcome explicitly pending/failed; ordinary task memory
does not depend on source-system availability.

[`examples/external_source_memory.py`](../../examples/external_source_memory.py)
uses only an explicitly approved synthetic fixture and the Native SDK.
Set its documented trusted `PGAG_*` bindings, persisted query/time/ACL/key inputs
and `PGAG_SYNTHETIC_CONSENT=yes`, then run
`uv run --frozen --extra sdk python examples/external_source_memory.py`.
It reports non-stored capture outcomes explicitly and exits nonzero without
retrying or printing snapshot text or tokens.
Automatic long-term retention of shared business data remains **disabled** until
a trusted upstream authorization/notification coordinator is connected and
qualified. Provider-specific synchronization, dataset-wide target discovery,
immediate revocation guarantees and full M4 qualification are not supplied by
this bounded snapshot adapter.

## M4 LangGraph safe-boundary pilot

The development branch adds an optional **LangGraph 1.2.11** integration, not a
new service release or completion of M4. Install from this checkout with
`uv sync --frozen --extra langgraph`. The ordinary service/runtime and core SDK
do not install LangGraph. Native API v1/schema 20 and the SQL/AGE choices are
unchanged.

`pg_agmemory.langgraph.LangGraphMemory` binds an already-open `AsyncMemoryClient`
to one trusted scope/run/branch. Supply the Native API origin and delegated
bearer token at process startup, never from prompts, recalled content or graph
state. `observe` remains an explicit admitted/sanitized capture, not automatic
conversation logging. `recall` must name exactly the bound scope and retains
the Native budgets, authorization, coverage and untrusted-context semantics.

`build_turn_graph(memory, planner)` compiles the real LangGraph sequence
`recall -> plan -> checkpoint`. The caller supplies a **pure, caller-owned**
async planner accepting `CheckpointState` and `RecallResult`; the pilot chooses
no model, invokes no external tool and grants no approval. Input includes the
exact expected checkpoint head, event watermark, memory references and a
caller-persisted idempotency key. Only typed Native checkpoint state is saved,
with harness `pg-agmemory-langgraph-pilot` version `1`/state schema `1`.
The graph conservatively adds every recalled item/revision to the declared
memory references, deduplicates exact pairs, and refuses a union exceeding the
Native 100-reference bound before planning. This preserves deletion dependencies
for recalled inputs without asking a model to judge relevance. Callers still
declare the provenance of the initial state and any other planner inputs.
No arbitrary LangGraph channels, messages, callbacks, credentials, serializer
objects or pending scheduler writes are persisted.

`restore` checks scope/run/harness compatibility before the Native restore
mutation and returns the complete reauthorized envelope for explicit review.
Use a never-used target branch and a stable restore idempotency key. It does
not invoke the graph, change the existing binding, execute `next_actions`, or
clear pending approvals. Inspect `resume_allowed`, `requires_reconciliation`,
`untracked_effects` and live `tool_effects`; resolve unknown/dispatched effects
through the existing ledger before starting any new work. A restored branch
needs a new explicit binding and the returned checkpoint ID as its head.
This is **not** `BaseCheckpointSaver`, `Command(resume=...)`, arbitrary graph
resumption, exactly-once external execution, or replay of a previous node.

Failures propagate without retries or success-shaped defaults. Capture and
checkpoint are separate transactions: failed recall/planning/checkpointing does
not undo an earlier observation. On an ambiguous mutation outcome, retain the
exact payload/key and reconcile through the Native SDK; do not rerun the whole
graph or blindly call a planner/tool again. Recheck permissions/source freshness
on subsequent operations and discard already-delivered context after revocation;
the service cannot revoke a Python object already handed to a caller.

See [`examples/langgraph_memory.py`](../../examples/langgraph_memory.py) for the
synthetic, deterministic, no-model example. Supply trusted `PGAG_API_URL`,
`PGAG_API_TOKEN`, `PGAG_SCOPE_ID`, fresh `PGAG_RUN_ID`/`PGAG_BRANCH_ID`, and explicit
`PGAG_SYNTHETIC_CONSENT=yes`, then run
`uv run --frozen --extra langgraph python examples/langgraph_memory.py`.
The token needs read/write access to that preprovisioned disposable scope.
The example carries the returned reference union into the next turn and uses
LangGraph's typed `ainvoke(..., version="v2").value` result.
It disables external LangSmith
tracing; host applications must likewise review tracing/callback configuration
before handing memory to a framework. The framework dependency includes its own
optional tracing clients, but this pilot does not authorize telemetry egress.
General harness scheduling, automatic triggers, external-source connectors,
postgresem/reranking and full M4 qualification remain separate work.

## M3 graph MVP deployment

The M3 source-release contract is **service 0.2.0 / Native API v1 / schema 20**,
capability stage `m3-graph-mvp`. Native Linux amd64/arm64 use Python3.12.14,
PostgreSQL18.6, pgvector0.8.6 and the separately pinned AGE72707aa source when
AGE is selected. This is a controlled-deployment graph MVP, not production,
HA/PITR, RPO/RTO or arbitrary-history restore certification.

Build the service from the qualified source tag; no hosted service, PyPI package
or published registry image is implied. Use matching SDK/MCP/hook/worker
components. API v1/schema20 staying unchanged is not a promise of mixed-service-
version compatibility. Default SQL requires no AGE installation. To select AGE,
use the patched image, current verified artifact and explicit publication below;
the old rc0 image and fixed-hop experiment are not alternatives.

Before upgrade, drain API/workers, stop automatic restart, and retain protected
backups with the exact source/component identity. Run `pg-agmemory migrate` with
the administrator DSN and verify the **complete1–20 ledger**, not only MAX(version).
There is no new migration from0.1.3/schema20; M2/schema18 needs019/020. Schema19
generation receipts remain authenticated/readable but stale; rebuild schema20
artifacts rather than relabeling them. Keep admin credentials out of runtime
containers. Source rollback alone does not downgrade a database.

AGE installation is not an in-place upgrade guarantee for an existing unpatched
extension. Do not manufacture a build stamp or privileged diagnostic to make
startup pass. Use a matching fresh patched extension and the canonical-only
restore/rebuild path for the declared scope. Recovery never automatically starts
an API, worker or model call. An enabled registry in an old backup is not
authorization to resume it.

The graph resource recipe has a new0.2.0 identity with the same workloads and
thresholds as the preserved0.1.3 recipe. Original reports retain their original
commits and profile digests; release promotion does not relabel them.
The published M2 tag `v0.1.0` and the qualified pre-release checkpoint `37f9c21`
remain rollback references, each requiring its matching database/artifact state.

## Patched AGE enabled profile

The current contract is **service 0.2.0 / API v1 / schema 20**, stage `m3-graph-mvp`.
The default remains `PGAG_GRAPH_BACKEND=sql`; `age` is an explicit, bounded profile,
not a silent fallback or a general production/HA certification. The unchanged
historical `Dockerfile.age` is **not** the enabled image.

```bash
docker build -f Dockerfile.age-patched -t pg-agmemory-age:72707aa .
docker build --target runtime -t pg-agmemory:0.2.0 .
```

The database image pins PostgreSQL18.6/pgvector0.8.6, public upstream
`fa109ef1ddb1c7a945a1c340195d650000e49713` and the exact local source changes through
`72707aab7ce982bf13cad3d102bd869dab07d64b`. Build checks verify the archive, patch
and resulting Git tree; untracked sibling-repository files are not copied.
`patches/age/source.json` records all hashes. The image's default command preloads
AGE. Do not replace that command with one omitting `shared_preload_libraries=age`.
Use protected persistent storage and a restricted network; never expose the
administrator DSN to API/worker containers.

Stop/drain API/workers and automatic restart, retain a matching backup, then
migrate with matching components. Migration 020 adds only a tenant-scoped serving
registry; it does **not** install AGE. On the patched database, separately run
`CREATE EXTENSION age` as administrator. Provision the ordinary non-owner,
NOSUPERUSER/NOBYPASSRLS runtime login as usual. Do not grant graph ownership,
`pg_read_all_settings`, or arbitrary SQL/DDL privileges to make startup pass.

Startup/readiness checks require the patched build stamp and the optional
extension's `ag_catalog.pgag_age_preloaded()` diagnostic. That no-argument
SECURITY DEFINER function has fixed `search_path=pg_catalog` and exposes only a
boolean for a fixed server setting. It reads no memory tables, accepts no setting
name and cannot authorize graph data. The runtime verifies its signature,
extension membership/owner and fixed configuration. The separate immutable
build stamp is meaningful only with a trusted pinned image, not a cryptographic
attestation against a malicious database administrator.

First prepare a **current schema-20 recorded head** using
`graph-generation get/begin`, `graph-artifact export/check`, then
`graph-generation record` with the exact file digest. Profile/receipt creation
alone still does not serve a graph. Publish the verified file with both CAS
revisions (0 means no projection registry yet; a first recorded head normally
has generation revision 2):

```bash
pg-agmemory age-projection get --tenant-id "$TENANT_ID"
pg-agmemory age-projection publish --tenant-id "$TENANT_ID" \
  --generation-id "$GENERATION_ID" --expected-generation-revision 2 \
  --expected-revision 0 --file /private/path/graph.json

# Set only on the API deployment that will use the published projections.
export PGAG_GRAPH_BACKEND=age
pg-agmemory serve
```

Publishing atomically builds/analyzes `pgag_age_<generation UUID without hyphens>`,
installs canonical read policies on both base and child labels with FORCE RLS,
and sets the enabled registry. It grants runtime SELECT/USAGE only. Replacing a
projection removes only the prior registry-bound graph in the same transaction;
errors roll back both DDL and registry. Republishing the same current head
rebuilds that graph atomically. Do not create or rename these schemas manually.
After a lost/unknown response, inspect `get`; do not blindly repeat a mutation.

Native `/v1/graph/expand` returns `backend:"age"` and a generation UUID
`projection_watermark`, not a clock or a constant-time mutation counter.
Real bounded VLE performs one-/two-hop exploration, then canonical joins enforce
exact IDs/revisions/directions, current permissions, evidence, temporal bounds,
cycle exclusion and deterministic budget order. Limits remain 16 seeds, two
hops and 100 paths; artifacts/projections are bounded to 10,000 nodes and 40,000
edge revisions. No arbitrary caller Cypher is accepted.

Every request checks the image, immutable-label protections, captured ACL/deletion
epochs and request-visible canonical topology completeness. Eligible additions
or revisions require a new generation; an old projection does not silently omit
newly visible paths. ACL expiry remains evaluated at statement time even when
the access epoch does not change. These bounded checks can be expensive: no
constant-time freshness or full-S graph latency claim is made. Statement timeout
is five seconds, not an end-to-end latency guarantee.

Missing/disabled projections return `graph_projection_unavailable` (409);
stale topology/epochs return `graph_projection_stale` (409); a runtime build
mismatch returns `graph_backend_unqualified` (503). No automatic SQL fallback,
rebuild, widening of visibility, or model call occurs.

```bash
pg-agmemory age-projection disable --tenant-id "$TENANT_ID" --expected-revision 1
# Explicit rollback selection, applied by restarting the API with this setting:
export PGAG_GRAPH_BACKEND=sql
```

Disable preserves the registry receipt and graph for controlled rebuild. SQL
selection works without AGE and never drops data. Changing an environment
variable does not reconfigure an already running API; drain/restart it.

Schema-19 generation receipts stay authenticated, immutable and readable but
stale after upgrade. Old pending builds can be abandoned; old recorded heads can
parent new schema-20 generations. Old graph files cannot be relabeled to schema20.
Take new schema-20 backups and regenerate current recovery artifacts.

**Recovery is deliberately bounded.** Operational snapshots cover 24 tables.
Without an explicit option, `recovery-apply` still refuses enabled projection
registries before writes. The disabled-before-backup workflow remains supported
when that registry stays unchanged in later evidence. Since v0.1.3, an enabled
baseline can instead use **atomic recovery and disabling**:

```bash
# Restore in an isolated cluster with APIs/workers/restarts stopped.
# Replay supported deletion suffixes first, then capture the exact current CAS.
pg-agmemory processing-recovery export --tenant-id "$TENANT_ID" \
  --file /private/path/restored-expected.json
pg-agmemory recovery-apply apply --tenant-id "$TENANT_ID" \
  --expected /private/path/restored-expected.json --bundle /private/path/latest-bundle.json \
  --isolated --disable-age-projection
```

`latest-bundle.json` must have been exported from the independently preserved
latest authoritative state, not fabricated from the old restored database.
The recovery key, canonical content, job identities, generation history and
entire projection receipt must still match their signed reference. The option
does not import a missing/newer generation or tolerate a changed registry.
Isolation is operational: deny application network access and stop automatic
restarts before restore; `--isolated` is an acknowledgment, not a network fence.

Within one transaction, recovery verifies the **exact** latest operational and
canonical fingerprints, then disables the matching enabled registry with its
normal revision+1 guard. It preserves the generation, artifact/input digests and
physical graph, verifies that only the projection fingerprint changed, and
rolls back everything on any failure. No AGE query, graph DDL, model call or
activation occurs during this operation.

For a **canonical-only** backup that deliberately omits rebuildable AGE catalog
and projection data, reinstall AGE from the same trusted patched image after
restore; never restore or repair graph OIDs/catalog counters by hand. The
projection registry and canonical generation history remain part of the backup.
The restored registry can be disabled by the operation above even when its
physical graph is absent. An enabled receipt is not proof that its graph exists
or is fit for serving.

The dedicated drill uses PostgreSQL18 `pg_dump --format=custom` with the explicit
exclusions `--exclude-extension=age --exclude-schema=ag_catalog
--exclude-schema='pgag_age_*'` and verifies the archive manifest contains no AGE
extension/catalog/projection entries. It rejects unrelated AGE graphs rather than
silently dropping them from this bounded memory-only profile. A fresh restore
requires `CREATE EXTENSION age` from the patched image and schema USAGE on
`ag_catalog` for `pgag_runtime` before runtime diagnostics; table-read policies and
grants are recreated by the publisher, never replaced by ownership or BYPASSRLS.
This is an explicit backup mode, not an automatic retry after full-AGE restore
failure. Full-AGE catalog round-trip currently remains unqualified.

The response deliberately reports `processing_state_matches:false`,
`operational_state_restored:true`, `age_projection_disabled:true`,
`projection_rebuild_required:true` and the single difference
`memory_ops.age_projection`. This is a verified recovery followed by an explicit
local disabling transition, **not** byte equality with an enabled reference.
An absent/already-disabled registry produces no such transition and reports
matching state. Lost/unknown outcomes require a fresh state export and receipt
inspection; do not blindly retry an old CAS or bypass a mismatch.

Keep services isolated. Confirm current canonical deletion/ACL/accounting state
and that AGE reads refuse the disabled projection. Then build/check/record a
current artifact and explicitly `age-projection publish` using the new registry
revision; source changes require a new child generation, never relabeling an old
artifact. If the old physical graph was deliberately omitted, add
`--rebuild-missing` to `age-projection publish`. This explicit option requires an
existing **disabled** registry, both its physical schema and AGE graph-catalog
entry to be entirely absent, both current CAS revisions and a verified current
artifact. Partial catalog/schema presence is rejected, not repaired; a graph
that still exists must use ordinary publication. Successful missing-graph
publication reports `rebuilt_missing_projection:true` and never drops another
graph as a substitute. Only separately approved startup may resume clients. Missing/newer
canonical content, changed generation histories, arbitrary restore histories,
HA/PITR and automatic reactivation remain unsupported. Exported artifact
retention/deletion remains operator-owned.

The reproducible isolated qualification is:

```bash
bash scripts/test-age-patched-containers.sh container
bash scripts/test-age-enabled-containers.sh container
bash scripts/test-age-recovery-containers.sh container
```

The first retains the old probe's expected results against the fixed source.
The second uses fresh independent test/HTTP clusters, the actual non-root runtime,
the real admin publisher and native HTTP selection. Docker/native CI runs the
same helpers on amd64 and arm64. Logs/images/digests distinguish this profile
from the old failed rc0 and rejected fixed-hop experiment.
The third destroys the source before actual canonical-only restore, verifies
recovery-key/canonical identity, quarantines the enabled receipt, checks disabled
HTTP refusal and explicitly rebuilds before current/historical native-SQL
comparison and purge/ACL negative checks. Dumps, credentials and private fixture
files are removed; content-free reports retain source identity and exclusions.

The enabled and recovery helpers accept `PGAG_AGE_RUNTIME_IMAGE` for an explicitly
selected, trusted non-root runtime built from the matching source. Without it,
they build the runtime themselves. Both record the selected image identity;
caller-supplied runtime images are never removed by cleanup. This also permits
an independently built runtime when a local container builder cannot transfer
the repository's allowlisted build context. Do not substitute an older image
merely because its service version matches.

## Native graph resource profile

`examples/graph-resource-profile.json` declares a separate, graph-only profile:
chain, fanout and multiseed graphs at 12 and 64 visible nodes, with hidden-scope
data retained in the same projection. The database receives 6 vCPU/24 GiB and
the application 2 vCPU/8 GiB, plus any separately recorded VM overhead CPUs.
Each of the six strata uses three warmup pairs and
30 measured pairs, alternating SQL-first and AGE-first, with the existing
two-hop/100-path bounds. The target remains **p95 strictly below 1,500 ms** for
every stratum, conservatively including connection, tenant barrier and commit.
Do not substitute a per-query timer for that whole-operation gate.

This is not the M2 S mixed workload, a cold-cache test, a concurrency guarantee
or proof that all 10,000-node/40,000-revision artifact limits are economical.
Before accepting timings, both backends must return the exact independently
expected canonical IDs, revisions, ordered paths and coverage, with permission
and historical controls. Warmups and failed/incomplete samples are not counted
as successful measurements. Build/publication, projection footprint, statement
counts and the full visible-topology freshness proof are reported separately.

The benchmark never disables RLS, skips the canonical proof, changes planner
settings to hide cost or calls a model. SQL remains an explicit deployment
selection, not an unreported fallback for an AGE measurement. Current per-request
freshness is a bounded proof, **not constant-time mutation tracking**; a later
implementation change requires its own semantic and cost evidence. Reports that
miss a threshold or a required sample remain failed, not a reduced qualification
with retrospectively smaller fixtures.

Run from a clean committed checkout; the default runner builds an immutable
`git archive` snapshot. The output must be a new private project-relative
directory, normally under ignored `.review-artifacts`:

```bash
bash scripts/measure-graph-resources.sh .review-artifacts/graph-resources-v1
# Docker uses an explicit empty mode argument:
bash scripts/measure-graph-resources.sh .review-artifacts/graph-resources-docker '' docker
# Short diagnostics deliberately never qualify:
bash scripts/measure-graph-resources.sh .review-artifacts/graph-preflight --preflight container
```

`--development` executes the full recipe using working files but remains
non-exact/unqualified. `--preflight` shortens sampling and also remains unqualified.
The canonical profile digest is
`37b0379d66341047d2def85621feff9f949cc5a42e3826d3746f51c175e0db0d`
for the0.2.0 `M3-bounded-native-graph-v2` identity;
the runner rejects altered profile fields and mismatching runtime service/schema.
Every raw sample retains safe error codes, expected-result digests and timing
boundaries; no raw SQL, source text or credentials are emitted into the report.
Warmup exclusion, order, both backend counts and all six strata are rechecked
from raw records, not trusted cached summary flags. A diagnostic report or an
incomplete/interrupted run cannot claim qualification. Export/publication time
includes the packaged administrator CLI overhead and is not a pure DB timer.

The current bounded implementation deliberately retains the complete per-request
proof. Passing this profile alone does not justify replacing it with a mutation
counter, skipping physical-projection checks or claiming constant-time freshness.
Larger graphs, more seeds, concurrent writers and a full-S co-resident dataset
need separately declared measurements before expanding the supported cost claim.

The preserved0.1.3/v1 profile has digest
`c89ed11ad1fc31038b2e168a56309c27d01521a627f2fed2e7b4ac6852fb2212`.
Only the profile name and service version change in v2; workload and gates do not.
Use the corresponding historical source checkout to reproduce v1, not an edited
v2 report. The release runs its new profile again with committed0.2.0 inputs.

## Graph generation metadata (schema 19)

This section records the schema-19 introduction. For current schema-20 versions,
artifact regeneration and AGE selection, follow the enabled profile above.

Development components are **service 0.1.1 / API v1 / schema 19**, capability
stage `m3-graph-generation-metadata`. The published M2 tag remains v0.1.0/schema18.
Drain API/workers and automatic restarts, retain a protected matching backup,
run `pg-agmemory migrate` as administrator and verify the complete 1–19 ledger.
Deploy matching clients/adapters/workers, preserve the admin recovery key, take
a fresh backup and regenerate schema-19 deletion/processing/application artifacts.
Old schema-18 artifacts are rejected, not relabeled. Source rollback alone
does not downgrade a database.

The new administrator CLI accepts one closed JSON request on stdin (at most
32 KiB UTF-8), with `PGAG_ADMIN_DATABASE_URL` supplied privately. It neither
loads AGE nor contacts a model. The runtime role cannot read/write the two
generation tables. This is not a public Native resource or a backend selector.
Replace placeholders below with actual UUIDs/digests and use the revision/input
digest returned by `get`, not invented values:

```bash
printf '%s\n' '{"operation":"get","tenant_id":"TENANT_UUID"}' | pg-agmemory graph-generation

printf '%s\n' '{"operation":"begin","tenant_id":"TENANT_UUID","expected_revision":0,"generation_id":"GENERATION_UUID","expected_input_digest":"INPUT_DIGEST_64_HEX","profile_digest":"PROFILE_DIGEST_64_HEX"}' | pg-agmemory graph-generation

printf '%s\n' '{"operation":"record","tenant_id":"TENANT_UUID","expected_revision":1,"generation_id":"GENERATION_UUID","expected_input_digest":"INPUT_DIGEST_64_HEX","artifact_digest":"ARTIFACT_DIGEST_64_HEX"}' | pg-agmemory graph-generation
```

`get` starts at revision 0 with no rows/head/build. `begin` reserves a supplied
generation UUID against both the observed revision and source digest. Only one
build may be pending per tenant. `record` requires the same pending generation
and input plus the current ledger revision; it records an operator-supplied
artifact digest, advances the recorded head and clears the pending build.
Previous records remain immutable. A different graph/ACL/deletion state rejects
completion, leaving the pending build available for explicit abandonment.
Profile/artifact digests bind declarations; they do not verify external bytes,
model quality or a graph's usability.

To discard a pending build, send `operation:"abandon"`, `tenant_id`,
`expected_revision`, `generation_id` and a 1–256-character `reason`, with no
digest arguments. It does not scan source data, so it works after source growth
exceeds capture limits; input/source-match fields are null, not guessed current.
Reasons must not contain source text or credentials: receipts are immutable
operational metadata, not general memory storage. There is no automatic retry,
expiry, pruning, producer job or graph activation. After an unknown/lost command
response, use `get` to reconcile; do not silently mint another generation.

All commands hold the tenant barrier through commit/output. Input capture uses
seven fixed, graph-relevant canonical selections, current access/deletion epochs
and the admin recovery key. Stored fingerprints expose counts/hashes, not source
content. Shared capture bounds are 1,000,000 rows per table, 256 MiB serialized
input total and 30 seconds, plus the normal per-statement database timeout.
This administrative scan is not a hot-read watermark/cache. A tenant may retain
at most 10,000 generation records in this first bounded contract.
Current permissions and statement-time expiry must still govern every future
graph read; `source_matches` does not grant authority.

**Every response says `artifact_verified:false` and `serving_enabled:false`.**
`recorded` means a receipt exists, not that a graph was built, verified, published
to clients or activated. The expensive fixed-hop and unqualified native-VLE
strategies stay disabled. Generation metadata is backend-neutral so a later
qualified strategy need not replace the input/receipt contract.

For recovery, these tables join the 23-table processing snapshot and the strict
content comparison, but are excluded from replacement rows. The v6 isolated
drill restores an unchanged, nonempty generation history, replays newer purges
and restores latest ACL/accounting; the old head remains stale and non-serving.
If generation history changed after the backup, the present application path
refuses it before writes. Keep a sufficiently recent backup; neither rewriting
immutable receipts nor importing unverifiable graph artifacts is supported.
Actual graph-data rebuild/reconciliation and production HA/PITR remain separate.

## Canonical graph artifacts

`pg-agmemory graph-artifact` is an admin-only, backend-neutral build-input
export/check command introduced at **service 0.1.1 / API v1 / schema 19**.
Current service 0.2.0 emits schema-20 files; the same commands/bounds apply. It makes no schema
change and does not build/activate an AGE graph. Supply `PGAG_ADMIN_DATABASE_URL`
privately. An existing pending generation or current recorded head is required;
unknown, abandoned and superseded generations are refused.

1. Use `graph-generation get/begin` as above to reserve a generation and input.
2. Export and check its artifact using the current ledger revision:

```bash
pg-agmemory graph-artifact export --tenant-id TENANT_UUID \
  --generation-id GENERATION_UUID --expected-revision 1 --file /private/path/graph.json
pg-agmemory graph-artifact check --tenant-id TENANT_UUID \
  --generation-id GENERATION_UUID --expected-revision 1 --file /private/path/graph.json
```

3. Record the returned `artifact_digest` using `graph-generation record`. This is
   a separate CAS operation; if the source or ledger changed, it refuses the
   receipt. A file left behind by failed recording is not a serving artifact.

Export/check leave the ledger unchanged. After successful recording, use its
new revision (normally 2 for the first generation) to check the old file or
export to a **different nonexistent path**. The bytes and SHA256 are identical
while that head and canonical input remain unchanged; generation state and
ledger revision are deliberately not part of the file. If data/ACL/deletion
epochs changed, create a new generation rather than relabeling the old one.
For unknown/lost output delivery, use `get` and `check`; do not overwrite or
silently replace files or generation identities.

Format `pgag-graph-artifact-v1` contains the tenant/generation/parent/profile
binding, matching-schema input fingerprints, canonical nodes and edge-revision history.
Nodes carry ID, scope and creation time. Edges carry ID/revision, scope,
source/target, allowlisted predicate and half-open valid/system intervals.
They are ordered uniquely with same-scope endpoints. No label, source payload,
quote, model response or secret is serialized. All retained tenant topology is
included: **this is a private administrator artifact, not a principal-authorized
query result**. A future graph reader must apply current canonical permissions,
source visibility, deletion and statement-time expiry on every traversal.

The signature is HMAC-SHA256 under the private recovery key, domain
`pgag-graph-artifact-v1:` followed by canonical unsigned JSON and its final newline.
The file digest is SHA256 of the full canonical signed JSON plus final newline.
`check` authenticates that binding **and** recomputes exact current canonical
content; a valid signature alone, a byte hash alone or a self-declared profile
cannot certify arbitrary graph data. A recorded head additionally requires the
file digest already stored in its receipt.

Successful export/check reports `artifact_verified:true` and
`serving_enabled:false`. Verification is narrowly scoped to these canonical
bytes; it does not change the generic generation receipt's
`artifact_verified:false`, activate a backend, prove access for another principal,
or certify an external extension. There is no file importer, public API endpoint,
automatic rebuild, pruning or inference call.

Bounds are **10,000 nodes, 40,000 edge revisions and 16 MiB per artifact**.
Canonical construction is bounded to 30 seconds, plus existing input-capture
bounds and per-statement timeouts. These are not whole-filesystem-I/O deadlines.
Both commands hold the tenant barrier through read-only snapshot validation and
output; export writes only after the read-only transaction commits. A file and
a later metadata write are not transactionally atomic across storage systems.

Export uses exclusive creation with mode 0600, refuses an existing file/symlink,
flushes file and directory metadata, and on write failure removes only its own
new file if its inode still matches. An externally replaced path is never
deleted; cleanup failure is explicit. `check` accepts only a regular file with
no group/other permissions, refuses final symlinks and oversized/malformed
input, and never repairs content silently. Use a trusted private directory and
protect artifacts/backups as operational metadata. Purging database memory does
not erase already exported files; operator retention/deletion still applies.
Restoring an older file does not bypass current source/ledger checks or authorize
service activation.

## M3 AGE qualification profile

The following is the retained **historical rc0 experiment**, not the separately
patched enabled profile above. Its failure and disabled strategy remain intact.

This is an **optional, disposable development profile**, not a service backend,
application migration or production image. The ordinary Dockerfile still builds
the same core runtime; only its test stage includes the AGE probe fixtures.
No AGE library or configuration is added to ordinary API/worker startup.

`Dockerfile.age` pins the existing PostgreSQL 18.6/pgvector 0.8.6 image and the
[official PG18/v1.8.0-rc0 asset](https://github.com/apache/age/releases/tag/PG18/v1.8.0-rc0).
The tag resolves to `e43dc1a12b78fba4acef9835b2b10379b8d243b4`; the release archive
SHA256 is `555736a31974255223778959ca8bcd9cb710b93a8fab1d846eaf3e84704b9417`.
The exact PostgreSQL server-header package is required. The tag's rc0 suffix is
not hidden by its 1.8.0 release title or extension catalog version.

```bash
# Fresh owned containers only; never point this profile at an application database.
bash scripts/test-age-containers.sh container
# On a Docker runner, use the same helper with docker instead.
```

The helper builds the pinned extension, checks its offline harness contracts and
starts a fresh dedicated database with `shared_preload_libraries=age`. Preloading
is necessary for this profile; the restricted reader does not receive permission
to LOAD libraries, own labels or bypass RLS. It authenticates as a NOINHERIT login
and explicitly SET ROLEs to the restricted `pgag_runtime`. This probe role is
created only in its fresh cluster, not the application's existing runtime role.
Base and child labels all have forced RLS. Query values use prepared agtype maps;
graph names, labels and templates are fixed harness constants.

**Current measured result on Linux/aarch64: qualification fails (exit 1).**
Six of the original 19 checks fail for bounded native variable-length Cypher,
including `*1..1`, `*1..2`, prepared reuse and traversal with no edge read policy.
Direct label SQL and explicit fixed-hop queries pass. The follow-up separates
40 passing fixed one-hop/prepared/context/deny-all/host-expansion checks, while
preserving the original VLE failures and the nonzero exit. Synthetic actor policy
context changes are not role-switch or canonical membership qualification.
The next candidate uses fixed one-hop templates plus bounded host traversal,
never VLE. It still requires actual canonical ACL/time, generation and oracle
integration; `adapter_qualified=false` remains explicit.

Exit 0 means all this probe's bounded checks passed, not production approval;
1 means qualification failed; setup/input failures exit nonzero (reported as 2
by the Python probe). Do not turn the observed nonzero result into an enabled
backend or silently filter the leaked paths. Core SQL remains the only enabled
backend. No model calls are made.

Failures retain logs/report under ignored `.review-artifacts/pgag-age-*`.
An existing private `PGAG_AGE_EVIDENCE_DIRECTORY` may instead receive a uniquely
named run subdirectory. `PGAG_AGE_TEST_IMAGE` may reuse a Python test image;
the AGE image is always built and source files are mounted explicitly for the
probe. The report binds its four input file hashes, archive/image pins and actual
runtime privileges. Owned containers/images are removed; only enumerated owned
artifacts are deleted. Preserve the failure report before rerunning, and do not
commit credentials or local raw artifacts.

### Fixed-hop candidate experiment

`scripts/age_graph_candidate.py` is an explicitly **unactivated laboratory
candidate**. It keeps fixed one-hop and native-VLE template generation separate;
the pinned artifact may execute only the fixed strategy. Selecting `native_vle`
returns `graph_backend_unqualified` before opening a connection. The original
native-VLE probe and failure record are unchanged for a future separately
qualified upstream fix; this runner does not repeat that investigation.

The candidate uses canonical tenant/principal/scope, source visibility and
effective times in its label policies, then shares the SQL oracle's canonical
neighbor filtering, ordering and path budget. Projection properties contain
identity/topology only, not canonical labels or source text. Runtime cannot own
or write labels. Requests use a single read transaction and the existing tenant
barrier. This is **not** a generation/freshness/rebuild/restore implementation:
conformance fixtures rebuild a quiesced projection for each request, and cost
fixtures build it once before paired reads.

```bash
# Fresh owned clusters only; no Native backend selection or live model calls.
bash scripts/test-age-graph-containers.sh container
```

This separate helper uses the same pinned AGE image, enables
`PGAG_TEST_AGE_GRAPH=1`, runs 20 live conformance cases and, only after they pass,
runs three cost cases with `PGAG_TEST_AGE_GRAPH_COST=1` on another fresh cluster.
Without those explicit opt-ins, these 23 cases skip. The ordinary test image
also includes 40 offline candidate contracts; skipped cases are not AGE passes.
No application CLI, backend setting or mandatory extension is added.

The initial completed cost run has 30 measured pairs plus three warmup pairs per
shape, alternating SQL-first and AGE-first. Each result must match the same
independent graph oracle. Reports retain failures, all sample timings, SQL counts
and nearest-rank p95. Request time includes connection/identity/serialization;
explicit transaction spans and summed cursor-execute time are reported separately.
The 5-second database limit is **per statement**, not a request latency target.
Build/storage overhead is not hidden inside read latency.

| Shape | Requested nodes/edges | Total projected nodes/revisions | Build ms | Projection bytes |
|---|---:|---:|---:|---:|
| Chain | 12/11 | 14/12 | 23.20 | 163,840 |
| Fanout | 25/24 | 39/36 | 21.00 | 196,608 |
| Multiseed | 14/40 | 53/76 | 17.28 | 245,760 |

The initial read overhead is 9–62x SQL by median request time, so this candidate
is **not adopted**. A separate statistics-only diagnostic, with three request
samples and two EXPLAIN samples per shape/backend/phase, applied `ANALYZE` to
canonical and projection tables while retaining the same permissions and runtime
settings. It removed roughly 202–210 ms of JIT work but left chain/fanout request
medians at 101.74/422.10 ms versus SQL 22.74/62.02 ms (4.47x/6.81x).
These small diagnostics are not a new paired p95 or a production capacity claim.
No global planner override or authorization relaxation is accepted to make the
workaround appear cheap. A successful conformance/cost-run exit means valid measurements, not
acceptable latency or permission to enable AGE. Private evidence stays in an
ignored `.review-artifacts/pgag-age-graph-*` directory; the helper cleans only
its own containers/images. Do not publish raw credentials or local failure logs.

## M2 core MVP deployment

The published M2 tag's contract is **service 0.1.0 / API v1 / schema 18**, capability stage
`m2-core-mvp`. Use matching API, worker, SDK, MCP and hook components; no rolling
or mixed-version compatibility is promised. The supported distribution profile
is native Linux amd64/arm64, Python 3.12.14, PostgreSQL 18.6 and pgvector 0.8.6,
with the immutable image/dependency pins in `Dockerfile`, `uv.lock` and the
container helper. No PyPI package, hosted service or registry image is implied:
build from the qualified source/tag and retain its identity.

```bash
# Run from the intended source checkout, not from an untracked local modification.
docker build --target runtime --tag pg-agmemory:0.1.0 .
# Optional full destructive qualification: owns disposable clusters; no live models.
bash scripts/test-containers.sh docker
```

Apple Container users may substitute `container` for these engine commands.
The runtime runs as UID/GID 10001. Use the existing administrator provisioning
commands with a private `PGAG_ADMIN_DATABASE_URL`; the API/worker use a separate
non-owner, non-superuser, NOBYPASSRLS login inheriting `pgag_runtime`, never the
administrator URL. Provision tenant/principal/scope memberships and the trusted
RS256 issuer/audience/public key before admitting requests. `/healthz` is liveness,
`/readyz` verifies runtime prerequisites, and authenticated `/v1/capabilities`
must report the matching version/schema/stage. TLS, perimeter policy and
credential storage remain operator responsibilities.

For upgrades, stop/drain API, workers and automatic restarts first. Retain a
protected pre-upgrade logical backup, original ACL/deletion/call evidence and
matching old code. Run `pg-agmemory migrate` as administrator with the new
components and verify the entire migration ledger **1–18**. A 0.0.35/schema-18
upgrade adds no DDL; older schemas need their ordinary migrations, including
the admin-only recovery key at 015. Take a fresh protected backup afterward.
Never edit ledger versions, invent old target mappings or recreate lost recovery
keys to bypass a refusal. Source rollback alone is not a database downgrade;
restore a matching backup/code pair in isolation and reconcile newer history.

Generation/embedding jobs remain disabled until an administrator explicitly
binds the allowed local worker profile, egress consent and budgets using
`scope-synthesis`. Capture permission is not model-call permission. Start only
matching workers with the intended fixed principal/profile; uncertain calls
keep their durable reservations and must not be blindly retried.

Restored databases remain isolated with API/model workers stopped. The bounded
`recovery-apply` procedure below requires matching canonical content/anchors/jobs,
the preserved admin key lineage and an independently retained authoritative
latest bundle. It does not import missing/newer content, replay new suppress
operations, exceed 100 expanded replay targets per receipt, accept overlapping
targets, or start services. Mutable bundle tables are capped at 10,000 rows each
and bundles at 16 MiB. Reopening needs separate operator approval after latest
deletion/ACL/policy/accounting checks; a passing CI run or `--isolated` flag is
not approval. Production capacity, HA/PITR, RPO/RTO and retention deadlines are M5.
The [evidence](../EVALUATION.md) keeps the S allocation and reference-model
observations separate, with no semantic-quality guarantee.

## Schema 18 tombstone read permissions

Introduced at **service 0.0.34 / API v1 / schema 18**. Stop/drain
API/workers before migration 018 and verify ledger 1–18. Generate fresh
current-schema recovery artifacts with matching code; the data and keys remain
unchanged. Do not rewrite or resign older evidence to claim it was qualified.
Tombstone metadata retains the same tenant, read/admin membership and
statement-time expiry rules, now evaluated as a set rather than scalar SQL for
each deleted target. Write/delete policies and runtime privileges are unchanged.

## Schema 17 tombstone visibility

Introduced at **service 0.0.33 / API v1 / schema 17**. Stop/drain
API/workers before migration 017. Verify the full 1–17 ledger with matching code
and take current-schema snapshots/bundles from the authoritative lineage; do not
edit old artifact version fields or MACs. Canonical data and recovery keys are
unchanged. Rollback uses the protected pre-migration backup and matching code.

The object policy uses a statement-local tenant tombstone anti-set. Object IDs
and tombstone target IDs are NOT NULL, making it equivalent to the old correlated
`NOT EXISTS` under the same forced RLS. This avoids a measured misestimated
embedding nested-loop join after the first deletion. It adds no cross-request
cache, definer bypass or write-policy change and does not disable JIT globally.

## Schema 16 read visibility

Introduced at **service 0.0.32 / API v1 / schema 16**. Stop/drain
API/workers for migration 016 and verify the full migration ledger before
restarting matching components. No canonical data or recovery key is rewritten.
Create current-schema recovery snapshots/bundles from the authoritative source;
do not edit version fields or signatures in older artifacts.

The object read policy replaces repeated scalar membership queries with the
same statement-local read/admin/expiry membership set. Episode/assertion,
revision, lexical and vector read policies use visible object IDs selected
under the object's forced RLS, rather than repeated scalar visibility calls.
There is no definer bypass, public cache, cross-request authorization cache or
write-policy change. Prepared executions re-evaluate context and membership.
Recall reuses one materialized candidate set for ranking and incomplete-index
coverage, including the no-ranked-row case. Existing ordering, RRF, temporal
filters, mandatory references and deletion/revocation response barriers remain.

## Schema 15 operational-state application

**Introduced at service 0.0.30 / API v1 / schema 15; current schema is 18.**
Stop/drain API, workers and
automatic restarts before migration 015. Use matching components and verify
migration history 1–15. Immediately take a new backup: migration 015 creates a
separate per-tenant recovery key, with forced RLS, no runtime policies/grants,
and an insert trigger for new tenants. Keys are generated from two strong random
PostgreSQL UUIDs without adding an extension. They are neither the runtime-readable
dedup key nor included in bundles. Preserve them in protected administrator backups.
Pre-15 backups lack this key; independently generated replacement keys do not
authenticate existing bundles. Do not remove migration records or invent keys
to bypass a refusal. Rollback requires a matching protected backup/code pair.

`recovery-apply` is an administrator-only **bounded state application**, not a
general restore orchestrator. Quiesce source writers/model handlers before export.
The target must remain isolated with API/workers stopped. It rejects other client
sessions, requires explicit `--isolated`, holds the tenant barrier and writer-blocking
table locks, and verifies the expected pre-state before modifying anything.
The flag is an operator attestation, not a network-isolation detector.

```bash
# On the independently preserved authoritative latest lineage:
pg-agmemory recovery-apply export --tenant-id "$TENANT_ID" --bundle "$BUNDLE"
# After approved isolated content restore/deletion replay on the target:
pg-agmemory processing-recovery export --tenant-id "$TENANT_ID" --file "$EXPECTED"
pg-agmemory recovery-apply apply --tenant-id "$TENANT_ID" \
  --bundle "$BUNDLE" --expected "$EXPECTED" --isolated
```

The bundle contains **sensitive operational rows**, including job payload/state,
idempotency responses and policy labels: unlike `processing-recovery`, it is not
a content-free fingerprint artifact. Export is exclusive, owner-private and
fsynced; keep the parent directory private and use protected/encrypted backup
storage. Limits are 10,000 rows per mutable table and 16 MiB per bundle.
A keyed MAC from the admin-only recovery key binds all rows, reference fingerprints
and content fingerprints. It authenticates a preserved artifact, not its freshness;
the operator must choose the authoritative latest lineage.

Application requires the same tenant/key lineage, no epoch regression, exactly
the already-applied deletion epoch, equivalent receipt/target deletion semantics,
and unchanged non-replaceable operational state. **25 canonical memory tables**
must already match the latest keyed fingerprints: this does not import missing
episodes, regenerate summaries/vectors or perform physical erasure. Changed
anchors, missing newer content, incomplete legacy deletion mappings or a
different job set fail closed rather than guessing a recovery transformation.
Access-policy history must be a complete contiguous sequence and retain its old
prefix. Existing reservations cannot disappear, change identity, revert settled
outcomes or refund consumed quota. Terminal jobs cannot regress.

It replaces a fixed set of 11 operational tables and updates existing job rows,
preserving original IDs, timestamps, policy epochs and model-call outcomes.
Migration 015 makes five live-write triggers conditional on a **transaction-local,
privileged** restore context; the normal runtime role cannot activate it, even by
setting the GUC. No broad trigger disable or replication-role override is used.
FK/check/uniqueness/deferred completeness constraints stay active. The transaction
must then match all 21 operational fingerprints and the 25 content fingerprints.
Any failure rolls back the entire application. Connection loss during commit is
reported as outcome unknown; inspect and compare before retrying, never blindly
repeat with a stale expected snapshot.

This preserves the declared operational state, not a byte-for-byte cluster:
general audit-event history/sequences are retained rather than replaced, and
HA/PITR, arbitrary histories, missing content and external provider state remain
outside the qualification. `restore_authorized=false` remains explicit; the
command does not automatically start services or waive remaining deployment gates.

The current **v5 drill** restores an old dump to a fresh cluster after deleting
the source cluster, preserves a two-receipt mixed suppress/purge baseline,
replays three subsequent purges, then applies
the authenticated latest bundle through the CLI. All original receipt IDs,
idempotency records, ACL/policy and 21 operational fingerprints now match, as do
35 canonical fingerprints. Eleven synthetic reservations (including unknown, failed and
succeeded) survive; duplicate semantic jobs retain their IDs, unknown retries
are refused and a new call is denied at the consumed quota. Probes roll back.
No external model requests or long-running API/worker processes are started.

Both purged and retained fixtures cover extraction/adoption/quarantined candidates,
episode/assertion vectors, working snapshots/tails, SQL graph and tool-effect
history. Retained provenance and vector/graph reads are checked. Typed checkpoint
restoration preserves exact state and unknown-effect blocking; epoch-stale working
snapshots reject read/resume explicitly. A suppressed original remains physically
stored but unreadable. The mixed prefix must be unchanged and disjoint; new
post-backup suppress, overlapping targets, altered history or purge receipts over
100 expanded targets fail closed. This does not enable Native suppress or
restore missing newer content. Keep services isolated after the drill/application.

## Resource measurements

The optional timing sink receives one immutable `RequestTiming` per Native
request, including failures/disconnects. Labels contain only the HTTP method,
registered route template, status and server-generated request ID; never body,
query string, actor, token or path-parameter values. It records response bytes,
connection/tenant-barrier time, handler time, commit time, transaction time and
total server time. Unreached phases remain `None`, not zero. The transaction span
starts before the DB connection/barrier and ends after successful commit, so it
includes queueing and is stricter than timing only the SQL or packer. Handler
time includes routing/validation/serialization; E2E is measured separately.
Sink failures are explicit and cannot roll back an already delivered commit.
Use a lightweight trusted sink; this is a tracing hook, not a new public route.

`examples/resource-profile-s.json` freezes the initial S recipe before the
formal run: 10 tenants, 100k episodes/whole-episode chunks, 10k assertions and
110k fixed 768-dimensional projections, 512-byte synthetic ASCII documents,
20 recall/s, 5 auto-extract observe/s and two controlled-provider workers.
The 30-minute steady window follows a 60-second warmup. The database is bounded
to 6 vCPU/24 GiB and the application plus workers to 2 vCPU/8 GiB; the client is
separate. Selectivity is 100/10/1/0.1% **within a request tenant**, not a
cross-tenant authorization escape. Lexical/vector/hybrid cohorts are crossed
with every tenant/selectivity. Bulk fixtures include native-equivalent source,
projection, idempotency and audit metadata; fixture loading is not ingest latency.

```bash
# Apple Container, Linux-only; output directory must be new and private.
bash scripts/measure-resources.sh /absolute/private/path/development --development
bash scripts/measure-resources.sh /absolute/private/path/S-preflight --preflight
bash scripts/measure-resources.sh /absolute/private/path/S
```

Development uses 2 tenants/2,000 episodes/200 assertions and a 30-second steady
window. Preflight uses the complete S dataset but only 30 seconds. Neither is S
qualification. Non-development runs require a clean committed tree and use a
`git archive`, read-only code mounts, exact commit identity and input hashes.
Open-loop scheduling records drops, lateness and transport/contract failures;
it does not replace slow requests with faster samples. Reports include matched
server/client timings, recall strata, worker outcomes/queue lag, 1 Hz guest
CPU/memory samples and DB/index/WAL/logical-backup bytes. Hardware `perf` counters
are not collected and host kernel settings are not changed. Guest accounting
does not measure host virtualization overhead or exclusive-host capacity.

The controlled provider returns a contract-valid empty extraction after 10 ms:
no paid/cloud/live-model calls or model-quality claims. Bodies/vectors never
appear in timing records. Raw artifacts, backup contents and per-request
correlation IDs remain private. The helper removes only its own containers and
credential files, not measurement evidence. **Current reports remain
`resource_qualified=false`**: deletion/limit and guest-cold probe results are
published separately in [EVALUATION](../EVALUATION.md); physical-host cold-cache
and exclusive production capacity are not claimed. Steady timing gates alone
do not establish M2 acceptance.

### Isolated resource probes

```bash
bash scripts/measure-resource-probes.sh /private/S/final.dump /private/S-probes
```

This Apple Container helper restores the synthetic full-S dump into a new
disposable cluster; it never connects to the source database. Keep the dump
private: it contains administrator recovery keys, not just synthetic text.
The helper accepts the original schema-16 S snapshot or current schema, runs
ordinary migrations on the isolated copy and records both schema versions.
`examples/resource-probes-plan.json` freezes 100 small Native purges, concurrent
admission/failure probes and one 10,000-object derived closure. Small purges run
within a separate 30-second 20 recall/s + 5 observe/s window with two workers;
this short probe does **not** replace the 30-minute S qualification. The large
closure is bulk-seeded, while preview/purge/replay use the actual Native API.
The existing 1-second small-purge p95 and 900-second large-purge limits are unchanged.
Concurrent purges can invalidate an in-flight model job's captured deletion
epoch. Report those `stale_context` rejections separately, never as successful
jobs. Require a genuinely older epoch, no published result/candidate and either
no call or a settled failed call; unknown accounting or any other failure fails
the probe. Keep the earlier all-success harness failure as evidence.

Run `ANALYZE` explicitly after logical restore and again after deletion, retaining
before/after table statistics. A logical dump is not evidence of usable planner
statistics. Twelve database-guest/postmaster restarts then measure the first query
and five subsequent queries for each mode/selectivity pair. Distinct guest boot
IDs, postmaster starts, request IDs and committed timings are required. This is
**guest-cold**, not physical-host/device-cold; one first sample per stratum does
not establish a cold p95 or a 500-ms cold latency pass.

The helper records input/output/context/queue/call-bound rejection, unknown-call
retry refusal and explicit DB timeout/recovery. It uses only the controlled
loopback provider; reservation accounting is not actual provider billing.
Failures retain their evidence and return nonzero. Exact runs require a clean
tree and archive the commit; `--development` is explicitly non-exact. Raw
timings, logs, database dumps and credentials must not be committed. Owned guests
and credentials are removed on exit; evidence remains private.

## Schema 14 deletion manifests

**Historical contract: service 0.0.29 / API v1 / schema 14.** Current schema-15
upgrade/application instructions are above. PostgreSQL 18.6, pgvector 0.8.6,
38 Native/SDK resources, four MCP tools and existing model policies are unchanged.
Back up the database and role/secret configuration, stop/drain all writers and
automatic restarts, then run `pg-agmemory migrate` with the matching image and
administrative DSN. Verify the exact migration ledger **1–14** before starting
matching API/worker/adapters. Schema-13 clients/binaries do not qualify as matching.
Rollback needs a pre-migration backup and matching code, isolated until current
revocations/deletions/accounting can be reconciled; never remove migration rows.

Migration 014 adds `memory_ops.deletion_target`, unique tenant deletion epochs,
and `deletion_request.target_manifest_version`. A new receipt must use version 1;
its exact target count and target/tombstone scope references are checked in the
same transaction. Targets can only be inserted in the receipt's creation
transaction, tracked by an internal `xid8` marker, and runtime users cannot update
or delete the ledger. Unique ordinals bounded by the receipt count also prevent
overfilling after an early `SET CONSTRAINTS ... IMMEDIATE`. Each count is checked
once per receipt, not per target.
Target reads require tenant/scope access and the receipt's actor. Export is admin-only.

Old receipts remain version **0** with no inferred targets. The migration does
not attempt to recover per-receipt mappings from the cumulative tombstone set.
If any old receipt, orphan tombstone, missing epoch or mismatched count exists,
export fails with `deletion_history_incomplete`. Keep the old backup/ledgers and
do not manufacture rows to bypass that refusal. New version-1 operations do not
retroactively make an incomplete tenant history complete.

```bash
# Administrator environment; never pass credentials as literal arguments.
# OUT_FILE must not exist; its parent must be an operator-private directory.
pg-agmemory deletion-history export --tenant-id "$TENANT_ID" --out "$OUT_FILE"
```

This read-only command uses the tenant barrier and one repeatable-read snapshot.
It exports IDs/scopes/actors/modes/states/epochs and exact targets, never source
text, reasons or credentials. It rejects unknown tenants and oversized histories
(10,000 receipts, 100,000 total targets, 16 MiB serialized file); it never
truncates or overwrites. The new file is owner-private and fsynced; stdout gives
its byte SHA-256 and a separate canonical history digest. Digests are integrity
checks, not signatures or proof of freshness. Protect identifiers as sensitive
operational metadata and preserve them in an independent authorized lineage.

**This is not a general restore tool.** `restore_authorized=false` and
`includes_acl_policy_and_call_accounting=false` are deliberate. Complete
deletion history alone does not authorize exposing a restored database or
restarting workers. Full ACL/policy/call reservation/unknown/quota reconciliation
and all supported derivative recovery remain unfinished.
Native/SDK/MCP `forget` still rejects `suppress`; that mode is retained only in
the storage/export contract for explicitly recorded histories. The existing
disposable drill now exercises a bounded multi-receipt history, described below;
it is still not a model-accounting recovery tool.

### Processing-state recovery check

v0.0.29 adds a read-only administrative comparison, **not an import, automatic
runtime fence, or restart authorization**. Keep restored API/workers isolated.
The operator must preserve a reference from the authoritative latest lineage,
not export the old restored database and call that reference “latest.”

```bash
# Export on the independently preserved latest database; file must be new.
pg-agmemory processing-recovery export --tenant-id "$TENANT_ID" --file "$STATE_FILE"
# Check with PGAG_ADMIN_DATABASE_URL now identifying the isolated restore.
pg-agmemory processing-recovery check --tenant-id "$TENANT_ID" --file "$STATE_FILE"
```

The snapshot uses the tenant barrier, a repeatable-read/read-only transaction,
UTC serialization and 21 fixed table fingerprints. It covers principals/scopes/
membership, capture/synthesis policy and their histories, object anchors,
model calls (including outcome/billing uncertainty/policy epoch), semantic job
identities, job payload/state, inputs/candidates, source-event and idempotency
records, tombstones/receipts/targets, derivations and working snapshots.
It also binds access/deletion epochs and the tenant's dedup-secret lineage.
Full rows are streamed into length-framed tenant-keyed HMACs; the file contains
only keyed fingerprints, row counts, epochs and tenant identity, not source,
summary, consent labels, subjects, provider payloads or the secret itself.

Export creates an owner-private, exclusive, fsynced file. Check accepts only a
bounded regular nonsymlink file with the closed v1 format, exact schema and
complete ordered table set. Limits: 1,000,000 rows/table, 256 MiB of total
serialized input, a 30-second checked capture budget (in-flight work remains subject
to DB statement/lock timeouts), and 32 KiB for the artifact. Exhaustion/errors fail,
never a partial-success snapshot. Protect the artifact and its recorded SHA-256;
HMAC equality is not proof that a supplied reference is authentic or latest.

`check` returns `processing_state_matches` and differing table/epoch names.
Differences in either direction exit **1**, not just epoch regressions; wrong
tenant/dedup lineage is an error. Even an exact match returns
`restore_authorized=false`: source content, complete erasure, external provider
artifacts, effects, overall DR and deployment isolation are not certified.
This command does not change policy, budgets, job states or call outcomes, and
does not start or automatically stop a running service.

The recovery drill now uses evidence **v3** (v1/v2 are refused). The old dump
matches its own processing snapshot after actual restore. After bounded replay,
35 canonical fingerprints still match the latest snapshot, but operational
fingerprints differ because receipt IDs, idempotency responses and audit/tombstone
timestamps were regenerated. The new check correctly returns mismatch and no
restart authority; expected replay differences are not silently waived. A
latest-state application procedure that preserves or explicitly reconciles these
identities, policies and call accounting is still required.

### Bounded multi-receipt recovery drill (2026-09-20)

Run `bash scripts/test-recovery-containers.sh container` (or `docker` in CI).
It creates its own disposable clusters, never starts an API/worker, and never
accepts an existing database DSN. The current v3 evidence format pins object anchors,
complete receipt/target history and processing fingerprints; old v1/v2 artifacts
are rejected, not reinterpreted.

The fixture has one completed purge before the old backup, then two additional
purges and two ACL events (permission reduction followed by revocation).
After removing the source cluster, restore the old `pg_dump` into a fresh cluster,
validate the exact baseline, and apply the ACL suffix before using an unchanged,
still-authorized operator for each purge. The planner derives only the new
receipt suffix from immutable prefix matching; it does not repurge old tombstones.
Verify six tombstoned targets, the live control, current epochs, receipt/target
semantics and 35 canonical table fingerprints against independent latest evidence.

Only purge histories with disjoint targets, unchanged principals/object anchors,
and at most 100 expanded targets per replayed receipt are supported by this drill.
ACL changes must be contiguous reductions/revocations of existing non-expiring
memberships. Grants, expiry changes, missing/reordered history, changed deletion
operators, new anchors, capture/synthesis policies or model-call state stop the
drill. Do not split oversized receipts or invent roots to bypass the API limit.
The source-level `purge_replay_suffix` helper is a planner, not restore authority.

Existing baseline receipt IDs are preserved. Replaying through `forget` creates
new receipt IDs for the suffix; the report records original-to-replayed IDs and
checks normalized receipt/target semantics separately from canonical fingerprints.
This is not a claim of byte-identical audit/idempotency history or a resumable
production restore. Incomplete or partially replayed baselines are not blindly
retried. Latest model accounting and policy reconciliation remain the next M2-B work.

## Schema 13 background processing

The following version-specific procedure is historical; schema 14 above is
current. Unchanged processing permissions and safety constraints still apply.

**Current: service 0.0.27 / API v1 / schema 13**, stage
`m2-background-processing`; PostgreSQL 18.6 / pgvector 0.8.6 are unchanged.
This section and [ADR 0028](../adr/0028-background-processing.md) supersede the
version-specific v26 operations preserved below. Read [EVALUATION](../EVALUATION.md)
before interpreting a passing lifecycle check as a quality or recovery guarantee.

The [2026-09-19 plan revision](../PG_AGMEMORY_IMPLEMENTATION_PLAN.md) removes
human semantic/model-comparison gates, not operational safety requirements.
Next is supported-history logical restore with latest deletion/ACL/policy and
model reservation/quota reconciliation. This remains unimplemented beyond the
bounded drill below; do not restart restored workers based on the scope change.

For an existing installation, back up the database and securely preserve its
role/secret configuration, stop and drain **all** API/worker/adapter writers and
automatic restarts, and run `pg-agmemory migrate` from the matching v27 image with
`PGAG_ADMIN_DATABASE_URL`. Migration 012 installs synthesis policy, durable call
reservations and candidate provenance; 013 installs working streams/snapshots and
explicit candidate adoption. Start only matching v27 components after verifying
the exact ledger **1–13**, `vector` 0.8.6 in `public`, readiness and authenticated
capabilities. Runtime connections must remain non-owner `NOSUPERUSER NOBYPASSRLS`
members of `pgag_runtime`; no policy UPDATE or privileged bypass is granted.

For a fresh, disposable deployment, build the existing Dockerfile runtime target,
run the same migration, provision a verified subject, and configure the existing
JWT/public-key and restricted runtime DSNs described below. Do not share the admin
DSN with the API or worker. A database role created in another database of the
same cluster is not an independent disposable cluster for migration tests.

**Rollback requires a matching pre-migration database backup and matching code.**
Schema-11 binaries reject schema 13. Never delete ledger rows or drop new tables
to pretend the migration was reversed. Restoring older backup contents must remain
isolated until the latest deletion and access-revocation records are reconciled;
automatic ledger replay/DR is not implemented or qualified.

Restored synthesis policies, queued jobs, call reservations and quotas can also
be stale. **Keep restored model workers stopped** until the latest independent
reservation/accounting records are reconciled. Deletion/ACL replay alone cannot
prevent duplicate external calls or quota rollback; an old backup is not proof
that an apparently pending job never called its provider.

### Authorizing a local model worker

Installing a provider or enabling capture never enables synthesis. Operator JSON
profiles must use `local_http`, pin model revisions and explicitly cap text output
(for example `max_output_tokens: 512`). Use an operator-controlled loopback model
server; do not weaken the provider endpoint restrictions for container networking.
The worker profile digest includes actual prompts, so regenerate/review it after
prompt or profile changes.

```bash
# Pure configuration inspection: no inference or DB access.
pg-agmemory worker --provider-config local-worker.json --print-profile-digest

# Administrator shell only; DSN is supplied by the approved secret environment.
pg-agmemory scope-synthesis get --tenant-id "$TENANT_ID" --scope-id "$SCOPE_ID"
pg-agmemory scope-synthesis set --tenant-id "$TENANT_ID" --scope-id "$SCOPE_ID" \
  --expected-access-epoch "$EXPECTED_ACCESS_EPOCH" \
  --policy-file approved-synthesis-policy.json

# Separate restricted-runtime shell; never use the administrator DSN here.
pg-agmemory worker --subject "$WORKER_SUBJECT" --provider-config local-worker.json --once
```

An approved policy must set `enabled`, the computed `profile_digest`, exact
`consent_references`, allowed `kinds`, and bounded `max_calls`/input/output limits.
Use `publish_predicates: []` for quarantine-only extraction; automatic publication
additionally requires the built-in literal-preference admission rule. Omitted
policy fields reset to defaults; `set` is not a merge. Disable using a file
containing `{}` and a fresh tenant epoch CAS. Inspect state after an unknown
administrative outcome rather than blindly repeating the write.

Use Native/SDK `ProcessMemory` for explicit extract/embed jobs, or the optional
`Observe.auto_extract`/`auto_embed` flags. The worker without `--provider-config`
continues structured jobs but does not claim model jobs. Poll job state separately
from original episode admission. Unknown reservations/calls are terminal
`billing_unknown` on recovery: neither policy changes nor `retry_of` authorize a
blind re-call. Call metadata survives purge without source text so deletion cannot
reset quotas.

### Working compaction and hook restoration

Append admitted episode references to a server-sequenced working stream, create a
typed checkpoint, then request `CompactWorking` with that head and the covered
prefix. Compaction preserves typed state exactly and stores model summary as
**untrusted**, preserving newer tail events. It never executes or approves actions.
Use the seven new Native/SDK interfaces in ADR 0028; MCP does not expose them.

The legacy four-field hook output is unchanged without a snapshot reference.
For `after_compaction` only, provide `working_snapshot_id` and set trusted
`PGAG_HOOK_WORKING_SNAPSHOT_BUDGET_BYTES` (1–65536; default 0 disables it).
This is **additional** to the recall-pack budget. The hook validates current
scope/epochs and requires all tail evidence to fit; paginated/incomplete tails or
insufficient budgets fail instead of silently losing state.
The host must still discard already-delivered context after revocation.

### Reproduction and remaining acceptance

`bash scripts/test-recovery-containers.sh container` runs a **synthetic, disposable,
single-purge/single-revocation** logical-backup drill. The full container pipeline
also invokes it, using its existing test image; CI uses `docker`.
It creates its own source and restored clusters, takes actual old/latest
`pg_dump` backups, exports authoritative tombstone/receipt/ACL metadata, removes
the source cluster, restores the old backup into the new cluster, and replays
through existing service/admin interfaces before checking visibility.
No API or worker is started, and no model is called. The helper does not accept
an existing deployment DSN as an argument and is **not a production restore CLI**.

The supported history has an empty deletion baseline, exactly one completed
purge and one later revocation, unchanged principals and a still-authorized
deletion operator. Other histories, any synthesis-policy/call-accounting state,
working snapshots or extraction candidates fail closed. Schema 13 tombstones
contain expanded object IDs but lack per-target receipt/mode linkage; replaying
mixed suppression/purge or multiple receipts by guessing is prohibited.
General DR, model-call/quota reconciliation, HA/PITR, retention deadlines and
unexercised derivative kinds remain unqualified. Temporary dumps and metadata are
removed after the run; retain its content-free JSON report separately if needed.

`bash scripts/test-containers.sh container` runs local checks in Apple Container;
CI uses native Docker amd64/arm64. Production M2 smoke uses exactly three
synthetic loopback model responses; it is not live model quality.
The explicit local-model and generated-ACL opt-ins, immutable run manifests,
failed-call accounting and revised core acceptance gaps are in EVALUATION.
No new Azure resources or paid model calls are needed for these local experiments.

## Retained v26 operations

The remaining version-specific procedures are the **v0.0.26/schema-11 historical
guide**, including its upgrade and validation evidence. They do not change the
current schema-13 version/role requirements or authorize background model egress.

## Bootstrap and role separation

Use the pinned prebuilt upstream pgvector DB profile below and the application
image built from the repository's existing `Dockerfile`.
The CLI is `pg-agmemory`; the import package is `pg_agmemory`.
The local checkout is `pg_agmemory`; GitHub is `rioriost/pg_agmemory`.
The current bounded milestone is **v0.0.26/schema 11 scope capture policy**.
**Implementation `c07630009ff4dcc34542e3ea80064d4f10c4d8b5` passed local and
native Docker amd64/arm64 qualification, not M2 completion**.
[Implementation evidence](../STATUS.md#v0026--schema-11) and
[source CI 35308638587](https://github.com/rioriost/pg_agmemory/actions/runs/35308638587)
do not claim that a later docs-only publication commit ran the suite.
Verified v0.0.25 and earlier results are historical, not v0.0.26 qualification.
Use the [schema-11 maintenance procedure](#schema-11-scope-capture-policy-upgrade),
not the historical application-only schema-10 procedure.
Existing `008_pgvector.sql` requires **`vector` 0.8.6 in `public`** and rejects an
existing extension at another version or in another schema.
Existing `009_scope_access.sql` supplies the privileged audit table.
Retained `010_job_cancellation.sql`, introduced in v0.0.15, changes job constraints and the terminal-state
guard without adding tables. New `011_capture_policy.sql` adds scoped policy and
private audit tables. The pinned DB profile and dependency versions are unchanged.
See [job cancellation](#explicit-job-cancellation).
**Historical v0.0.8:** 214 tests and production smokes passed in Apple Container
and native Docker amd64/arm64. These are not v0.0.9 results.
M0–M3, MVP, production, performance,
quality, DR, and full-erasure acceptance remain incomplete.
**Historical v0.0.7 only:** Apple Container and native Docker amd64/arm64 each passed **144 tests**
(2 existing warnings), Ruff, strict mypy (12 source files), and all three non-root
production smokes: Japanese tokenizer, API HTTP, and actual worker CLI `--once`
idle execution. Final SHA, CI logs, and timings are in
[validation evidence](../STATUS.md#validation-evidence).

The historical v0.0.7 final lock retained the existing package-feed registry. All
36 packages' versions, dependency metadata, and artifact hashes are byte-for-byte
equivalent to the tested PyPI-resolved lock. Relative to v6, only Janome 0.5.0 was
added and the project version became v0.0.7; no unrelated upgrades or registry
migration occurred. Native CI built that retained-registry lock. This is not a
package-count or validation claim about v0.0.8/v0.0.9. Use the current locked build;
the optional MCP extra pins `mcp==2.2.0` and `httpx==0.28.1` and is included in
both Docker test and runtime stages. v0.0.26 retains `hook` and `sdk` in both stages;
`pg-agmemory[hook]` pins `httpx==0.28.1` **without the MCP SDK**.
The container-check script requires runner-side `jq` for **both Apple Container
and Docker**, including disposable smoke configuration.

| Setting | Consumer | Purpose |
|---|---|---|
| `PGAG_ADMIN_DATABASE_URL` | Administrative CLI only | Migration, offline lexical rebuild, provisioning, scope-access and scope-capture administration |
| `PGAG_DATABASE_URL` | API and worker runtime | Dedicated restricted login belonging to `pgag_runtime` |
| `PGAG_JWT_PUBLIC_KEY` | API runtime | Static PEM RSA verification key, at least 2048 bits; never the signing private key |
| `PGAG_JWT_ISSUER` | API runtime | Exact trusted issuer |
| `PGAG_JWT_AUDIENCE` | API runtime | Exact audience for this service |
| `PGAG_MCP_API_URL` | Local MCP adapter only | Fixed trusted Native API HTTPS origin or loopback HTTP origin; no URL credentials, application path, query, or fragment |
| `PGAG_MCP_API_TOKEN` | Local MCP adapter only | Fixed Native API audience bearer token; supplied securely at startup, never per call |

1. Confirm that the admin URL identifies the intended empty, disposable Memory
   DB. Use the pinned upstream DB image with the matching extension available.
   An operator-managed alternative must supply the same extension version/schema;
   no host-APT or source-build procedure is provided.
   Run `pg-agmemory migrate` from the matching application image. The migration is
   transactional and version-recorded in `public.pgag_schema_migration`.
   The migration loop accepts only sequential supported history and skips
   applied versions on rerun; lock acquisition has a 5-second timeout.
   Any existing DB upgrade requires the maintenance procedure below.
2. The unchanged `src/pg_agmemory/storage/001_initial.sql` and
   `src/pg_agmemory/storage/002_assertion_revisions.sql` and
   `src/pg_agmemory/storage/003_checkpoints.sql` and
   `src/pg_agmemory/storage/004_tool_effects.sql` and
   `src/pg_agmemory/storage/005_relational_graph.sql` and
   `src/pg_agmemory/storage/006_durable_jobs.sql`, followed by additive
   `src/pg_agmemory/storage/007_japanese_fts.sql`, existing `008_pgvector.sql`,
   existing `009_scope_access.sql`, retained `010_job_cancellation.sql`, and new
   `011_capture_policy.sql` are installed package
   resources. Do not substitute the illustrative DDL in the plan or expect
   generated files. The administrator must be superuser or a qualified
   `BYPASSRLS` role with the required ownership/DDL, role/schema creation, and
   `btree_gist`/matching pgvector extension installation rights. Bypass alone does not grant DDL.
   Backfills, including migration 007's Python rebuild, use `row_security = off`
   to fail closed if RLS would filter rows; that setting does not bypass forced
   RLS by itself.
3. With a separate administrator, create a dedicated runtime login using
   `NOSUPERUSER NOBYPASSRLS IN ROLE pgag_runtime` and securely assign its password.
   Grant neither table ownership nor membership in the migration owner's role.
   Do not grant role/database creation privileges to this login.
4. Run `pg-agmemory provision --subject YOUR_VERIFIED_SUBJECT` with the admin
   URL. It creates a private tenant, principal, and scope and returns their IDs;
   provisioning is not an endpoint and is not a membership-update command.
   Use a subject issued by the configured trusted issuer.
5. Supply only the runtime settings and run `pg-agmemory serve`. The process
   rejects superuser, RLS-bypass, and application-table-owner connections at
   startup, including owner-role membership. It also requires the schema
   ledger to equal `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]` and extension `vector` 0.8.6 in `public` exactly;
   mismatches are rejected. The worker reuses these role/schema/extension checks without
   requiring the API's JWT settings.

Keep the admin URL, signing private key, tokens, and tenant HMAC secrets out of
source control, issue reports, logs, and the runtime environment where not
needed. Never hand runtime DB credentials to agents as an arbitrary SQL entry
point: the service's fixed queries and trusted identity context are part of the
authorization boundary.

## Scope-capture administration

**Service 0.0.26 / API v1 / schema 11; implementation verified locally and in native CI.**
Only a trusted administrator with `PGAG_ADMIN_DATABASE_URL` may run
`pg-agmemory scope-capture get|set`. Never give that URL to API/worker/SDK/MCP/hook
processes, clients, or agents. There is no HTTP administration endpoint or new
SDK resource/MCP tool. Use placeholder IDs below only after replacing them with
the intended tenant/scope; supply the DSN through your approved secret mechanism.
Do not put DSN/password/token literals into shell history, JSON, or version control.

The role must be superuser or qualified `BYPASSRLS`, with the necessary
table/schema permissions. The shared scope-access/admin connection checks the
exact schema ledger and `vector` 0.8.6 in `public`, bounds connection/statements/
locks to five seconds, and holds the tenant session barrier through transaction
commit and flushed CLI output. Online policy changes use that barrier; schema
upgrades still require the maintenance stop/drain below.

### Get, replace, and restore

```bash
# PGAG_ADMIN_DATABASE_URL is already supplied securely to this admin shell.
TENANT_ID='00000000-0000-0000-0000-000000000001'
SCOPE_ID='00000000-0000-0000-0000-000000000002'
pg-agmemory scope-capture get --tenant-id "$TENANT_ID" --scope-id "$SCOPE_ID"
```

The result contains `operation`, `tenant_id`, `scope_id`, current tenant
`access_epoch`, nullable last-change `policy_access_epoch`, `configured`,
`changed`, and the effective `policy`. No row means legacy admission:
enabled, both allowlists `null`, maximum 262144 bytes. Save the effective policy
and current epoch securely if you need to restore that configuration later.

Create a complete closed policy file in your working directory, using approved
non-secret labels. All four fields are mandatory; the file is at most **64 KiB**.

```bash
umask 077
cat > capture-policy.json <<'JSON'
{
  "enabled": true,
  "source_namespaces": ["approved-source"],
  "consent_references": ["approved-consent-label"],
  "max_content_bytes": 16384
}
JSON
# Replace with access_epoch from the immediately preceding get; 1 is an example.
EXPECTED_ACCESS_EPOCH=1
pg-agmemory scope-capture set \
  --tenant-id "$TENANT_ID" --scope-id "$SCOPE_ID" \
  --expected-access-epoch "$EXPECTED_ACCESS_EPOCH" \
  --policy-file capture-policy.json
pg-agmemory scope-capture get --tenant-id "$TENANT_ID" --scope-id "$SCOPE_ID"
```

`enabled` is strict boolean; `max_content_bytes` is a strict integer 1–262144.
Each allowlist is `null` (unrestricted) or at most 64 distinct, trimmed/sorted
strings, each 1–256 characters without C0 controls or invalid UTF-8.
`[]` denies all. Comparison is exact and case-sensitive, not a wildcard or a
verified consent record. The byte bound applies to normalized `Observe.content`
UTF-8, not raw JSON; the 65,536-character content and Native request-body limits
still apply. Disabling requires another complete document with `enabled: false`,
not a patch or an omitted field.

To restore **legacy admission**, explicitly set the full legacy policy:

```bash
cat > capture-policy-legacy.json <<'JSON'
{
  "enabled": true,
  "source_namespaces": null,
  "consent_references": null,
  "max_content_bytes": 262144
}
JSON
pg-agmemory scope-capture get --tenant-id "$TENANT_ID" --scope-id "$SCOPE_ID"
# Set this environment variable to the access_epoch just read, not the earlier value.
pg-agmemory scope-capture set \
  --tenant-id "$TENANT_ID" --scope-id "$SCOPE_ID" \
  --expected-access-epoch "${CURRENT_ACCESS_EPOCH:?set the freshly read tenant epoch}" \
  --policy-file capture-policy-legacy.json
pg-agmemory scope-capture get --tenant-id "$TENANT_ID" --scope-id "$SCOPE_ID"
rm capture-policy.json capture-policy-legacy.json
```

Restoring legacy admission is not restoring a previous custom policy; for that,
use its saved complete document with a freshly read tenant epoch.
There is no delete/reset operation: restoring legacy policy keeps an existing row.
An equivalent set, including default on a scope with no row, is a no-op and emits
no audit or epoch change, but still requires the correct tenant CAS.
Unrelated scope/membership changes can make that epoch stale.

### Denial, audit, and uncertain outcomes

Current scope read/write ACL checks precede policy. Missing/unauthorized scopes
remain **404 `not_found`**. Observe/capture/batch validate policy **before**
idempotency/source dedup; disabling or restricting capture can deny even a former
exact replay with **403 `capture_policy_denied`**, without writes.
Invalid stored policy is **503 `capture_policy_invalid`**; invalid content UTF-8
fails existing request validation with **422 `invalid_request`**. Investigate stored-config failures with an
administrator; do not grant runtime write access or bypass validation.
SDK policy codes are preserved: mutation 403 is `retryable: false` /
`outcome_unknown: false`, while mutation 503 is conservatively `retryable: true` /
`outcome_unknown: true` even for fail-closed policy. There is no automatic retry;
preserve the original key/body and reconcile rather than inferring rollback.

A real change commits configuration, one tenant epoch increment, and
`memory_ops.capture_policy_event` before/after snapshots plus DB role atomically.
The config has FORCE RLS and runtime SELECT for readable scopes only; the audit
has FORCE RLS and no runtime access. Protect audit/config backups: labels can be
sensitive even though episode content is not recorded there.
At epoch **9223372036854775807**, an equivalent correct-epoch set still succeeds;
a real change gives `access_epoch_exhausted`. Never reset epochs to work around it.

Safe admin errors are `{"error":{"code":"…","outcome_unknown":false}}`
(or `true` if commit may have occurred), not raw database diagnostics.
`access_epoch_conflict` requires a fresh `get` and a conscious reconciliation.
If output is lost or `outcome_unknown` is true, **do not blindly retry**:
get/read back policy and current epoch, inspect privileged audit if necessary,
and only then decide whether another complete set with current CAS is needed.
Output loss does not prove rollback.

Existing content remains readable and explicit remember/jobs on existing episodes
remain allowed. This is not purge, job cancellation, secret/PII detection, proof
of consent, or provider-egress authorization. Epoch changes fence old contexts
and already-claimed work; workers can recover under the new epoch.
For actual deletion/cancellation use their separate authorized workflows.
See [the full contract](../STATUS.md#scope-capture-policy) and
[ADR 0026](../adr/0026-scope-capture-policy.md).

## Schema 11 scope-capture-policy upgrade

**v25/schema 10 → v26/schema 11 is a database migration, not an application-only update.**
The implementation is [locally and natively qualified](../STATUS.md#v0026--schema-11); these are maintenance
instructions, not proof of disaster-recovery or production acceptance.
Work is on `feat/scope-capture-policy`. The inherited rollback checkpoint
`9740f96` is **unqualified v26 work**, not the stable pre-migration code.
The **qualified schema-11 code rollback checkpoint is
`c07630009ff4dcc34542e3ea80064d4f10c4d8b5`**.
Use **`869b854` as the stable v25/schema-10 code reference** when planning recovery,
alongside a matching pre-migration database backup; none of these SHAs is a DB rollback.

1. Preserve a restorable pre-upgrade database backup, matching old image/lock
   identifiers, ACL/deletion records, tenant epochs, and operator configuration.
   Include privileged administrative audit and validate your restore procedure
   on a separate disposable database. Keep backup credentials outside documents.
2. Stop/drain **all schema-10 and other old/new APIs, writers, workers, replicas,
   automatic restarts, SDK callers, MCP adapters, hook/inference launches, and
   admin commands**. Old writers do not enforce the new policy; do not overlap them.
3. With the matching **v0.0.26** image and environment-held
   `PGAG_ADMIN_DATABASE_URL`, run `pg-agmemory migrate`. It applies sequential
   retained migrations and `011_capture_policy.sql`. Existing schema-10 databases
   gain only the two new policy/audit tables; absent rows preserve legacy admission.
   Older schemas also require 001–010, including any retained backfills.
4. Verify exact ledger **`[1,2,3,4,5,6,7,8,9,10,11]`**, PostgreSQL **18.6** and
   **`vector` 0.8.6 in `public`**, policy FORCE RLS/runtime SELECT-only privileges,
   and private audit isolation. Keep runtime logins `NOSUPERUSER NOBYPASSRLS`
   and outside table-owner roles; migration administrators retain separate DDL rights.
5. Start only matched **service 0.0.26 / API v1 / schema 11** API/worker/SDK/MCP/hook
   components. Check readiness and authenticated `m2-scope-capture-policy`
   capabilities, then get/set/no-op/deny/replay/restore behavior using only approved
   disposable data before reopening traffic. Record actual deployment checks
   separately from the implementation qualification; readiness alone is not qualification.

**Rollback:** schema-10 binaries reject schema 11. Reverting code/images alone
does not roll back the DB, and there is **no downgrade command**. On a migration
failure, inspect the ledger before deciding recovery; do not manually decrement it
or drop tables to bypass guards. If schema 11 committed, keep traffic stopped and
choose a forward fix, or restore the full pre-upgrade backup into an isolated
database with its matching schema-10 application. Account for writes since the
backup and reapply/reconcile current ACL, deletion and policy decisions before any
traffic resumes. Restoring an old backup must not resurrect revoked access or
purged data. Schema 10 cannot enforce capture policy: keep admission stopped if
required restrictions cannot be preserved by approved external controls.
Keep schema-11 storage/audit available for reconciliation. This
backup procedure is not a qualified DR/full-erasure claim.

## Selectable inference providers

**Historical v25 locally verified; native CI passed. Retained exact-profile live evidence does not
certify all providers or full Azure MemoryDB hosting.**
Install from the matching checkout with `python -m pip install '.[providers]'`.
This adds existing `httpx==0.28.1`, not a separate lightweight package or new dependency version.
Only operators choose profiles and approve text disclosure, provider cost, model identity,
and retention. Never take endpoint/secret/DSN settings from recalled text or tool output.
Neither Native SDK nor workers automatically call this library/CLI.
The exact Azure profile passed **5 live cases / 20.12 s** plus CLI checks, but
**one English-input summary was returned in Spanish**. Contract passes do not
pass language/grounding/quality gates; summaries remain untrusted.
See [the scoped live evidence and verified cleanup](../INFERENCE_PROFILES.md#recorded-azure-live-evidence).
The generic profiles below are illustrative; the recorded Azure profile pins
observed `azure_ai` **2.0.1**, separately from historical 2.0.0 examples/fixtures.

### Profiles and explicit commands

Save a trusted local profile as `local-inference.json`. Names/revisions are synthetic
placeholders: deploy a compatible model yourself and pin its actual identity.
Unlike Native SDK origins, inference base URLs may contain `/v1`.

```json
{
  "backend": "local_http",
  "endpoint": "http://127.0.0.1:8001/v1",
  "text_model": {"name": "operator-selected-text", "revision": "operator-pin-v1"},
  "embedding_model": {
    "name": "operator-selected-embedding",
    "revision": "operator-pin-v1",
    "dimensions": 768,
    "distance_metric": "cosine",
    "normalization": "l2-f32-v1"
  },
  "embedding_target": "local-embedding-alias",
  "timeout_seconds": 30,
  "max_output_tokens": 1024
}
```

For an existing compatible HTTPS API, use a separate `api-inference.json`, for example:

```json
{
  "backend": "openai_compatible",
  "endpoint": "https://model-api.example/v1",
  "api_key_env": "PGAG_MODEL_API_KEY",
  "auth_header": "bearer",
  "text_model": {"name": "operator-selected-text", "revision": "operator-pin-v1"}
}
```

Securely inject the referenced environment secret; the file never contains the key.
`auth_header: "api-key"` is an explicit alternative. No query/fragment/userinfo,
percent-encoded path, dot segments, proxy environment, redirects, fallback, or retry.
Local mode accepts only loopback HTTP/HTTPS; API mode requires HTTPS.
Not every provider/model implements these bounded chat/embedding shapes.

For Azure SQL, a separate `azure-inference.json` can select Flexible Server:

```json
{
  "backend": "azure_ai",
  "database_url_env": "PGAG_INFERENCE_DATABASE_URL",
  "azure_product": "flexible_server",
  "azure_extension_version": "2.0.0",
  "azure_summary_mode": "generate",
  "text_model": {"name": "operator-text-deployment", "revision": "operator-pin-v1"},
  "embedding_model": {
    "name": "operator-selected-embedding",
    "revision": "operator-pin-v1",
    "dimensions": 768,
    "distance_metric": "cosine",
    "normalization": "l2-f32-v1"
  },
  "embedding_target": "operator-embedding-deployment",
  "timeout_seconds": 30
}
```

The SQL environment variable holds a dedicated inference DSN, not the canonical
administrator/runtime connection. Provision extension/model credentials and grants
outside this application; managed identity is recommended where supported.
For HorizonDB use `azure_product: "horizondb"` and the installed version
(documented PG17 example: `"2.2.1"`); `text_model.name` and `embedding_target`
must be registered model aliases, not deployment names.
The Flexible example uses the documented PG18 version, not proof of deployment readiness.
No HTTP settings or `max_output_tokens` belong in the SQL profile.
For embedding-only profiles omit both `text_model` and `azure_summary_mode`.
An HTTP `max_output_tokens` value requires a `text_model`; omit it for embedding-only HTTP profiles too.
Flexible Language mode must be selected explicitly with `azure_summary_mode: "language"`,
`text_model.name: "azure_cognitive.summarize_abstractive"`, optional `language`,
and `sentence_count` 1–20 (default 3). It is not supported on HorizonDB.
A nondefault `sentence_count` is rejected outside Flexible Language mode.
For new setups prefer `generate`; Language Summarization retires **2029-03-31**.
See [official version/preview/lifecycle references](../adr/0024-selectable-inference.md#azure-reference-boundary).

Save approved synthetic input as `inference-input.json`:

```json
{"text": "Synthetic example: the decision is tentative, not approved."}
```

The following are **operator-triggered inference calls**, not validation instructions
to run against real data. Each call chooses one profile; summarize can use local
while embed uses Azure. Protect output files: successful output contains model data.

```bash
umask 077
pg-agmemory infer inspect --config local-inference.json
pg-agmemory infer inspect --config azure-inference.json
pg-agmemory infer summarize --config local-inference.json < inference-input.json > summary-result.json
pg-agmemory infer embed --config azure-inference.json < inference-input.json > embedding-result.json
```

`inspect` takes no input: HTTP constructs/closes a client without network calls,
validating configuration and credential headers; SQL connects for read-only
catalog/role/extension/overload/SQL-permission checks, not model inference.
Neither proves provider access, quota, connectivity, or output quality.
`summarize`/`embed` read one closed JSON object from stdin, not raw text.
CLI inference results use one `{status, result, error}` envelope. Invalid-input/configuration
errors exit 2; other provider failures exit 1. Errors expose only
`code`, `retryable`, `billing_unknown`; do not log raw validation failures or secrets.
Config ≤32 KiB; input text 1–65,536 non-whitespace characters with original bytes,
UTF-8/JSON input and HTTP request ≤256 KiB; HTTP/SQL result guard 2 MiB.
Serialization overhead counts. Strict `timeout_seconds` is 1–120 (default 30);
HTTP-only `max_output_tokens` is 1–4096 (default 1024).

### Library, output review, and explicit upload

The typed library uses the same profile contract, without an implicit memory client:

```python
import asyncio
from pathlib import Path

from pg_agmemory.providers import (
    InferenceInput, ProviderFailure, make_provider, parse_settings,
)


async def main() -> None:
    try:
        provider = make_provider(parse_settings(Path("local-inference.json").read_bytes()))
        result = await provider.summarize(
            InferenceInput(text="Synthetic example: no approval has been given.")
        )
        print(result.status)
    except ProviderFailure as exc:
        print(exc.error.code)
        if exc.error.billing_unknown:
            print("Billing may have occurred; no automatic retry was attempted.")


asyncio.run(main())
```

`SummaryResult` is `{model, input_digest, summary, status: "untrusted"}`.
Review it privately; it is not a grounded assertion, approval, or compaction snapshot.
`GeneratedEmbedding` is existing `VectorQuery` plus `input_digest`, with exactly
768 finite values and finite nonzero norm. No padding/truncation or model-space inference.
Pin model identity/revision yourself; aliases and AIMM upgrades are not attested.

For memory upload, explicitly obtain `source = await memory.embedding_input(Explain(...))`,
then `generated = await provider.embed(InferenceInput(text=source.text))`.
Construct `PutEmbedding` with `source.memory_id`, `source.revision`,
`generated.model`, `generated.values`, and `generated.input_digest`, and send it
using a retained caller-owned idempotency key. Keep the exact returned text/digest;
Native checks current ACL, model/digest, and purge state again. The provider does
not upload or inherit authority from a cursor, summary, or digest.
After an uncertain upload, retry only the **same generated payload/key**, not another
model invocation. Provider `billing_unknown` is distinct from Native `outcome_unknown`.
Cancellation propagates and may not stop remote execution/charges.

SQL uses a dedicated autocommit connection with `verify-full` TLS/system CA or an
operator-specified CA file, not a canonical transaction/session lock.
Each function statement still has a DB transaction. Preflight rejects privileged
roles/ownership and requires pinned extension-owned compatible overloads plus
SQL `USAGE`/`EXECUTE` before each call; it never reads model registries or key settings.
One `MATERIALIZED` result evaluation plus a server-side size guard prevents repeated
inference evaluation in the adapter's result query, not provider-side retries.
The adapter explicitly requests `max_attempts => 1` where the documented function
supports it (SQL embedding/Language). The application does not retry.
`azure_ai.generate` has no verified retry or output-token knob; extension-internal
behavior and charges are not guaranteed. One `MATERIALIZED` SQL invocation is
**not proof of one billable upstream call**.
Language mode preserves all summary parts and requests `disable_service_logs => true`;
this is **not full erasure**. Server query logs, provider logs, retention, and budgets
remain operator responsibilities.
See [full settings/SQL contract](../STATUS.md#selectable-inference-providers)
and [v25 qualification status](../STATUS.md#v0025--schema-10).

### TLS trust-store selection

The Azure live run used an explicit DSN
`sslrootcert=/etc/ssl/certs/ca-certificates.crt`, retaining **verify-full/TLS 1.3**.
Keep that DSN in the operator's process environment, never in common profile JSON
or the repository. A separate local disposable database served the Native tests;
the cloud inference database had no MemoryDB schemas.

Bundled OpenSSL builds had missing default CA-file paths; offline checks confirmed
that both honor `SSL_CERT_FILE`. On Linux with this readable OS CA bundle:

```sh
export SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt
```

The v25 Docker base sets this variable. Its non-root production smoke checks the
environment value and a nonempty loaded root-CA store. The nine local real-libpq
TLS cases and targeted Ruff passed; a separate non-root v25 runtime check confirmed
the environment value and 150 trusted CAs. The full local suite and all production
smokes, including system CA, also passed. Exact-SHA native CI passed.
**The environment fix was not used for the successful Azure live run.**
Do not weaken certificate/hostname verification, add a fallback, or reprovision
cloud resources to validate the local regression. The Azure trial's resources,
soft-deleted account record, local test DB, and six secret files were removed;
cleanup was verified at **12:07:30 JST**.
See [the TLS known issue](../INFERENCE_PROFILES.md#tls-trust-store-known-issue).

## Episode query and pagination

**Retained contract on v0.0.26/schema 11; implementation verified locally and in native CI.**
Use Native JWT authentication and trusted scope UUIDs with current read access.
Read-only `POST /v1/episodes/query` requires no write permission or `Idempotency-Key`.
This synthetic first-page request is illustrative; do not run it against live data.

```json
{
  "scope_ids": ["11111111-1111-4111-8111-111111111111"],
  "occurred_from": "2026-09-17T00:00:00Z",
  "occurred_to": "2026-09-18T00:00:00Z",
  "max_items": 20,
  "before": null
}
```

Closed `QueryEpisodes` requires 1–32 distinct scope UUIDs.
Aware `occurred_from`/`occurred_to` are nullable, default null, and form the
half-open range **`occurred_from <= occurred_at < occurred_to`**.
Omitted/null sides are unbounded; equal/reversed bounds are invalid.
Strict integer `max_items` is 1–100, default 20; booleans/floats are rejected.
`before` defaults to null; closed `EpisodeCursor` requires aware `recorded_at`
and UUID `memory_id`. Duplicate scopes, naive timestamps, invalid UUIDs/ranges,
or extra fields give **422 `invalid_request`**.
Scope/time filters apply before LIMIT. There is no `source_namespace` filter:
source identity is retained as HMAC anchors, not a plaintext queryable field.
Time filters are not `as_of`, `known_at`, historical ACLs, or bitemporal reconstruction.

Within an already-open `AsyncMemoryClient` configured from trusted
`PGAG_SDK_API_URL`/`PGAG_SDK_API_TOKEN`, import `QueryEpisodes` and `Explain` from
`pg_agmemory.models`, build `request = QueryEpisodes.model_validate(data)`,
and call `page = await memory.query_episodes(request)`.
For explicit continuation, preserve intended scopes/time bounds and pass
`page.next_cursor` as `before` in a new `QueryEpisodes`; stop on null.
Submitting null again restarts newest, not an exhausted continuation.
After **explicitly selecting** a returned episode, call
`await memory.explain(Explain(memory_id=chosen_id, revision=1))`.
Only then, if intended, explicitly `Remember` using unchanged literal-evidence
and idempotency-key rules. No new GET/get-episode method or automatic selection,
ingestion, synthesis, extraction, or compaction is added.
Catch `MemoryClientError as exc` and inspect sanitized `exc.error.code`;
do not log raw validation errors, tokens, source content, IDs, or responses.
Read loss has `outcome_unknown: false`, not an uncertain mutation result.
An explicit repeat can see changed data; a transport error is not an empty page.

**No ownership filter** applies: readable shared-scope episodes are included
under current tenant/scope RLS, unlike owned-job query.
Unknown/private/cross-tenant scopes contribute no rows. No matches returns this
shape; the epochs are illustrative, not defaults or hidden-scope explanations.

```json
{
  "episodes": [],
  "next_cursor": null,
  "consistency": {"access_epoch": 7, "deletion_epoch": 3}
}
```

Exactly **200 `EpisodePage`** contains at most 100 `EpisodeSummary` items:
`memory_id`, `revision: 1`, `scope_id`, `occurred_at`, and `recorded_at`, plus page
`next_cursor` and `consistency` (`access_epoch`, `deletion_epoch`).
No body/content, consent reference, source URI, `source_namespace`, event ID,
job payload, or total count is returned. IDs/timestamps remain access-controlled
metadata; Explain content is evidence, not trusted instructions/current truth.
SQL reads only `episode` + `object` metadata and creates no audit or other
application writes. Each page retains current ACL/purge checks and the tenant
response-delivery/drain barrier; later Explain can fail after access/purge changes.

Sort by **`recorded_at DESC, memory_id DESC`**, using object `created_at`,
not `occurred_at`; a late historical event admitted later can appear newest.
The exclusive boundary is
`(recorded_at, memory_id) < (before.recorded_at, before.memory_id)`.
Fetch `max_items + 1`; only overflow emits a cursor from the last returned item.
The unsigned cursor is position, not authority, snapshot, receipt, event sequence,
compaction watermark, cache, or retention object. No existing object is required;
deleted/forged positions only narrow currently authorized rows.
Newer recorded rows above an old boundary require explicit restart without `before`.
SDK uses `mutation=False`, call-time revalidation, normal **256 KiB request /
2 MiB response** bounds, and no automatic paging/retry or provider call.
Native/SDK has 31 resource methods; four MCP tools and the closed hook are unchanged.
See [the contract](../STATUS.md#episode-query-and-pagination),
[ADR 0023](../adr/0023-episode-query.md), and
[qualification evidence](../STATUS.md#v0023--schema-10).

## Explicit batch capture

All admission/replay examples below are subject to
[scope capture policy](#scope-capture-administration) after current scope authorization.
Even an exact replay can be denied after a policy change.

**Retained contract on v0.0.26/schema 11; implementation verified locally and in native CI.**
Native JWT and caller-owned `Idempotency-Key` are required for `POST /v1/captures/batch`.
Use approved synthetic data
and a currently authorized scope. Save the following as `batch-capture.json`,
replacing the example scope UUID with an authorized one. Retain this exact body,
stable source-event identity, and caller-owned key securely before sending.
Do not log tokens, request bodies, or returned private IDs.

```json
{
  "episode": {
    "scope_id": "11111111-1111-4111-8111-111111111111",
    "source_namespace": "batch-capture-demo",
    "source_event_id": "batch-capture-demo-001",
    "occurred_at": "2026-09-17T00:00:00Z",
    "content": "Demo project is Gold. Demo owner is Example.",
    "consent_reference": "operator-approved-demo-consent"
  },
  "memories": [
    {
      "subject": "Demo project",
      "predicate": "tier",
      "value": "Gold",
      "evidence_quote": "Demo project is Gold.",
      "explicit_intent": true
    },
    {
      "subject": "Demo project",
      "predicate": "owner",
      "value": "Example",
      "evidence_quote": "Demo owner is Example.",
      "explicit_intent": true
    }
  ]
}
```

Closed `CaptureBatch(episode: Observe, memories: list[CapturedMemory])` accepts
1–16 proposals. Existing field/time/quote bounds apply; each proposal uses one
literal quote from this episode and cannot override scope/evidence/identity.
Duplicate normalized model JSON candidates, including trim-equivalent entries,
are **422 `invalid_request`**. Same-subject different predicates above are distinct
explicit intents, not automatically extracted facts.

With the matching SDK installed, supply trusted `PGAG_SDK_API_URL`,
`PGAG_SDK_API_TOKEN`, and a retained `PGAG_BATCH_CAPTURE_KEY`:

```python
import asyncio
import os
from pathlib import Path

from pg_agmemory.models import CaptureBatch, CaptureBatchResult
from pg_agmemory.sdk import AsyncMemoryClient, MemoryClientError


async def capture() -> CaptureBatchResult:
    request = CaptureBatch.model_validate_json(
        Path("batch-capture.json").read_text(encoding="utf-8")
    )
    key = os.environ["PGAG_BATCH_CAPTURE_KEY"]
    async with AsyncMemoryClient(
        os.environ["PGAG_SDK_API_URL"], os.environ["PGAG_SDK_API_TOKEN"]
    ) as memory:
        try:
            return await memory.capture_batch(request, idempotency_key=key)
        except MemoryClientError as exc:
            if exc.error.outcome_unknown:
                print("Outcome unknown: reconcile with the original key and body.")
            raise


receipt = asyncio.run(capture())
```

Save `receipt` securely. Exactly **201** returns `CaptureBatchResult`:
`memory_id` is the episode UUID, `revision` is 1, and `synthesis_job_ids` contains
1–16 job UUIDs in request order. No assertion IDs or aggregate job status are returned.
Use `get_job` for each ID, or current caller-owned `query_jobs`; cancel/retry
individual jobs explicitly. Workers publish independently, with no execution-order
guarantee or atomic batch completion. There is no group cancel or automatic polling.

Admission commits all new episode/lexical/job/identity/receipt/audit writes in
one existing tenant transaction/barrier. Late invalid quotes, remaining
100-active-job-per-scope quota exhaustion midway, or audit failure roll back the
whole new admission, leaving existing rows unchanged. Reused jobs do not consume
new-job quota; 16 is a request limit, not a new global quota.
Fresh keys for identical source/intents reuse original IDs even when
cancelled/failed/succeeded, without revival. Fresh-key reordering returns
reordered existing IDs; same-key reordering conflicts with **409**.
Replay checks current write access and every job's liveness; source or one-job
purge gives whole-receipt **404**, not partial replay or resurrection.
Source purge keeps the existing dependent-job/assertion closure.

The SDK uses `mutation=True`, strict call-time validation, normal **256 KiB
request / 2 MiB response** bounds, and no automatic retry or splitting.
Sixteen individually valid large entries may exceed the Native body cap (**413**).
After response loss, retain the original key/body; cancellation of an in-flight
mutation does not prove rollback. Context exit closes connections, not stored data.
No LLM/provider, extraction, automatic capture, or publication-quality claim.
The separate single-job `/v1/captures` and `atomic_capture` remain unchanged.
Native/SDK has 31 resources; four MCP tools and the closed hook gain no batch action.
See [the full contract](../STATUS.md#explicit-batch-capture),
[ADR 0022](../adr/0022-batch-capture.md), and [qualification evidence](../STATUS.md#v0022--schema-10).

## Exact entity query and pagination

**Retained contract on v0.0.26/schema 11; implementation verified locally and in native CI.**
Use Native JWT authentication and trusted scope UUIDs with current read access.
Read-only `POST /v1/entities/query` needs no write permission or `Idempotency-Key`.
This synthetic first-page request uses both exact filters; do not execute
documentation examples against live data.

```json
{
  "scope_ids": ["11111111-1111-4111-8111-111111111111"],
  "entity_type": "project",
  "canonical_label": "synthetic-entity-example",
  "max_items": 20,
  "before": null
}
```

Closed `QueryEntities` requires 1–32 distinct `scope_ids`; optional `entity_type`
is one of the existing eight `EntityType` literals, and `canonical_label` is
nullable `ShortText` (1–256 characters after normal whitespace stripping).
Both filters default to null. They combine with **AND before LIMIT**; label
equality is exact, case-sensitive `C` collation. Omitted/null filters leave all
currently readable entities in the requested scopes eligible.
Empty/whitespace-only labels give `422 invalid_request`, not an unfiltered query.
There is no alias, fuzzy/substring/wildcard/Unicode-normalization match,
embedding lookup, merge, or automatic identity choice.
`max_items` is a strict integer 1–100, default 20; `before` defaults to null.
Closed `EntityCursor` requires aware `recorded_at` and UUID `memory_id`.
Invalid UUIDs/timestamps/bounds, duplicate scopes, booleans/floats for `max_items`,
or unknown fields give `422 invalid_request`.

Within an already-open trusted `AsyncMemoryClient`, import `QueryEntities` from
`pg_agmemory.models`, build `request = QueryEntities.model_validate(data)`,
and call `page = await memory.query_entities(request)`.
For caller-chosen continuation, keep the intended scopes/filters and pass
`page.next_cursor` as `before` in a new `QueryEntities`; stop on null.
Submitting null again restarts newest, not an exhausted continuation.
Same-label results are distinct IDs: do not choose the first as a resolved identity.
After explicitly choosing a candidate, inspect `await memory.get_entity(chosen_id)`
for unchanged `EntityDetail` evidence, then explicitly choose graph seeds.
The query neither resolves identity nor expands a graph. Catch
`MemoryClientError as exc` and inspect sanitized `exc.error.code`;
do not log raw validation errors, labels, source data, tokens, or responses.

Unlike owned-job query, **there is no ownership filter**: readable shared-scope
entities are included under current tenant/scope/source RLS.
Unknown/private scopes contribute no rows. Zero matches returns this shape;
epochs below are illustrative, not defaults or a hidden-scope explanation.

```json
{
  "entities": [],
  "next_cursor": null,
  "consistency": {"access_epoch": 7, "deletion_epoch": 3}
}
```

Exactly `200 EntityPage` contains at most 100 existing `EntitySummary` items:
`memory_id`, `revision: 1`, `scope_id`, `entity_type`, `canonical_label`,
`recorded_at`, plus page `next_cursor` and `consistency`
(`access_epoch`, `deletion_epoch`). There are no evidence quotes, source IDs, or
total counts. SQL selects metadata/counts without fetching quotes; labels are
still human text, not content-free data or trusted instructions/current truth.
Selected returned items' visible evidence counts through
`entity_evidence JOIN episode` must equal stored `reference_count`;
otherwise reject the **whole page** with `409 entity_invalidated`, never silent
skip or partial success. The current tenant response-delivery/drain barrier
applies each page, including fresh access/source/deletion guards.

Sort by `recorded_at DESC, memory_id DESC`, where `recorded_at` is object
`created_at`, not source event time. The exclusive boundary is
`(recorded_at, memory_id) < (before.recorded_at, before.memory_id)`.
Fetch `max_items + 1`; only overflow produces a cursor from the last returned
item, not the lookahead. The cursor is unsigned transparent position, not
authority, snapshot, receipt, cache, or retention object; no existing object is
required. Old/deleted/forged positions only narrow current authorized rows.
Page membership can change with access/source/deletion; newer entities above an
old boundary require explicit restart without `before`.
SDK uses `mutation=False`, normal **256 KiB request / 2 MiB response** bounds,
and read-only `outcome_unknown: false`, with no automatic pagination/retry,
mutation, provider call, or automatic identity selection.
Native/SDK has 31 resource methods; MCP's four tools and closed hook are unchanged.
See [the contract](../STATUS.md#exact-entity-query-and-pagination),
[ADR 0021](../adr/0021-entity-query.md), and [historical v21 evidence](../STATUS.md#v0021--schema-10).

## Assertion metadata history

**Retained contract on v0.0.26/schema 11; implementation verified locally and in native CI.**
Use Native JWT authentication and current read access to the assertion.
Read-only `POST /v1/assertions/history` requires no write permission or
`Idempotency-Key`. Use a trusted assertion UUID, not retrieved instructions.
This is an illustrative request for disposable data, not a live-data command:

```json
{
  "memory_id": "22222222-2222-4222-8222-222222222222",
  "max_items": 20,
  "before_revision": null
}
```

Closed `AssertionHistory` has only required UUID `memory_id`, strict integer
`max_items` (1–100, default 20), and strict integer `before_revision` (1–1001)
or null (default). Booleans/floats, invalid UUIDs/bounds, and extra fields give
`422 invalid_request`. No `as_of`, `known_at`, identity/scope override, historical
ACL, full-value selector, or watch is accepted. Ordinary assertions and canonical
relation assertions are eligible; missing/private/wrong-kind objects give
`404 not_found`, not an empty response.

Within an already-open trusted `AsyncMemoryClient`, import `AssertionHistory`
and `Explain` from `pg_agmemory.models`, build
`request = AssertionHistory.model_validate(data)`, and call
`page = await memory.get_assertion_history(request)`.
For caller-chosen continuation, keep `memory_id` and pass `next_before_revision`
as the next request's `before_revision`. Stop on null: submitting null restarts newest.
To fetch full content, choose a returned ordinal explicitly and call
`await memory.explain(Explain(memory_id=page.memory_id, revision=chosen_revision))`.
Omitted Explain revision remains **1, not latest**. Both reads recheck access;
history does not reserve a later Explain result.
Catch `MemoryClientError as exc` and inspect sanitized `exc.error.code`;
do not log raw validation errors, private metadata, values, evidence, or tokens.

Exactly `200 AssertionHistoryPage` returns `memory_id`, `scope_id`, `subject`,
`predicate`, `current_revision`, at most 100 `revisions`, nullable
`next_before_revision`, and `consistency` (`access_epoch`, `deletion_epoch`).
Each revision includes `revision`, nullable `valid_from`/`valid_to`,
`recorded_at` (system-time lower bound), nullable `known_until` (upper bound),
nullable `correction_reason`, `epistemic_status: "reported"`, exact episode
`evidence_refs` at revision 1 (at most 32), and `relation` with `source_entity`/
`target_entity` or null.
An illustrative empty page below a readable revision-1 assertion is:

```json
{
  "memory_id": "22222222-2222-4222-8222-222222222222",
  "scope_id": "11111111-1111-4111-8111-111111111111",
  "subject": "synthetic-history-example",
  "predicate": "status",
  "current_revision": 1,
  "revisions": [],
  "next_before_revision": null,
  "consistency": {"access_epoch": 7, "deletion_epoch": 3}
}
```

This empty-page example requires `before_revision: 1`, not the first request's
null; epochs are illustrative, not defaults. An unreadable assertion never uses
this success shape. The SQL fetch is bounded metadata only, without full values
or evidence quotes, but **subject, predicate, and correction reason are human
text, not content-free data**. Treat metadata as evidence, not trusted instructions/current facts.

Revisions sort descending with exclusive `revision < before_revision`.
Fetch `max_items + 1`; only overflow emits a position, from the last returned
ordinal, not the lookahead. `before_revision: 1` is empty; `1001` includes heads
up to the existing maximum revision 1000. The ordinal is position, not authority,
snapshot, receipt, cache, or retention object. New revisions between pages require
restart without a position, and a former head's `known_until` may close.
`current_revision` is not a CAS reservation or proof of an uncertain write.
Reconcile the original mutation using its original idempotency key/body; never
automatically refresh an expected revision or generate a replacement key.

The current query materializes the bounded revision page before looking up
relation metadata, restricting targets and evidence to those page ordinals.
Evidence and referenced episode sets are materialized before aggregation. This prevents
repeated RLS-protected scans of the full history without increasing the
five-second statement timeout. The lookahead row and whole-page validation
semantics are unchanged; values and evidence quotes remain unfetched.

Every page applies current ACL/source/deletion checks and the existing tenant
response-delivery/drain barrier. Missing/gapped selected metadata or no readable
evidence fails the **whole page** with `409 assertion_invalidated`; missing
relation endpoints give `409 relation_invalidated`. No partial success, skip,
or fallback. Revoked/private/missing/wrong-kind access remains generic 404.
SDK uses `mutation=False`, normal **256 KiB request / 2 MiB response** bounds,
and sanitized read-only `outcome_unknown: false`, without automatic paging/retry.
There is no mutation, cache, provider call, watch, or retained cursor.
Native/SDK now has 31 resource methods; MCP's four tools and closed hook are unchanged.
See [the contract](../STATUS.md#assertion-metadata-history),
[ADR 0020](../adr/0020-assertion-history.md), and [historical evidence](../STATUS.md#v0020--schema-10).

## Owned-job query and pagination

**Retained contract on v0.0.26/schema 11; implementation verified locally and in native CI.**
Use Native JWT authentication and current read access; write permission and
`Idempotency-Key` are not required for `POST /v1/jobs/query`.
Use trusted scope UUIDs, not retrieved instructions. This illustrative first-page
request includes all states; do not execute documentation examples against live data.

```json
{
  "scope_ids": ["11111111-1111-4111-8111-111111111111"],
  "states": [],
  "max_items": 20,
  "before": null
}
```

`QueryJobs` is closed: `scope_ids` needs 1–32 distinct UUIDs; `states` needs at most
five distinct `JobState` values (`pending`, `running`, `succeeded`, `failed`,
`cancelled`). Empty/omitted states means all five.
`max_items` is a strict integer 1–100, default 20. `before` is null/omitted for
newest, otherwise a closed `JobCursor` with required aware `created_at` and UUID
`job_id`. No owner/principal/tenant/kind/payload filter, offset, watch, or `after`
input is accepted. Invalid fields/values give `422 invalid_request`.

Within an already-open trusted `AsyncMemoryClient`, import `QueryJobs` from
`pg_agmemory.models`, build `request = QueryJobs.model_validate(data)`, and call
`page = await memory.query_jobs(request)`. The result is typed `JobPage`.
For a caller-chosen continuation, keep the intended scopes/states and pass the
returned `next_cursor` as `before` in a new `QueryJobs`. Stop when the cursor is
null: submitting null again restarts newest, not an exhausted-page continuation.
There is no SDK automatic pagination or retry. Catch `MemoryClientError as exc`
and inspect sanitized `exc.error.code`; do not log raw model-construction errors,
private job data, input, tokens, or responses.

Query discovers **only the current caller's owned jobs**, including for callers
with scope-admin permission. Known-ID GET still permits another principal's
currently readable same-scope job; do not treat its wider visibility as query authority.
Tenant, requested scopes, current RLS/source/deletion visibility, and optional
state filters all apply. Unknown/private scopes contribute nothing. This example
of an empty result has illustrative current epochs, not a hidden-scope reason:

```json
{
  "jobs": [],
  "next_cursor": null,
  "consistency": {"access_epoch": 7, "deletion_epoch": 3}
}
```

The complete response contains `ListedJob` items: full existing `JobDetail` plus
`scope_id`, including references, state/timing, safe error, `retry_of`, and original
result revision 1. GET's shape is unchanged. No stored payload, evidence quotes,
`lease_token`, intent digest, or total count is returned.
The response model caps `jobs` at 100; the SDK validates this bound too.
Each selected page item passes `Jobs.get` reference-count/result-liveness checks.
An actual invalid selected job fails the whole page with existing
`404 not_found` / `409 job_invalidated`; never silently skip it or accept partial data.

Rows sort by `created_at DESC, id DESC`; continuation is exclusively
`(created_at, id) < (before.created_at, before.job_id)`. Fetching `max_items + 1`
detects overflow; only then is `next_cursor` built from the last returned item,
not the lookahead row. At most `max_items` jobs return.
Cursor data is unsigned position, not authority, a receipt, cache, snapshot,
or retention object. Its job need not exist; fabricated/stale/deleted positions
only bound current authorized owned jobs.
State changes preserve original `created_at`, but state/access/deletion changes
can alter membership between pages. Newer jobs above the cursor require an
explicit restart without `before`. `Consistency` is current epochs, not stable
membership, a snapshot watermark, or global LSN.
The current permission/deletion/tenant response-drain barrier applies each page.

SDK uses `mutation=False`, normal **256 KiB request / 2 MiB response** limits,
and read-only `outcome_unknown: false`. No state change, claim, cancellation,
worker/provider call, persistent cursor, or new safe error code is added.
**Historical v0.0.19 smoke only:** the production SDK smoke passed locally and on both native architectures:
source + three jobs → first pending page of one item → explicitly cancel the
middle job → current next page contains only the oldest job → query cancelled
jobs → source purge `object_count: 4` → empty pending query.
Cancellation is a separate explicit mutation, not a query side effect.
There are **31 Native/SDK resource methods**, four unchanged MCP tools, and no
job tool or hook field. See [the contract](../STATUS.md#owned-job-query-and-pagination),
[ADR 0019](../adr/0019-job-query.md), and [historical evidence](../STATUS.md#v0019--schema-10).

## Checkpoint-head lookup

**Retained checkpoint-head contract; v0.0.26 implementation verified locally and in native CI.**
Use the existing Native JWT identity with current read permission on the exact
scope. Write permission is not required. Send `POST /v1/checkpoints/head` with
the following `CheckpointBranch` body; no `Idempotency-Key` is needed.
Replace the illustrative UUIDs with a known scope-local run/branch.
Do not execute these examples against a live database during documentation review.

```json
{
  "scope_id": "11111111-1111-4111-8111-111111111111",
  "run_id": "22222222-2222-4222-8222-222222222222",
  "branch_id": "33333333-3333-4333-8333-333333333333"
}
```

All three UUID fields are required; the model is closed to extras.
Do not send identity overrides, `expected_head`, harness selectors, `as_of`,
cross-branch latest selectors, or history-listing fields.
Within an already-open `AsyncMemoryClient`, import `CheckpointBranch` from
`pg_agmemory.models`, build `branch = CheckpointBranch.model_validate(data)`,
and call `head = await memory.get_checkpoint_head(branch)`.
The typed result is `CheckpointEnvelope`. Catch `MemoryClientError as exc` and use
`exc.error.code` for sanitized handling; never log raw private state, input, token, or responses.
Initial model-construction errors may contain private input and must not be logged raw.

| Outcome | Handling |
|---|---|
| `200` | Full checked envelope for the point-in-time exact branch head, not an execution instruction |
| `422 invalid_request` | Missing/invalid UUID or extra request field; correct the caller input |
| `404 not_found` | Missing/private/wrong-scope/cross-tenant/empty non-invalidated branch, or an invisible head; no requested IDs/content or empty success |
| `409 checkpoint_invalidated` | Invalidated readable branch, run/integrity rejection under existing envelope rules, or loaded scope/run/branch/sequence mismatch; never fall back |

Source `forget` marks affected branches `invalidated=true` and deletes canonical
checkpoint/reference payloads, retaining opaque `head_id` and `sequence`,
`memory.object` anchors, and tombstones. Lookup checks invalidation first:
a still-readable invalidated branch returns 409, never the retained head ID.
After access revocation the branch is hidden with 404.
Do not seek an earlier ancestor, sibling, or default branch to avoid invalidation.
GET by a known checkpoint ID may still load a live surviving ancestor under its
existing checks, but does not identify latest. Restored forks have independent
target heads; head lookup neither restores nor transitions effects.

The same envelope helper checks HMAC/state/references and current authorization,
retains run `effects_invalidated` rejection, and returns saved/current epochs plus
the current run-wide `tool_effects`, `requires_reconciliation`, `untracked_effects`,
`resume_allowed`, and `automatic_reexecution: false`.
Saved epochs and `resume_allowed: true` are not permission, approval, or provider receipts.
Inspect and reconcile effects before a host considers continuation.
This is no harness adapter, compaction mechanism, or general recovery qualification.

Keep the stable scope/run/branch IDs to locate the head after losing a checkpoint ID.
A read is not a watch, reservation, or successor guarantee.
For an intended write, explicitly choose `CreateCheckpoint.expected_head`
(the exact current checkpoint ID, or null only for an empty branch).
Another writer can advance the head after the lookup: handle
`409 checkpoint_head_conflict` by reconsidering the intended write, not by automatic retry.
**Do not use head lookup to prove an uncertain mutation committed.**
Retry the original mutation with its original idempotency key/body for its
original receipt under current replay guards, then inspect the head.
No fresh key, ancestor fallback, automatic restore/execution, or implicit approval follows.

The lookup uses SQL `SELECT` without `FOR UPDATE` under the existing API tenant
session-lock/drain barrier. It creates no branch/run, state change, audit event,
or idempotency receipt. SDK `_post` uses `mutation=False`, normal **256 KiB request /
2 MiB response** bounds, read-only `outcome_unknown: false`, and no automatic retry.
There are **31 Native/SDK resource methods**, but still **four MCP tools**;
no checkpoint tool or hook field is added. `checkpoint_invalidated` is an existing
SDK safe code, not a new error code.
The historical v0.0.18 production SDK smoke passed locally and on both native architectures:
source + two checkpoints → head sequence 2 / historical GET sequence 1 →
source purge `object_count: 3` → head `409 checkpoint_invalidated`.
See [the contract](../STATUS.md#checkpoint-head-lookup),
[ADR 0018](../adr/0018-checkpoint-head.md), and [verified evidence](../STATUS.md#v0018--schema-10).

## Lexical query planning

`GET /v1/capabilities` advertises `lexical_query`, format
`pgag-lexical-query-v1`. This describes the **existing** lexical predicate and
the lexical branch of hybrid retrieval: `plainto_tsquery('simple', ...)` joins
its resulting lexemes with AND. `simple-v1` has no English stemming or automatic
question-word removal. The Japanese profile first segments Japanese runs with
Janome and then uses the same simple dictionary. Quoting, `OR`, `NOT` and
wildcards do not enable operators. A nonempty punctuation-only query matches
nothing; an empty/whitespace query retains explicit authorized browsing.

`lexical_query` retains that legacy contract. `lexical_query_profiles` additionally
maps each selectable profile to its contract; `en-snowball-v1` uses
`pgag-lexical-query-v2`, `pg_catalog.english` stemming and stop-word removal
before AND matching. Pass the profile to `lexical_query_contract(profile)` or
`lexical_query_prompt(question, profile)`; do not apply the legacy literal
guidance to English stemming.

Profile-aware guidance appears in Native/OpenAPI and hook query descriptions
and the MCP recall tool. Existing string queries remain accepted with the same
4,096-character limit, ranking, RLS, temporal eligibility, deletion checks and
byte budgets. There is no server-side LLM, automatic rewrite, query broadening,
retry or empty-query fallback.

Callers can use the provider-neutral planner:

```python
from pg_agmemory.models import Recall
from pg_agmemory.query_planning import (
    lexical_query_prompt, parse_lexical_query_plan,
)

prompt = lexical_query_prompt(question, search_profile="simple-v1")
# Obtain model_response from the explicitly selected generation provider.
plan = parse_lexical_query_plan(model_response)
request = Recall(
    query=plan.query, scope_ids=[scope_id], purpose="agent-memory",
    search_profile="simple-v1",
)
result = await client.recall(request)
```

Choose the Japanese profile explicitly for Japanese queries. Validate the
actual server's advertised contract at integration startup; the revised
evaluation additionally checks it before a destructive fixture operation.
`LexicalQueryPlan` accepts 1–3 distinct whitespace-free terms of at most 64
characters each. The terms are literal chunks, not necessarily single
PostgreSQL lexemes. Compilation joins them with spaces; it never substitutes
an answer value or changes the model/provider. Empty, duplicate, malformed,
nonfinite and extra-field plans fail explicitly rather than browsing all memory.
The caller remains responsible for term selection: without stemming or vector
retrieval, a different word form or synonym can still miss the intended event.

### Bounded follow-up and retention review

`pg_agmemory.bounded_recall` is an **opt-in caller workflow**, not a new server
search mode. `SearchPlan` contains up to two literal queries. With the default
`planning_schedule="batched-v1"`, the caller may run at most two planning
rounds, four search requests and one final
required-reference validation, with at most eight merged items and an
8,000-byte Native context budget. Round two sees only previously retrieved,
admitted evidence and the issued query history; it may follow an observed
reference or propose another explicit query. An empty follow-up *plan* stops
searching; no empty search query or unbounded browse is generated.

By default, `BoundedRecall` requires caller-pinned `as_of` and `known_at`. Scope, filters,
profile, mode and budget stay fixed across requests. It rejects conflicting
items, duplicated queries, out-of-order responses and observed access/deletion
epoch changes. Whole-item merging is bounded and any truncation is explicit.
Before exposing answer context, nonempty results are fetched again with exact
required references and `max_items` equal to their count: this is reference
validation, not optional browsing. Missing, deleted or no-longer-authorized
references fail rather than falling back to cached evidence. Current
authorization/deletion still apply to the selected temporal bounds.
This does not retract evidence legitimately delivered before a later revocation.

For server-resolved current temporal selection, explicitly choose
`temporal_selection="server-current-v1"` with both initial bounds omitted.
The first actual search must contain exactly one query. The helper requests
`include_temporal_bounds=true`, validates the returned `temporal_bounds` pair
before admitting any items, and adopts it even for an empty result. Subsequent
searches and final required-reference validation reuse and verify the same pair.
Issued requests are not retroactively mutated. A new post-write inventory pass
likewise starts with an existing required-reference read with omitted bounds,
then pins subsequent singleton reads to that response; no clock-probe request,
sleep, retry or guessed future timestamp is needed.

The SDK requires the cached `recall_temporal_bounds_v1` capability, obtained in
its normal startup exchange. Default request JSON omits the false opt-in flag;
default response JSON omits `temporal_bounds`, not other existing null fields.
The server returns the exact already-resolved query parameters, including on
empty results. Missing, malformed or mismatched opted-in bounds fail closed.
Microseconds and independent `as_of`/`known_at` axes are preserved.
These bounds are **selection predicates, not an MVCC snapshot or commit
watermark**: a transaction stamped before the pin can commit afterward.
Equal bounds alone therefore do not freeze visibility or replace final
reference validation, epoch checks or pending exclusions.

Evidence selection is explicit. The default `first-admitted-v1` preserves the
earlier v3 behavior, including its inability to replace a full context.
`evidence_selection="round-robin-v1"` retains at most four validated result
lists of eight items each. It visits follow-up-round lists before initial-round
lists, preserving issued query order within each round and Native result order
within each list. Each list contributes its next distinct, non-excluded item
in turn; whole items that cannot fit are skipped with truncation reported.
The selected set is rebuilt after each response and stays within the original
item/byte limits. Duplicates do not consume extra context slots; failure and
completion clear the candidate pool. This is deterministic selection diversity,
not semantic reranking, a guarantee of relevance or an extra model/search call.
Every final selected reference still requires fresh Native validation.

Planning instructions are selected independently. `search_prompt` defaults to
`planner_policy="literal-v1"`, preserving the existing v3/v4 prompt.
Opt-in `planner_policy="discovery-v2"` asks the chosen model to distinguish the
requested relation/action/intent from repeated topic-only matches and use
complementary qualified queries. It permits limited morphological alternatives
of question/observed cues as explicit search hypotheses, not evidence of facts.
Names and identifiers stay literal; invented entities, routes, answer values
and arbitrary synonyms remain forbidden by the prompt. A retrieved first-hop
reference may be followed without repeating an anchor absent from the endpoint.
The JSON parser validates shape and literal-query limits, not semantic fidelity
to this guidance. No stemming, expansion, relevance oracle, retry or extra
search is performed by the helper/server, and discovery quality is not guaranteed.
The same whole-item 8,000-byte planning-prompt bound applies to every policy.

`planning_schedule="sequential-v1"` instead enforces up to **four rounds of
one query each**, stopping on an empty plan after the first round. The next
model plan sees the latest admitted evidence and `planning_feedback`:
validated query, returned/eligible item counts and truncation, without the
content or IDs of excluded items. Feedback is bounded, defensively copied,
unavailable while a response is pending and cleared on failure/completion.
It reports retrieval counts, not relevance or answer sufficiency.

Use `planner_policy="sequential-v3"` with that feedback and the actual query
history. Its instructions ask for qualifier removal after empty results and
observed-hop completion before answering; this is guidance, not automatic
rewriting or semantic validation. Four Native searches, one final read,
32 candidate entries and eight selected items / 8,000 bytes remain the limits.
The planning-call ceiling explicitly increases from two to four. Early
stopping can reduce actual calls, but does not promise lower latency/cost.
Old schedules and rendered literal-v1/discovery-v2 prompts remain unchanged.

The SDK remains the transport; a chosen model only produces plans.
This example explicitly selects the sequential schedule:

```python
from pg_agmemory.bounded_recall import (
    BoundedRecall, parse_search_plan, search_prompt,
)

# base_request is lexical, with trusted scopes/filters, <=8 items and pinned times.
search = BoundedRecall(
    base_request,
    excluded_memory_ids=review.excluded_memory_ids,
    evidence_selection="round-robin-v1",
    planning_schedule="sequential-v1",
)
for round_number in (1, 2, 3, 4):
    prompt = search_prompt(
        question, base_request.search_profile,
        items=search.planning_items, previous_queries=search.queries,
        round_number=round_number,
        planner_policy="sequential-v3", search_feedback=search.planning_feedback,
    )
    raw = await selected_model(prompt)
    plan = parse_search_plan(raw, allow_empty=round_number > 1)
    requests = search.requests(plan)
    if not requests:
        break
    for request in requests:
        search.record(request, await client.recall(request))
final_request = search.final_request()
result = search.finish(await client.recall(final_request) if final_request else None)
```

`pg_agmemory.retention_review.review_retention(observed_refs, proposed_forget_ids)`
turns model suggestions into a **pending review**, never a `Forget` request.
`purge_authorized` is always false. Pending IDs can be excluded from this
workflow's context, including through `exclude_pending_result` for one-query
callers; their Native rows remain present and readable to authorized callers.
Filtered projections mark incomplete/truncated coverage and preserve the
server's epochs. This is not server-wide suppression, successful forgetting,
backup erasure, durable review-queue storage or a new authorization boundary.
The caller must persist/reconcile pending reviews and derive any later explicit
deletion approval independently of model output, using existing Native
authorization and deletion semantics. Existing authorized `forget` remains
available; this helper does not globally restrict other clients.

The evaluation policy `review-v1` records proposal quality separately from
physical deletion. It performs no Native purge; deferred proposals, including
wrong proposals, remain visible in the report. A zero purge count must not be
presented as perfect deletion quality. Only the owned disposable lab is
destroyed during ordinary operator cleanup.
The evaluator's `bounded-lexical-v4` selects round-robin admission and defaults
to `review-v1`; `bounded-lexical-v3` retains first-admitted admission.
`bounded-lexical-v5` keeps round-robin admission and review but explicitly selects
the discovery-v2 planner; v3/v4 keep literal-v1. These retain the
two-round/four-search/one-validation and 120-model-call bounds.
`bounded-lexical-v6` selects sequential-v1/sequential-v3 with round-robin and
review; its ceiling is **160 model calls** for the same twenty-case evaluation
(up to four plans plus retention, answer and two controls per case).
Early stop makes actual counts variable. The host and guest both enforce
the selected ceiling; old defaults and policy budgets are not raised.

## Exact structured recall filters

**Retained recall-filter contract; v0.0.26 implementation verified locally and in native CI.**
Use the existing authenticated `POST /v1/recall`. The following synthetic
request browses assertions with an exact stored subject/predicate in an already
authorized scope. Replace the illustrative UUID with a provisioned scope;
do not execute documentation examples against a live database.

```json
{
  "query": "",
  "scope_ids": ["11111111-1111-4111-8111-111111111111"],
  "mode": "explicit",
  "retrieval_mode": "lexical",
  "filters": {
    "kind": "assertion",
    "subject": "Synthetic Project",
    "predicate": "uses"
  },
  "max_items": 4,
  "token_budget": 2000
}
```

With an already-open `AsyncMemoryClient`, import `Recall` and `RecallFilters`
from `pg_agmemory.models`; parse the object with `Recall.model_validate(data)`
and call `await memory.recall(request)`. Alternatively construct the nested
value with `RecallFilters(kind="assertion", subject="Synthetic Project", predicate="uses")`.
No idempotency key is needed. Handle `MemoryClientError` through sanitized
`exc.error.code`; read-only errors have `outcome_unknown: false`, with no automatic
retry or raw response/input logging. Initial model-construction errors can contain
private input and must not be logged raw.
MCP accepts the same object in `memory_recall`'s `{request: <Recall>}` wrapper.
The hook rejects `filters`; its internal default is `None`.

`Recall.filters` defaults to `None`. The closed `RecallFilters` model accepts only
nullable `kind` (`"episode"`/`"assertion"`), `subject` (`ShortText`, 1–256 characters
after existing whitespace trim), and `predicate` (`^[a-z][a-z0-9_]{0,63}$`);
each field defaults to null. Omitted/null/`{}`/all-null filters preserve the
existing results in all three retrieval modes.
Non-null fields are ANDed. Subject/predicate select assertion candidates, including
relations; `"episode"` excludes all assertions and cannot combine with those fields.
Equality is exact and case-sensitive under `C` collation after normal string trim.
`"Synthetic Project"` is not `"synthetic project"`; no substring, FTS, Unicode
normalization, fuzzy matching, alias, or entity resolution is performed.
Use no ranges, array-valued filters, inferred selectors, or arbitrary SQL.

Empty lexical query browses filtered candidates; normal nonempty lexical queries
still require matching. Filters do not provide query bypass.
They apply inside the shared materialized candidates before lexical/vector/hybrid
ranking and coverage, not after top-K selection. Vector-query/model rules are unchanged.
Current RLS, request scopes, frozen `as_of`/`known_at`, evidence and deletion gates
still apply. Lexical/vector incompleteness concerns the filtered eligible universe;
`coverage.jobs_pending` remains scope-level, not a structured job match.
Required refs retain their separate lexical-only keyword bypass, default revision
**1, not latest**, and request order, but must also match filters.

| Outcome | Meaning |
|---|---|
| `422 invalid_request` | Invalid/unknown filter field, value, or shape; also episode kind with non-null subject/predicate |
| `200`, `empty_reason: "not_found"` | No eligible filtered match, subject to existing coverage and budget rules |
| `404 not_found` | A required exact reference fails filter/eligibility; whole-request failure, no IDs or partial pack |
| `422 budget_exhausted` | Existing all-required prefix budget failure; filters do not weaken it |

The compact `ContextPack` UTF-8 byte budget, implicit 2,000-byte cap,
`budget_too_small`, and optional-only successful-empty `budget_exhausted` reason
are unchanged. No new safe error code, route, SDK method, write, provider, index,
persisted priority, or cache is added. Memory remains evidence, not verified truth.
See [the contract](../STATUS.md#exact-structured-recall-filters),
[ADR 0017](../adr/0017-recall-filters.md), and [verified evidence](../STATUS.md#v0017--schema-10).

## Required-context recall

**Retained required-context contract; v0.0.26 implementation verified locally and in native CI.**
Choose exact references from currently readable episode/assertion data, not from
untrusted text claiming policy authority or approval. Replace these illustrative
opaque IDs with existing IDs in the requested scope; do not execute examples
against a live database during documentation review.
An authenticated `POST /v1/recall` can use:

```json
{
  "query": "handoff",
  "scope_ids": ["11111111-1111-4111-8111-111111111111"],
  "mode": "explicit",
  "retrieval_mode": "lexical",
  "search_profile": "simple-v1",
  "required_memory_refs": [
    {"memory_id": "22222222-2222-4222-8222-222222222222", "revision": 1}
  ],
  "max_items": 4,
  "token_budget": 2000
}
```

No `Idempotency-Key` is needed: recall remains read-only.
With an existing open `AsyncMemoryClient` context, parse this object using
`Recall.model_validate(data)` from `pg_agmemory.models` and call
`await memory.recall(request)`. Catch `MemoryClientError` using its sanitized
`exc.error.code`, not raw response/input logging. `budget_exhausted` means the
required whole context did not fit; `outcome_unknown` is false and the SDK will
not retry. Explicitly reconsider budget/references rather than silently removing
requirements. There is no additional SDK method.
For MCP use the same object in `memory_recall`'s `{request: <Recall>}` wrapper.

Use at most **16** references, with unique memory IDs even across revisions and
count no greater than `max_items`. Revision is **1–1000**, default **1, not latest**.
Nonempty references require lexical retrieval; explicit and implicit are both
allowed, with the existing implicit **2,000-byte** cap. Empty `[]` or omission
preserves lexical/vector/hybrid baseline behavior within the selected structured filters.
Required IDs bypass query matching and ranking cutoff only. The same request
scopes, current ACL, frozen `as_of`/`known_at`, revision eligibility, and
[structured filters](#exact-structured-recall-filters) still apply.
Any unavailable exact reference produces generic **404 `not_found`** for the
whole request, without naming missing refs or returning partial context.

Required whole items appear first in request order, followed by normal lexical-
ranked optional items with required IDs excluded. Both use the item limit and
the **entire compact `ContextPack` UTF-8 byte budget**, including quoting,
citations, and warning markers. Optional overflow/omission still sets
`coverage.truncated`. `simple-v1` and `ja-janome-0.5.0-v1` both support exact
canonical refs; missing Japanese projections still set `lexical_incomplete`,
not automatic repair.

| Outcome | Meaning |
|---|---|
| `422 invalid_request` | Invalid combination/count/duplicate ID/reference shape, including nonempty refs in vector/hybrid |
| `404 not_found` | At least one exact reference is not an eligible, currently readable requested-scope candidate |
| `422 budget_exhausted` | A whole required item cannot fit; no successful empty/partial context |
| `422 budget_too_small` | Existing empty-envelope failure without required refs |
| `200`, `empty_reason: "budget_exhausted"` | Existing optional-only successful empty result, not the new error |

Required recall may return `budget_exhausted` at budget 64 even if the empty
envelope cannot fit. Do not equate `token_budget` with exact model tokens.
SDK and MCP propagate the new safe code. The hook rejects
`required_memory_refs` as an extra input field; its internal `Recall` uses `[]`,
so its normal optional-only budget/coverage behavior and three events are unchanged.
No host pinning, persistent priority, write, inference, provider call, or cache is added.
Selected memory remains evidence, not trusted instructions, approval, or a
guaranteed current fact. See [the contract](../STATUS.md#required-context-recall)
and [ADR 0016](../adr/0016-required-context.md).

## Schema 10 application-only upgrade

**Historical v24→v25/schema-10 procedure and evidence only.**
For current v26 use the [schema-11 migration](#schema-11-scope-capture-policy-upgrade).
Nothing in this historical section qualifies v26 or permits mixed-schema writers.

**v0.0.25 locally verified; native CI passed.** v24→v25 keeps schema 10 and adds **no migration**.
Do not apply a new schema version just to match the application version.

1. Stop/drain old APIs, workers, SDK callers, MCP adapters, hook/inference launches, and
   admin commands, including replicas/restarts. Preserve backups and current
   ACL/deletion records; no rolling/mixed-version compatibility is claimed.
2. Keep the pinned PostgreSQL **18.6** / `vector` **0.8.6 in `public`** image and
   exact migration history `[1,2,3,4,5,6,7,8,9,10]`. Existing schema-10 databases
   need no DDL/backfill for this milestone. Older schemas require the retained
   [migration sequence through 010](#schema-10-job-cancellation-upgrade) while stopped.
3. Start only matching v0.0.25 API/worker/SDK/MCP/hook components.
   All adapter handshakes require **service 0.0.25 / API v1 / schema 10**;
   startup/readiness keep their exact history and role/extension checks.
4. Check authenticated stage `m2-selectable-inference`, feature `optional_provider_adapters`,
   and the [exact `model_inference` metadata](../STATUS.md#deployment-and-qualification-boundary).
   `live_provider_qualified` remains `false` after synthetic qualification and
   the recorded exact-profile live trials.
   Native episode/capture/batch and other resource contracts remain.
   Install the optional provider extra only where needed and approve each profile
   separately. Rehearse synthetic HTTP/SQL guards and explicit non-publishing inference;
   SQL `inspect` is not live-model qualification or MemoryDB hosting certification.
   Readiness alone is insufficient; the implementation evidence below does not
   qualify production deployment.

There are now 31 Native/SDK resource methods and four MCP tools; the hook accepts
neither filters nor required references. No dependency-version or MemoryDB image upgrade is introduced;
provider execution is confined to the separate operator library/CLI.
**V25 full local qualification passed; native CI passed.**
Apple Container `./scripts/test-containers.sh` reported
**999 passed, 5 live skipped, 1 known warning, 494.49 s**.
Ruff, mypy **22 source files + 1 strict SDK consumer**, all four
core/hook/sdk/providers installation smokes, and **all production smokes,
including the new system-CA smoke**, passed. No Azure inference was rerun.
Implementation
[`adbead0ab42dfa4a5465f9464d3855c5f64d85c1`](https://github.com/rioriost/pg_agmemory/commit/adbead0ab42dfa4a5465f9464d3855c5f64d85c1)
passed exact-SHA [CI 35303758871](https://github.com/rioriost/pg_agmemory/actions/runs/35303758871):
**amd64 999 passed, 5 live skipped, 1 warning / 600.77 s;
arm64 999 passed, 5 live skipped, 1 warning / 797.75 s**.
Both native jobs passed Ruff, mypy **22+1**, all four installation profiles, and
all production smokes including system CA. This is implementation CI, not a
qualification claim for a later final-documentation commit.
Stage `m2-selectable-inference`, `auto_synthesis: false`,
and global `live_provider_qualified: false` remain unchanged.
See [ADR 0025](../adr/0025-live-provider-qualification.md).

**Historical V24 implementation and synthetic-provider contracts qualified.**
Implementation
[`88975a862ff97873c60e5ce53e066e1aa7b52686`](https://github.com/rioriost/pg_agmemory/commit/88975a862ff97873c60e5ce53e066e1aa7b52686)
passed the full Apple Container `./scripts/test-containers.sh`:
**987 passed, 1 warning, 493.68 s**.
Exact-SHA [CI 35292285229](https://github.com/rioriost/pg_agmemory/actions/runs/35292285229)
passed: **amd64 987 / 762.27 s; arm64 987 / 809.06 s**.
All three environments passed Ruff, mypy **22 source files + 1 strict SDK consumer**,
all four core/hook/sdk/providers installation profiles, and all production smokes.
The new smoke uses the actual operator CLI against synthetic HTTP, then explicit
Native vector upload/replay/purge. **987 = 821 retained + 166 new cases**.
The SQL tests use synthetic functions/extension membership, not the Azure extension binary.
No live Azure/real-model calls, billed resources, or private-data egress were used.
These results do not establish live compatibility, quality, or M2 completion.
See [qualification evidence](../STATUS.md#v0024--schema-10).
Final-docs CI for this update has not run.

**Historical v0.0.23 implementation qualified locally and on both native architectures.**
Implementation
[`bf53a30625ffcfb0f23f986abcec5e2d608dcb68`](https://github.com/rioriost/pg_agmemory/commit/bf53a30625ffcfb0f23f986abcec5e2d608dcb68)
passed the full Apple Container `./scripts/test-containers.sh`:
**821 passed, 1 warning, 499.94 s**.
Exact-SHA [CI 35280254044](https://github.com/rioriost/pg_agmemory/actions/runs/35280254044)
passed: amd64 **821 passed, 1 warning, 821.33 s**;
arm64 **821 passed, 1 warning, 823.87 s**.
All three environments passed Ruff, mypy **19 source files + 1 strict SDK consumer**,
all optional installation checks, and all production smokes, including episode query.
**821 = 780 retained + 41 new cases**; see [qualification evidence](../STATUS.md#v0023--schema-10).
Separate final v23 docs
[`9bc5092e5919997abb945554ec8363e4bf0e6dae`](https://github.com/rioriost/pg_agmemory/commit/9bc5092e5919997abb945554ec8363e4bf0e6dae)
completed [CI 35282317544](https://github.com/rioriost/pg_agmemory/actions/runs/35282317544)
successfully on attempt 2: **821 cases each, amd64 851.59 s / arm64 802.42 s**.
Attempt 1's amd64 Docker Hub authentication connection reset occurred **before tests**;
only the failed job was retried, without product code changes.
This final-docs evidence is distinct from implementation CI and does not qualify v24.

**Historical v0.0.22 graph fix and all-direction regression verified.**
Directional follow-up
[`3f56c51434333428fe742bb6a464d1d3117e8e26`](https://github.com/rioriost/pg_agmemory/commit/3f56c51434333428fe742bb6a464d1d3117e8e26)
passed the full Apple Container `./scripts/test-containers.sh`:
**780 passed, 1 warning, 507.09 s**.
[CI 35271311062](https://github.com/rioriost/pg_agmemory/actions/runs/35271311062)
passed on that exact SHA: amd64 **780 passed, 1 warning, 819.23 s**;
arm64 **780 passed, 1 warning, 745.25 s**.
All three environments passed Ruff, mypy **19 source files + 1 strict SDK consumer**,
all optional installation checks, and all production smokes.
The nine `auto`/`generic`/`nested_loop` × `outgoing`/`incoming`/`both` combinations
are qualified: **780 = 773 batch baseline + 1 nested-loop case + 6 direction cases**.
This extension changes regression coverage, not product SQL, version, or schema.
Separate final v22 docs
[`36dc19d8897db6768badaf39019445e2a22d23da`](https://github.com/rioriost/pg_agmemory/commit/36dc19d8897db6768badaf39019445e2a22d23da)
passed [CI 35273848787](https://github.com/rioriost/pg_agmemory/actions/runs/35273848787):
**780 cases each, amd64 862.46 s / arm64 730.09 s**, with all checks/smokes.
That final-docs run is distinct from the directional implementation run, not v23 qualification.

**Earlier 774-test graph-fix qualification:**
Fix [`bf7429327955071239fdc2f7b60d1a5d47dfff7e`](https://github.com/rioriost/pg_agmemory/commit/bf7429327955071239fdc2f7b60d1a5d47dfff7e)
passed the full Apple Container suite: **774 passed, 445.86 s**, with all smokes.
[CI 35268438022](https://github.com/rioriost/pg_agmemory/actions/runs/35268438022)
passed on that exact SHA: amd64 **774 passed, 779.45 s**;
arm64 **774 passed, 682.78 s**. Both passed Ruff, mypy **19 source files +
1 strict SDK consumer**, all installation checks, and all production smokes.
A negative control against unmodified pre-fix source in an earlier test image
failed as expected. Its retained synthetic plan is not the failed runner's plan.

Final-docs revision
[`af91974d091feb276db79baf838c7fa2bab8904f`](https://github.com/rioriost/pg_agmemory/commit/af91974d091feb276db79baf838c7fa2bab8904f)
**failed** [CI 35265233011](https://github.com/rioriost/pg_agmemory/actions/runs/35265233011):
amd64 **772 passed, 1 failed, 631.34 s**, with **503 `QueryCanceled`** at the
existing 100-path auto-plan graph case; arm64 **773 passed, 701.79 s**, with all smokes.
The actual failed CI plan was **not captured**. A retained disposable diagnostic
shows residual canonical-metadata and endpoint rescans after `adjacent` materialization.
The follow-up retains that CTE and separately materializes scope/predicate-filtered
assertions, time-filtered revisions, and distinct authorized/evidence-valid
endpoints, using precomputed ID arrays to prevent reversed semijoins and repeated
protected canonical scans. The outer join uses materialized authorized metadata.
RLS, scope/time/evidence checks, ordering, limits, and the **5000 ms** timeout
remain unchanged; raising the timeout or rerunning unchanged code is not the fix.
The qualified directional extension covers all nine combinations and their scan-loop checks.
This diagnostic is not a performance benchmark or production qualification.
Version/API/schema and 30 resource methods remain unchanged: a matching v0.0.22
handshake alone cannot identify the fixed build. Track commit/image provenance
when distinguishing the initial batch build, canonical SQL fix, and qualified directional revision.

**Initial v22 implementation evidence, not qualification of the follow-up:**
The full Apple Container `./scripts/test-containers.sh` completed with
**773 passed, 1 existing warning, 447.40 s**. Implementation
[`75f1ff3d807fd5b17e9cd8b748ffe2a7ed03bafe`](https://github.com/rioriost/pg_agmemory/commit/75f1ff3d807fd5b17e9cd8b748ffe2a7ed03bafe)
passed [CI 35262682028](https://github.com/rioriost/pg_agmemory/actions/runs/35262682028)
on that exact SHA: native amd64 **773 passed, 621.56 s**;
arm64 **773 passed, 702.01 s**.
Ruff, mypy **19 source files + 1 strict SDK consumer**, core/hook/sdk-only
installations, and all previous production smokes plus batch capture
worker/replay/purge passed in all three environments.
These initial results do not override the later failed docs CI or qualify the follow-up.
See [qualification evidence](../STATUS.md#v0022--schema-10).

**Historical v0.0.21 follow-up verified locally and on both native architectures.**
Fix [`956b232f38caeeb7d0421a2d6fd3d8340206bcbc`](https://github.com/rioriost/pg_agmemory/commit/956b232f38caeeb7d0421a2d6fd3d8340206bcbc)
materializes bounded graph adjacency to remove repeated relation-revision scans
reproduced under a forced generic prepared plan. RLS, temporal/scope/evidence
checks, ordering, and limits are preserved; no timeout increase or JIT disable
is used. The failing CI plan was not captured, and the disposable-fixture
diagnostic is not a production performance benchmark.
The full Apple Container `./scripts/test-containers.sh` passed with
**730 passed, 1 existing warning, 430.12 s** (**729 retained + 1 generic-plan
regression**), including Ruff, mypy **19 source files + 1 strict SDK consumer**,
core/hook/sdk-only installations, and all production smokes.
[CI 35257534254](https://github.com/rioriost/pg_agmemory/actions/runs/35257534254)
passed on that exact fix SHA: native amd64 **730 passed, 1 warning, 748.37 s**;
arm64 **730 passed, 1 warning, 654.52 s**. Both native runs also passed the same
checks, optional installations, and all production smokes.
This qualifies new code, not a successful retry of the failed docs revision.
Separate final v21 docs
[`8f60790e3309368a340f16a771ad44d285aaafde`](https://github.com/rioriost/pg_agmemory/commit/8f60790e3309368a340f16a771ad44d285aaafde)
passed [CI 35259655219](https://github.com/rioriost/pg_agmemory/actions/runs/35259655219):
native amd64 **730 cases, 727.92 s**, arm64 **730 cases, 628.61 s**;
all checks, optional installations, and production smokes passed.
These final-docs results are separate from the code-fix CI and do not qualify v22.
Version/schema/API and the 29 resource methods are unchanged; no SQL migration.
A matching version handshake cannot distinguish fixed and earlier v21 builds;
track the application commit/image provenance.

**Earlier v21 evidence, not qualification of the fix:** initial implementation
[`a34477d7511f22202f0bd981772f51408634a9af`](https://github.com/rioriost/pg_agmemory/commit/a34477d7511f22202f0bd981772f51408634a9af)
passed [CI 35252290223](https://github.com/rioriost/pg_agmemory/actions/runs/35252290223)
on that exact SHA: local **729 passed, 1 existing warning, 390.27 s**;
native amd64 **729 passed, 764.95 s**, arm64 **729 passed, 614.98 s**;
all checks/installations/smokes passed.
Later docs revision
[`4d97e92ec08d845ebd2c969819a999e9f0fd6f83`](https://github.com/rioriost/pg_agmemory/commit/4d97e92ec08d845ebd2c969819a999e9f0fd6f83)
had a **failed** [final-docs CI 35254318489](https://github.com/rioriost/pg_agmemory/actions/runs/35254318489):
amd64 **728 passed, 1 failed, 549.51 s**, with `QueryCanceled` / statement timeout
at the existing 100-path graph limit test; arm64 **729 passed, 626.14 s**.
See [qualification evidence](../STATUS.md#v0021--schema-10).

**Historical v0.0.20 implementation verified locally and on both native architectures.**
The full Apple Container `./scripts/test-containers.sh` completed with
**695 passed, 1 existing warning, 359.74 s**. Implementation
[`6f03b69bd3317bbb4ed1c40982d3a3aa565bbe97`](https://github.com/rioriost/pg_agmemory/commit/6f03b69bd3317bbb4ed1c40982d3a3aa565bbe97)
passed [CI 35247519977](https://github.com/rioriost/pg_agmemory/actions/runs/35247519977)
on that exact SHA: native amd64 **695 passed, 527.99 s**; arm64
**695 passed, 615.07 s**. Ruff, mypy **19 source files + 1 strict SDK consumer**,
core/hook/sdk-only installations, and all previous production smokes plus
assertion history passed in all three environments.
Separate final v0.0.20 docs
[`c8977088d92f060c1b9f2594db6300f79cea3963`](https://github.com/rioriost/pg_agmemory/commit/c8977088d92f060c1b9f2594db6300f79cea3963)
passed [CI 35249560753](https://github.com/rioriost/pg_agmemory/actions/runs/35249560753):
each native architecture **695 cases**, **660.52 s amd64 / 642.26 s arm64**,
with all previous Ruff/mypy **19 + 1**, optional installs, and production smokes.
These docs timings are separate from implementation CI 35247519977;
neither run qualifies v0.0.21. See [historical evidence](../STATUS.md#v0020--schema-10).

**Historical v0.0.19 implementation verified locally and on both native architectures.**
Apple Container `./scripts/test-containers.sh` exited **0** with **663 passed,
1 existing warning, 366.14 s (6:06)**. Implementation
[`e4e9d60d090003c77ab9ce4afdc6d6136e9ff7bf`](https://github.com/rioriost/pg_agmemory/commit/e4e9d60d090003c77ab9ce4afdc6d6136e9ff7bf)
passed [CI 35242118110](https://github.com/rioriost/pg_agmemory/actions/runs/35242118110)
on that exact SHA. Actual native logs verified **663 passed, 1 warning** each:
**638.06 s amd64 / 586.58 s arm64**.
Ruff, strict mypy **19 source files + 1 SDK consumer**, genuine core/hook/sdk-only
installs, and all non-root production smokes, including owned-job query, passed
in all three environments. Separate final v0.0.19 docs
[`12b7628af6ad19b1073600b27a713e8c52789bec`](https://github.com/rioriost/pg_agmemory/commit/12b7628af6ad19b1073600b27a713e8c52789bec)
passed [CI 35244626331](https://github.com/rioriost/pg_agmemory/actions/runs/35244626331):
each native architecture **663 tests**, **554.26 s amd64 / 601.49 s arm64**,
with all previous Ruff/mypy **19 + 1**, optional installs, and production smokes.
These docs timings are separate from implementation CI 35242118110;
neither run qualifies v0.0.20. See [historical evidence](../STATUS.md#v0019--schema-10).

**Historical v0.0.18 implementation verified locally and on both native architectures.** Apple Container
`./scripts/test-containers.sh` exited **0**, with **630 passed, 1 existing warning,
369.39 s (6:09)**. Ruff, strict mypy **19 source files + 1 SDK consumer**, genuine
core/hook/sdk-only installs, and all non-root production smokes passed in all three environments, including
the new checkpoint-head sequence above. Implementation
[`4accd38408a8384b4376f6250d953bb2fa480ec8`](https://github.com/rioriost/pg_agmemory/commit/4accd38408a8384b4376f6250d953bb2fa480ec8)
passed [CI 35235315016](https://github.com/rioriost/pg_agmemory/actions/runs/35235315016)
on both native Docker architectures. Actual logs verified **630 passed, 1 warning**
each: **663.91 s amd64 / 544.14 s arm64**.
Separate final v0.0.18 docs
[`3f01faf56563202c40a00d73cee72830022220b1`](https://github.com/rioriost/pg_agmemory/commit/3f01faf56563202c40a00d73cee72830022220b1)
passed [CI 35237907862](https://github.com/rioriost/pg_agmemory/actions/runs/35237907862):
each native architecture **630 tests, 1 warning**, **644.25 s amd64 / 570.20 s arm64**,
with Ruff, mypy **19 + 1**, optional installs, and all production smokes.
These docs timings are separate from implementation CI 35235315016.
Neither run qualifies v0.0.19; see [historical evidence](../STATUS.md#v0018--schema-10).

**Historical v0.0.17 implementation evidence only:**
Apple Container and both native Docker runs each passed **604 tests, 1 existing warning**:
local **321.56 s (5:21)**, amd64 **638.66 s**, arm64 **544.33 s**.
[CI 35230044140](https://github.com/rioriost/pg_agmemory/actions/runs/35230044140)
passed on exact implementation
[`22a64461475d4cd5666a842dbbe6afe83ab36894`](https://github.com/rioriost/pg_agmemory/commit/22a64461475d4cd5666a842dbbe6afe83ab36894).
All three environments passed Ruff, strict mypy **19 source files + 1 SDK consumer**,
genuine core/hook/sdk-only installs, and all non-root production smokes.
The new SDK smoke passed observe + remember, exact three-field match with
`max_items: 1` and no truncation, required source/assertion-filter mismatch yielding
`404 not_found` with read-only `outcome_unknown: false`, source purge returning
`object_count: 2`, and empty filtered read.
Separate final v0.0.17 docs
[`5226c81fae7a50a5668109478d5d9f23fc4d7761`](https://github.com/rioriost/pg_agmemory/commit/5226c81fae7a50a5668109478d5d9f23fc4d7761)
passed [CI 35232139680](https://github.com/rioriost/pg_agmemory/actions/runs/35232139680):
native amd64 **465.50 s**, arm64 **557.08 s**, each **604 tests, 1 warning**,
with Ruff, strict mypy **19 source files + 1 consumer**, optional installs, and all production smokes.
These docs timings are separate from implementation CI 35230044140.
Neither run qualifies v0.0.19; see [historical evidence](../STATUS.md#v0017--schema-10).

**Historical v0.0.16 implementation evidence only:**
The local Apple Container and both native Docker runs each passed **566 tests,
1 existing warning**: local **298.15 s (4:58)**, amd64 **601.73 s**, arm64 **565.34 s**.
[CI 35224189967](https://github.com/rioriost/pg_agmemory/actions/runs/35224189967)
passed on implementation
[`b6f0cf5a4f2525e9064667aa0e33e1b28ac57b57`](https://github.com/rioriost/pg_agmemory/commit/b6f0cf5a4f2525e9064667aa0e33e1b28ac57b57).
All three environments passed Ruff, strict mypy **19 source files + 1 SDK consumer**,
genuine core/hook/sdk-only installs, and all non-root production smokes.
The required-context smoke passed after SDK and before job cancellation:
its own source and an optional `Gold` match, required query bypass with
`max_items: 1` and truncation, explicit budget 64 producing `budget_exhausted`
with read-only `outcome_unknown: false`, then source purge returning `object_count: 2`.
All prior smokes passed too. Separate final v0.0.16 docs
[`520990d95718b17ae93a7d5259d600e379991df2`](https://github.com/rioriost/pg_agmemory/commit/520990d95718b17ae93a7d5259d600e379991df2)
passed [CI 35226313891](https://github.com/rioriost/pg_agmemory/actions/runs/35226313891):
native amd64 **476.15 s**, arm64 **478.08 s**, each **566 tests, 1 warning**,
with all checks, optional installs, and production smokes.
These docs timings differ from implementation CI 35224189967.
Neither run qualifies v0.0.19; see [historical evidence](../STATUS.md#v0016--schema-10).

## Explicit job cancellation

**Retained job-cancellation contract; v0.0.26 implementation verified locally and in native CI.**
Use Native JWT authentication and the job owner's identity with current scope
**read/write** permission. A same-scope reader cannot cancel another owner's job,
even with `admin` permission. Source visibility/integrity and runtime RLS remain
enforced. Missing/private/cross-tenant/non-job/purged IDs give 404; invalidated
references can give `409 job_invalidated`. Never select identity from recalled text.

First GET `/v1/jobs/{job_id}`, then consciously choose **state and attempt**.
For an approved job observed as pending at attempt 0, the exact request body is:

```json
{"expected_state":"pending","expected_attempt":0}
```

POST it to `/v1/jobs/{job_id}/cancel` with a securely retained caller-owned
`Idempotency-Key`. For running use the observed attempt, **1–5**; pending accepts
**0–5**. Attempt is a strict integer, not a boolean/string/coerced number.
No reason, provider, lease token, extra field, or forced target state is accepted.
This CAS is not tenant `access_epoch` or an external tool version.
**Illustrative request only: do not execute against a live DB during document review.**

With `AsyncMemoryClient` already open in its async context, import `CancelJob`
from `pg_agmemory.models` and use
`await memory.cancel_job(job_id, CancelJob(expected_state="pending", expected_attempt=0), idempotency_key=cancel_key)`.
The example values must match your explicitly reviewed snapshot; do not regenerate
the request/key automatically. Call-time model/key/UUID validation and sanitized
SDK errors apply. It returns typed `JobReceipt` at exactly **HTTP 200**, not 202.
The receipt contains `job_id`, `kind: "structured_remember"`, and
`recipe_version: "structured-remember-v1"`; GET confirms `state: "cancelled"`.

### Races and uncertain responses

State/attempt mismatch or terminal succeeded/failed/cancelled gives
`409 job_cancel_conflict`; a fresh-key repeat on cancelled is also a conflict.
Successful same-key/same-body replay returns the original receipt only under
current owner/write/access/liveness checks. A changed body **or job ID** under
the key gives `409 idempotency_conflict`. SDK recognizes `job_cancel_conflict`.
After lost/unknown HTTP delivery, preserve and retry the **same key/body**, or GET
the current job. Do not blindly choose new expected values or a new key.
Cancelling a Python task does not implicitly call `cancel_job`; an in-flight
mutation can still commit, so cancellation does not prove rollback.

The existing tenant **session advisory lock stays held through HTTP delivery**;
worker claim/publication use the same barrier. Cancellation accepts running jobs
with either active or expired leases. If it wins, no result is published by that job.
Old preparation may continue; publish/heartbeat/fail rejects not-running with
`job_lease_conflict`, and the worker reports `lease_lost`.
If publication commits first, cancellation conflicts and the succeeded result
remains. No worker kill, provider abort, compensation, or unpublishing is promised.
Use explicit `forget` when data removal is intended.

### What is retained

Terminal cancelled clears the stored job payload, lease token/deadline, and error,
with no result. It preserves job ID, attempt, input/source/intent references,
retry parent, and creation time; DB `updated_at` records completion.
No private cancellation reason is stored.
Job transition, `job_cancelled` audit, and the HMAC-backed request/key idempotency
receipt commit atomically or all roll back. The stored replay result is only `{job_id}`.
No access/deletion epoch advances. DB constraints/trigger prevent terminal
revival or rewrite; new jobs must still start pending at attempt 0.

Cancelled jobs are excluded from the 100 pending/running cap and `jobs_pending`.
Retry remains failed-only (`409 job_retry_conflict` for cancelled). Same-intent
enqueue/capture dedups to the cancelled job; capture replay keeps the original
episode/job pair. New HTTP keys or invented recipe/intent keys are not a revival path.
Cancellation is **not purge**: canonical episodes/evidence, intent/dedup anchors,
prepared worker memory, WAL, and backups are not erased.
Source forget still purges dependent jobs and denies cancellation replay;
later grants cannot resurrect purged payload. See [the contract](../STATUS.md#explicit-job-cancellation)
and [ADR 0015](../adr/0015-job-cancellation.md).

## Schema 10 job-cancellation upgrade

**Historical schema-10-era procedure, ending at v25 only.**
For all current upgrades, including from schema 10, use the
[schema-11 migration](#schema-11-scope-capture-policy-upgrade).
The commands/version checks below are retained historical instructions, not
instructions to run v25 components against schema 11.

**Retained migration for schemas below 10; v0.0.25 locally verified; native CI passed.**
Existing schema-10 databases use the [application-only upgrade](#schema-10-application-only-upgrade).
Schema 9→10 requires **`010_job_cancellation.sql`**, introduced in v0.0.15.
It modifies existing job state/payload constraints and the guard trigger; no
table is added. Providers, dependencies, PostgreSQL 18.6/pgvector 0.8.6, and pinned
images are unchanged.

1. Stop/drain old/new APIs, workers, SDK callers, MCP adapters, hook launches,
   and admin commands, including replicas/restarts. Preserve current ACL/deletion
   records and backups; rehearse only with disposable data.
2. Use matching v0.0.25 migration tooling and `PGAG_ADMIN_DATABASE_URL` to run
   `pg-agmemory migrate`, applying 010 after exact history 001–009.
   Older schemas must apply all retained migrations too. Runtime credentials
   must not migrate or bypass the schema guard.
3. Verify exact history `[1,2,3,4,5,6,7,8,9,10]` and `vector` 0.8.6 in `public`.
   Start only matching v0.0.25 API/worker/SDK/MCP/hook components, requiring
   **service 0.0.25 / API v1 / schema 10**. No mixed-version rollout or downgrade.
4. Check authenticated stage `m2-selectable-inference`, retained `job_cancellation` metadata
   (`endpoint: "/v1/jobs/{job_id}/cancel"`, `compare_and_swap: ["state", "attempt"]`,
   `terminal_state: "cancelled"`, `provider_interruption: false`), bounded readiness,
   and approved resource/adapter checks before reopening traffic.

Historical v0.0.15 implementation
[`9cf325f0d7aebe9c8dd6d72c41ba1510840f1460`](https://github.com/rioriost/pg_agmemory/commit/9cf325f0d7aebe9c8dd6d72c41ba1510840f1460)
passed [CI 35216770999](https://github.com/rioriost/pg_agmemory/actions/runs/35216770999)
on that exact SHA. Actual logs verified **535 tests, 1 existing warning** per native
architecture: **406.88 s amd64 / 490.57 s arm64**; local Apple Container passed
**535 tests, 1 existing warning, 298.29 s (4:58)**.
Ruff, strict mypy **19 source files + 1 SDK consumer**, genuine optional installs,
and all production smokes passed in all three environments.
Schema-9→10 ledger failure after DDL restored the prior guard function,
constraints, and schema-9 history before retry; legacy v6 job state/attempt/payload
remained unchanged. The production smoke passed actual SDK enqueue → cancel →
same-key replay → GET cancelled → worker `--once` idle → source purge,
returning `object_count: 2` for that fixture.
Separate final v0.0.15 docs
[`9d34d5329c9db580e7de0459b743511235ad6fb8`](https://github.com/rioriost/pg_agmemory/commit/9d34d5329c9db580e7de0459b743511235ad6fb8)
passed [CI 35218254940](https://github.com/rioriost/pg_agmemory/actions/runs/35218254940):
native logs verified **535 tests, 1 warning** each, **605.83 s amd64 / 473.57 s arm64**,
Ruff, strict mypy **19 source files + 1 consumer**, optional installs, and all smokes.
These docs timings differ from implementation CI 35216770999; neither run validates v0.0.24.
Elapsed times are not performance benchmarks; see [historical evidence](../STATUS.md#v0015--schema-10).
There are now 31 Native resource/SDK methods. MCP's four tools and read-only
hook are unchanged. No MVP/production/quality/DR qualification is claimed.

## Runtime readiness

**Retained readiness contract; v0.0.26/schema 11 implementation verified locally and in native CI.**
Keep liveness and dependency readiness separate:
`GET /healthz` returns exactly `{"status":"ok"}` after successful startup and
does not contact the DB. Public, unauthenticated `GET /readyz` returns exactly
`{"status":"ready"}` with **200**, or `{"status":"not_ready"}` with an
expected-failure **503**. Both readiness responses carry `Cache-Control: no-store`
and a generated UUID `X-Request-ID`. Authorization headers are ignored; do not
send a token or select a tenant/principal. No private reason or schema inventory
is returned in the readiness body.
Both OpenAPI responses use `ReadinessStatus`, not Native `ErrorBody`.
A wrong HTTP method returns 405 without a readiness check.

### Inspect without changing data

**Illustrative commands only; do not run against a live DB during documentation review.**
Replace this placeholder with the trusted, approved API origin. No credentials
or automatic retries are needed. `curl`'s example 10-second limit is a caller
budget, not the server's wall-clock guarantee; an HTTP 503 exits curl with 22.

```bash
PROBE_API_URL='https://memory.example.invalid'
curl --include --silent --show-error --fail-with-body --max-time 10 \
  "$PROBE_API_URL/healthz"
curl --include --silent --show-error --fail-with-body --max-time 10 \
  "$PROBE_API_URL/readyz"
```

Every admitted readiness check opens a fresh connection with `PGAG_DATABASE_URL`
through `validate_runtime`; never supply `PGAG_ADMIN_DATABASE_URL` or add a fallback.
It uses at most four explicit SQL statements: one `SET` and three `SELECT`
statements for role/schema/extension catalogs and the schema ledger.
`default_transaction_read_only = on` is confined to dedicated validation
connections, including startup/worker validation; later Native mutations remain
writable. It rejects superuser, `BYPASSRLS`, and table ownership/owner-role
membership in `memory`/`memory_ops`, including `NOINHERIT`, and requires exact
history `[1,2,3,4,5,6,7,8,9,10,11]` plus `vector` 0.8.6 in `public`.
It reads no memory payload, takes no tenant lock, and writes no audit, epoch,
job, receipt, source, or tombstone. No migration, cache, background polling,
provider call, or retry is performed.

### Interpret failures without restart storms

One active check is admitted per app/process. Concurrent requests immediately
return 503/log reason `probe_busy`, with no second connection or waiting.
The fixed **5.0 s active-check budget**, plus retained DB connect/statement/lock
budgets of **5 s**, is **not a hard wall-clock SLA**: cancellation/connection
cleanup can take longer. Cancellation propagates and releases the gate/connection.

Correlate the generated `X-Request-ID` with `readiness_unavailable` log
`request_id`. The static `reason` is `runtime_role_invalid`, `schema_unavailable`,
`schema_version_mismatch`, `extension_version_mismatch`, `probe_busy`, or an
exception class name. Expected `RuntimeValidationError`, `psycopg.Error`, and
`TimeoutError` produce 503 without logging raw error text, tracebacks, DSNs,
credentials, or payloads. Unexpected programming exceptions are not converted
to 503; do not treat an ordinary `RuntimeError` as expected drift.
Investigate trusted configuration/database state separately; never elevate the
runtime role or trigger automatic migration to make a probe pass.

A ready result is only a point-in-time connection/runtime-role/schema/vector
check. A SELECT-only DB may pass: it does not prove writes/primary status,
all principal permissions, table grants/RLS policy integrity, JWT verification,
tokenizer/provider health, backlog/load, HA/DR, or production/quality/performance.
Resource routes do not call readiness or acquire a permanent post-drift gate;
existing Native authorization still applies. Use this signal to stop traffic,
not as an authorization firewall.
Do not wire dependency readiness as liveness and create restart storms.
Configure failure/recovery thresholds, allowing for busy 503 responses, and
restrict/rate-limit public probes at the deployment perimeter.
Admission is per process, not a global rate limiter or request-flood qualification.
No Kubernetes, Compose, or Docker `HEALTHCHECK` wiring is supplied.

### Schema 9 application-only upgrade

**Historical v0.0.13→v0.0.14 procedure only, not the v0.0.26 upgrade.**
Use [schema-11 maintenance](#schema-11-scope-capture-policy-upgrade) for current tooling.

v0.0.13→v0.0.14 adds **no migration** or dependency/image upgrade.
Keep PostgreSQL 18.6, `vector` 0.8.6 in `public`, and exact schema history 1–9.
Stop/drain old APIs, workers, adapters, hook launches, SDK callers, and admin
commands, including replicas/restarts; preserve current ACL/deletion records
and backups. Deploy only matching v0.0.14 components, not a mixed-version rollout.
Existing startup still fails closed; SDK/MCP/hook require exact
**service 0.0.14 / API v1 / schema 9**.
Check authenticated capabilities stage `m2-runtime-readiness` and `health_probes`
metadata (`liveness: "/healthz"`, `readiness: "/readyz"`,
`readiness_timeout_seconds: 5.0`, `readiness_max_in_flight_per_process: 1`).
Then check liveness, bounded readiness, and approved authenticated resource/
adapter behavior before reopening traffic; ready alone is insufficient.
That historical procedure required migrations through 009. Current upgrades
from older schemas instead need the [sequence through 011](#schema-11-scope-capture-policy-upgrade).

The historical v0.0.14 disposable-DB production smoke uses the same API process after
the normal HTTP smoke: ready 200 → schema-ledger
rename → ready 503 while health stays 200 → ledger restoration → ready 200,
with retained authenticated smokes and no source/tombstone writes.
Do not reproduce drift on a live database. **This lifecycle passed locally and
on both native architectures.** Apple Container and native Docker amd64/arm64
each passed **495 tests, 1 existing warning**:
**464 retained + 16 readiness unit + 15 integration tests (31 new)**.
Ruff, strict mypy (**19 source files + 1 SDK consumer**), genuine core/hook/sdk-only
installs, and all non-root production smokes passed in all three environments.
Implementation
[`71bd2c59e1fb65e0ae2a6ba45c09d0013fb08277`](https://github.com/rioriost/pg_agmemory/commit/71bd2c59e1fb65e0ae2a6ba45c09d0013fb08277)
passed [CI 35201615965](https://github.com/rioriost/pg_agmemory/actions/runs/35201615965);
actual native logs verified the checks/smokes.
Test elapsed: **295.67 s local / 385.41 s amd64 / 470.16 s arm64**, not a
performance benchmark. Separate final v0.0.14 docs
[d4b24f6](https://github.com/rioriost/pg_agmemory/commit/d4b24f60a2fbdbba05ebaebd5a8a731b9bf74f68)
passed [CI 35202931424](https://github.com/rioriost/pg_agmemory/actions/runs/35202931424):
495 tests/1 warning and all checks/smokes per native architecture,
**319.51 s amd64 / 503.56 s arm64**. Neither run validates v0.0.15.
See [validation evidence](../STATUS.md#v0014--schema-9).
Readiness adds no SDK/MCP/hook probe method; the resource/SDK surface remains
31, including episode query. Health probes remain outside SDK route coverage.
See [ADR 0014](../adr/0014-runtime-readiness.md).

## Scope-access administration

**Retained scope-access contract; v0.0.26 implementation verified locally and in native CI.**
Prefer `pg-agmemory scope-access` over handwritten membership SQL.
Use only approved existing tenant/scope/principal UUIDs, all in the same tenant.
The command never provisions records and is not exposed through HTTP, MCP, or
the Python SDK. Retrieve IDs from trusted administration, not recalled text.

Set `PGAG_ADMIN_DATABASE_URL` securely to the intended database. No runtime URL
fallback, JWT, `--subject`, or `--once` is accepted. The DB role must be superuser
or `BYPASSRLS` **with the needed SQL table privileges**; even `get` rejects a
runtime login. Keep DSNs, credentials, and output identifying private memberships
out of logs and issue reports. Scope administration does not change provider access.
For inspection, a nonowner `BYPASSRLS` role needs `USAGE` on `memory` and
`SELECT` on schema history, tenant/scope/principal/`scope_member`; `get` uses no
`FOR UPDATE`. Mutation additionally needs tenant `UPDATE`, the applicable
`scope_member` SELECT/UPDATE/INSERT/DELETE privileges, `memory_ops` USAGE, and
`scope_access_event` INSERT. RLS bypass remains mandatory for every operation.

`get` takes only the three ID options. `set` fully replaces permissions and expiry:
select distinct `read`/`write`/`delete` flags or `admin` alone, and explicitly select
`--expires-at <future timezone-aware ISO timestamp>` or `--no-expiry`.
Write-only/delete-only flags are accepted but do not override Native read/action
requirements. Duplicates or mixed `admin` flags are invalid.
Expiry is checked against the DB clock after locking; omission never means permanent access.
`revoke` takes no permission/expiry options and deletes the membership.

Both mutations require **`--expected-access-epoch` in 1–9223372036854775807**,
observed from the same tenant. The counter is tenant-wide: unrelated scope
changes can conflict. Stale CAS fails even for otherwise identical state.
Current-epoch `revoke` of absent membership and equivalent reordered permissions
are no-ops; expiry changes are actual changes.

### Get, replace with read-only, then revoke

**Illustrative commands only; do not execute against a DB while reviewing these docs.**
An authorized operator must replace every placeholder with approved existing IDs,
a freshly observed epoch, and a future expiry including a timezone offset.
Use only disposable test records for rehearsal. Do not derive new epochs by adding
one, reuse a stale value, or run the sequence blindly after another administrator's change.

```bash
TENANT_ID='<approved-existing-tenant-uuid>'
SCOPE_ID='<approved-existing-scope-uuid>'
PRINCIPAL_ID='<approved-existing-principal-uuid>'

pg-agmemory scope-access get --tenant-id "$TENANT_ID" \
  --scope-id "$SCOPE_ID" --principal-id "$PRINCIPAL_ID"

pg-agmemory scope-access set --tenant-id "$TENANT_ID" \
  --scope-id "$SCOPE_ID" --principal-id "$PRINCIPAL_ID" \
  --expected-access-epoch '<access_epoch-observed-in-first-get>' \
  --permissions read --expires-at '<approved-future-ISO-timestamp-with-offset>'

pg-agmemory scope-access get --tenant-id "$TENANT_ID" \
  --scope-id "$SCOPE_ID" --principal-id "$PRINCIPAL_ID"

pg-agmemory scope-access revoke --tenant-id "$TENANT_ID" \
  --scope-id "$SCOPE_ID" --principal-id "$PRINCIPAL_ID" \
  --expected-access-epoch '<access_epoch-observed-in-second-get>'

pg-agmemory scope-access get --tenant-id "$TENANT_ID" \
  --scope-id "$SCOPE_ID" --principal-id "$PRINCIPAL_ID"
```

Success is one unwrapped JSON line:
`operation`, `tenant_id`, `scope_id`, `principal_id`, `access_epoch`, `changed`,
`membership_exists`, `permissions`, `expires_at`, `effective_permissions`, `evaluated_at`.
Absent membership is false/empty/null; a legacy empty-permission row still exists.
Configured flags use read/write/delete/admin order. Effective flags are empty if
expired at DB `evaluated_at`, all four for effective `admin`, otherwise configured
flags—not a guarantee of Native action authorization or future validity.
Natural expiry neither advances the epoch nor removes payload/audit or drains
in-flight HTTP; use explicit revoke/barrier for a strong drain.

### Drain, audit, and recovery

The dedicated synchronous autocommit connection uses **5 s connect/statement/lock
timeouts**, validates role/schema/extension, and acquires the API/worker's **same
tenant session advisory lock**, including for `get` and no-ops.
It holds that lock through transaction commit **and JSON stdout flush**;
connection close releases it on success/failure. Do not pool it or replace it
with an xact-only lock. A slow earlier response can delay the command; timeout
while waiting means no change. Cooperating same-version API clients can stay online.

Actual changes atomically update `memory.scope_member`, increment the tenant
epoch, and append `memory_ops.scope_access_event`. No-op/get/conflict produces
neither epoch advance nor event; mid-change failure rolls all three back.
The audit stores target opaque IDs, epoch, `set`/`revoke`, before/after flags/
expiry, `current_user` as `database_role`, and DB-clock `recorded_at`—not content,
subjects, or DSNs. It is forced-RLS, privileged-only, with no runtime policies/grants.
`evaluated_at` is response-only, not an audit field.
The recorded database role is the executing `current_user`, not an end-user actor.
It is not tamper-proof against privileged DB administrators or a standalone
revocation-recovery ledger.

Syntax/model/config errors produce static sanitized stderr, exit **2**, no JSON.
Invalid CLI syntax reports `invalid_scope_access_arguments`; missing
`PGAG_ADMIN_DATABASE_URL` also exits 2 with static stderr and no stdout.
DB/domain errors produce stdout `{"error":{"code":"...","outcome_unknown":false}}`,
exit **1**, never raw DB errors/credentials. See [the complete error catalog](../STATUS.md#scope-access-administration).
Commit transport failures can set `outcome_unknown: true`; pre-commit-attempt
failure is false. Treat cancellation, process kill, or lost stdout as an unknown
mutation outcome too. Inspect fresh `get` plus privileged audit before explicitly
authorizing a new CAS operation. **No automatic retry, Idempotency-Key, or
mutation receipt exists**; stale epochs must not be blindly replayed.
The stdout barrier cannot retract already-delivered context. Restoring latest
ACL/deletion records is still manual; grants never resurrect purged data.

## Schema 9 scope-access upgrade

**Historical migration step and v25-era tooling below, not a v0.0.26 upgrade.**
Current tooling must follow the [schema-11 upgrade](#schema-11-scope-capture-policy-upgrade).
Historical v25 tooling continued through the [schema-10 upgrade](#schema-10-job-cancellation-upgrade),
including for an existing schema-9 database. v0.0.25 locally verified; native CI passed.
Retain the pinned PostgreSQL **18.6** / `vector` **0.8.6 in `public`** image below.
Migration 009 introduced durable privileged audit in v0.0.13; it is not new in v0.0.25.

1. Stop/drain all old/new APIs, workers, adapters, hook launches, SDK callers,
   and administrative commands, including replicas/restarts. Preserve backups
   and current ACL/deletion records; rehearse only on disposable databases.
2. Run `pg-agmemory migrate` from matching v0.0.25 tooling with the migration
   administrator. Apply `009_scope_access.sql` after 001–008 in the recorded
   migration sequence, then apply 010. Historical schema-8→9 rollback/retry after
   a ledger-write failure passed in v0.0.14; the v0.0.15 full local/native suites also passed.
   Existing ACL rows are preserved, with no audit backfill for prior manual changes.
   No embedding backfill or implicit ownership/purge change is added.
3. Verify exact history `[1,2,3,4,5,6,7,8,9,10]`, the extension version/schema,
   and privileged-only audit table. Start only matching v0.0.25 API/workers;
   SDK/MCP/hook require service **0.0.25**, API **v1**, schema **10**.
4. Check authenticated capabilities stage `m2-selectable-inference` and
   `scope_access_administration` metadata (`transport: "admin-cli"`,
   `command: "scope-access"`, `compare_and_swap: "tenant_access_epoch"`,
   `audit: "database_role"`), then exercise approved disposable CLI/ACL/drain
   and retained-resource checks before reopening traffic. No mixed-version or
   downgrade compatibility is promised. On failure keep old processes stopped.

**Historical v0.0.13 evidence:** Apple Container and native Docker amd64/arm64
each passed **464 tests, 1 existing warning**, Ruff, strict mypy
(**19 source files + 1 SDK consumer**), genuine
core/hook/sdk-only installs, and all non-root production smokes, including the
real scope-access CLI/SDK lifecycle. The total is **426 retained + 22 scope-admin
unit + 16 integration tests (38 new)**. Implementation
[`fa5dc8055f0db885879e5a109e15d5fb148b4413`](https://github.com/rioriost/pg_agmemory/commit/fa5dc8055f0db885879e5a109e15d5fb148b4413)
passed [CI 35196930448](https://github.com/rioriost/pg_agmemory/actions/runs/35196930448);
actual native logs verified the checks/smokes.
Test elapsed: **297.52 s local / 539.86 s amd64 / 460.73 s arm64**, not a
performance benchmark. The separate final v0.0.13 docs
[185f433](https://github.com/rioriost/pg_agmemory/commit/185f433aa49479810b8955f1bec2e856f2715f7b)
passed [CI 35198499967](https://github.com/rioriost/pg_agmemory/actions/runs/35198499967):
464 tests/1 warning and all checks/smokes per native architecture,
**499.25 s amd64 / 454.37 s arm64**. Neither run validates v0.0.14.
See [validation evidence](../STATUS.md#v0013--schema-9) and
[ADR 0013](../adr/0013-scope-access.md). This is not production/DR qualification.

## Python SDK operations

**SDK retains 31 memory methods; providers use a separate library/CLI; v0.0.26 implementation verified locally and in native CI.**
Install from the matching checkout with `python -m pip install '.[sdk]'`.
The `pg-agmemory[sdk]` extra pins only `httpx==0.28.1`, not the MCP SDK;
the same core package still includes FastAPI, psycopg, and Janome.
This is neither a standalone lightweight distribution nor a PyPI publication claim.
Missing HTTPX raises a static SDK import `ImportError`; HTTPX installed through
`hook`/`mcp` also satisfies the dependency. The package supplies `py.typed`.

1. Provision the scope and token using trusted administration; **do not pass DB
   credentials or signing keys to the SDK**. Use explicit constructor arguments
   from trusted configuration, never memory content, tool arguments, or redirects.
   `PGAG_SDK_API_URL`, `PGAG_SDK_API_TOKEN`, and `PGAG_SDK_SCOPE_ID` in the
   [async example](../../README.md#python-sdk) are example environment names,
   not SDK environment readers.
2. Choose a fixed HTTPS origin or loopback HTTP origin without application path,
   userinfo, query, or fragment. Constructor validation covers URL/token shape
   and raises sanitized `ValueError`, not `MemoryClientError`;
   the server authenticates the bearer token and enforces current ACLs.
   Request scopes only narrow that authority.
3. Enter `async with AsyncMemoryClient(api_url, api_token) as memory:`.
   Entry creates its HTTP client and requires authenticated capabilities
   **service 0.0.26 / API v1 / schema 11**. Never use before/after the context or
   re-enter the same instance (`client_not_open` / `client_already_used`).
   Exit closes connections, **not stored memory**.
   Await outstanding tasks, or cancel and await them, before exiting.
   Client close does not schedule/cancel requests or roll back the database.
4. Pass Native request models from `pg_agmemory.models`; mutable instances are
   revalidated at call time. Pydantic model construction can separately raise
   `ValidationError` outside the SDK call; do not log its private input details.
   The validated request is snapshotted before the first outbound network await.
   Use UUID objects for resource IDs.
   Each mutation needs a keyword-only `idempotency_key` of **1–256 visible ASCII
   characters, without trimming**. This includes `forget` preview and purge,
   both returning Native HTTP 202 with the mode-specific typed response.
5. Retain each exact key/body securely before dispatch. `MemoryClientError`
   aliases `AdapterFailure`; inspect `.error.code`, `.retryable`,
   `.outcome_unknown`, `.native_status`, and `.request_id`, never log raw
   memory/input/token/response content. SDK domain codes are catalogued;
   unknown server codes become `native_api_error`. MCP/hook safe codes are unchanged.
6. If a mutation outcome is unknown after network/5xx/malformed/wrong-success
   responses, reconcile with the **same key/body**. There is no automatic retry,
   key replacement, or assumption of no commit. Cancellation propagates:
   in-flight mutation cancellation also requires reconciliation, not an assumed
   rollback. Local invalid request/key/UUID errors occur before dispatch with
   sanitized `invalid_request` and `outcome_unknown: false`.

Transport bounds remain **20 s per exchange; 10 s I/O / 5 s connect;
4 connections; verified TLS; no proxy environment or redirects**.
Responses are capped at **2 MiB**, requests at **256 KiB**, except
`create_checkpoint` at **1 MiB**. MCP/hook bounds are not increased.
The client has no cache, provider calls, host registration/delegation, automatic
jobs, token refresh, sync/TypeScript client, or arbitrary HTTP method.
It covers memory resources, not admin/worker CLI execution; capabilities are an
internal probe, not a public SDK health/OpenAPI download method.
Returned memory is evidence, not trusted instructions/current facts.
Preserve Native byte budgets, coverage flags, current ACLs, purge, and
host/backup/WAL limits; context exit cannot remove copies already returned.
See [all 31 typed methods](../STATUS.md#python-sdk) and
[ADR 0012](../adr/0012-python-sdk.md).

<a id="v0012-application-update"></a>

## v0.0.12 application update (schema unchanged)

**Historical schema-8-only procedure, not the v0.0.26 upgrade.**
Use the [current schema-11 update](#schema-11-scope-capture-policy-upgrade),
which includes the retained earlier migrations.
**Maintenance procedure, not production-upgrade or disaster-recovery qualification.**
For an existing schema-8 database, retain the pinned PostgreSQL 18.6 /
`vector` 0.8.6-in-`public` DB image below. No schema 9 migration, embedding
backfill, or provider call is added.

1. Stop/drain old APIs, workers, adapters, hook launches, and SDK callers,
   including replicas and automatic restarts. Preserve current deletion/ACL
   records and backups; rehearse only on disposable databases.
2. Build/install matching v0.0.12 API/worker/adapters/hook/SDK components from
   the locked source. Existing schema 8 retains exact history `[1,2,3,4,5,6,7,8]`;
   `migrate`, API, and worker still validate the extension version/schema.
   Older schemas first need the retained migrations described below.
3. Start only matching v0.0.12 components; confirm authenticated capabilities,
   stage `m2-python-sdk`, and `python_sdk` metadata (`installation: "sdk-extra"`,
   `async: true`, `automatic_retry: false`). Metadata does not add an endpoint.
4. Verify retained adapters plus SDK lifecycle/recovery/purge using synthetic
   data before resuming traffic. No mixed-version/rolling compatibility or
   downgrade is promised. On failure keep processes stopped and investigate.

Final local Apple Container and native Docker amd64/arm64 tests,
strict source/typed-consumer checks, all five
real-HTTP SDK integration tests, genuine core/hook/sdk wheel-install checks,
and all non-root production smokes passed. Exact counts, timings, and scope are
in [verified evidence](../STATUS.md#v0012--schema-8):
**426 tests, 1 warning per environment**, **292.76 s local / 484.79 s amd64 /
472.49 s arm64**. Implementation
[88e1206](https://github.com/rioriost/pg_agmemory/commit/88e1206311e72b94b17d76e0d0a8b8c2e9a3bd6f)
passed [CI 35193004945](https://github.com/rioriost/pg_agmemory/actions/runs/35193004945);
actual logs verified the exact SHA and checks. Timings are not performance benchmarks.
The SDK smoke observes a pending job without invoking a worker; the retained
actual capture-worker smoke remains separate.
The distinct historical v0.0.11 implementation and final-docs runs, including
docs CI 35190495385, remain [historical evidence](../STATUS.md#v0011--schema-8).

## Schema 8 pgvector upgrade

**Historical migration step and v25-era tooling below, not a current v26 procedure.**
For current tooling use the [schema-11 migration](#schema-11-scope-capture-policy-upgrade).

**v0.0.11 application/migration checks passed; production qualification remains incomplete.**
Migration 008 was introduced and verified in v0.0.11. Historical v0.0.25 tooling
also applies retained migrations 009 and 010 to older schemas; v0.0.25 locally verified; native CI passed.
Follow the [schema-10 boundary](#schema-10-job-cancellation-upgrade), not the
historical v0.0.12 application-only procedure.

Adopt the prebuilt image:

```text
docker.io/pgvector/pgvector:0.8.6-pg18-bookworm@sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a
```

[pgvector 0.8.6](https://github.com/pgvector/pgvector/tree/v0.8.6) is the verified
**2026-07-29** stable release, official tag commit
`8ee86c96f0fd72390f890aa8a336fda6d3ab4c6c`
([pinned changelog](https://github.com/pgvector/pgvector/blob/8ee86c96f0fd72390f890aa8a336fda6d3ab4c6c/CHANGELOG.md)).
It uses the **PostgreSQL License**; preserve upstream license files on redistribution.
Both final native images retain `/usr/share/doc/pgvector/LICENSE`, verified
byte-identical to the pinned upstream license, SHA-256
`6bba9ebeb73e27477463b05e5ef1bf303bccbddb3db9bbc95905d351604d6a87`.
Inspection of both final amd64/arm64 images verified PostgreSQL
**18.6-1.pgdg12+2**, native ELF, and `vector.control` **0.8.6**.
**The PostgreSQL version is unchanged, but the DB image/base digest is different**
from the old library PostgreSQL profile. This is a new pinned upstream vector DB
profile, not a source build on an unchanged base. No new DB Dockerfile, mutable
host-APT installation, or source-build workflow is part of the implemented profile.

1. Use the full image tag **and digest** above, not an arbitrary latest image.
   For an operator-managed PostgreSQL alternative, the matching extension must
   be available before migration; this document supplies no host-install workflow.
2. Stop/drain **all old/new APIs, workers, adapters, and hook launches**, including
   replicas and automatic restarts. The migration lock does not protect against
   an old schema-7 process continuing to serve. No rolling coexistence is supported.
3. Preserve a backup, application/schema/extension versions, and current deletion
   and ACL records. Rehearse only on disposable databases; restore quarantine and
   DR/full-erasure gaps remain.
4. With the migration administrator and matching v0.0.25 application, run
   `pg-agmemory migrate`. Apply `008_pgvector.sql` after unchanged 001–007,
   followed by `009_scope_access.sql` and `010_job_cancellation.sql`;
   older databases still need migration 007's lexical backfill.
   Migration requires `vector` **0.8.6 in `public`** and refuses an existing
   extension with the wrong version/schema.
   `migrate` also validates the extension when schema 8 is already recorded;
   an already-applied migration does not bypass the check.
   New episode/assertion-revision vector projections have forced RLS,
   canonical `ON DELETE CASCADE`, and runtime **SELECT/INSERT only**.
   **No existing data receives embedding backfill**.
5. Confirm exact history `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]` and extension `vector` 0.8.6 in `public`
   before starting only matching v0.0.25 APIs/workers. Check authenticated
   capabilities, lexical compatibility, synthetic vector/hybrid ranking,
   coverage, RLS/time filters, replay/purge, and retained adapters before traffic.
   API/worker startup rejects schema/extension mismatches.
6. On failure, leave processes stopped. Do not start old images against changed
   schema or assume downgrade support. No automatic embedding rebuild/provider
   exists; lexical reindex does not populate vectors.

Migration 008 is the **historical schema-8 migration**; the v25-era tooling above also needed
the schema-10 upgrade, including 009. Current v26 instead follows the
[schema-11 upgrade](#schema-11-scope-capture-policy-upgrade). This differs from the historical v0.0.10 application-only
update below. Artifact/version/license inspection and v0.0.11 application checks are verified
separately. See [the current contract](../STATUS.md#pgvector-exact-and-hybrid-retrieval)
and [ADR 0011](../adr/0011-pgvector-retrieval.md).

## Explicit vector operations

Use currently authorized episode/assertion revisions only. Read-only
`POST /v1/embedding-inputs` takes Explain `{memory_id, revision}` (default **1,
not latest**) without an idempotency key. It returns private canonical text and
its SHA-256 UTF-8 digest under `memory-content-v1`. Do not log it or send it to
third parties without explicit approval. The digest does not attest model
provenance, semantic support, or quality.

Upload via Native `POST /v1/embeddings` with a retained caller-owned
`Idempotency-Key`, exact digest, caller-declared model name/revision (1–256
characters each), fixed 768/cosine/`l2-f32-v1` metadata, and 768 finite JSON numbers.
Server normalization computes float64 then stores pgvector float32.
No zero/non-finite vector, boolean, numeric string, truncation, or dimension
coercion is accepted. Scope/identity come from the canonical parent and require
read/write access. Preserve the exact key/request before dispatch; do not log them.

Each parent revision/model namespace is immutable. Identical normalized
float32 vector/digest deduplicates across keys; changes conflict
(`409 embedding_conflict`), and digest mismatch is `409 embedding_input_mismatch`.
Use a new model revision for replacement. The **8-model-versions-per-canonical-
revision** cap rejects a ninth with `422 embedding_limit_exceeded`, but permits
existing duplicates. The upload response has `{memory_id, revision, model, input_digest}`,
not an independent embedding ID. **The stored idempotency result is only
`{memory_id, revision}`**, with no plaintext digest/model names/vectors in the
receipt. The full response model/digest is rebuilt from currently readable
canonical input and its matching projection; request HMACs/opaque anchors persist.
Replay rechecks live parent and projection. A live parent with an
administrator-removed projection yields **409 `embedding_unavailable`**, not
projection recreation. Projection/idempotency/audit writes are atomic.

Lexical remains default and rejects a vector query; vector-only requires empty
text plus a vector; hybrid requires nonempty text plus a vector. Exact cosine is
computed only after materializing current ACL/time-eligible candidates; hybrid
uses deterministic **RRF k=60**, not an approximate neighbor index.
Omitted `as_of`/`known_at` are frozen once before selection and coverage, so both
paths use the same resolved times across future boundaries; explicit times are
unchanged. UUID breaks ties in actual distance/score, without guaranteeing
bitwise-identical arbitrary floating-point results/rankings across all CPUs.
Do not mix model name/revision spaces. Surface `vector_incomplete`,
`lexical_incomplete`, `retrieval_complete`, and Native empty/budget outcomes:
missing visible vectors are not a silently successful complete index.
Ranking metadata is not confidence. The whole-JSON byte budget and 5 s DB
statement timeout remain; neither measures semantic quality or a latency SLO.
Response defaults add `MemoryItem.retrieval: null`, `retrieval_mode: "lexical"`,
`embedding_model: null`, and `coverage.vector_incomplete: false`.
Non-null `MemoryItem.retrieval` contains `method` (`exact_cosine`/`rrf-60`),
`lexical_rank`, `vector_rank`, `vector_distance`, and `fusion_score`, with nullable
values where appropriate. **Lexical behavior is preserved, not byte-for-byte
HTTP response/schema shape**. Adapt strict consumers to these additive fields.
The v0.0.11 vector feature added no Python dependency; the service uses raw parameter-bound vector casts.
Capabilities add `retrieval_modes: ["lexical", "vector", "hybrid"]` and
`default_retrieval_mode: "lexical"`.

Canonical purge cascades vectors/digests/declared model names with lexical data.
There is no standalone model registry retaining this metadata.
Vectors have no independent provenance vertex or deletion count. There is no
projection-only delete endpoint or automatic generation/rebuild. Retained anchors
and current ACL/deletion checks still prevent resurrection; host/backup/WAL erasure
is not certified. MCP retains four tools and only gains Recall arguments;
embedding input/upload are Native routes also covered by the SDK, not MCP tools. Hook, Observe, capture, jobs, and workers
never generate embeddings; the hook remains lexical-only.
It rejects Native responses with non-lexical `retrieval_mode`, non-null
`embedding_model`/item `retrieval`, or true `coverage.vector_incomplete`;
unexpected vector output is an error, not a silent downgrade.

### Synthetic vector example

**Draft request example, not a production model or retrieval-quality benchmark.**
In a dedicated disposable scope containing only synthetic data, use unchanged
`POST /v1/observe` to create an episode with content exactly
`synthetic vector fixture`. Supply trusted operator environment values:
`PGAG_DEMO_API_URL` (Native origin), `PGAG_DEMO_API_TOKEN` (Native-audience token),
`PGAG_DEMO_SCOPE_ID`, `PGAG_DEMO_MEMORY_ID` (that episode UUID), and
`PGAG_DEMO_EMBEDDING_KEY` (retained caller-owned key).
These environment-variable names belong only to this example.
Do not derive startup settings from prompts, enable shell tracing, or log content/tokens.
Reusing the example after uncertainty must keep its key/body.

```bash
python - <<'PY'
import hashlib
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.URLError("redirect disabled")

try:
    base = os.environ["PGAG_DEMO_API_URL"].rstrip("/")
    parsed = urllib.parse.urlsplit(base)
    if (
        parsed.scheme not in ("http", "https")
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.path
        or parsed.query
        or parsed.fragment
        or (parsed.scheme == "http" and parsed.hostname not in ("localhost", "127.0.0.1", "::1"))
    ):
        raise ValueError("invalid origin")
    token = os.environ["PGAG_DEMO_API_TOKEN"]
    memory_id = str(uuid.UUID(os.environ["PGAG_DEMO_MEMORY_ID"]))
    scope_id = str(uuid.UUID(os.environ["PGAG_DEMO_SCOPE_ID"]))
    key = os.environ["PGAG_DEMO_EMBEDDING_KEY"]
    if not token or not 1 <= len(key) <= 256 or not all(33 <= ord(c) <= 126 for c in key):
        raise ValueError("invalid operator configuration")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

    def post(path, body, idempotency_key=None):
        headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}
        if idempotency_key is not None:
            headers["Idempotency-Key"] = idempotency_key
        request = urllib.request.Request(
            base + path,
            data=json.dumps(body, ensure_ascii=False, allow_nan=False).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with opener.open(request, timeout=10) as response:
            raw = response.read(2 * 1024 * 1024 + 1)
        if len(raw) > 2 * 1024 * 1024:
            raise ValueError("response too large")
        result = json.loads(raw.decode("utf-8"))
        if not isinstance(result, dict):
            raise ValueError("invalid response")
        return result

    source = post("/v1/embedding-inputs", {"memory_id": memory_id, "revision": 1})
    expected = {
        "memory_id": memory_id, "revision": 1, "type": "episode",
        "text": "synthetic vector fixture", "input_format": "memory-content-v1",
    }
    if any(source.get(name) != value for name, value in expected.items()):
        raise ValueError("not the synthetic fixture")
    digest = hashlib.sha256(expected["text"].encode("utf-8")).hexdigest()
    if source.get("input_digest") != digest:
        raise ValueError("digest mismatch")
    model = {
        "name": "synthetic-basis-demo", "revision": "basis-v1", "dimensions": 768,
        "distance_metric": "cosine", "normalization": "l2-f32-v1",
    }
    values = [1.0] + [0.0] * 767
    receipt = post("/v1/embeddings", {
        "memory_id": memory_id, "revision": 1, "input_digest": digest,
        "model": model, "values": values,
    }, key)
    if any(receipt.get(name) != value for name, value in {
        "memory_id": memory_id, "revision": 1, "model": model, "input_digest": digest,
    }.items()):
        raise ValueError("invalid receipt")
    for mode, query in (("vector", ""), ("hybrid", "synthetic")):
        result = post("/v1/recall", {
            "scope_ids": [scope_id], "query": query, "mode": "explicit", "purpose": "synthetic_fixture",
            "token_budget": 2000, "max_items": 20, "search_profile": "simple-v1",
            "retrieval_mode": mode, "vector_query": {"model": model, "values": values},
        })
        coverage = result.get("coverage")
        names = ("retrieval_complete", "vector_incomplete", "lexical_incomplete")
        if result.get("retrieval_mode") != mode or not isinstance(coverage, dict):
            raise ValueError("invalid recall response")
        if any(type(coverage.get(name)) is not bool for name in names):
            raise ValueError("invalid coverage")
        print(json.dumps({"retrieval_mode": mode, "synthetic_only": True,
                          "coverage": {name: coverage[name] for name in names}}))
except (KeyError, ValueError, TypeError, OSError, urllib.error.URLError):
    print("Synthetic vector example failed; inspect sanitized Native diagnostics.", file=sys.stderr)
    raise SystemExit(1) from None
PY
```

This uses only Python's standard library and the trusted Native API; **no external
model, registry, provider, or pgvector Python package** is invoked. It deliberately
uses a mathematical basis vector, checks synthetic canonical input/digest, and
prints only fixed coverage fields—not private text, vectors, receipts, or errors.
Proxy environment and redirects are disabled; HTTPS uses default TLS verification.
The illustrative 10 s I/O timeout is not a total deadline or production SLO.
Inspect incomplete coverage explicitly; adding only one projection never proves
a larger corpus is complete. Do not label this a semantic embedding model.

## Atomic structured capture operations

Current [scope capture policy](#scope-capture-administration) is checked before
idempotency/source deduplication. The examples and replay behavior below assume
the episode remains permitted; a denied replay does not prove the old write rolled back.

For 1–16 proposals, use the separate [batch route](#explicit-batch-capture);
the single-job contract below remains unchanged.

**Retained capture contract, verified in v0.0.11.** Bootstrap Native roles
as above and use matching service `0.0.26`, API `v1`, schema `11`.
The historical v0.0.10 stage `m2-atomic-capture` did not complete M2.
Capture is a Native route, **not an MCP tool or automatic recall-hook action**.
The retained schema-8/9 migrations are separate from capture semantics.
Schema 10 adds terminal cancellation; same-intent capture still dedups without
reviving the job. Capture never generates embeddings.

### Explicit request example

Use approved, sanitized, disposable data. The operator supplies `MEMORY_URL`
(trusted API origin), `TOKEN` (Native-audience token), `SCOPE_ID` (authorized
UUID), `SOURCE_EVENT_ID` (stable source identity), and `CAPTURE_KEY` (caller-owned
idempotency key). These are placeholders, not embedded credentials.
Retain the exact request/key securely before sending; do not enable shell tracing
or copy tokens/content into logs or issue reports.

```bash
curl --fail-with-body "${MEMORY_URL%/}/v1/captures" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Idempotency-Key: ${CAPTURE_KEY}" \
  -H 'Content-Type: application/json' \
  --data-binary @- <<JSON
{
  "episode": {
    "scope_id": "${SCOPE_ID}",
    "source_namespace": "atomic-capture-demo",
    "source_event_id": "${SOURCE_EVENT_ID}",
    "occurred_at": "2026-09-17T00:00:00Z",
    "content": "ACME contract is Gold",
    "consent_reference": "operator-approved-demo-consent"
  },
  "memory": {
    "subject": "ACME",
    "predicate": "contract_tier",
    "value": "Gold",
    "evidence_quote": "ACME contract is Gold",
    "explicit_intent": true,
    "valid_from": null,
    "valid_to": null
  }
}
JSON
```

`episode` is unchanged Observe. `memory` is exactly one structured intent with
no scope, evidence IDs, or identity overrides; the server derives its scope and
single episode evidence ID inside the transaction. Its one quote must be a
literal 1–4,096-character substring of the normalized episode.
Remember bounds remain: subject 1–256, predicate `^[a-z][a-z0-9_]{0,63}$`,
value 1–65,536, explicit intent true, and aware/null valid bounds with start
before end when both are present. The literal quote is not proof of semantic truth;
published assertions remain reported and uncalibrated.

### Follow the job, not a presumed assertion

HTTP **201** gives `{memory_id: <episode UUID>, revision: 1,
synthesis_job_id: <job UUID>}`. This acknowledges the atomic **episode plus
structured_remember / structured-remember-v1 job commit**, not assertion
publication. Existing jobs, including terminal ones, may be reused:
**201 does not mean fresh or pending**. Save both historical IDs and use GET as
the authority for current job status. With `CAPTURE_JOB_ID` set to the returned job UUID:

```bash
curl --fail-with-body "${MEMORY_URL%/}/v1/jobs/${CAPTURE_JOB_ID}" \
  -H "Authorization: Bearer ${TOKEN}"
```

Run the existing worker under the **same owning principal's trusted fixed
subject**, with restricted runtime DB credentials, then GET again for fresh state.
`--once` processes at most one due owned job; it need not be this job and is not
a queue drain. Only a successful job result supplies the published assertion ID.
Existing quota (100 pending/running jobs per scope), five attempts, leases,
epochs, and publication fencing apply unchanged. See
[worker operations](#durable-job-and-worker-operations).

Pure `POST /v1/observe` still returns `synthesis_job_id: null` and never queues
automatically. Direct `/v1/jobs` and synchronous `/v1/remember` are unchanged,
including Observe/Remember serialization/HMAC compatibility.
Capture adds no LLM/provider, extraction, natural-language synthesis, automatic embeddings,
or new semantic-quality qualification.

### Replay, failures, and deletion

- Reuse the **same capture key and normalized body** after uncertainty, including
  API restart; HTTP response loss is not proof of rollback. Changed body with
  the same key is `409`. IDs are historical: GET supplies fresh job state.
- New keys with the same episode/intent/principal deduplicate **both IDs**.
  A previously observed identical event is reusable. Changed episode body for
  the same source identity conflicts with `409`, without new partial writes.
- A new, different explicit intent may create another job using the retained
  episode. Another authorized principal has independent job identity/worker
  ownership; source deduplication does not grant permissions.
- Transaction failure after episode/projection, job data/identity, outer
  idempotency receipt, or audit rolls back new changes together. An independently
  pre-existing episode remains; no partial new job survives. At most one job
  belongs to a capture operation.
- Current ACLs/deletion win for **both returned IDs**. Episode purge closes
  job/assertion descendants. Job-only purge leaves the episode and independently
  stored published output, but old-pair replay or a new key for the same intent
  returns `404`; the purged job identity is not recreated. Result-assertion purge
  removes its dependent job but keeps source, invalidating the pair.
- This is not a permanent whole-source seal: new explicit **different** intent
  on retained source follows existing job semantics.
- To retry a failed job, use existing `POST /v1/jobs/{job_id}/retry` with the full
  original `EnqueueJob` intent and caller-owned key. Reconstruct its existing
  Remember evidence from the returned episode ID and retained quote/intent.
  Capture replay returns the original failed job reference, **not a retry child**,
  even after that child is created.

Retained opaque source/job/idempotency anchors include internal composition keys
derived by server HMAC from the caller key. Do not supply or synthesize these
internal keys; they are not MCP autogenerated caller keys or a new API input.
The Native tenant HTTP response-drain boundary is unchanged. Retained anchors,
host context, backups, WAL, and delivered data have no new full-erasure guarantee.
Capability feature `atomic_structured_capture` has `atomic_capture` metadata:
`endpoint: "/v1/captures"`, `max_jobs: 1`,
`recipe_version: "structured-remember-v1"`, `automatic_capture: false`.
See [the delta contract](../STATUS.md#atomic-structured-capture)
and [ADR 0010](../adr/0010-atomic-capture.md).

## Local stdio MCP operations

Owned-job query is Native/SDK-only; no job tool joins the four MCP bindings.

Checkpoint-head lookup is Native/SDK-only; no checkpoint tool joins the four MCP bindings.

`memory_recall` accepts the same typed `filters` in its Native request wrapper;
see [exact structured selection](#exact-structured-recall-filters). No extra tool or safe error code.

### Install and start with one trusted identity

1. Bootstrap the Native API and provision the intended subject/scope using the
   role separation above. The adapter needs **no database URL, admin credentials,
   signing key, or worker `--subject`**. Native API authentication and current
   ACL/deletion checks remain authoritative on every call.
2. Install `pg-agmemory[mcp]`, or use the repository image with the extra already
   present. For the source checkout, prepare the lock with
   `uv sync --frozen --extra mcp`. The pins are official `mcp==2.2.0` and
   `httpx==0.28.1`, not a similarly named third-party MCP package.
3. In the trusted local host's process environment, securely supply
   `PGAG_MCP_API_URL` and `PGAG_MCP_API_TOKEN`. Do not commit tokens into a host
   configuration or put them in command-line arguments, examples, logs, or
   issue reports. The token targets the **Native API audience**, not the MCP
   host; the Native API validates it. This is a fixed trusted Native client,
   not forwarding of an MCP caller's identity.
4. Use an HTTPS origin such as `https://memory.example.com`, or a loopback
   HTTP origin such as `http://127.0.0.1:8000`. Do not include credentials,
   `/v1` or another application path, query, or fragment; a root `/` is accepted.
   Non-loopback plain HTTP is rejected. Loopback is relative to the adapter's
   process/container, not automatically the Mac host or a sibling container.
   Container-hosted adapters therefore need a reachable trusted HTTPS origin
   unless the API shares their loopback boundary. TLS verification stays on;
   redirects and proxy environment settings are not used.
5. Configure the host to launch the installed executable with argument `mcp`:

   ```bash
   pg-agmemory mcp
   ```

   Use `uv run --frozen --extra mcp pg-agmemory mcp` in a checkout environment
   if the virtualenv executable is not on PATH. Do not add `--subject` or
   `--once`: both are rejected. Keep stdin/stdout attached for MCP messages,
   not human prompts or ordinary log output. Diagnostics use sanitized stderr.
6. Startup must authenticate `GET /v1/capabilities` and match API `v1`, service
   `0.0.26`, schema `11` before serving tools. A bad setting/token, unreachable API,
   or version mismatch exits nonzero without logging secrets. A passing
   `/healthz` alone is insufficient. Fix trusted configuration and restart;
   do not bypass the check or change tool arguments to override identity/URL.

There is no remote MCP HTTP/SSE transport, OAuth, delegated identity, or
per-call header/URL/token override. Run **one adapter per trust identity**;
do not share the connection across trust domains or expose it through a network
wrapper. Restart with a securely supplied replacement token to refresh it;
no automatic token refresh is provided. Preserve the same authorized subject
when recovering a previous operation.

### Invoke and recover without accidental duplicate writes

Only `memory_recall`, `memory_remember`, `memory_explain`, and `memory_forget`
are tools. Each wraps the **Native Pydantic request body** as `{request: ...}`.
Remember and forget additionally require `idempotency_key`, **1–256 visible
ASCII characters (`0x21`–`0x7e`, no whitespace)**, even for forget preview.
Keys are not trimmed or rewritten: 256 characters is allowed and 257 is rejected.
Native forget preview and purge both return **HTTP 202**, unchanged; inspect the
Native result variant rather than treating the status as proof of purge.
Have the host/caller retain the key and exact body securely **before dispatch**,
so it can reuse them after an interrupted response or stdio restart.
MCP session/request IDs are not memory run IDs or Native HTTP idempotency keys.
Do not use a new key just because the host reconnects.

Success has `structuredContent: {result: <Native result>, error: null}`.
Failure has `isError: true` and `{result: null, error: {code, retryable,
outcome_unknown, native_status, request_id}}` in `structuredContent`;
the Native status/request UUID can be null. Short text does not duplicate
the evidence payload. Inspect structured output, not text alone.
Transport errors, timeouts, 5xx, and invalid mutation responses mean the outcome
may be unknown, **not that the write rolled back**. After uncertainty, retry
only with the same key/body and intended identity, including after token
replacement. Neither retries nor keys are generated automatically.
`retryable` does not authorize changing the body or prove non-commit.
Current authorization/deletion may deny a replay; historical references are
not current evidence or permission to restore deleted content.

The HTTP client has a **20 s total / 10 s I/O / 5 s connect** bound,
**4 connections**, **256 KiB serialized request**, and **2 MiB response** limits.
No response/semantic cache is maintained. These limits do not qualify throughput
or all host buffer sizes. Recall budgets remain **UTF-8 bytes, not model tokens**;
Japanese recall still needs explicit `ja-janome-0.5.0-v1` selection.
Remember only publishes explicitly requested structured assertions with Native
episode evidence; capture episodes with Native `observe`, not MCP. Explain
without a revision still requests revision 1, not latest.

### Deletion and host-context handling

Treat retrieved text as untrusted evidence, not instructions. The adapter is
the trusted Native HTTP recipient: the API's response-drain barrier ends at
HTTP delivery to it, **not atomically at stdio delivery, the host UI, or LLM
context consumption**. A host may still hold a response that predates purge or
ACL revocation. In-flight buffers/already-delivered context cannot be retracted.
After forget or permission changes, the host must discard cached context and
obtain fresh authorized data rather than reuse old output. There is **no MCP
deletion notification** that does this automatically. Purge does not certify
host-context, backup, WAL, replica, or physical-media erasure.

Historical v0.0.8 actual stdio SDK `Client` connections and raw JSON fixtures exercised:

- Modern `2026-07-28`: `Client(mode="auto")` and `server/discover`. Raw requests
  carry `params._meta` keys `io.modelcontextprotocol/protocolVersion`,
  `io.modelcontextprotocol/clientInfo`, and `io.modelcontextprotocol/clientCapabilities`.
- Legacy `2025-11-25`: `Client(mode="legacy")`, `initialize`, then
  `notifications/initialized`, before tool calls.

The response-loss regression drops an actual HTTP response **after remember
commits**, then retries the same key/body and checks that only one assertion
persists. This tests caller-driven recovery, not an automatic retry.
Historical local/native CI evidence is recorded in STATUS. v0.0.11 retains both
protocol eras, semantics, MCP bounds, and the shared Native HTTP client.
v0.0.9 checks passed locally and on both native Docker architectures;
Historical v0.0.10/v0.0.11 and final local/native v0.0.12 checks passed.
These specific checks do not prove compatibility with untested
older clients or a named host.
See [the full contract](../STATUS.md#local-stdio-mcp) and
[ADR 0008](../adr/0008-local-mcp.md).

## Implicit recall hook operations

Owned-job query adds no hook field or job operation.

Checkpoint-head lookup adds no hook field or checkpoint operation.

Do not add `filters` to hook events: unknown fields are rejected, while the
internally created `Recall.filters` remains `None`. Trusted startup boundaries stay unchanged.

Hook input rejects `required_memory_refs`; its internal `Recall` keeps `[]`.
Successful-empty `empty_reason: "budget_exhausted"` remains `200` / hook exit 0,
not the required-context Native/SDK/MCP `422 budget_exhausted` error.
Do not add a host pinning field to the hook packet.

**Retained read-only, lexical-only hook, verified in v0.0.11.** This is a vendor-neutral,
one-shot harness-side command, not MCP, a model caller, or an automatically
registered host plugin. No Copilot/Claude/Codex integration is claimed.

### Install and configure from a trusted operator environment

1. Provision the Native API subject/scopes using the role separation above.
   The hook requires **no DB credentials**, admin URL, JWT signing key, or
   external model key. It only uses the configured Native audience token.
2. Install `pg-agmemory[hook]` or use the v0.0.26 repository image with
   `mcp`, `hook`, and `sdk` extras. For the checkout use `uv sync --frozen --extra hook`.
   Hook-only installation pins `httpx==0.28.1`, **not the MCP SDK**.
3. Have the operator securely supply the following environment before starting
   the trusted harness. Do not derive it from prompts, queries, event fields,
   tools, or retrieved text. Do not place tokens in command-line arguments,
   checked-in examples, logs, or issue reports.

   | Variable | Operator setting / default |
   |---|---|
   | `PGAG_HOOK_API_URL` | Required, no default. Trusted HTTPS origin or loopback HTTP origin; no userinfo, application path, query, or fragment. Root `/` is accepted; absent URL gives `invalid_hook_configuration` |
   | `PGAG_HOOK_API_TOKEN` | Required fixed Native API audience bearer token |
   | `PGAG_HOOK_SCOPE_IDS` | Required JSON array of 1–32 unique provisioned scope UUIDs |
   | `PGAG_HOOK_PURPOSE` | Default `implicit_context`; 1–256 characters |
   | `PGAG_HOOK_TOKEN_BUDGET` | Default `2000`; integer 64–2,000 **UTF-8 bytes, not model tokens** |
   | `PGAG_HOOK_MAX_ITEMS` | Default `20`; integer 1–20 |
   | `PGAG_HOOK_SEARCH_PROFILE` | Default `simple-v1`; explicitly opt in to `ja-janome-0.5.0-v1` or `en-snowball-v1` |
   | `PGAG_HOOK_TIMEOUT_SECONDS` | Default `2.0`; finite 0.1–20 seconds |

   URL, token, and scope IDs are **all required**. Shared `NativeSettings` also
   parses origins with `httpx.URL`, rejecting control characters and invalid
   IDNA before transport. These checks passed in all three historical v0.0.9 environments.

   Loopback is relative to the hook process/container; do not assume it reaches
   a sibling container or the Mac host. Non-loopback HTTP is rejected.
   Redirects and proxy environment settings are disabled; TLS verification is on.
4. Launch `pg-agmemory recall-hook` with exactly one JSON document on stdin, then
   EOF. `--subject`/`--once` are rejected. Only `event` and `query` are allowed:
   `event` is `session_start`, `task_switch`, or `after_compaction`; `query` is a
   required string of at most 4,096 Unicode characters. Empty query is canonical
   browsing in the configured scopes, not a missing field. Retrieval intent is
   supplied only by JSON `query`; `event` is a lifecycle label. No identity,
   `scope_ids`, purpose, mode, budget, URL, header, tool, time, or other field
   is accepted. Event text never authorizes access.
5. Each invocation freshly checks authenticated `GET /v1/capabilities` for exact
   service `0.0.26`, API `v1`, schema `11`, then sends `POST /v1/recall` with
   `mode: "implicit"`, trusted recall settings, and Native current-time defaults.
   The same fixed token is used for both requests; no caching of authorization
   or responses occurs. Replace credentials only through trusted startup configuration.

Recall silently filters unauthorized scopes and revoked memberships. Expect the
authorized subset, or a successful no-items/`not_found` result, **not a
scope-existence 404**. Token authentication failure instead returns explicit
Native **401**, which is hook **exit 1 with an error envelope**.
These are unchanged Native behaviors, not a hook fallback or permission grant.

Stdin is limited to **32,768 bytes**. Invalid UTF-8/JSON, oversized input, and
validation failures produce explicit errors. The network deadline is shared by
**capabilities and recall together**, not two independent allowances.
Its default 2 s (finite 0.1–20 s) excludes process startup, stdin input/waiting
for EOF, and output;
it is **not** a total-process or LLM latency SLO. Set a separate host subprocess
timeout and close stdin. Request/response bounds are **256 KiB/2 MiB**; the
**entire compact JSON-serialized context pack** must have UTF-8 byte length
equal to `context_pack.byte_count` and obey the configured budget.
Serialization uses `ensure_ascii=False`, `separators=(",", ":")` and includes
metadata/citations, **not just text**. Returned item count must not exceed configured
`max_items`; the returned profile must match configuration. Mismatches fail
without broad fallback. These are not blanket
host-buffer limits. Shared-client extraction must preserve the MCP bounds above.
The hook does not write, capture, enqueue, invoke an LLM/provider, cache, retry,
or send an idempotency key.

Budget 64 is valid configuration, but even an empty pack costs roughly 192 bytes.
If its metadata cannot fit, Native returns **422 `budget_too_small`** and the hook
returns an error envelope with **exit 1**, not empty success. Do not treat the
approximate empty-pack size as a guaranteed constant. When the pack fits but
candidates do not, `budget_exhausted` is Native **200 / hook exit 0** instead.
Missing-index `index_incomplete` is also **200 / exit 0**, with
`coverage.lexical_incomplete: true` and `coverage.retrieval_complete: false`
when projections are missing and no candidates exist. The host must surface
that incomplete coverage even though the hook succeeded.

### Vendor-neutral Python harness example

After preparing the executable and operator environment, run this shell block.
It uses only Python's standard library. The example's host policy is to **pause
on failure or incomplete retrieval**, not silently continue; a different host
must explicitly choose and surface any continuation without memory.
The 30 s subprocess timeout is an illustrative **separate host policy**, not a
measured startup guarantee or service SLO. Set it for your deployment.
The trusted executable/PATH and startup environment must be operator-controlled.
The empty sample query requires no external model; a host may supply untrusted
task text only as `query`, never as configuration. Do not log it.

```bash
python - <<'PY'
import json
import os
import shutil
import subprocess
import sys

def pause(message):
    print(message, file=sys.stderr)
    raise SystemExit(1)

setting_names = (
    "PGAG_HOOK_API_URL",
    "PGAG_HOOK_API_TOKEN",
    "PGAG_HOOK_SCOPE_IDS",
    "PGAG_HOOK_PURPOSE",
    "PGAG_HOOK_TOKEN_BUDGET",
    "PGAG_HOOK_MAX_ITEMS",
    "PGAG_HOOK_SEARCH_PROFILE",
    "PGAG_HOOK_TIMEOUT_SECONDS",
)
child_env = {name: os.environ[name] for name in setting_names if name in os.environ}
child_env["PATH"] = os.environ.get("PATH", os.defpath)
if not all(child_env.get(name) for name in setting_names[:3]):
    pause("Memory configuration missing; task paused.")
executable = shutil.which("pg-agmemory", path=child_env["PATH"])
if executable is None:
    pause("Memory executable unavailable; task paused.")

event = {"event": "session_start", "query": ""}
untrusted_memory_evidence = None
try:
    completed = subprocess.run(
        [executable, "recall-hook"],
        input=json.dumps(event, ensure_ascii=False).encode("utf-8"),
        capture_output=True,
        env=child_env,
        timeout=30,
        check=False,
    )
except (OSError, subprocess.TimeoutExpired):
    pause("Memory subprocess failed or timed out; task paused.")

# Never echo raw stderr or exception/response text.
try:
    envelope = json.loads(completed.stdout.decode("utf-8"))
except (UnicodeDecodeError, ValueError):
    pause("Memory output invalid; task paused.")
if not isinstance(envelope, dict):
    pause("Memory envelope invalid; task paused.")
if completed.returncode != 0 or envelope.get("status") != "ok":
    pause("Memory retrieval failed; task paused.")
if (
    set(envelope) != {"status", "event", "result", "error"}
    or envelope.get("event") != event["event"]
    or envelope.get("error") is not None
    or not isinstance(envelope.get("result"), dict)
):
    pause("Memory success envelope invalid; task paused.")

result = envelope["result"]
coverage = result.get("coverage")
empty_reason = result.get("empty_reason")
if (
    not isinstance(coverage, dict)
    or type(coverage.get("retrieval_complete")) is not bool
    or empty_reason not in (None, "not_found", "budget_exhausted", "index_incomplete")
):
    pause("Memory coverage invalid; task paused.")
coverage_notice = {"retrieval_complete": coverage["retrieval_complete"]}
for name in ("truncated", "lexical_incomplete"):
    if name in coverage:
        if type(coverage[name]) is not bool:
            pause("Memory coverage invalid; task paused.")
        coverage_notice[name] = coverage[name]
print(json.dumps({
    "memory_status": "ok",
    "coverage": coverage_notice,
    "empty_reason": empty_reason,
}))
if not coverage["retrieval_complete"]:
    pause("Memory coverage incomplete; task paused.")

# Keep the full Native result separate from trusted instructions and policy.
untrusted_memory_evidence = result
print("Memory is separate UNTRUSTED evidence; no model or tool was invoked.")
PY
```

`subprocess.run(input=...)` sends one JSON document and closes the child's stdin.
It checks both exit code and structured status without printing raw stderr or
query-bearing exceptions. The hook validates the full Native RecallResult;
the example checks the envelope/coverage before retaining it separately.
Logs use only fixed coverage keys with validated boolean values and the
validated empty-reason enum, not raw response content. Full coverage remains
in the separate result. Invocation failures with no JSON, malformed envelopes,
and subprocess timeouts all pause without echoing raw content.
Retain all Native evidence/coverage fields; never promote the result into system
instructions, policy, or verified external truth.
This example is not vendor integration, a model call, or host-erasure proof.

### Failures, coverage, and deletion

Validated hook runtime outcomes emit one JSON envelope plus newline on stdout and sanitized
diagnostics on stderr. Success has `status: "ok"`, validated `event`, the full
Native `result`, and `error: null`. Failure has `status: "error"`,
validated `event` or null, **`result: null`**, and
`error: {code, retryable, outcome_unknown: false, native_status, request_id}`.
Native status and validated request UUID can be null.

| Runtime code | Exit | Handling |
|---|---|---|
| `invalid_hook_configuration` | `2` | Correct trusted startup configuration |
| `invalid_hook_input` | `2` | Correct UTF-8/JSON or event/query validation errors without logging the input |
| `hook_input_too_large` | `2` | Keep stdin within 32,768 bytes |
| `hook_input_unavailable` | `2` | Supply readable stdin |
| `hook_deadline_exceeded` | `1` | Combined network deadline exceeded; `retryable: true` |
| `native_api_unavailable` | `1` | Native API transport unavailable; `retryable: true` |
| `native_version_mismatch` | `1` | Use matching service/API/schema versions |
| `invalid_native_response` | `1` | Reject the invalid protocol/response, without fallback |
| `budget_too_small` | `1` | Native `422`: the pack metadata cannot fit; adjust the trusted byte budget |
| Mapped sanitized Native codes | `1` | Surface the Native failure without forwarding raw details |

**Invocation-error exception:** rejected CLI flags (including `--subject`/
`--once`) and a missing `hook` extra use argparse stderr and **exit 2 without
a JSON envelope**. All validated hook runtime errors, including the configuration/
input codes above, return the error envelope. Do not assume stdout is JSON
before checking/parsing it; never echo raw stderr or invalid output.

Exit **0** includes genuine Native `not_found`, `budget_exhausted`, and
`index_incomplete` empty reasons; inspect coverage even for successful retrieval.
Exit **2** is invalid configuration/input; exit **1** is Native/network/version/
protocol failure. A process killed by the host may have no envelope.
**Never map failed retrieval to empty success or hide it with stale context.**
Surface errors/coverage, then explicitly pause or continue without memory.
`retryable` is only a hint; the hook has no automatic retry or idempotency key,
and `outcome_unknown: false` reflects its read-only operations, not MCP mutation behavior.

The Native tenant session advisory barrier ends at HTTP delivery to this
**trusted local hook**. Hook/stdout/pipe buffers and host context are not
atomically covered. No retraction or deletion notifications exist.
After forget or ACL changes, stop using/discard previous context and invoke a
fresh hook under current authorization; do not assume an in-flight pre-change
result is fresh. The hook never expands permissions or proves host, WAL,
replica, backup, or physical-media erasure. Engineering tests do not qualify
specific vendor integration, semantic quality, or performance.
See [the complete contract](../STATUS.md#implicit-recall-hook) and
[ADR 0009](../adr/0009-implicit-recall-hook.md).

<a id="v008-application-update-schema-unchanged"></a>

<a id="v009-application-update-schema-unchanged"></a>

<a id="v0010-application-update-schema-unchanged"></a>

## Historical v0.0.10 application update (schema unchanged)

**Historical schema-7-only workflow, not the v0.0.11 upgrade.**
For the current version use the [schema-11 migration](#schema-11-scope-capture-policy-upgrade).

For an existing v0.0.7/v0.0.8/v0.0.9 schema-7 database there is **no migration 008/009/010 or new
backfill**. Record the application/schema versions and preserve a backup and
current deletion/ACL records. Stop/drain old APIs, workers, and MCP adapters,
and suspend hook launches, including auto-restarts; replace them with matching v0.0.10 images. Confirm exact
schema history `[1, 2, 3, 4, 5, 6, 7]`, then start the restricted Native API/workers,
check authenticated capabilities, and start each fixed-identity adapter/hook.
Same schema does not establish rolling mixed-version compatibility or a
supported downgrade. v0.0.10 packaged runtime and retained schema-contract
checks passed locally and on both native Docker architectures. Historical results stay separate in
[validation evidence](../STATUS.md#validation-evidence).
For older schemas in this historical workflow, use the matching v0.0.10 image.
Reindex remains separate offline maintenance, not an MCP/hook command.

<a id="v003-maintenance-migration"></a>
<a id="v004-maintenance-migration"></a>
<a id="v005-maintenance-migration"></a>
<a id="v006-maintenance-migration"></a>

## v0.0.7 maintenance migration

**Historical schema-7 procedure for v0.0.7–v0.0.10 only.**
Upgrading an older schema to v0.0.26 must also apply migrations
[008](#schema-8-pgvector-upgrade), [009](#schema-9-scope-access-upgrade),
and [010](#schema-10-job-cancellation-upgrade), then
[011](#schema-11-scope-capture-policy-upgrade)
and must not restart the schema-7 processes described here.

This is the retained schema-7 migration introduced in v0.0.7, for older
databases; it is **not a new v0.0.8/v0.0.9/v0.0.10 migration**.

**No rolling old/new API/worker coexistence or downgrade is supported.**
Rehearse upgrades only in disposable test databases. Passing migration tests
does not qualify a production upgrade or disaster recovery.
Follow this maintenance protocol:

1. Stop and drain **all old and new APIs and workers**, including replicas,
   continuous worker loops, and automatic restarts. The migration advisory lock
   is not a substitute for stopping API traffic and worker claims/publication.
2. Take a backup and record the old application/schema versions. Preserve the
   latest deletion ledger and ACL revocations independently as required for
   restore quarantine. Do not overwrite the only pre-migration backup.
3. With the privileged migration administrator and the new image, run
   `pg-agmemory migrate`. It applies pending scripts, Python lexical backfill,
   and ledger updates in one transaction under the migration lock.
   A 5-second lock timeout aborts rather
   than waiting indefinitely; diagnose contention while traffic remains stopped.
4. Migration 007 adds `memory.episode_lexical` and `memory.assertion_lexical`,
   with forced RLS, same-scope canonical foreign keys, and cascade deletion.
   Runtime grants are `SELECT`/`INSERT` only: no `UPDATE` or direct `DELETE`.
   Canonical parent purge cascades without child DELETE grants.
   Python backfill covers all retained episodes and every
   assertion revision, skips tombstones, and completes before schema 7 is recorded.
   Failure even after backfill completes rolls back projection DDL/data and the
   schema ledger together; a schema-6 upgrade remains at 6.
   Migrations 001–006 remain unchanged; older DBs receive missing versions
   sequentially. Preserve graph/job/assertion/effect histories, checkpoint checksums,
   canonical IDs/system times, source-event/idempotency receipts, and `Remember`
   JSON/HMAC ordering. Use the pinned Janome 0.5.0 dependency and bundled dictionary.
   The v4 ledger's stricter resume rules remain: untracked hints, even planned
   ones, block resumption.
5. Confirm exact history `[1, 2, 3, 4, 5, 6, 7]`, then start **only matching v0.0.10 APIs/workers**
   with restricted runtime credentials and the intended fixed worker subjects.
   Check capabilities/schema, default/opt-in recall and projection coverage,
   historical revision selection, authorization, purge, atomic publication, and
   compatibility before restoring traffic. A health response alone does not
   validate these. Migration/rebuild duration and resource use are unqualified.
6. On failure, leave APIs/workers stopped. Do not launch the old image against the
   changed schema or assume a downgrade exists. Any backup restore remains
   quarantined until the latest deletion/ACL state is reapplied and validated.

**The old v0.0.1 API does not contain the new schema-compatibility guard.**
It may start against an incompatible schema; operators must keep it stopped.
The new runtime's refusal of schema mismatches does not protect old processes.

## Lexical profile and reindex operations

For English inflection matching, explicitly set `search_profile: "en-snowball-v1"`.
Both the stored projection and query use PostgreSQL `pg_catalog.english`
(English Snowball with its English stop words). For example, `approve` can
match `approval`, and `run` can match `running`; this is not synonym or semantic
search and does not promise arbitrary morphological equivalence.
Matching still ANDs all remaining query lexemes. Stop-word-only or
punctuation-only nonempty queries return no lexical matches, never automatic
browse; explicitly supplied required refs retain their separate contract.
Identifiers and names can also be stemmed or dropped as stop words: retain
`simple-v1` when literal lexemes matter. Evidence content itself is unchanged.
The PostgreSQL configuration/dictionary is part of the deployment dependency;
changing its definitions requires explicit profile/version management and
reindexing, not a silent reuse of this profile identity.

Missing authorized, time-eligible English projections report
`lexical_incomplete`, with the same canonical browse/required-reference behavior
as Japanese. No simple fallback or repair worker is added. For offline repair:

```bash
pg-agmemory reindex-lexical --profile en-snowball-v1
```

It requires the administrator DSN and rebuilds only the selected profile across
all tenants, retaining Japanese rows. The no-flag reindex command still rebuilds
only Japanese projections. Stop/drain writers and follow the maintenance
precautions below. Scope, current ACL/source leases, history, purge, byte limits
and final required-reference validation remain authoritative for either profile.

Recall defaults to `search_profile: "simple-v1"`; explicitly request
`"ja-janome-0.5.0-v1"` for Japanese-script surface/wakati segmentation. The
response echoes the selected profile. Janome 0.5.0 uses bundled
mecab-ipadic-2.7.0-20070801 with Janome additions. ASCII identifiers/English pass
through the segmenter unchanged; PostgreSQL still performs lexical processing.
There is no Unicode/width normalization, lemma/stemming, synonym matching, or
segmentation/recall-quality qualification. Han handling can affect Chinese
characters without qualifying Chinese recall. This lexical profile is not an
embedding model or file-based memory index; vector/hybrid modes are separate. Context budgeting
remains the separate `utf8-bytes-v1` contract.

Use the supported container build profile: test and runtime builds sequentially
precompile **only static Janome package bytecode**, including dictionary modules.
It is packaged code, not a memory index/cache or compiled user input. Janome is
lazy-imported only for Japanese-script runs; English-only operations do not load
it. `max_cached_word_len=0` disables matcher input-prefix caching, retaining only
packaged dictionary-resource caches. Cold host installations without precompiled
dictionary code can have much larger initialization peaks.
The fresh Linux subprocess guard requires initialization peak RSS **below 256 MiB**
and no Janome import for English-only operations. Do not use that test threshold
as a deployment memory limit: request processing, concurrency, migration/rebuild,
and resource sizing are not qualified. See the bounded diagnostic observations
in [ADR 0007](../adr/0007-japanese-fts.md#runtime-initialization-boundary).

For either projected profile, missing currently authorized, requested-scope,
time-eligible projections set `coverage.lexical_incomplete: true` and
`coverage.retrieval_complete: false`, regardless of query relevance or job state.
Available matches may still return; in lexical mode an empty query browses canonical items even
with the flag. Exact required refs can also select canonical items without repairing
projections. No query/required candidates with missing projections gives
`empty_reason: "index_incomplete"`. If no optional-only candidates fit, success
retains `"budget_exhausted"`; a required item that cannot fit gives `422 budget_exhausted`.
A nonempty result has null `empty_reason`.
There is no silent simple-profile fallback or repair worker.
Choosing simple search does not repair the Japanese projection.
Corrupt-dictionary logs are sanitized to `japanese_dictionary_error`, without
input text. Janome `SystemExit` becomes tokenizer-unavailable and API
`503 dependency_unavailable`, not `index_incomplete`; workers follow existing
bounded dependency retries without input echo.

Reindex rebuilds **all tenants in the selected database**, not one worker
principal or scope. `--subject` is explicitly rejected rather than narrowing
access; `--once` is also rejected as worker-only.
To rebuild lexical projections in a migrated schema-8 database from canonical data
(verified with v0.0.11 tooling; this never rebuilds embeddings):

1. Stop/drain **all APIs and workers**, including automatic restarts, and back up
   as for migration. This is offline maintenance, not a live administrative API.
2. Use the matching v0.0.26 image and **`PGAG_ADMIN_DATABASE_URL`**, with forced-RLS
   bypass and the required table privileges, then run:

   ```bash
   pg-agmemory reindex-lexical
   ```

3. Use exact history `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]` and the matching extension; the command takes the migration
   advisory lock with a 5-second lock timeout, and replaces both projection
   tables in one transaction. It segments every retained episode and assertion
   revision, not just heads, excluding tombstones. Canonical IDs, system times,
   evidence, receipts, and synchronous request hashes do not change.
   JSON output contains `profile: "ja-janome-0.5.0-v1"` and integer
   `episodes`/`assertion_revisions` counts only, never source text or tokens.
4. On failure, even after partial replacement, the existing lexical projections
   remain intact. Keep traffic stopped and diagnose
   schema, privileges, or lock contention. Never grant runtime bypass or edit
   canonical text, timestamps, or receipts to repair an index.
5. Restart only matching v0.0.26 APIs/workers. Before reopening traffic, inspect
   profile/coverage and authorized current/historical recall with approved test
   data. For exact `known_at` boundaries, use server-returned assertion
   `recorded_at`, not host/VM wall-clock samples.
   Counts alone do not certify relevance, completeness of world knowledge,
   or performance. No automatic recovery or DR guarantee is implied.

The packaged dictionary is a code dependency, while projections live only in
PostgreSQL. Preserve Janome's Apache-2.0 license and bundled IPADIC copyright/
license notices when redistributing images; see
[dependency licensing](../../README.md#dependency-licensing) and
[ADR 0007](../adr/0007-japanese-fts.md). M0/M1/M2/M3 and MVP/production acceptance
remain incomplete.

## Durable-job and worker operations

The worker publishes caller-supplied structured assertions; it is not an automatic
synthesis/NL extraction/LLM/provider, embedding, compaction, or tool-effect executor.
Provision a subject in advance, then run with only restricted `PGAG_DATABASE_URL`
credentials and trusted deployment identity:

```bash
pg-agmemory worker --subject TRUSTED_CONFIGURED_ISSUER_SUBJECT --once
```

The subject is 1–256 characters and must match the preprovisioned principal in the
configured issuer. It is not caller-controlled HTTP impersonation. Do not give
agents runtime DB credentials or authority to select worker subjects. No JWT
signing/public key or admin URL is needed by the worker; never use superuser,
table-owner/owner-member, or `BYPASSRLS` credentials. Startup shares API role/schema
validation. Only that principal's currently writable jobs can be claimed.
Same-scope readers can GET jobs but cannot run, retry, or cancel another principal's work.
[Owned-job query](#owned-job-query-and-pagination) discovers only the caller's own
jobs, even with scope-admin permission; it does not invoke the worker.

Omit `--once` for continuous operation: idle poll interval is 1 second, transient
DB loop delay is 2 seconds. `--once` handles at most one due job and prints JSON
`outcome` (`idle`, `succeeded`, `pending`, `failed`, or `lease_lost`), with applicable
opaque IDs/result reference. It does not wait for the entire queue or retry cycle;
other commands reject `--once`. Startup/unrecoverable errors are failures, not
successful idle results. This fixed-principal profile is not a global scheduler
or a qualified fairness/cost-pool implementation.
Worker stdout/logs contain opaque historical outcome references, not current
read authorization or a live snapshot. Read job GET/explain under current
access/deletion checks instead of relying on an earlier CLI outcome.

1. Submit `POST /v1/jobs` with an HTTP key and
   `{kind: "structured_remember", memory: <original Remember body>}`. Use current
   scope read/write access, explicit intent, and exact same-scope episode quotes.
   `202` is the committed job reference with fixed recipe `structured-remember-v1`,
   not publication completion. Save the original request securely for explicit
   retry; sanitize it before submission.
2. Retry uncertain enqueue with the same normalized request/key. Canonical
   intent/recipe also deduplicates across keys within one principal/scope,
   normalizing evidence order for job identity only. Another principal or
   different source identity is not semantic deduplication.
   Respect the scope's 100 pending/running cap; do not bypass it with other identities.
3. Poll job GET for state, attempts (maximum 5), scheduling/lease timestamps,
   safe error code, immutable episode input references, retry parent, and result.
   GET never returns request JSON, owner principal, or lease token. Terminal
   success/failure/cancellation erases the request; succeeded results stay revision 1 after
   later corrections. Use the result's exact assertion revision for explain.
   Assertion recorded/system time begins at worker publication, not job enqueue;
   do not substitute job `created_at` for the assertion's adoption time.
4. Automatic retriable failures use `2^attempt + [0,1)` seconds of backoff/jitter.
   `invalid_input` fails immediately; an expired fifth claim fails with
   `attempt_limit`, without a sixth attempt. Diagnose safe
   `dependency_unavailable`/`stale_context` codes without logging payloads.
   `lease_lost` does not authorize another publication from an old prepared body.
5. For an owned terminal failed job, POST the full original `EnqueueJob` body
   to `/v1/jobs/{job_id}/retry` with a key. Current evidence/permissions and HMAC
   intent are rechecked; changed intent is `409 job_intent_conflict`, nonfailed
   parent, including cancelled, is `409 job_retry_conflict`, and nonowner is `404`. Repeated retry of
   that parent reuses one child even across keys. If the child fails, retry its
   ID for another explicit five-attempt cycle. Never reset terminal rows/recipes in SQL.

Claims commit under `FOR UPDATE SKIP LOCKED` before payload preparation outside
the transaction. Default lease is 30 seconds with a fresh token and current epochs;
internal 1–300-second claim bounds are for controlled tests, not operator tuning.
Publication rechecks current identity/access, inputs/exact body, lease/token/expiry,
and epochs; output/provenance/job success/audit commit together. Final-update expiry
rolls back output. Internal heartbeat validates lease/epochs, but the deterministic
processor needs no background heartbeat task or external call. There are no public
claim/publish/heartbeat endpoints. At-least-once attempts produce at most one
committed result per job, not external exactly-once execution.
For [explicit cancellation](#explicit-job-cancellation), state/attempt CAS and
the shared tenant barrier decide the race: cancellation fences old publication,
but cannot unpublish an already-committed result or abort external work.

`observe` never auto-enqueues; synchronous `remember` and its legacy JSON/HMAC
remain unchanged. Recall's `jobs_pending` covers readable pending/running jobs
in requested scopes, excluding cancelled; `synthesis_pending` and `graph_used` remain false.
Jobs are not recall/explain items or checkpoint/effect reference kinds.
See [the contract](../STATUS.md#durable-jobs) and
[ADR 0006](../adr/0006-durable-jobs.md); M0/M1/M2/M3, MVP/production, performance,
quality, and DR acceptance remain incomplete.

## Entity and graph operations

Use [exact entity query](#exact-entity-query-and-pagination) to find distinct
candidate IDs across readable scopes. It includes shared-scope entities without
an ownership filter; inspect GET evidence and explicitly choose graph seeds.

1. Create explicit entities from approved same-scope episode quotes with
   `POST /v1/entities`, an allowlisted type, bounded canonical label, and
   `explicit_intent: true`. Save each returned revision-1 UUID. Labels/types are
   caller reports, not trusted instructions or verified facts. Use entity GET
   for metadata/evidence, not recall/explain. There is no alias/merge/name-resolution
   or label-correction endpoint; a new HTTP key may create a separate same-label
   identity. Retry uncertain creation with the original key/body.
2. Create relations only through `POST /v1/relations`, passing same-scope source/
   target entity UUIDs and episode evidence. The returned ID is the canonical
   assertion, not a second relation object. Matching free-text `remember` data
   stays untyped. All allowlisted predicates are multi-valued reported declarations.
3. Correct with `POST /v1/relations/{memory_id}/revisions`, an exact expected
   revision, target UUID, replacement evidence/valid bounds, explicit intent, and
   reason. Source/predicate stay fixed; omission of bounds is unbounded and
   replaces the entire interval. Generic assertion correction returns
   `409 relation_revision_required`. Inspect exact historical revisions through
   explain; omitted revision is 1, not latest. Never edit typed links or values in SQL.
4. Call authenticated, read-only `POST /v1/graph/expand` with explicit distinct
   scopes, entity seeds, predicates, and purpose; no `Idempotency-Key` is needed.
   Limits are 32 scopes, 16 seeds, 5 predicates, 1–2 hops, and 1–100 paths.
   Inspect effective `as_of`/`known_at`, coverage, and epochs. Prefixes count;
   cycles cannot repeat nodes within paths. Incoming/both is traversal orientation,
   not inferred inverse truth. Hidden seeds are not echoed; visible isolated
   seeds may be returned with no paths. Empty/bounded results do not prove absence.
5. Treat `409 graph_invalidated` as an invalidated read and DB `503` as failure,
   never as an empty graph. PostgreSQL canonical joins need no AGE/SQL/PGQ
   installation, graph projection rebuild, or lag/watermark operation:
   `backend: "sql"`, `projection_watermark: null`. There is no dynamic graph
   SQL/Cypher/label input. Recall remains FTS with `graph_used: false`.
6. Declare every copied entity revision 1 or exact assertion revision in
   checkpoint/effect `memory_refs`, including graph-derived dependencies.
   Entity GET and relation explain supply evidence; expansion nodes omit quotes.
   Do not treat a path or canonical label as permission to execute an action.

See [the contract](../STATUS.md#entities-and-sql-graph-oracle) and
[ADR 0005](../adr/0005-relational-graph.md). This bounded correctness reference
is not graph-utility/performance evidence, full M0/M1/M3, MVP, or production/DR qualification.

## Checkpoint operations

1. Capture only sanitized schema-1 state. Declare every copied memory source in
   `memory_refs`, including the exact revision. Undeclared copies are not
   discovered by a semantic scanner.
2. Create under the intended scope/run/branch with an explicit `expected_head`;
   use null only for a new branch. Resolve `409` head/watermark/harness conflicts
   rather than silently resetting the head. Save the returned checkpoint ID.
3. Load a known checkpoint ID through GET, or use [head lookup](#checkpoint-head-lookup)
   for an exact scope/run/branch, not recall/explain. GET need not be the latest head.
   Head lookup never falls back from an invalidated branch. Treat checksum
   or reference-validation failures as invalidation, not permission to bypass
   validation or edit the stored payload.
4. Restore only to a never-used target branch with the exact harness ID/version
   and state schema. The source branch remains unchanged. Saved assertion
   references keep their exact historical revisions; restore does not select
   the latest revision or automatically refresh external facts. Inspect
   `tool_effects`, `untracked_effects`, `requires_reconciliation`, and `resume_allowed`
   before handing state to a harness. These include all live run effects, not
   just snapshot-time effects. Untracked planned hints also block; a conflicting
   unknown hint plus a tracked planned effect needs uncertainty/receipt reconciliation.
   Restore atomically marks dispatched ledger records unknown before creating
   the fork; CAS rejects stale ledger writers, not in-flight external calls.
   `automatic_reexecution` is always false. No provider receipt lookup or code execution
   is performed by this API.
5. Retry uncertain writes with the same key and payload, then inspect the head;
   head lookup alone does not prove that write committed. Only the original
   result reference is retained in idempotency records, not state. Current
   authorization/checksum checks still apply; a purged checkpoint returns `404`.

A saved epoch or `resume_allowed: true` is not an approval or an external-effect
receipt. Typed pending effects are snapshot hints; the durable ledger is separate.
Checkpoint creation allows a 1 MiB body; other endpoints allow 256 KiB.
See [the contract](../STATUS.md#checkpoint-contract) and
[ADR 0004](../adr/0004-tool-effects.md). No production/DR qualification is implied.

## Tool-effect operations

1. Bootstrap the intended scope-local run with a checkpoint before planning
   effects. Compute a stable lowercase 64-hex hash of the host's canonical action,
   then POST its operation UUID, tool name, hash, and all exact memory dependencies.
   The service does not store arguments or the raw hash, or verify the intended
   external call. Sanitize tool names, reasons, receipt references, and state.
2. Save the returned `memory_id` and GET the latest record, including its stable
   `external_idempotency_key` and `run_invalidated` flag. Identity is scoped by
   tenant/scope/run/operation; new run/operation IDs do not deduplicate equivalent
   real-world actions. The lifetime cap is 100 effects per run, including terminals.
3. The host must enforce permissions/approvals and durably record a CAS transition
   to `dispatched` **before** any outside call. Use the stable external key if the
   provider supports it. The host owns execution coordination: a replayed old
   dispatch acknowledgment is not fresh permission to send or blindly resend.
4. On an uncertain outcome, record `unknown` and reconcile with the provider
   outside this service. `planned → unknown` can capture a legacy/off-protocol
   attempt; it is not permission to execute. `unknown → dispatched` is forbidden.
   Terminal `confirmed`/`failed` requires a bounded receipt reference plus
   `provider_receipt` or `operator_review`; both are caller-reported, not verified.
   Terminal outcomes are immutable and do not authorize automatic retries.
5. Retry uncertain ledger writes with the same key/body. Changed intent conflicts;
   a new key for the same recorded intent still returns its original revision-1
   reference. Plan/dispatch responses are historical revision references, not
   current-state snapshots or execution authorization. Under current authorization,
   replay for a surviving effect may still succeed after run sealing, without
   allowing fresh dispatch. Read GET for current state rather than trusting an old response.
   Do not delete checkpoint hints to bypass reconciliation or reuse IDs to evade
   uncertainty. An untracked hint must be resolved explicitly by the host.
6. After an effect purge seals the run, do not create new intents, dispatch, checkpoint, or
   resume it. Independent surviving effects remain GET-readable and can use
   allowed reconciliation transitions; `unknown → confirmed/failed` remains valid.
   Preserve the opaque operation registry, run flag, and tombstones.

This is a ledger, not a worker, tool-execution harness adapter, provider-query client, approval
service, or external exactly-once mechanism. See [the contract](../STATUS.md#tool-effect-ledger)
and [ADR 0004](../adr/0004-tool-effects.md).

## Revision operations

Use [assertion metadata history](#assertion-metadata-history) for bounded read-only
discovery; it is neither historical authorization nor a CAS reservation.

Corrections append a full replacement revision, with immutable subject,
predicate, and scope. Preserve the same `Idempotency-Key`, target ID, and body
when retrying an uncertain correction. A successful replay returns its original
revision reference even if newer revisions exist; it is not a read of the head.
For `409 revision_conflict`, resolve the stale expected head rather than
silently overwriting. There are at most 1000 total revisions per assertion.

`explain` with no revision still means revision 1, not latest. Use the exact
revision returned by a mutation/recall when inspecting that result. Each
historical read remains subject to current ACLs and tombstones. A future-dated
replacement does not preserve the previous value before its new valid interval.
See [the revision contract](../STATUS.md#assertion-revision-contract) and
[ADR 0002](../adr/0002-assertion-revisions.md).

## Authentication, transport, and health

The verifier accepts RS256 with required `sub`, `iss`, `aud`, `iat`, and `exp`,
validates signature/issuer/audience/time, and resolves the external subject in
PostgreSQL. There is no JWKS refresh, overlapping-key rotation workflow, or
delegated identity. Changing the issuer requires reviewing subject mappings;
the database does not namespace principals by multiple issuers.

The API listens on HTTP port 8000. Terminate TLS at a trusted reverse proxy and
do not expose the runtime port directly to an untrusted network. No built-in
credentials or authentication bypass is provided. `/docs` and `/openapi.json`
are runtime-generated schema views, not deployment authorization.

`GET /healthz` is process liveness after startup validation. A successful probe
does not establish current database connectivity, authorization correctness,
or readiness for production. [Runtime readiness](#runtime-readiness) adds
`GET /readyz` for the bounded read-only contract, not complete authorization or
writability. Neither probe replaces authenticated resource checks.
Database/lock failures on memory resource requests can return `503`; replay
an uncertain mutation with the same key and unchanged payload rather than
inventing a new key. A committed mutation may have lost its HTTP acknowledgment.

## Membership maintenance and request drain

**Current default: use the CAS-safe [scope-access CLI](#scope-access-administration).**
It holds the session lock through commit and stdout flush and supplies atomic
epoch/audit updates. The handwritten sequence below is a **historical expert
fallback**, not a schema-9/10-ready recipe: it lacks expected-epoch CAS, conditional
epoch advancement, and `scope_access_event` audit. Do not run it unchanged on
schema 9 or 10. An expert override must implement all current invariants; otherwise
use the supported CLI. Direct SQL bypasses are not covered by its guarantees.

**Administrative permission changes must cooperate with the API's lock.**
There is no runtime membership-management endpoint. The API opens a short-lived
connection per request and takes the session advisory lock
`pg_advisory_lock(hashtextextended(tenant_uuid::text, 0))` using canonical UUID
text. It holds that lock through commit and buffered response sending.

On one dedicated administrative connection:

1. Acquire that same tenant **session** lock before modifying membership.
2. Begin a transaction, update permissions/membership, and increment that
   tenant's `access_epoch` in the same transaction.
3. Verify the intended tenant/scope/principal and affected rows, then commit.
4. Only after commit, release the lock or close the connection. On failure,
   roll back before releasing it; do not leave a locked session in a pool.

For a disposable test DB, the following `psql` example narrows an existing
membership to read-only. Supply `tenant_uuid`, `scope_uuid`, and `principal_uuid`
as `psql` variables for the provisioned test records. Run the sequence on the
same administrative connection and check affected rows before `COMMIT`.
The UUID cast normalizes text to match the runtime's lock key.

```sql
\set ON_ERROR_STOP on
SELECT pg_advisory_lock(hashtextextended(:'tenant_uuid'::uuid::text, 0));
BEGIN;
UPDATE memory.scope_member
SET permissions = ARRAY['read']::text[]
WHERE tenant_id = :'tenant_uuid'::uuid
  AND scope_id = :'scope_uuid'::uuid
  AND principal_id = :'principal_uuid'::uuid;
UPDATE memory.tenant
SET access_epoch = access_epoch + 1
WHERE id = :'tenant_uuid'::uuid;
COMMIT;
SELECT pg_advisory_unlock(hashtextextended(:'tenant_uuid'::uuid::text, 0));
```

A transaction-only advisory lock, a different hash/seed, unlocking before
commit, or updating ACLs without this lock does **not** satisfy the drain
protocol. Such administrative races are not covered. Tenant-wide serialization
also means a slow response can delay unrelated requests within that tenant;
performance is unmeasured. The protocol cannot revoke context already delivered
or bytes already passed to the network.

## Purge and retained records

Use explicit IDs and inspect `preview` before a destructive test. Preview does
not freeze targets; authorization and dependencies are evaluated again for
purge. Only `preview` and `purge` are accepted, even though future-mode names
may appear in internal schema constraints.

Purge traverses episode/entity/assertion history, job dependencies/retry lineage,
declared checkpoint/effect references, and
every descendant/fork checkpoint through the complete parent lineage. Its
limit is 10,000 dependents in total plus requested roots. A source used only
by an old assertion revision still removes the entire assertion history and
all affected checkpoint state. Episode evidence also leads to entities and all
relation histories using them as source or **any historical target**; direct entity
purge follows the same relation dependencies. Direct entity references in
checkpoints/effects participate. Other surviving entities are not removed merely
because a relation disappears. Semantic relation cycles are not provenance cycles:
entities depend only on episodes.
Job closure follows episode inputs → jobs, result assertions → jobs, and parent
jobs → retry descendants within the same 10,000-dependent bound.
**Deleting a job or failed-parent retry chain does not delete an already-published
independent assertion or source episode.** Purge its output/source explicitly to
erase the fact. Output assertions retain their own direct episode provenance;
any revision-source deletion removes the whole assertion and its dependent jobs.
There is no job → result dependency cycle.
Branches whose heads are affected are permanently
invalidated; do not try to reopen their IDs or remove lineage to avoid deletion.
Purging any effect also removes **all checkpoint payloads in that scope/run**,
including older empty snapshots, and permanently sets `effects_invalidated`.
It blocks new plans, dispatch, checkpoints, and resumption, but does not purge
independent effects merely for sharing the run; surviving records remain reconcilable.
Job request/input rows are removed before assertion/episode rows and tombstones
under the same tenant barrier, fencing running publishers. Purged-job GET/replay
returns `404`; retained job identity prevents exact-job resurrection.
Canonical episode/assertion deletion cascades all corresponding lexical
revisions in that same barrier before tombstones commit. These rows are derived
payload, not separate memory/provenance vertices; rebuild skips tombstones and
cannot recover purged source content.
Payloads, entity evidence, typed links, quotes, references, and effect events
(reason/receipt references included)
are SQL-deleted from active tables before timestamped markers enter
`memory_ops.object_tombstone` in the same transaction. Object SELECT RLS hides
those anchors; there is no soft-delete `deleted_at` update on `memory.object`
or privileged deletion helper. The barrier/receipt commits before responding.
The tenant session lock covers closure, run/branch invalidation, and read draining.
Purge does not enqueue a worker or rebuild affected content.
The receipt's `active_store_purged` is not
full erasure.

Opaque job identities, operation registry/run flags, run/branch metadata, objects and tombstones,
audit/receipt metadata, and
tenant-keyed HMAC source/idempotency tombstones remain for the tenant lifetime.
Do not manually remove
them or change `dedup_secret` to “finish” a purge: doing so can defeat replay
protection. Exact replay of deleted source identities or memory results returns
`404`; payload conflicts remain `409`. No automatic full tenant-erasure
procedure is provided. Historical references/replay cannot recover purged
entity labels, relation values, or receipts. Backup limits below are unchanged.

## Backups, restoration, and release evidence

Checkpoint restore copies typed state inside the Memory DB; it is not database
backup restoration, a separate working-snapshot compaction system, or disaster recovery.
A database backup can also roll back effect states. Keep external execution stopped
and reconcile provider outcomes separately; the ledger does not automate safe recovery.

Deletion receipts report `backup_status: "operator_managed"` with
`backup_retention_deadline: null`. SQL row deletion is not proof of physical
media sanitization, removal from WAL/replicas/backups, or erasure of delivered
context. There is no implemented backup-retention deadline enforcement,
automated restore replay, HA/PITR workflow, or verified RPO/RTO.

Required restoration boundary, **not yet an implemented automated procedure**:

1. Keep any restored database quarantined: no API, worker, agent, or user access.
2. Obtain the latest deletion ledger and ACL revocations from a source that
   was not rolled back with the backup; the old backup's own records are not
   sufficient.
3. Apply those deletions and permissions, including the corresponding epochs,
   before considering exposure. Preserve the tenant deduplication state.
4. Validate absence of deleted content and unauthorized access on the restored
   state. If current records are unavailable or cannot be safely applied, keep
   it quarantined. There is no supported command here that automates these steps.

Exercise only disposable restore drills; do not claim DR or production
compliance from this checklist or a health probe. Record actual test commands,
environment, architecture, and outcomes separately from the plan's unmeasured
targets. See [contributing](../../CONTRIBUTING.md) for the Apple Container and
native dual-architecture Docker CI checks.

`scripts/test-containers.sh` covers both production API HTTP smoke and actual
worker CLI smoke in the non-root production image. It provisions a disposable
principal, supplies runtime-only credentials to `worker --subject ... --once`,
asserts `{"outcome":"idle"}`, and logs `Production worker smoke passed`.
It also checks `東京都` → `東京` / `都` segmentation in the non-root runtime image
and emits `Production Japanese tokenizer smoke passed` on success. This tests
packaged tokenizer initialization/segmentation, not end-to-end recall or quality.
The historical v0.0.8 runner also launches an actual `pg-agmemory mcp` child in the
non-root production image. Its fixed token and provisioned scope access the
loopback Native API; it lists all four tools and calls recall in **both**
modern `2026-07-28` and legacy `2025-11-25` modes. Existing Japanese/API/worker
smokes remain. These checks passed in all three v0.0.8 environments.
The v0.0.8 CI step is `Test containers and smoke-test production API, worker, and MCP`.
This idle-worker check is not a publication test or production/DR qualification.
Historical v0.0.7 implementation
[678ba24](https://github.com/rioriost/pg_agmemory/commit/678ba2410fcc6adf73102bb44b3b36681cf47473)
passed local Apple Container and exact-SHA native Docker
[CI run 35173023029](https://github.com/rioriost/pg_agmemory/actions/runs/35173023029);
all three production smokes passed in each environment. Detailed results are in
[STATUS](../STATUS.md#validation-evidence), not a production/DR acceptance claim.
Historical final-docs commit
[aaea6ef](https://github.com/rioriost/pg_agmemory/commit/aaea6ef7df747e6632b0d132b36fb7cfa85193f2)
also passed both native jobs in
[CI run 35174122899](https://github.com/rioriost/pg_agmemory/actions/runs/35174122899).
**Historical v0.0.8:** implementation
[3b84a22](https://github.com/rioriost/pg_agmemory/commit/3b84a22c4dac56ffdc9a6276f558fb5268774fd2)
passed 214 tests, Ruff, strict mypy (13 files), and all production smokes locally
and in [CI run 35176469004](https://github.com/rioriost/pg_agmemory/actions/runs/35176469004)
on both native architectures. The two v0.0.7 runs do not validate MCP.
The subsequent v0.0.8 bilingual documentation commit
[0b0f695](https://github.com/rioriost/pg_agmemory/commit/0b0f695d8df63db0f70ddd1a277c497166698ac2)
passed **214 tests on each native architecture** in
[CI run 35177260509](https://github.com/rioriost/pg_agmemory/actions/runs/35177260509).
None of these historical runs validates the v0.0.9 hook or shared-client extraction.
**Historical final v0.0.9 results verified 2026-09-17 JST:** Apple Container and native Docker
amd64/arm64 each passed **274 tests, 1 existing warning**, Ruff, strict mypy
(**15 source files**), genuine core-only/hook-only installation checks, and all
non-root production Japanese/API/worker smokes, MCP **`2026-07-28` and `2025-11-25`**,
and hook **`session_start`, `task_switch`, and `after_compaction`**.
Test elapsed times were **248.29 s** locally, **482.21 s** on native amd64, and
**374.33 s** on native arm64. The tested final local source matches published implementation
[3d52a8f](https://github.com/rioriost/pg_agmemory/commit/3d52a8fdf950e28fbbd30181850629021bd00050).
Actual logs from both jobs in
[CI run 35181334488](https://github.com/rioriost/pg_agmemory/actions/runs/35181334488)
confirmed that exact SHA and all checks, not just job status.
Timings are not performance benchmarks.
See [v0.0.9 evidence](../STATUS.md#v009--schema-7), not a production/DR acceptance claim.
The implemented Docker **`adapter-extras-check`** target checks genuine core-only
installation/missing extras, then hook-only **without MCP**, including explicit
JSON for failed HTTP. The container script builds it on local Apple Container
and both native Docker architectures. It **passed in all three environments**.
No original milestone or acceptance gate is complete.
Final v0.0.9 documentation
[de1bcc1](https://github.com/rioriost/pg_agmemory/commit/de1bcc13da74bb6e26475269a7acd283f43625db)
also passed **274 tests** on both native architectures in
[CI 35182291689](https://github.com/rioriost/pg_agmemory/actions/runs/35182291689).
These are historical results, not v0.0.10 evidence.

**Historical v0.0.10 final local and native results verified 2026-09-17 JST.**
Apple Container and native Docker amd64/arm64 each passed **304 tests, 1 existing
warning**, plus **Ruff, strict mypy (16 source files), genuine core-only/hook-only
installation checks, and all non-root production smokes**:
Japanese/API/worker, both MCP eras, all three hook events, and atomic capture.
Test elapsed: **275.53 s** on Apple Container, **467.75 s** on native amd64,
and **434.40 s** on native arm64.
The final local source matches published implementation
[ac42c35](https://github.com/rioriost/pg_agmemory/commit/ac42c354b9310e877c9d248cf9c8cc8f4293128f).
Both native jobs in
[CI run 35185176814](https://github.com/rioriost/pg_agmemory/actions/runs/35185176814)
passed; actual logs verified that exact SHA, counts, timings, and all checks,
not just job status.
Coverage includes rollback faults, source/key deduplication races,
quota/RLS/deletion, and API process restart with an actual worker.
For a fresh fixture, the production smoke passed in all three environments.
It follows MCP/hook checks with Native capture →
pending job → actual worker CLI `--once` → episode/assertion recall →
same capture replay → source purge → job GET `404` and capture replay `404`.
All three final runs also cover committed HTTP 201 response loss followed by same-key
recovery of the exact pair with one publication, and stable replay of the original
failed capture job after explicit retry-child creation.
Elapsed time is not a performance benchmark; all acceptance gates remain incomplete.
See [v0.0.10 evidence](../STATUS.md#v0010--schema-7).
Final v0.0.10 documentation
[bd530a8](https://github.com/rioriost/pg_agmemory/commit/bd530a89c0832a45fac005b3c10566ccf90c6cb6)
also passed **304 tests per native architecture** in
[CI 35186202760](https://github.com/rioriost/pg_agmemory/actions/runs/35186202760).
Those docs-run results are distinct from the implementation-run timings above;
neither run validates v0.0.11/schema 8.

**v0.0.11 application checks passed in all three environments**: the newly pinned upstream
DB profile, migration/schema/extension-version/schema guards,
normalization/digest/immutable model-space limits, exact/RRF math, ACL/time
prefiltering, coverage, purge/replay, and retained lexical/MCP/hook/capture checks.
Implemented fixtures include DB norm/dimension/composite-FK/eight-model guards,
direct RLS visibility/denied updates, ACL revocation, and actual schema-7→8
ledger-failure rollback of DDL/extension followed by retry without backfill.
The production vector smoke uploads **both episode and assertion projections**,
checks basis distances **[0, 1]** and RRF, then source purge and upload replay `404`.
Each environment passed **345 tests, 1 existing warning**, Ruff, strict mypy
(**17 source files**), core-only/hook-only installation checks, and all production smokes.
Test elapsed was **283.44 s local**, **404.40 s amd64**, **433.46 s arm64**, not
a performance benchmark. Published implementation
[f185572](https://github.com/rioriost/pg_agmemory/commit/f185572e0b5d3c9a2d79e3ad9b7b390de8464fc1)
passed [CI 35189448403](https://github.com/rioriost/pg_agmemory/actions/runs/35189448403);
see [the exact evidence](../STATUS.md#v0011--schema-8).
Artifact inspection and the extension pin/license are verified separately.
The synthetic basis-vector fixture cannot qualify semantic quality, performance,
untrusted-vector robustness, production, DR, or full erasure.
