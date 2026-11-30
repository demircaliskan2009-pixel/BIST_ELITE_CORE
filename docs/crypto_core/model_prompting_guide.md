# crypto_core Model Prompting Guide

Durable authoring guide for the active council of `MINIMAL_OPERATIONAL_CONTROL_PLANE_KERNEL_V1` as amended by the
amendments listed in its header (`docs/crypto_core/agent_workflow.md` section 24 — the authority; this guide
teaches how to WRITE prompts for it and never overrides it). Claude prompt templates:
`docs/crypto_core/agent_prompts/opus5_prompting_playbook.md`. Codex executor adapter:
`.codex/skills/crypto-core-executor-fallback/SKILL.md`. Research protocol:
`docs/crypto_core/deep_research_protocol.md`. On any conflict, section 24 and the stricter safety rule win. Nothing
in this guide proves repository state or authorizes a merge.

Active council (section 24.3): ChatGPT controller (read-only first, `CONTROLLER_READONLY_FIRST_POLICY`),
Claude Opus 5.5 (`claude-opus-5-5`), the conditional Codex executor (`CODEX_EXECUTOR_QUOTA_FALLBACK_V1`, adopted id
`gpt-6.2-astra`, routed only by an explicit controller selection), the `ACTIVE_SOL_AUDITOR` (resolved under section
24.7 `SOL_ROUTE_STATE_RESOLUTION`: GPT-6.1 Sol, `gpt-6.1-sol`, for a verified pre-activation state; GPT-6.2 Sol,
`gpt-6.2-sol`, for a verified post-activation state after the named activation of section 24.14; no route if unknown),
ChatGPT Work, Deep Research, and any conditional route admitted under section 24.15 `ROLE_QUALIFICATION` (none until
admitted). GPT-6.1 Terra (`gpt-6.1-terra`) is `EVALUATION_ONLY`. Not routable as a primary, default or automatic
fallback, and routable at all only through a current section 24.15 conditional admission that their status never
bars: GPT-6 Astra
(`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT`); Codex GPT-5.6 Sol (`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_ROUTING`); Claude
Sonnet 5, Codex GPT-5.6 Terra and Codex GPT-5.6 Luna (`NOT_IN_ACTIVE_COUNCIL`); Claude Opus 5
(`SUPERSEDED_BY_OPUS_5_5`); Claude Opus 4.8 (`SUPERSEDED_BY_OPUS_5`); Claude Fable 5 (`INACTIVE_EXPIRED_RETIRED`);
Copilot (`INACTIVE_UNAVAILABLE`).
Copilot-era repository files are inactive compatibility material and never enter prompt construction.

## 1. Serious prompt shape

Every serious prompt uses the section 24.6 `SERIOUS_PROMPT_COMPILER` order: `TASK_INTENT`,
`SEMANTIC_BOUNDARY`, `STATE_PIN`, `MODEL_RUNTIME_PROOF`, `ALLOWED_FILES`, `INVARIANTS`, `BLOCKER_INVENTORY`,
`VALIDATION_MATRIX`, `GITHUB_AUTHORIZATION`, `FORBIDDEN`, `STOP_CONDITIONS`, `HANDOFF`. Authoring notes:

- `TASK_INTENT` comes first, one per prompt; never an implementation together with its own independent audit.
- `SEMANTIC_BOUNDARY` names the one contract the PR closes as the largest safe semantic closure (section
  24.8) — never a file-count or LOC target.
- `STATE_PIN` carries exact SHAs, branch, PR and open-PR count; the writer binds its local base/head/tree and clean status to the controller’s remote proof
  (for a writer continuing from a recorded checkpoint, the section 24.15 `WRITER_RECOVERY_STATE` checkpoint record).
- `MODEL_RUNTIME_PROOF` carries the compact section 24.12 runtime block and requirements (`MODEL_ID_REQUIRED`,
  required thinking, the fixed literal effort, the admission path), with the host label written literally, plus the
  candidate's implementer set (section 24.4 `NO_SELF_AUDIT`, reused-material authors included). Writers are admitted
  on `PATH_A` only; an authorized audit, re-audit or auditor qualification of the active Sol auditor or of a section
  24.15 auditor id may use `PATH_B` with the human selection attestation and the controller's admission decision
  naming the residual limitation. A conditional route also carries its current section 24.15 admission record (id,
  role, standard, host, effort literal) and the decision-table row that permits it. Required thinking fails closed on
  `UNKNOWN`, and only optional effort, speed and usage telemetry may stay `UNKNOWN`.
