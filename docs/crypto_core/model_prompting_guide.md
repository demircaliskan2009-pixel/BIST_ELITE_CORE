# crypto_core Model Prompting Guide

Durable authoring guide for the active council of `MINIMAL_OPERATIONAL_CONTROL_PLANE_KERNEL_V1` as amended by the
amendments listed in its header (`docs/crypto_core/agent_workflow.md` section 24 — the authority; this guide
teaches how to WRITE prompts for it under section 24.6 `MODEL_NATIVE_PROMPT_PROFILES` and never overrides it). Claude
writer templates: `docs/crypto_core/agent_prompts/opus5_prompting_playbook.md`. Secondary writer adapter:
`.codex/skills/crypto-core-executor-fallback/SKILL.md`. Research protocol:
`docs/crypto_core/deep_research_protocol.md`. On any conflict, section 24 and the stricter safety rule win. Nothing
in this guide proves repository state or authorizes a merge.

Roles (section 24.3 `MODEL_ASSIGNMENT_MATRIX`, the only assignment source): the ChatGPT controller (read-only first,
`CONTROLLER_READONLY_FIRST_POLICY`); the `PRIMARY_WRITER` Claude Opus 5.5 (`claude-opus-5-5`); the `SECONDARY_WRITER`
GPT-6.2 Astra (`gpt-6.2-astra`), routed only by an explicit controller selection; the `PRIMARY_AUDITOR` GPT-6.2 Sol
(`gpt-6.2-sol`); the dormant `SECONDARY_AUDITOR` candidate Claude Sonnet 5.5 (`claude-sonnet-5-5`), not routable
until its section 24.14 qualification and activation complete; Dot as advisory `PERSISTENT_INTELLIGENCE`; ChatGPT
Work; Deep Research. GPT-6.1 Terra (`gpt-6.1-terra`) is `EVALUATION_ONLY`. Not routable, and never an automatic
fallback: GPT-6.1 Sol (`gpt-6.1-sol`, the superseded primary auditor); GPT-6 Astra
(`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT`); Codex GPT-5.6 Sol (`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_ROUTING`); Claude
Sonnet 5, Codex GPT-5.6 Terra and Codex GPT-5.6 Luna (`NOT_IN_ACTIVE_COUNCIL`); Claude Opus 5
(`SUPERSEDED_BY_OPUS_5_5`); Claude Opus 4.8 (`SUPERSEDED_BY_OPUS_5`); Claude Fable 5 (`INACTIVE_EXPIRED_RETIRED`);
Copilot (`INACTIVE_UNAVAILABLE`).
Copilot-era repository files are inactive compatibility material and never enter prompt construction.

## 1. Serious prompt shape

Every serious prompt uses the section 24.6 `SERIOUS_PROMPT_COMPILER` order: `TASK_INTENT`,
`SEMANTIC_BOUNDARY`, `STATE_PIN`, `MODEL_RUNTIME_PROOF`, `ALLOWED_FILES`, `INVARIANTS`, `BLOCKER_INVENTORY`,
`VALIDATION_MATRIX`, `GITHUB_AUTHORIZATION`, `FORBIDDEN`, `STOP_CONDITIONS`, `HANDOFF`. The controller returns ONE
best prompt, model and effort combination per stage, never competing variants. Authoring notes:

- `TASK_INTENT` comes first, one per prompt; never an implementation together with its own independent audit.
- `SEMANTIC_BOUNDARY` names the one contract the PR closes as the largest safe semantic closure (section
  24.8) — never a file-count or LOC target.
- `STATE_PIN` carries exact SHAs, branch, PR, open-PR count, the writer preflight kind (§24.5
  `WRITER_PREFLIGHT_KINDS`), the actual cumulative lifecycle execution count and the applicable publication
  authority; the writer binds its local base/head/tree and clean status — or exactly the transferred or own recorded
  state its kind admits — to the controller’s remote proof.
- `MODEL_RUNTIME_PROOF` carries the routing header — role, model id, host, effort literal, fresh or retained
  context — and the compact section 24.12 runtime block and requirements (`MODEL_ID_REQUIRED`, required thinking,
  the fixed literal effort, the admission path), with the host label written literally. Writers and the secondary
  auditor are admitted on `PATH_A` only; an authorized `PRIMARY_AUDITOR` stage may use `PATH_B` with the human
  selection attestation and the controller's admission decision. A recorded human selection attestation is
  sufficient selection evidence and is never re-demanded (`HUMAN_SELECTION_ATTESTATION`). Required thinking fails
  closed on `UNKNOWN`, and only optional effort, speed and usage telemetry may stay `UNKNOWN`.
- `BLOCKER_INVENTORY` names inherited blockers by semantic defect (identity survives renames and model changes)
  and, for a repair or re-audit, the complete audited P1/P2 set.
- `VALIDATION_MATRIX` is exact; the full crypto_core suite runs only via `run_full_tests_logged.ps1`, and claims cite
  the full authoritative log (`VALIDATION_EVIDENCE_INTEGRITY`, section 24.5).
- `GITHUB_AUTHORIZATION` lists authorized and not-authorized actions separately, citing the applicable grants by
  source and scope; a first start's PR is created as a draft (`gh pr create --draft --base main --head
  <topic-branch>`), a continuation, resume or repair updates the existing draft PR and never creates a second one (a
  continuation with no draft creates one only under explicit publication authority), ready-for-review is a separate
  grant, and merge is never implied.
- `HANDOFF` requires `AGENT_OS_HANDOFF_V1` with the actual cumulative meaningful-prompt count, the lifecycle
  execution accounting and exactly one next safe action.
- Carry the domain profile (`CRYPTO_CORE_DOMAIN_OPERATING_PROFILE`, section 24.2) and every standing rail;
  shortening a prompt never drops a stop condition, invariant, permission boundary or validation gate.
- Compact by reference (`PROMPT_COMPACTION_V1`, section 24.6): cite the repository doctrine instead of pasting
  it; keep the twelve top-level fields in their canonical order, with every required dynamic value inside its own
  field (state in `STATE_PIN`, runtime requests in `MODEL_RUNTIME_PROOF`, blocker identities in
  `BLOCKER_INVENTORY`); keep each field to the task-specific material it needs — no history replay, no giant logs
  (failure tails only), no redundant prose. Include a load-bearing rule verbatim only where the routed model cannot
  read the canon. Cache friendliness comes from stable doctrine and template references and minimal repeated
  prose, never from moving a required field; no prompt or report claims a cache hit or a measured saving.

## 2. Role-by-role rules

### 2.1 ChatGPT controller

- **Owns:** routing; architecture adjudication; serious prompt compilation; evidence judgement and
  contradiction detection against live GitHub/terminal proof; `CONTROLLER_ACCEPTED_STATE` with the
  execution-ownership record; merge-readiness judgement; exactly one next action.
- **Accounting duty (section 24.8 `EXECUTION_ACCOUNTING`):** target the fewest specialist executions (normal targets
  2 clean and 4 repaired, one normal recovery reserve, normal ceiling 5 — operational defaults, not a universal
  ceiling) and count every substantive execution per PR lifecycle (governance operations — state proof, CI/status
  reads, adjudication, merge-readiness, the authorization request, merge, post-merge verification, fresh-chat
  acceptance — do not count); never hide specialist work inside governance; admit work beyond the normal ceiling
  only under one attributable `BOUNDED_LIFECYCLE_EXTENSION` grant; adjudicate a disputed severity under
  `AUDIT_MATERIALITY_BOUNDARY_V1` before applying `FIXED_POINT_STOP`; classify a surviving blocker before asking
  for an `ADDITIONAL_REPAIR_AND_REAUDIT` grant, and never for a repeated root cause, growing complexity or inadequate
  architecture; open a new attempt only through a `TASK_INTENT=ARCHITECTURE` `ROOT_CAUSE_ESCAPE` decision.
- **Audit routing and last-resort fallback:** route every independent audit to an eligible auditor route (sections
  24.3 and 24.4) — the `PRIMARY_AUDITOR` with the compact `SOL_AUDIT_PREFLIGHT_PACKET`, or an activated
  `SECONDARY_AUDITOR` within its effectively activated scope under `SECONDARY_ROUTE_SELECTION` and an applicable
  auditor grant — deciding independence before availability from the candidate's cumulative authorship set with each
  material author's identity evidence: an unresolved material author that no attributable evidence excludes holds
  the dependent route, and neutral evidence is no authorship (section 24.4 `INDEPENDENCE_ASSURANCE`). Apply section
  24.7 `COMMON_AUDITOR_ROUTE_ADMISSION` to every new candidate stage, writer stages included: it establishes route
  authority, never availability; an unresolved role holds only the stages that require it, after one bounded
  recovery attempt, verified incumbent routes stay usable for the others, and an unresolved state is no fallback
  reason. Protected work goes only to an eligible protected route at its required
  literal and otherwise holds on the frozen exact head (`PROTECTED_AUDIT_ROUTES`). For a non-protected candidate
  only, when no eligible auditor route can run — reason recorded — the controller audits as the last resort: the
  controller, including through ChatGPT Work, materially authored no part of the candidate and its independence from
  every material author is established; fresh pinned-head
  READ_ONLY; complete blocker collection with evidence; zero mutation; never a protected audit. A replacement audit
  receives neutral evidence and no earlier verdict pressure (`REPLACEMENT_AUDIT`, `NO_VERDICT_SHOPPING`). No
  independent eligible reviewer → `STOP_WITH_PROOF`. An introducing control-plane candidate is audited under section
  24 and the adapters of its base, modified only by the external human decisions of its `APPROVAL_SOURCE_PACKET`,
  never under its own text (section 24.14 `RESILIENT_DUAL_ROUTE_TRANSITION`); completed transitions are historical
  and never cited for another candidate.
- **Audit admission:** for a `PATH_B` audit, record the human selection attestation, the complete cumulative
  authorship set excluded from the selected model (no author with that id and no unresolved material author without
  attributable exclusion; section 24.4 path-specific `INDEPENDENCE_ASSURANCE`) and an explicit admission decision
  naming the residual assurance limitation — process and selected-model separation only (section 24.12). A
  candidate-specific external limited admission rests only on its own direct human authority and is never
  generalized. Classify every failing required check
  (`CANDIDATE_SEMANTIC_DEFECT`, `CI_GATE_BLOCKER`, `INFRASTRUCTURE_FAILURE`, `UNCONFIRMED_OR_UNCLASSIFIED`) and admit a
  first `REPAIR_ONLY` audit only on the ten section 24.4 eligibility conditions; otherwise wait for terminal green CI.
- **Qualification and activation (section 24.14 `MODEL_ROLE_QUALIFICATION_AND_ACTIVATION`):** obtain the human's
  separate qualification authority for a named scope (ordinary, or ordinary and protected) first; fix the evaluation
  boundary, known defects, reference findings, negative controls and criteria before the run and withhold the
  reference answers; classify a failed or interrupted run under `QUALIFICATION_FAILURE_CLASSES` and charge it by its
  actual substantive activity (a pre-substance stop consumes nothing); issue an activation decision only for a
  qualified scope under `ACTIVATION_DECISION_ELIGIBILITY` — the independent `ACTIVATION_DECISION_INPUTS` (the defining
  policy's core adoption complete, complete adjudicated qualification, the runtime and independence conditions,
  current authority, verified pre-decision assignment states and available publication sources) plus a
  `QUIESCENT_ACTIVATION_BOUNDARY` proven from state alone (no open candidate PR, ownership resolved with no active or
  resumable candidate execution on your execution-ownership record, and no dispatch since that proof) — never on its
  own publication or verification; then publish its record in the accepted handoff chain and the Project
  Instructions without claiming an effective route; route to the scope only after a fresh context has verified it;
  stop the activation if its authority is revoked or expires, a conflicting dispatch occurs or a material
  contradiction arises before that verification; carry the `DUAL_ROUTE_STATE_MODEL` record, per scope, in every accepted handoff; and report a
  failed, stopped, deferred or ordinary-only upgrade as incomplete without invalidating the incumbent routes.
- **Grants and continuity (section 24.5):** recover a grant's source, scope, expiry and revocation before asking
  again (`AUTHORIZATION_CONTINUITY`); record every grant with `HUMAN_GRANT_FIELDS`; keep a per-candidate exception
  per-candidate (`EXCEPTION_SCOPE_AND_EXPIRY`); resolve ownership before any takeover (`EXECUTION_OWNERSHIP_TRANSFER`);
  after a lost context reconstruct state under section 24.7 `FRESH_CONTROLLER_RECONSTRUCTION`, never by transcript
  replay.
- **Prompt safety (`CONTROLLER_PROMPT_SAFETY_AND_SCOPE_V1`, section 24.6):** compile legitimate, explicitly scoped
  tasks with stable authority references; never request hidden reasoning, credentials or unrelated session data;
  on a platform restriction, collect only safely reportable state, mark the work `INCOMPLETE` and never rephrase,
  obfuscate or switch models to get around it.
- **Usage duty (`SOL_AUDIT_USAGE_EFFICIENCY_V1`):** spend auditor allowance on independent judgment only — do every
  status read, CI poll, thread enumeration and preflight step around an audit yourself, with Dot's evidence
  preparation where it helps; never inflate an audit prompt; never narrow, shorten or fragment an audit to save
  allowance.
- **Secondary writer routing.** Put the attributable §24.3 A–G decisions in `MODEL_RUNTIME_PROOF` for this stage.
  For gate A, record two separate facts: the reason (the primary's limitation evidence — Claude's own limit message
  or a current attributable firsthand human statement suffices — or the human's preference) and the authority, which
  is always an applicable human `SECONDARY_ROUTE_GRANT` whose actor, role, scope, condition, currentness and expiry
  match the stage (§24.3 `SECONDARY_ROUTE_AUTHORITY_REQUIRED`), reused while current and refreshed only on a passed
  reset or expiry, revocation, changed applicability or contradiction. A quota message alone authorizes nothing;
  without an applicable grant the stage waits or you request one focused grant. A preference is never presented as a
  failure, and no repeated primary attempt is required. For F,
  explain why the named writer can finish this scope and validation. For G, record the verified assignment state,
  its origin and the eligible auditor routes from §24.7 `COMMON_AUDITOR_ROUTE_ADMISSION`, with prospective
  independence from every material author (the route's model id outside the authorship set and every unresolved
  author excluded by attributable evidence); G fails while a state the stage requires is unresolved or that
  independence is not established, whatever A–F, a grant or a waiver show. Leave executing-session confirmation to the writer before
  mutation. A proven effort conflict follows §24.12 `EFFORT_CONTRADICTION_POLICY`; a waiver records its binding and
  your sufficiency judgement with F before mutation and never fills D or E. Preserve the stage boundary, slot and
  interrupted-stage rules of §24.3.
- **Never:** product implementation; any protected audit; an independent audit outside that fallback or of
  its own implementation or repair; a substitute for local tests; memory as repository state; GitHub mutation
  without an exact human action authorization; merge authority.
- **Anti-patterns:** trusting a report because it is detailed; merging on `mergeable` alone; issuing two
  writers at once; accepting one finding at a time from an auditor; shopping for an `ACCEPT`; asking again for a
  grant that is still valid; treating Dot memory as state.

### 2.2 ChatGPT Work

- **Best tasks:** substantial multi-step execution that genuinely needs a cloud browser/computer, many files,
  apps, or broad evidence collection.
- **Rules:** runs from a serious prompt with the same gates; its output is a claim until the controller
  verifies it; its delegated execution counts as authorship of what it produced; it never holds governance,
  accepted-state or merge authority and never runs a model the matrix does not assign.

### 2.3 Deep Research — external/current facts

- **Best tasks:** current exchange/Deribit APIs, fees, rate limits, funding, margin, liquidation,
  microstructure, custody/security/regulation, current framework or model/tool behavior,
  readiness/shadow/live standards, architecture benchmarks — load-bearing external facts.
- **Bad tasks:** repo/PR/CI state, threads, local tests, branch hygiene, routine implementation, and research Dot or
  the controller already answered to the needed standard.
- **Rules:** controller-orchestrated, read-only, advisory, primary sources first with dates and versions;
  conflicting facts and uncertainty stated; REPO_EVIDENCE / EXTERNAL_EVIDENCE / INFERENCE / UNKNOWN kept separate;
  never a gate waiver. The evidence standard decides, not the tool name: apply the one §24.9
  `RESEARCH_EVIDENCE_STANDARD` decision — is the fact load-bearing; does an existing packet from Dot, you or an
  earlier run suffice for the exact question (authoritative quality, applicable version and currentness, complete
  coverage, your verification, no contradiction or known staleness, repository applicability); only then research,
  and only the missing part. A sufficient packet is reused; a limited, stale, contradicted or incomplete one triggers
  Deep Research for what it lacks while the load-bearing fact stays unproven; a phase boundary or new decision alone
  forces no repeat.

### 2.4 Dot — persistent intelligence (advisory)

- **Best tasks:** recovering a past decision and its source, evidence and preflight preparation for the controller,
  obligation and contradiction tracking, bounded non-load-bearing research and efficiency observations (section 24.9).
- **Prompt:** objective, purpose, relevant sources, authorized access (exact folders, files or connectors), depth,
  evidence standard, deliverable, completion condition and escalation. Bounded background work states its
  completion. A read-only monitor that names its objective, scope, permitted sources, trigger, privacy limits,
  completion condition and escalation inside an applicable existing grant (§24.9 `BOUNDED_ADVISORY_MONITORING`)
  needs no new approval and ends at its completion condition; unrestricted, broad, higher-risk or out-of-scope
  monitoring, a new connector, broad local access or external transmission needs separate authority. No monitor
  dispatches a writer, auditor or trading action.
- **Rules:** findings are advisory inputs the controller verifies; Dot memory is a pointer, never authority or
  repository state, and stores no volatile state as a durable fact. Dot never dispatches a stage, mutates the
  repository, accepts, merges or formally audits (`DOT_FORMAL_AUDITOR=NO`, `DOT_PROTECTED_AUDITOR=NO`), and a claim
  about its backend model stays `UNPROVEN`. Its neutral evidence is no authorship and excludes no auditor; a material
  design contribution enters the authorship set with that unproven backend (§24.4). Its unavailability blocks no
  execution.

### 2.5 Claude Opus 5.5 — `PRIMARY_WRITER`

- **Best tasks:** complex semantic implementation, fail-closed artifact design, cross-module integration,
  mathematical contracts, producer-consumer-verifier closure, forensic debugging with long validation loops, the
  `ROOT_CAUSE_ESCAPE` implementation and a consolidated repair of a candidate, together with the repo-native
  navigation, mechanical, static-inspection, test-generation, local validation and CI-diagnosis work of that same
  task.
- **Prompt:** name the contract, affected entry points, invariants and negative cases. Give the validation ladder
  and publication authority. Fix an offered Opus 5.5 literal under §24.12 (`xhigh` where offered and appropriate,
  `max` only on a named trigger, otherwise an adequate native literal, no equivalence claim). Use the existing Opus
  playbook for implementation or a consolidated repair.

### 2.6 GPT-6.2 Astra — `SECONDARY_WRITER`

- **Prompt:** name the dependency chain, financial or authority boundary, and the negative case that would
  expose a broken link. For difficult repairs, supply the complete blocker set and require root-cause and
  regression evidence. Supply the same complete contract and validation, plus the §24.3 A–G controller record inside
  `MODEL_RUNTIME_PROOF`. For a continuation or takeover, give the exact starting state, the recorded ownership
  transfer and the writer preflight kind (§24.5 `WRITER_PREFLIGHT_KINDS`: the inherited in-scope diff, branch and any
  existing draft PR, the actual cumulative count and the publication authority), the completed and remaining
  construction and the validation already done. Prefer `xhigh`, `max`
  only on a named critical trigger, never `ultra`; a different supported native literal may be selected explicitly
  without an equivalence claim. For a CLI writer, name the literal config option and require proof this execution
  accepted it. For desktop, name the actual selector label and the §24.12 evidence path. Ask for the writer's
  separate session and checkout proof, then a scoped commit and exact-head handoff where authorized.
  [Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)

### 2.7 GPT-6.2 Sol — `PRIMARY_AUDITOR` (audit-only)

- **Best tasks:** the exhaustive fresh-context whole-contract audit and the whole-contract re-audit of every
  serious candidate (`GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1` standard); for protected work, including control-plane
  changes, the same execution is the protected T4 `CLASS_C_CROSS_CONTRACT` audit and terminal decision.
- **Bad tasks:** implementation, repair, routine GitHub status, CI polling, thread enumeration, repository
  archaeology and mechanical work — they belong to a writer or the controller and spend the allowance that buys
  independent judgment.
- **Rules:** `MODEL_ID_REQUIRED=gpt-6.2-sol` and thinking `ENABLED`, admitted on `PATH_A` or, where authorized,
  `PATH_B` (section 24.12); host labels written literally and never mapped (`Ultra` is never written as `max`). A
  protected audit requires `Ultra`, and an unexposed `Ultra` stops it for the controller to re-prove the host
  vocabulary; a non-protected audit requests `Ultra` by default and otherwise the available literal label the
  controller supplies, without that stop; `SPEED_MODE_DEFAULT=STANDARD`, Fast only on a recorded time-critical
  authorization and never as a correctness upgrade; `SOL_SUBAGENTS_DEFAULT=0`; runtime proof before substantive
  audit; never mutates; independence by authorship set and the path-specific model id (§24.4: the execution-proven
  actual id on `PATH_A`, the attested selected id on `PATH_B` with its limited assurance recorded); complete material
  P1/P2 collection
  under `AUDIT_MATERIALITY_BOUNDARY_V1` and `FINITE_AUDIT_RULE`. A first-audit P1/P2, or a confirmed
  `CI_GATE_BLOCKER` from a `REPAIR_ONLY` first audit, opens the consolidated repair; a genuine P1/P2 remaining after
  the re-audit leads to `FIXED_POINT_STOP` unless the controller records an applicable additional-repair grant. Its
  unavailability holds a protected gate on the frozen exact head unless an activated eligible secondary auditor is
  routed.
- **Efficiency (`SOL_AUDIT_USAGE_EFFICIENCY_V1`):** the prompt carries the controller's neutral preflight packet
  inside its canonical fields; the auditor re-proves its head once, reads from the changed files outward, reuses
  green exact-head evidence instead of rerunning the full suite for duplication, runs the re-audit delta-aware but
  whole-contract, and returns the `COMPACT_AUDIT_HANDOFF` with speed and usage telemetry when the host exposes them
  (`UNKNOWN` otherwise).

### 2.8 Claude Sonnet 5.5 — `SECONDARY_AUDITOR` candidate (dormant, audit-only)

- **Status:** not routable — `SECONDARY_AUDITOR_QUALIFICATION=UNPROVEN`, `SECONDARY_AUDITOR_ACTIVATION=NOT_COMPLETED`
  — until section 24.14 `MODEL_ROLE_QUALIFICATION_AND_ACTIVATION` completes. Never prompt it for a candidate audit
  before then, and never for its own introducing amendment.
- **Qualification prompt (step 3, separately authorized):** frozen read-only representative examples outside every
  candidate lifecycle; the controller's evaluation boundary; no reference answers; one fresh-context
  whole-contract verdict per example with evidence for every blocker; `PATH_A` runtime proof on the Claude host;
  the selected supported literal (`xhigh` where the host offers it, §24.12 `SECONDARY_AUDITOR_EFFORT_POLICY`);
  `STANDARD` speed; no write tools or authorship.
- **Audit prompt (after effective activation, within the activated scope; protected only when that scope is protected):** the same twelve fields and the same complete
  audit contract as the primary, with the full doctrine references, the neutral preflight packet, the exact head and
  the formal blocker inventory; emphasis on mathematical and temporal correctness, provenance, replay,
  engine-verifier equivalence and materiality. Never pass a writer's reasoning or an acceptance expectation. The
  effort is the literal its activation record qualified, never mapped to `Ultra`; a stage outside its effectively
  activated scope is not routed to it.

### Evaluation profiles outside the council

The controller may use these profiles to design a separate evaluation under §24.3 or a §24.14 qualification. Each
uses the same twelve fields. Name fixed inputs, a verifiable outcome and allowed tools. These examples grant no
candidate role. Effort and speed for an evaluation must be supported on the exact host, with the selected literals
and runtime/thinking evidence reported separately. A prospective profile cannot authorize an evaluation run.

| Model and question | What to put in the prompt |
|---|---|
| Claude Sonnet 5.5 (`claude-sonnet-5-5`), secondary auditor qualification (§24.14 `MODEL_ROLE_QUALIFICATION_AND_ACTIVATION`, step 3) | Frozen read-only representative examples covering the §24.14 coverage list, with independently established material defects, negative controls and clean paths; at least one whole-contract review. Withhold the source-grounded reference inventory. The selected supported literal, `STANDARD` speed, `PATH_A` admission under §24.12. Request one fresh-context whole-contract verdict per example with evidence for every blocker. Score misses and false findings for independent adjudication, exclude every implementing/repairing ID, and use comparable usage only where available. No writer profile exists for this id. |
| GPT-6.1 Terra (`gpt-6.1-terra`), mechanical or visual evidence | Supply an exact image or UI state, permitted observations/actions, expected output and independently checkable reference. Require a stop on ambiguous or missing inputs. Keep ordinary GitHub verification with the controller. Exclude repository writing, governance and audit. |

### 2.9 Superseded lanes

GPT-6.1 Sol (`gpt-6.1-sol`, the superseded primary auditor), GPT-6 Astra (`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT`)
and Codex GPT-5.6 Sol (`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_ROUTING`) are no crypto_core lane, default, fallback or
dependency, and their dated records are HISTORICAL. GPT-6.2 Astra (`gpt-6.2-astra`) is a different model id, routable
only as the secondary writer of section 2.6. The transitions that introduced earlier lanes are HISTORICAL records of
section 24.14. No superseded model ID receives a new prompt.

## 3. Shared serious prompt

Use one instance of this template. Put stage-specific inputs in their existing fields.

```text
TASK_INTENT: <one routed stage>
SEMANTIC_BOUNDARY: <contract, supported paths and completion condition>
STATE_PIN: <repository, base, head/tree, PR state and source of the snapshot>
MODEL_RUNTIME_PROOF: <routing header (role, model id, host, effort literal, fresh or retained context), §24.7 route
  admission for a candidate stage, host selection, required id/thinking, execution proof per §24.12>