- `BLOCKER_INVENTORY` names inherited blockers by semantic defect (identity survives renames) and, for a repair
  or re-audit, the complete audited P1/P2 set.
- `VALIDATION_MATRIX` is exact; the full crypto_core suite runs only via `run_full_tests_logged.ps1`.
- `GITHUB_AUTHORIZATION` lists authorized and not-authorized actions separately; merge is never implied.
- `HANDOFF` requires `AGENT_OS_HANDOFF_V1` with the meaningful-prompt count and exactly one next safe action.
- Carry the domain profile (`CRYPTO_CORE_DOMAIN_OPERATING_PROFILE`, section 24.2) and every standing rail;
  shortening a prompt never drops a stop condition, invariant, permission boundary or validation gate.
- Compact by reference (`PROMPT_COMPACTION_V1`, section 24.6): cite the repository doctrine instead of pasting
  it; keep the twelve top-level fields in their canonical order, with every required dynamic value inside its own
  field (state in `STATE_PIN`, runtime requests in `MODEL_RUNTIME_PROOF`, blocker identities in
  `BLOCKER_INVENTORY`); keep each field to the task-specific material it needs — no history replay, no giant logs
  (failure tails only), no redundant prose. Cache friendliness comes from stable doctrine and template references
  and minimal repeated prose, never from moving a required field; no prompt or report claims a cache hit or a
  measured saving.

## 2. Lane-by-lane rules

### 2.1 ChatGPT controller

- **Owns:** routing; architecture adjudication; serious prompt compilation; evidence judgement and
  contradiction detection against live GitHub/terminal proof; `CONTROLLER_ACCEPTED_STATE`; merge-readiness
  judgement; exactly one next action.
- **Budget duty:** target the fewest specialist prompts (2 clean, 4 repaired, semantic hard maximum 5; operational
  recovery counted separately under section 24.15) and count them
  per PR lifecycle (governance operations — state proof, CI/status
  reads, adjudication, merge-readiness, the authorization request, merge, post-merge verification, fresh-chat
  acceptance — do not count); never issue a sixth ordinary or procedural execution; never hide specialist work inside
  governance; classify every interruption under the section 24.15 `OPERATIONAL_DECISION_TABLE`; adjudicate a
  disputed severity under `AUDIT_MATERIALITY_BOUNDARY_V1` before applying `FIXED_POINT_STOP`; open a new attempt only
  through a `TASK_INTENT=ARCHITECTURE` `ROOT_CAUSE_ESCAPE` decision or, after a qualifying operational closure, a
  human-authorized section 24.15 `OPERATIONAL_RELAUNCH`.
- **Audit routing and last-resort fallback:** route every independent audit to the `ACTIVE_SOL_AUDITOR` (sections
  24.3 and 24.4) with the compact `SOL_AUDIT_PREFLIGHT_PACKET`, resolving which id that is only under section 24.7
  `SOL_ROUTE_STATE_RESOLUTION` (never from memory, a missing record or model availability) and carrying the
  resolved state and its record origin in `MODEL_RUNTIME_PROOF`; apply section 24.7 `COMMON_AUDITOR_ROUTE_ADMISSION`
  to every new candidate stage, writer stages included, so an unresolved state holds them all after one bounded
  recovery attempt and is no fallback reason. For a non-protected candidate only, when GPT-6.1 Sol is
  unavailable, quota-blocked or stopped by runtime proof — reason recorded — an eligible admitted conditional auditor
  (section 24.15) audits and, only when none is eligible, the controller audits as the last resort: the controller, including through ChatGPT Work, neither implemented nor repaired the candidate; fresh
  pinned-head READ_ONLY; complete blocker collection with evidence; zero mutation; never a protected audit.
  Protected work waits on the frozen exact head unless an admitted conditional protected auditor is eligible under
  section 24.3 `GPT61_SOL_T4_EXCLUSIVE` and section 24.15; GPT-6 Astra and Codex GPT-5.6 Sol are no fallback unless so
  admitted. Decide independence first against the candidate's implementer set (section 24.4 `NO_SELF_AUDIT`): every
  implementing and repairing id, recovery writers included, and every author of material reused from an earlier
  candidate, taken from that lifecycle's execution-ownership record; reject any auditor in it, admit any otherwise
  eligible auditor outside it, and hold the audit while reused material lacks attributable authorship.
  No independent eligible reviewer → `STOP_WITH_PROOF`. Exception: the change that introduces this routing is
  audited under section 24 and the adapters of its base — the final legacy GPT-6 Astra audit — not its own text
  (section 24.14 `GPT61_SOL_AUDIT_TRANSITION`); the change that introduces
  `CRYPTO_CORE_FINAL_CONTROL_PLANE_STABILIZATION_V1` is accepted by the incumbent GPT-6.1 Sol at `Ultra` under its
  base as modified only by the external human decisions that `FINAL_CONTROL_PLANE_STABILIZATION_TRANSITION` names.
- **Audit admission:** for a `PATH_B` audit, record the human selection attestation and an explicit admission
  decision naming the residual assurance limitation (section 24.12). Classify every failing required check
  (`CANDIDATE_SEMANTIC_DEFECT`, `CI_GATE_BLOCKER`, `INFRASTRUCTURE_FAILURE`, `UNCONFIRMED_OR_UNCLASSIFIED`) and admit a
  first `REPAIR_ONLY` audit only on the ten section 24.4 eligibility conditions; otherwise wait for terminal green CI.
- **Successor activation:** follow the steps of section 24.14 `GPT62_SOL_SUCCESSOR_ACTIVATION` exactly; issue the
  activation decision only on complete adjudicated qualification evidence and at a proven
  `QUIESCENT_ACTIVATION_BOUNDARY` (no open candidate PR and no active candidate execution on your execution-ownership
  record), publish its record in the accepted handoff chain and the Project Instructions, dispatch no candidate stage
  until a fresh context has verified the effective route, carry `SOL_ROUTE_STATE` in every accepted handoff, and
  report the upgrade incomplete when qualification fails or stops.
- **Prompt safety (`CONTROLLER_PROMPT_SAFETY_AND_SCOPE_V1`, section 24.6):** compile legitimate, explicitly scoped
  tasks with stable authority references; never request hidden reasoning, credentials or unrelated session data;
  on a platform restriction, collect only safely reportable state, mark the work `INCOMPLETE` and never rephrase,
  obfuscate or switch models to get around it.
- **Usage duty (`SOL_AUDIT_USAGE_EFFICIENCY_V1`):** spend Sol allowance on independent judgment only — do every
  status read, CI poll, thread enumeration and preflight step around an audit yourself; never inflate an audit
  prompt; never narrow, shorten or fragment an audit to save allowance.
- **Executor routing.** Put the attributable §24.3 A–G decisions in `MODEL_RUNTIME_PROOF` for this stage. For gate A,
  a current attributable firsthand human statement that Claude is quota-blocked or unavailable suffices; reuse it
  while current and refresh it only on a passed reset, changed applicability or contradiction.
  For F, explain why the named writer can finish this scope and validation. For G, record the verified route state,
  its origin and the resolved `ACTIVE_SOL_AUDITOR` from §24.7 `COMMON_AUDITOR_ROUTE_ADMISSION`; G fails while the route
  is unresolved, whatever A–F or a waiver show. Leave executing-session confirmation
  to the writer before mutation. A proven effort conflict proceeds only under §24.12 `EFFORT_MISMATCH_WAIVER`: record
  the human waiver's binding and your sufficiency judgement with F before mutation; it never fills D or E. Preserve
  the stage boundary, slot and interrupted-stage rules of §24.3.
- **Never:** product implementation; any protected audit; an independent audit outside that fallback or of
  its own implementation or repair; a substitute for local tests; memory as repository state; GitHub mutation
  without an exact human action authorization; merge authority.
- **Anti-patterns:** trusting a report because it is detailed; merging on `mergeable` alone; issuing two
  writers at once; accepting one finding at a time from an auditor.

### 2.2 ChatGPT Work

- **Best tasks:** substantial multi-step execution that genuinely needs a cloud browser/computer, many files,
  apps, or broad evidence collection.
- **Rules:** runs from a serious prompt with the same gates; its output is a claim until the controller
  verifies it; it never holds governance, accepted-state or merge authority.

### 2.3 Deep Research — external/current facts