ALLOWED_FILES: <exact scope or READ_ONLY>
INVARIANTS: <task-specific invariants and standing rails by reference>
BLOCKER_INVENTORY: <inherited identities and exact evidence, or NONE>
VALIDATION_MATRIX: <required local checks, remote gates and owners>
GITHUB_AUTHORIZATION: <exact actions, limits and applicable grants by source>
FORBIDDEN: <standing rails and stage-specific exclusions>
STOP_CONDITIONS: <evidence failures, scope and authority boundaries>
HANDOFF: <§24.6 packet, execution accounting and one next safe action>
```

- **Secondary implementation or repair:** under `MODEL_RUNTIME_PROOF` give the stage-specific A–G record,
  including A's reason and authority and F's basis. Ask for both that source and the actual pre-mutation proof in
  `HANDOFF`.
- **External decision:** put the §24.5 `APPROVAL_SOURCE_PACKET` in `STATE_PIN` and carry it into `HANDOFF`.
  Keep the direct grant and its limits in `GITHUB_AUTHORIZATION`. Link the exact accessible source to avoid
  replaying the surrounding conversation.
- **Audit:** place the §24.4 packet's check/thread snapshot and the authorship set in `STATE_PIN` and known findings
  in `BLOCKER_INVENTORY`. Request the complete material P1/P2 set in one read-only pass. For a `REPAIR_ONLY` first
  audit, add the eligibility record and failure classification and request `CI_GATE_BLOCKERS` separately. A
  replacement audit receives the same neutral packet and no earlier verdict.
- **Consolidated repair:** supply that entire blocker set, including confirmed `CI_GATE_BLOCKERS`, with the expected
  regression proof per defect; an additional repair also cites its exact-candidate grant, your eligible
  classification and the stable blocker identities.
- **Whole-contract re-audit:** supply both heads and inherited identities. Inspect the delta first, then the
  whole contract. Apply §24.8 to the result.
- **Root-cause escape:** the controller's architecture decision names the failed invariant, changed boundary
  and accepted starting point before a replacement implementation is routed.

## 4. Research packet and freshness

A CONTROLLER_TO_DEEP_RESEARCH packet carries the exact question, why current external facts are required, the
pinned repository state and files, primary-source requirements, prohibited weak sources, evidence buckets,
forbidden mutations and the expected output. Freshness follows the one §24.9 `RESEARCH_EVIDENCE_STANDARD`
decision: research is reused while the question, the relevant repository state and the source versions are
materially unchanged and it stays sufficient; an API/pricing/regulation/framework change refreshes the affected
part; before a current external decision is authorized, its currentness is re-checked for that decision and only
what fails is refreshed. The controller verifies repository
claims, inspects load-bearing citations, separates facts from inference, and converts accepted findings into
at most one bounded next-PR proposal — never merge authorization.

## 5. Non-regression

This guide changes prompting ergonomics only. It does not alter: one open PR; one repository writer; no
direct `main` push; standard merge only; explicit per-PR, exact-head human merge authorization; pending CI =
`NOT_READY`; current valid material P1/P2 threads block; an eligible independent protected audit for protected work;
post-merge verification; crypto_core-only scope; paper-first/fail-closed/deterministic rails; and the
validity of any open blocker until its own gates close it. A secondary route changes none of these: it takes the
replaced primary stage's slot, never adds a slot or a repair, and a writer never audits.