- **Best tasks:** current exchange/Deribit APIs, fees, rate limits, funding, margin, liquidation,
  microstructure, custody/security/regulation, current framework or model/tool behavior,
  readiness/shadow/live standards, architecture benchmarks.
- **Bad tasks:** repo/PR/CI state, threads, local tests, branch hygiene, routine implementation.
- **Rules:** controller-orchestrated, read-only, advisory, primary sources first with dates;
  REPO_EVIDENCE / EXTERNAL_EVIDENCE / INFERENCE / UNKNOWN kept separate; never a gate waiver.

### 2.4 Claude Opus 5.5 — deep semantic implementation and repair

- **Best tasks:** complex semantic implementation, fail-closed artifact design, cross-module integration,
  forensic debugging with long validation loops, the `ROOT_CAUSE_ESCAPE` implementation and the single
  consolidated repair of a candidate, together with the repo-native navigation, mechanical, static-inspection,
  test-generation, local validation and CI-diagnosis work of that same task.
- **Prompt:** name the contract, affected entry points, invariants and negative cases. Give the validation ladder
  and publication authority. Fix an offered Opus 5.5 literal under §24.12 (`xhigh` where offered and appropriate,
  otherwise an adequate native literal, no equivalence claim). Use the existing Opus playbook for implementation or
  the single consolidated repair.

### 2.5 GPT-6.2 Astra — conditional whole-stage executor

- **Prompt:** name the dependency chain, financial or authority boundary, and the negative case that would
  expose a broken link. For difficult repairs, supply the complete blocker set and require root-cause and
  regression evidence. Supply the same complete contract and validation, plus the §24.3 A–G controller record inside
  `MODEL_RUNTIME_PROOF`. Prefer `xhigh`, `max` only on a named critical trigger, never `ultra`; a different supported
  native literal may be selected explicitly without an equivalence claim. For a CLI writer, name the literal config
  option and require proof this execution accepted it. For desktop, name the actual selector label and the §24.12
  evidence path. Ask for the writer's
  separate session and checkout proof, then a scoped commit and exact-head handoff where authorized.
  [Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)

### 2.6 Active Sol auditor (GPT-6.1 Sol; GPT-6.2 Sol after activation) — primary independent auditor (audit-only lane)

- **Best tasks:** the exhaustive fresh-context whole-contract audit and the one whole-contract re-audit of every
  serious candidate (`GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1`); for protected work, including control-plane
  changes, the same execution is the protected T4 `CLASS_C_CROSS_CONTRACT` audit and terminal decision.
- **Bad tasks:** implementation, repair, routine GitHub status, CI polling, thread enumeration, repository
  archaeology and mechanical work — they belong to Claude or the controller and spend the allowance that buys
  independent judgment.
- **Rules:** `MODEL_ID_REQUIRED` is the active Sol auditor's id and thinking `ENABLED`, admitted on `PATH_A` or, where
  authorized, `PATH_B` (section 24.12); host labels written literally and never mapped
  (`Ultra` is never written as `max`). A protected audit requires `Ultra`, and an unexposed `Ultra` stops it for the
  controller to re-prove the host vocabulary; a non-protected audit requests `Ultra` by default and otherwise the
  available literal label the controller supplies, without that stop; `SPEED_MODE_DEFAULT=STANDARD`, Fast only on
  a recorded time-critical authorization and never as a correctness upgrade; `SOL_SUBAGENTS_DEFAULT=0`; runtime
  proof before substantive audit; never mutates; independence by lane and executing model id; complete material
  P1/P2 collection under `AUDIT_MATERIALITY_BOUNDARY_V1` and `FINITE_AUDIT_RULE`. A first-audit P1/P2, or a confirmed
  `CI_GATE_BLOCKER` from a `REPAIR_ONLY` first audit, opens the one consolidated repair; a genuine P1/P2 remaining
  after the one re-audit rejects the candidate. Its unavailability reassigns protected T4 only under section 24.3
  `GPT61_SOL_T4_EXCLUSIVE` to an eligible admitted conditional protected auditor where the section 24.15 table permits
  (never for a platform restriction, an unknown cause or an unresolved route); with none, the protected gate waits on
  the frozen exact head.

### 2.6a Conditional admitted routes (section 24.15)

- **When:** only after the id holds a current section 24.15 admission record for that role, standard and host, and
  only where the section 24.15 `OPERATIONAL_DECISION_TABLE` and the role's gates permit (for an auditor, after
  independence is decided; never for a platform restriction, an unknown cause, an unresolved Sol route or a completed
  verdict on that head). A historical, superseded or former primary status never bars it; council-row prohibitions do.
- **Prompt:** `MODEL_ID_REQUIRED` is the admitted id; the effort is the admitted native literal, written literally and
  never mapped from or onto `Ultra`; `MODEL_RUNTIME_PROOF` cites the admission record and the permitting row; an
  auditor gets the same packet, scope and `COMPACT_AUDIT_HANDOFF` as the primary and may use `PATH_B` only where
  authorized, with the residual limitation recorded; a writer gets the §24.3 A–G record with gate C matching the
  admission.
- **Stops:** a missing, stale, revoked, inaccessible or contradicted admission record makes that route unavailable
  (the stage returns to the controller, and nothing else is held); an unexposed or mismatched literal, missing
  runtime proof or an id in the implementer set stops before substantive work.
- **Efficiency (`SOL_AUDIT_USAGE_EFFICIENCY_V1`):** the prompt carries the controller's preflight packet inside its
  canonical fields; the
  auditor re-proves its head once, reads from the changed files outward, reuses green exact-head evidence instead
  of rerunning the full suite for duplication, runs the one re-audit delta-aware but whole-contract, and returns
  the `COMPACT_AUDIT_HANDOFF` with speed and usage telemetry when the host exposes them (`UNKNOWN` otherwise).

### Evaluation profiles outside the council

The controller may use these profiles to design a separate evaluation under §24.3. Each uses the same twelve
fields. Name fixed inputs, a verifiable outcome and allowed tools. These examples grant no candidate role.
Effort and speed for an evaluation must be supported on the exact host, with the selected literals and
runtime/thinking evidence reported separately. A prospective profile cannot authorize an evaluation run.

| Model and question | What to put in the prompt |
|---|---|
| GPT-6.2 Sol (`gpt-6.2-sol`), successor auditor qualification (§24.14 `GPT62_SOL_SUCCESSOR_ACTIVATION`, step 5) | Frozen read-only representative examples with independently established material defects, negative controls and clean paths; at least one whole-contract review. Withhold the source-grounded reference inventory. Literal `Ultra`, `STANDARD` speed, runtime admission under §24.12. Request one fresh-context whole-contract verdict per example with evidence for every blocker. Score misses and false findings, exclude every implementing/repairing ID, examine shared-family misses, and use comparable usage only where available. No executor profile exists for any Sol id. |
| Any id, conditional writer or auditor route qualification (§24.15 `ROLE_QUALIFICATION`) | The same frozen, read-only, reference-withheld design for the role and standard sought, scored only on examples whose implementer set excludes the id. The authorization fixes one supported native effort literal for that host and standard in advance — never conditioned on or mapped to `Ultra` — and the qualification runs at it; an unsupported or unexposed literal, a proven mismatch or missing runtime proof stops it. Record host, speed, runtime and thinking evidence separately. Admission still needs controller adjudication, a controller decision and the human authorization. |
| GPT-6.1 Terra (`gpt-6.1-terra`), mechanical or visual evidence | Supply an exact image or UI state, permitted observations/actions, expected output and independently checkable reference. Require a stop on ambiguous or missing inputs. Keep ordinary GitHub verification with the controller. Exclude repository writing, governance and audit. |

### 2.7 Superseded lanes

GPT-6 Astra (`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT`) and Codex GPT-5.6 Sol
(`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_ROUTING`) are no crypto_core primary, default or automatic lane, fallback or
dependency, and their dated records are HISTORICAL. GPT-6.2 Astra (`gpt-6.2-astra`) is a different model id, routable
only as the conditional executor of section 2.5. The change that introduces GPT-6.1 Sol is accepted by the final legacy
GPT-6 Astra audit under its accepted base (section 24.14 `GPT61_SOL_AUDIT_TRANSITION`). Neither superseded model ID
receives a new audit prompt unless a current section 24.15 admission record routes it (section 2.6a).

## 3. Shared serious prompt

Use one instance of this template. Put stage-specific inputs in their existing fields.

```text
TASK_INTENT: <one routed stage>
SEMANTIC_BOUNDARY: <contract, supported paths and completion condition>
STATE_PIN: <repository, base, head/tree, PR state and source of the snapshot>
MODEL_RUNTIME_PROOF: <route, §24.7 route admission for a candidate stage, host selection, required id/thinking,
  execution proof per §24.12>
ALLOWED_FILES: <exact scope or READ_ONLY>
INVARIANTS: <task-specific invariants and standing rails by reference>
BLOCKER_INVENTORY: <inherited identities and exact evidence, or NONE>
VALIDATION_MATRIX: <required local checks, remote gates and owners>
GITHUB_AUTHORIZATION: <exact actions and limits>
FORBIDDEN: <standing rails and stage-specific exclusions>
STOP_CONDITIONS: <evidence failures, scope and authority boundaries>
HANDOFF: <§24.6 packet, specialist count and one next safe action>
```

- **Conditional implementation or repair:** under `MODEL_RUNTIME_PROOF` give the stage-specific A–G record,
  including F's basis. Ask for both that source and the actual pre-mutation proof in `HANDOFF`.
- **External decision:** put the §24.5 `APPROVAL_SOURCE_PACKET` in `STATE_PIN` and carry it into `HANDOFF`.
  Keep the direct grant and its limits in `GITHUB_AUTHORIZATION`. Link the exact accessible source to avoid
  replaying the surrounding conversation.
- **Audit:** place the §24.4 packet's check/thread snapshot in `STATE_PIN` and known findings in
  `BLOCKER_INVENTORY`. Request the complete material P1/P2 set in one read-only pass. For a `REPAIR_ONLY` first
  audit, add the eligibility record and failure classification and request `CI_GATE_BLOCKERS` separately.
- **Consolidated repair:** supply that entire blocker set, including confirmed `CI_GATE_BLOCKERS`, with the expected
  regression proof per defect.
- **Whole-contract re-audit:** supply both heads and inherited identities. Inspect the delta first, then the
  whole contract. Apply §24.8 to the result.
- **Root-cause escape:** the controller's architecture decision names the failed invariant, changed boundary
  and accepted starting point before a replacement implementation is routed.
- **Recovery execution (§24.15):** compile only after classifying the interruption under the
  `OPERATIONAL_DECISION_TABLE`; keep the stage's own `TASK_INTENT` and semantic position; put the row, cause evidence
  (`UNKNOWN` stays `UNKNOWN`) and recovery count n/m in `MODEL_RUNTIME_PROOF`; for a writer, put the
  `WRITER_RECOVERY_STATE` checkpoint record in `STATE_PIN` and the new human action grant for the remaining actions in
  `GITHUB_AUTHORIZATION`; for an audit, request a fresh complete whole-contract audit of the same exact head, with any
  partial findings as candidate findings in `BLOCKER_INVENTORY`. A pre-substance end needs no recovery count; a second
  unknown-cause end of the same operation gets no prompt (terminal hold).
- **Operational relaunch (§24.15):** after the human's relaunch decision, an implementation prompt from accepted main
  that inherits every blocker identity and recorded candidate finding, names any reused closed-candidate content with
  its source and its authors, and adds those authors to the implementer set that bars them from auditing it.

## 4. Research packet and freshness

A CONTROLLER_TO_DEEP_RESEARCH packet carries the exact question, why current external facts are required, the
pinned repository state and files, primary-source requirements, prohibited weak sources, evidence buckets,
forbidden mutations and the expected output. Research is reused only while the question, the relevant
repository state and the source versions are materially unchanged; it is refreshed on API/pricing/regulation/
framework changes or before authorizing a current external decision. The controller verifies repository
claims, inspects load-bearing citations, separates facts from inference, and converts accepted findings into
at most one bounded next-PR proposal — never merge authorization.

## 5. Non-regression

This guide changes prompting ergonomics only. It does not alter: one open PR; one repository writer; no
direct `main` push; standard merge only; explicit per-PR, exact-head human merge authorization; pending CI =
`NOT_READY`; current valid material P1/P2 threads block; the protected audit only under §24.3 `GPT61_SOL_T4_EXCLUSIVE`;
post-merge verification; crypto_core-only scope; paper-first/fail-closed/deterministic rails; and the
validity of any open blocker until its own gates close it. The conditional Codex executor changes none of these:
it takes the replaced Claude stage's slot, never adds a slot or a repair, and never audits.
