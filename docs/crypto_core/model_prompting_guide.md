# crypto_core Model Prompting Guide

Durable authoring guide for the active council of `MINIMAL_OPERATIONAL_CONTROL_PLANE_KERNEL_V1` as amended by the
amendments listed in its header (`docs/crypto_core/agent_workflow.md` section 24 — the authority; this guide
teaches how to WRITE prompts for it, carries each role's projection only (§24.13 `CANONICAL_DECISION_OWNERSHIP`) and
never overrides it). Claude writer templates: `docs/crypto_core/agent_prompts/opus5_prompting_playbook.md`; Claude
audit-only profile: `CLAUDE.md`. `SECONDARY_WRITER` adapter: `.codex/skills/crypto-core-executor-fallback/SKILL.md`.
Research protocol: `docs/crypto_core/deep_research_protocol.md`. On any conflict, section 24 and the stricter safety
rule win. Nothing in this guide proves repository state or authorizes a merge.

Active council (section 24.3; each role routable only as §24.7 `ROLE_ASSIGNMENT_STATE` resolves it, and each named
unit's holder only as §24.7 `ROLE_SUCCESSION_RESOLUTION` or `CONTROLLER_ROLE_RESOLUTION` resolves it): the
`ACTIVE_CONTROLLER` — the ChatGPT controller, or Dot only after §24.14 `NAMED_SUCCESSOR_ACTIVATION` (read-only first,
`CONTROLLER_READONLY_FIRST_POLICY`); the `ACTIVE_PRIMARY_WRITER` — Claude Opus 5.5 (`claude-opus-5-5`), or Claude
Opus 5.6 (`claude-opus-5-6`) only once its unit is effective — as `PRIMARY_WRITER`; GPT-6.2 Astra (`gpt-6.2-astra`)
as `SECONDARY_WRITER`, routed only under §24.3 `SECONDARY_ROUTE_SELECTION`; the `ACTIVE_SOL_AUDITOR` as
`PRIMARY_AUDITOR` (resolved under §24.7 `SOL_ROUTE_STATE_RESOLUTION`: GPT-6.1 Sol, `gpt-6.1-sol`, for a verified
pre-activation state; GPT-6.2 Sol, `gpt-6.2-sol`, for a verified post-activation state after the named activation of
section 24.14; no route if unknown); Claude Sonnet 5.5 (`claude-sonnet-5-5`) as `SECONDARY_AUDITOR` candidate, DORMANT
per scope until §24.14 `SECONDARY_AUDITOR_SCOPE_ACTIVATION`, and Claude Sonnet 5.6 (`claude-sonnet-5-6`) in a scope only
once §24.14 `NAMED_SUCCESSOR_ACTIVATION` makes that scope's unit effective; ChatGPT Work; Dot
(`PERSISTENT_INTELLIGENCE`, advisory, and the named `CONTROLLER` successor); Deep Research. A unit's superseded holder
is never a fallback. GPT-6.1 Terra (`gpt-6.1-terra`) is `EVALUATION_ONLY`. Not routable, and never an automatic
fallback: GPT-6 Astra (`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT`); Codex GPT-5.6 Sol
(`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_ROUTING`); Claude Sonnet 5 (a different model id from `claude-sonnet-5-5`), Codex
GPT-5.6 Terra and Codex GPT-5.6 Luna (`NOT_IN_ACTIVE_COUNCIL`); Claude Opus 5 (`SUPERSEDED_BY_OPUS_5_5`); Claude Opus
4.8 (`SUPERSEDED_BY_OPUS_5`); Claude Fable 5 (`INACTIVE_EXPIRED_RETIRED`); Copilot (`INACTIVE_UNAVAILABLE`). Copilot-era
repository files are inactive compatibility material and never enter prompt construction.

## 1. Serious prompt shape

Every serious prompt uses the section 24.6 `SERIOUS_PROMPT_COMPILER` order: `TASK_INTENT`,
`SEMANTIC_BOUNDARY`, `STATE_PIN`, `MODEL_RUNTIME_PROOF`, `ALLOWED_FILES`, `INVARIANTS`, `BLOCKER_INVENTORY`,
`VALIDATION_MATRIX`, `GITHUB_AUTHORIZATION`, `FORBIDDEN`, `STOP_CONDITIONS`, `HANDOFF`. Authoring notes:

- `TASK_INTENT` comes first, one per prompt, and for a writer stage names its §24.5 `WRITER_ENTRY_DECISION` case with
  the `REMAINING_WORK` class and the settled-operations proof it rests on; never an implementation together with its
  own independent audit.
- `SEMANTIC_BOUNDARY` names the one contract the PR closes as the largest safe semantic closure (section
  24.8) — never a file-count or LOC target.
- `STATE_PIN` carries exact SHAs, branch, PR and open-PR count; the writer binds its local base/head/tree and the
  start state of its entry case to the controller’s remote proof.
- `MODEL_RUNTIME_PROOF` carries the compact section 24.12 runtime block and requirements (`MODEL_ID_REQUIRED`,
  required thinking, the fixed literal effort, the admission path), with the host label written literally, and the
  stage's row of §24.12 `RUNTIME_ASSURANCE_TABLE`, which alone states what that role proves and what may stay
  `UNKNOWN`. A stage routed under `SECONDARY_ROUTE_SELECTION` also carries its case, reason and grant.
- `BLOCKER_INVENTORY` names inherited blockers by semantic defect (identity survives renames) and, for a repair
  or re-audit, the complete audited P1/P2 set.
- `VALIDATION_MATRIX` is exact and names the §24.5 `VALIDATION_LADDER_DECISION` case of the expected changed scope —
  the Markdown ladder for a Markdown-only implementation or repair, the full product ladder otherwise; the full
  crypto_core suite runs only via `run_full_tests_logged.ps1`.
- `GITHUB_AUTHORIZATION` lists authorized and not-authorized actions separately; merge is never implied.
- `HANDOFF` requires `AGENT_OS_HANDOFF_V1` with the controller-pinned actual cumulative specialist execution count
  and exactly one next safe action.
- Carry the domain profile (`CRYPTO_CORE_DOMAIN_OPERATING_PROFILE`, section 24.2) and every standing rail;
  shortening a prompt never drops a stop condition, invariant, permission boundary or validation gate.
- Compact by reference (`PROMPT_COMPACTION_V1`, section 24.6): cite the repository doctrine instead of pasting
  it; keep the twelve top-level fields in their canonical order, with every required dynamic value inside its own
  field (state in `STATE_PIN`, runtime requests in `MODEL_RUNTIME_PROOF`, blocker identities in
  `BLOCKER_INVENTORY`); keep each field to the task-specific material it needs — no history replay, no giant logs
  (failure tails only), no redundant prose. Cache friendliness comes from stable doctrine and template references
  and minimal repeated prose, never from moving a required field; no prompt or report claims a cache hit or a
  measured saving.

## 2. Role-by-role rules

### 2.1 ChatGPT controller

- **Holder:** this section binds the `ACTIVE_CONTROLLER` (§24.3), which every would-be controller resolves under §24.7
  `CONTROLLER_ROLE_RESOLUTION` before each controller act and records with it: the ChatGPT controller as incumbent, or
  Dot only after §24.14 `NAMED_SUCCESSOR_ACTIVATION` and §24.7 `CONTROLLER_ROLE_TRANSFER`, and then only within its
  demonstrated capabilities, research orchestration (§24.9) included. Exactly one acts; an unresolved, pending or
  vacant controller unit holds every act except read-only state proof, its own pending decision's publication,
  verification, abort or lapse, the read-only vacancy verification and its custody recovery (§24.7); the non-protected
  fallback audit stays the ChatGPT controller's alone, and only while it holds the role.
- **Owns:** routing; architecture adjudication; serious prompt compilation; evidence judgement and
  contradiction detection against live GitHub/terminal proof; `CONTROLLER_ACCEPTED_STATE` with its
  execution-ownership record (§24.5); merge-readiness judgement; exactly one next action.
- **Decision order (§24.13 `DECISION_COMPOSITION`):** compose each stage in its acyclic row order — policy and route
  state, authority, ownership, operation disposition and terminal ownership, remaining work, audit route
  eligibility, route admission, accounting, writer entry, secondary and protected routing, dispatch — then leave
  runtime admission, an auditor's `AUDIT_SESSION_ADMISSION` and mutation permission to the executing session; a row
  consumes only earlier rows or recorded results of completed earlier instances.
- **Budget duty (§24.8 `PROMPT_BUDGET`, `STAGE_ACCOUNTING`):** target the fewest specialist executions (2 clean,
  4 repaired, one `NORMAL_RECOVERY_RESERVE` slot, ceiling 5; beyond it only a human `BUDGET_EXTENSION` for the exact
  candidate) and count them per PR lifecycle — governance operations (state proof, CI/status reads, adjudication,
  merge-readiness, the authorization request, merge, post-merge verification, fresh-chat acceptance) and an
  administrative publication recovery do not count; never hide specialist work inside governance; run
  `CONTINUATION_BUDGET_CHECK` before any continuation, replacement or later required stage, recording the actual
  count, the outstanding ordinary stages, the reserve unused or spent, the remaining capacity and any extension
  (spending the reserve exhausts only that one-use privilege; a valid replacement's verdict stands in for the one it
  replaces, so the stages that still fit continue, or a clean one goes to closeout); adjudicate a disputed severity
  under
  `AUDIT_MATERIALITY_BOUNDARY_V1`; after a re-audit with material P1/P2, classify the remainder and recommend one
  §24.8 `REPAIR_PATH_DECISION` outcome; open a new attempt only through a `TASK_INTENT=ARCHITECTURE`
  `ROOT_CAUSE_ESCAPE` decision.
- **Audit routing:** type each nominated route on pre-dispatch evidence only, keeping the three §24.4 results
  apart: structural `AUDIT_ROUTE_ELIGIBILITY` first (resolved core route, every material author resolved, the
  nominated id outside the `MATERIAL_AUTHOR_SET`, the role or scope effective for the protection class), then
  `AUDIT_ROUTE_CAPABILITY` (supported host, required literal, assurance path) and `AUDIT_ROUTE_AVAILABILITY`;
  hold the audit while any material author is `UNRESOLVED`; they permit conditional dispatch only,
  and the dispatched session's `AUDIT_SESSION_ADMISSION` (runtime and its path's `INDEPENDENCE_ASSURANCE` row) is
  never your input; apply §24.7 `COMMON_AUDITOR_ROUTE_ADMISSION` to every
  new candidate stage, writer stages included; route to the `ACTIVE_SOL_AUDITOR` with the compact
  `SOL_AUDIT_PREFLIGHT_PACKET`, or to a `SECONDARY_AUDITOR` within an `EFFECTIVE` scope under
  `SECONDARY_ROUTE_SELECTION`; route every audit only by the one §24.3 `PROTECTED_AUDIT_ROUTES` case (`P0`–`P5`,
  keyed by the primary's typed state; a primary without `Ultra` is a `P2` limitation that never blocks a granted,
  `DISPATCHABLE` secondary), otherwise it holds, waits on the frozen exact head or stops with proof, as that case
  states. For a non-protected candidate only, in the `P2` case — reason recorded — the controller audits as the last
  resort: it, including through ChatGPT Work,
  neither implemented nor repaired the candidate; fresh pinned-head READ_ONLY; complete blocker collection with
  evidence; zero mutation; never a protected audit. No independent eligible reviewer → `STOP_WITH_PROOF`. A change
  that introduces an amendment is audited under section 24 and the adapters of its base, modified only by the direct
  external human decisions in its `APPROVAL_SOURCE_PACKET` (§24.14 `DUAL_ROUTE_ADOPTION_TRANSITION`).
- **Audit admission:** for a `PATH_B` audit, record the human selection attestation and an explicit admission
  decision naming the residual assurance limitation; for a `CANDIDATE_SPECIFIC_AUDITOR_ADMISSION`, record every
  condition of section 24.12 — the attributable decision, its named candidate, stage and exact head, the direct
  session-bound selection before substance, the literal effort, the fresh READ_ONLY context, every material author
  resolved on `PATH_A`, the named `UNKNOWN` fields and the disclosed gap with its section 24.4
  `INDEPENDENCE_ASSURANCE` row. Classify every failing
  required check (`CANDIDATE_SEMANTIC_DEFECT`, `CI_GATE_BLOCKER`, `INFRASTRUCTURE_FAILURE`,
  `UNCONFIRMED_OR_UNCLASSIFIED`) and admit a first `REPAIR_ONLY` audit only on the ten section 24.4 eligibility
  conditions (condition 9: a conditional primary or secondary dispatch case on pre-dispatch evidence); otherwise wait
  for terminal green CI.
- **Secondary routing (§24.3 `SECONDARY_ROUTE_SELECTION`):** at a stage boundary, record exactly one case, decided
  on pre-dispatch evidence only. Record the route reason truthfully by class — a primary limitation, for an audit the
  primary's author exclusion, or a preference recorded as a preference, never as a failure — with the primary's own
  limit message or a current attributable firsthand human statement as evidence, reused while current; demand no
  primary retry or duplicate proof. Route only with an applicable human grant (§24.5 `GRANT_APPLICABILITY`). For a
  `SECONDARY_WRITER` stage put the attributable §24.3 A–G decisions in `MODEL_RUNTIME_PROOF` in this order: A, the
  route reason with its evidence and the grant (an input of the decision, never its output); C; your D host record;
  F, why the named writer can finish this scope and validation; G, the verified route state, its origin and the
  resolved `ACTIVE_SOL_AUDITOR` from §24.7 `COMMON_AUDITOR_ROUTE_ADMISSION`, the actual material authors, the labelled
  projection that adds the nominated executor id, and one witness with its host, literal and path: an audit route the
  protection class permits (for protected work a member of the `ELIGIBLE_PROTECTED_ROUTE_SET` of §24.3
  `PROTECTED_AUDIT_ROUTES`) that is itself both structurally `ELIGIBLE` against that projection and technically
  `CAPABLE`. G fails without that witness or while the route is unresolved, whatever A–F or a waiver show; the later
  audit stage's availability, grant and session admission are never its inputs. Then derive the case from them, and B
  records `R1_ROUTE_SECONDARY`. A missing grant gives `R2_NO_APPLICABLE_GRANT`, a held or failed G
  `R3_SECONDARY_NOT_ROUTABLE`. Leave executing-session D and E confirmation to the writer before mutation (§24.5
  `MUTATION_PERMISSION`); a failed confirmation or a known contradiction of the A–G record returns the stage to you as
  new evidence. A proven effort conflict proceeds only under §24.12
  `EFFORT_MISMATCH_WAIVER`: record the human waiver's binding and your sufficiency judgement with F before mutation;
  it never fills D or E.
- **Writer entry (§24.5 `WRITER_ENTRY_DECISION`):** first prove `CANDIDATE_OPERATIONS_SETTLED` (§24.5
  `OPERATION_DISPOSITION`; a pending or unknown operation holds the stage), then classify `REMAINING_WORK` and derive
  the case from the ownership record and that class. A retained same execution resuming in its context does whatever
  remains, publication included, with no transfer and no new slot. For an `AUTHORIZED_CONTINUATION` (construction,
  validation or commit left), first end the predecessor's ownership and record the complete
  `EXECUTION_OWNERSHIP_TRANSFER`. Treat an earlier execution as terminal only under §24.5 `TERMINAL_OWNERSHIP`
  (`ENDED`, or `TRANSFERRED` by a completed transfer, operations settled; never relabelled). A dispatch that stopped
  before substance is recorded `ENDED` with count 0, so the stage's next launch is `FIRST_START` or `REPAIR`, never a
  continuation; a resumed or continued repair stage carries its exact preserved or transferred state and stays the
  one repair. When only publication of an ended writer's validated commit remains, route
  `ADMINISTRATIVE_PUBLICATION_RECOVERY` (`P0` push and the missing draft, `P1` draft, `P2` no mutation, `PX` stop) with
  its authority and no construction scope, never a new substantive execution.
- **Activations:** follow §24.14 `GPT62_SOL_SUCCESSOR_ACTIVATION`, separately per scope
  `SECONDARY_AUDITOR_SCOPE_ACTIVATION`, and separately per unit `NAMED_SUCCESSOR_ACTIVATION` (for U4 with §24.7
  `CONTROLLER_ROLE_TRANSFER`) exactly; decide only when every pre-decision input holds — the current resolved
  route state, applicable activation authority, qualification adjudicated against the frozen rubric, a proven
  `QUIESCENT_ACTIVATION_BOUNDARY` (no open candidate PR, no `ACTIVE` or `RESUMABLE` candidate execution on your record
  and every candidate operation settled, ended executions' included), available publication sources and no material
  contradiction — and re-check that authority at publication and at the fresh verification (expiry, revocation or
  contradiction first returns the scope or unit to `QUALIFIED` or `REVOKED`); publish the record in the accepted handoff
  chain and change only that decision's own line in each mandatory source (a Sonnet succession never rewrites the
  incumbent's scope line); while a decision is pending, dispatch only to the holder that §24.7
  `S1_PUBLICATION_PENDING` names (a verified incumbent, never the decided holder or a successor under revocation) and
  to the activated route only after a fresh context has verified it; for U4
  apply the §24.7 freeze, its bounded abort and rollback, and the custody recovery that restores the incumbent without a
  quiescent boundary — reconciling only the attributable effects of its carried operations against its unamended
  record, ending at a terminal lapse when its authority does, and leaving a vacated U4 to the read-only vacancy
  verification and an unresolved one in `S0`, never to a holder; carry `SOL_ROUTE_STATE`, the other role assignment
  states and the four `NAMED_SUCCESSION_RECORD` unit entries in every accepted handoff; never credit one id, scope or
  holder with another's qualification or execution; report an upgrade incomplete when qualification fails or stops.
- **Adoption and setup closure (§24.14):** drive `ADOPTION_SEQUENCE` step by step, with the complete closeout evidence
  of its step 3 and the route-origin and authority sources of its step 6 — synchronization is an input to adoption,
  never its consequence; check the Project Instructions computationally against `PROJECT_INSTRUCTIONS_PUBLICATION` for
  every state they can take; derive `SETUP_STATUS` only under `SETUP_CLOSURE_DECISION`: every mandatory obligation
  discharged, with a `HOST_SETUP_VERIFICATION` for each host on which an adopted role is routable, and each requested
  secondary-auditor scope `EFFECTIVE` or explicitly deferred by the human; report a requested named-unit upgrade
  (§24.7) as a closure gap with its honest state, never as a reason to hold product routing or to ask for its
  disposition (§24.14 `PRODUCT_ROUTING_ELIGIBILITY`).
- **Research (§24.9 `RESEARCH_SUFFICIENCY_DECISION`):** decide the case before any research; reuse sufficient verified
  evidence; give Dot only bounded assignments under the §24.9 profile.
- **Prompt safety (`CONTROLLER_PROMPT_SAFETY_AND_SCOPE_V1`, section 24.6):** compile legitimate, explicitly scoped
  tasks with stable authority references; never request hidden reasoning, credentials or unrelated session data;
  on a platform restriction, collect only safely reportable state, mark the work `INCOMPLETE` and never rephrase,
  obfuscate or switch models to get around it.
- **Usage duty (`SOL_AUDIT_USAGE_EFFICIENCY_V1`):** spend audit allowance on independent judgment only — do every
  status read, CI poll, thread enumeration and preflight step around an audit yourself; never inflate an audit
  prompt; never narrow, shorten or fragment an audit to save allowance.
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
  readiness/shadow/live standards, architecture benchmarks — when §24.9 returns `DEEP_RESEARCH_REQUIRED`.
- **Bad tasks:** repo/PR/CI state, threads, local tests, branch hygiene, routine implementation.
- **Rules:** orchestrated by the `ACTIVE_CONTROLLER` (Dot only within its demonstrated §24.14 research capability),
  read-only, advisory, primary sources first with dates; REPO_EVIDENCE / EXTERNAL_EVIDENCE / INFERENCE / UNKNOWN kept
  separate; never a gate waiver or controller authority.

### 2.4 Claude Opus 5.5 — `PRIMARY_WRITER` (Opus 5.6 after its activation)

- **Best tasks:** complex semantic implementation, fail-closed artifact design, cross-module integration,
  forensic debugging with long validation loops, the `ROOT_CAUSE_ESCAPE` implementation and every repair stage §24.8
  `REPAIR_PATH_DECISION` admits, together with the repo-native navigation, mechanical, static-inspection,
  test-generation, local validation and CI-diagnosis work of that same task.
- **Prompt:** name the entry case and remaining work, the contract, affected entry points, invariants and negative
  cases. Give the §24.5 `VALIDATION_LADDER_DECISION` case and publication authority. Name the resolved
  `ACTIVE_PRIMARY_WRITER` as the exact `MODEL_ID_REQUIRED` (`claude-opus-5-5`, or `claude-opus-5-6` only once U1 is
  effective; a `claude-opus-5-6` qualification only under its §24.14 grant). Fix an offered literal for that id
  under §24.12 `CLAUDE_EFFORT_POLICY` (`xhigh` where offered and appropriate, otherwise an adequate native literal, no
  equivalence claim). Use the Opus playbook templates.

### 2.5 GPT-6.2 Astra — `SECONDARY_WRITER`

- **Prompt:** name the entry case and remaining work, the dependency chain, financial or authority boundary, and the
  negative case that would expose a broken link. For difficult repairs, supply the complete blocker set and require
  root-cause and regression evidence. Supply the same complete contract and validation, plus the route case, reason,
  grant and §24.3 A–G controller record inside `MODEL_RUNTIME_PROOF`. Prefer `xhigh`, `max` only on a named critical
  trigger, never `ultra`; a different supported native literal may be selected explicitly without an equivalence
  claim. For a CLI writer, name the literal config option and require proof this execution accepted it. For desktop,
  name the actual selector label and the §24.12 evidence path. Ask for the writer's separate session and checkout
  proof; then, for a substantive case, only the construction, validation, scoped commit and publication its proven
  state still needs; for `ADMINISTRATIVE_PUBLICATION_RECOVERY`, only its case's push or draft PR, with no commit; and
  an exact-head handoff. [Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)

### 2.6 Active Sol auditor (GPT-6.1 Sol; GPT-6.2 Sol after activation) — `PRIMARY_AUDITOR`

- **Best tasks:** the exhaustive fresh-context whole-contract audit and each whole-contract re-audit of every
  serious candidate routed to it (`GPT61_SOL_UNIFIED_INDEPENDENT_AUDIT_V1`); for protected work, including
  control-plane changes, the same execution is the protected T4 `CLASS_C_CROSS_CONTRACT` audit and terminal decision
  on the primary route of §24.3 `PROTECTED_AUDIT_ROUTES`.
- **Bad tasks:** implementation, repair, routine GitHub status, CI polling, thread enumeration, repository
  archaeology and mechanical work — they belong to the writer or the controller and spend the allowance that buys
  independent judgment.
- **Rules:** `MODEL_ID_REQUIRED` is the active Sol auditor's id and thinking `ENABLED`, admitted on its §24.12
  `RUNTIME_ASSURANCE_TABLE` row (`PATH_A`, `PATH_B` where authorized, or a named candidate-specific admission); host
  labels written literally and never mapped (`Ultra` is never written as `max`). A protected audit requires `Ultra`,
  and an unexposed `Ultra` stops it for the controller to re-prove the host vocabulary; a non-protected audit
  requests `Ultra` by default and otherwise the available literal label the controller supplies, without that stop;
  `SPEED_MODE_DEFAULT=STANDARD`, Fast only on a recorded time-critical authorization and never as a correctness
  upgrade; `SOL_SUBAGENTS_DEFAULT=0`; never mutates; dispatched by a §24.3 `PROTECTED_AUDIT_ROUTES` case on the
  route's typed pre-dispatch results, it passes `AUDIT_SESSION_ADMISSION` (runtime proof and independence on its
  §24.4 row) before substantive audit, and on a retained resumption re-proves it and continues its blocker collection;
  complete material P1/P2 collection under `AUDIT_MATERIALITY_BOUNDARY_V1` and `FINITE_AUDIT_RULE`. A
  first-audit P1/P2, or a confirmed `CI_GATE_BLOCKER` from a `REPAIR_ONLY` first audit, opens the consolidated
  repair; material P1/P2 after a re-audit goes to §24.8 `REPAIR_PATH_DECISION` (default `FIXED_POINT_STOP`).
- **Efficiency (`SOL_AUDIT_USAGE_EFFICIENCY_V1`):** the prompt carries the controller's preflight packet inside its
  canonical fields; the auditor re-proves its head once, reads from the changed files outward, reuses green exact-head
  evidence instead of rerunning the full suite for duplication, runs each re-audit delta-aware but whole-contract, and
  returns the `COMPACT_AUDIT_HANDOFF` with speed and usage telemetry when the host exposes them (`UNKNOWN` otherwise).

### 2.7 Claude Sonnet 5.5 — `SECONDARY_AUDITOR` candidate (audit-only; Sonnet 5.6 per scope after its activation)

- **Before a scope is `EFFECTIVE`:** only a separately authorized bounded qualification of that scope (§24.14
  `SECONDARY_AUDITOR_SCOPE_ACTIVATION` step 3, or for `claude-sonnet-5-6` `NAMED_SUCCESSOR_ACTIVATION` step 3; see
  the table below).
- **Audit prompt, within an `EFFECTIVE` scope:** the same twelve fields as a Sol audit, with `TASK_INTENT` `AUDIT` or
  `REAUDIT`, the route case, reason and grant, `MODEL_ID_REQUIRED` = the scope's resolved holder (`claude-sonnet-5-5`,
  or `claude-sonnet-5-6` once that scope's unit is effective), `PATH_A` only, the literal of
  §24.12 `SECONDARY_AUDITOR_EFFORT_POLICY` (never `Ultra`), `ALLOWED_FILES: READ_ONLY`, the material author set and
  the preflight packet with the route's `PROTECTED_AUDIT_ROUTES` case and typed results; protected work only as the
  secondary route of §24.3 `PROTECTED_AUDIT_ROUTES` within an `EFFECTIVE` `PROTECTED` scope. The session passes §24.4
  `AUDIT_SESSION_ADMISSION` before substance. Request the complete material
  P1/P2 set and the `COMPACT_AUDIT_HANDOFF` with the admission result and independence row.

### 2.8 Dot — `PERSISTENT_INTELLIGENCE`

- **Assignment:** name the objective, sources, access, deliverable, materiality, completion condition, escalation,
  privacy limits and forbidden actions (§24.9 `PERSISTENT_INTELLIGENCE_PROFILE`); a read-only monitor names its
  trigger and completion condition.
- **Use:** verify its output like any claim; material reuse of its text makes Dot a material author (§24.4), and its
  backend stays `UNRESOLVED` unless execution-proven, which holds every audit route.
- **Controller successor (unit U4):** only a separately authorized bounded capability qualification under §24.14
  `CONTROLLER_CAPABILITY_RUBRIC` until activation and §24.7 `CONTROLLER_ROLE_TRANSFER`; then the `ACTIVE_CONTROLLER`
  within its demonstrated capabilities, backend identity possibly `UNKNOWN`. Never an audit (the fallback included),
  implementation, concealed authorship, a substitute for a human decision, a scheduler, unrestricted delegation,
  automatic mutation, or merge, readiness, credential or capital authority; its advisory work is never a controller
  act.

### Evaluation profiles outside the council

The controller may use these profiles to design a separate evaluation under §24.3 or §24.14. Each uses the same
twelve fields. Name fixed inputs, a verifiable outcome and allowed tools. These examples grant no candidate role.
Effort and speed for an evaluation must be supported on the exact host, with the selected literals and
runtime/thinking evidence reported separately. A prospective profile cannot authorize an evaluation run.

| Model and question | What to put in the prompt |
|---|---|
| GPT-6.2 Sol (`gpt-6.2-sol`), successor auditor qualification (§24.14 `GPT62_SOL_SUCCESSOR_ACTIVATION`, step 5) | Frozen read-only representative examples with independently established material defects, negative controls and clean paths; at least one whole-contract review. Withhold the source-grounded reference inventory. Literal `Ultra`, `STANDARD` speed, runtime admission under §24.12. Request one fresh-context whole-contract verdict per example with evidence for every blocker. Score misses and false findings, exclude every implementing/repairing ID, examine shared-family misses, and use comparable usage only where available. No executor profile exists for any Sol id. |
| Claude Sonnet 5.5 (`claude-sonnet-5-5`), secondary-auditor qualification per scope (§24.14 `SECONDARY_AUDITOR_SCOPE_ACTIVATION`, step 3) | Frozen read-only representative cases for the one scope (protected cases for `PROTECTED`) under the §24.14 frozen rubric: reference findings, seeded defects, controls, severity and acceptance criteria frozen before execution and withheld; every mandatory dimension covered (whole-contract review, known material P1/P2, negative controls, false-positive discrimination, mathematics, `Decimal`/`Fraction`, fees and funding, temporal order, point-in-time availability, prefix invariance, replay, digests, canonical serialization, provenance, duplicates, fail-closed transitions, state and authority boundaries, engine-verifier equivalence, governance and ownership, supported-path materiality, complete blocker collection); never a digest-only or governance-only set. `PATH_A` at the §24.12 `SECONDARY_AUDITOR_EFFORT_POLICY` literal (`xhigh`, unless the grant or its bounded recovery decision names another supported literal of that host with a recorded reason — an adequate one where `xhigh` is not offered, or a justified higher one); no literal relaxes the rubric or a mandatory dimension; a fresh audit-only session; plan mode or a UI label never proves READ_ONLY independence. Never coach with expected answers; return findings for independent adjudication of every predetermined defect. |
| Claude Opus 5.6 (`claude-opus-5-6`), writer qualification (§24.14 `NAMED_SUCCESSOR_ACTIVATION` U1, step 3) | Frozen bounded crypto_core implementation and repair cases on an isolated checkout at a pinned revision, with no push, PR or publication; reference outcomes withheld; `PATH_A` at the §24.12 `CLAUDE_EFFORT_POLICY` literal with `MODEL_ACTUAL=claude-opus-5-6` on execution evidence; tree-bound validation through the logged wrappers; return the diff and evidence for independent adjudication of every predetermined requirement. No credit from `claude-opus-5-5`. |
| Claude Sonnet 5.6 (`claude-sonnet-5-6`), secondary-auditor qualification per scope (§24.14 `NAMED_SUCCESSOR_ACTIVATION` U2 or U3, step 3) | As the Claude Sonnet 5.5 row, on fresh cases that neither Sonnet id has seen, at the §24.12 `SECONDARY_AUDITOR_EFFORT_POLICY` literal with `MODEL_ACTUAL=claude-sonnet-5-6`; one scope per qualification, and no credit from `claude-sonnet-5-5` or the other scope. |
| Dot, controller capability qualification (§24.14 `CONTROLLER_CAPABILITY_RUBRIC`, U4 step 3) | One positive case and one adjacent negative control for each of the eleven capabilities (research orchestration with an unavailable-access control included), frozen before execution with reference outcomes withheld; Dot demonstrates each itself on primary evidence; operation-class demonstrations only on reversible non-candidate targets the grant names; record each capability as demonstrated or not, never as claimed; adjudication by a fresh execution that is neither Dot nor the ChatGPT controller. |
| GPT-6.1 Terra (`gpt-6.1-terra`), mechanical or visual evidence | Supply an exact image or UI state, permitted observations/actions, expected output and independently checkable reference. Require a stop on ambiguous or missing inputs. Keep ordinary GitHub verification with the controller. Exclude repository writing, governance and audit. |

### 2.9 Superseded lanes

GPT-6 Astra (`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_AUDIT`) and Codex GPT-5.6 Sol
(`SUPERSEDED_FOR_ACTIVE_CRYPTO_CORE_ROUTING`) are no crypto_core lane, default, fallback or dependency, and their
dated records are HISTORICAL. GPT-6.2 Astra (`gpt-6.2-astra`) is a different model id, routable only as the
`SECONDARY_WRITER` of section 2.5. Neither superseded model ID receives a new prompt. A named unit's replaced holder
(§24.3: Claude Opus 5.5, Claude Sonnet 5.5 for one scope, or the ChatGPT controller) is superseded for that unit only
and receives no prompt in that role unless a separately authorized §24.7 recovery restores it.

## 3. Shared serious prompt

Use one instance of this template. Put stage-specific inputs in their existing fields.

```text
TASK_INTENT: <one routed stage; for a writer, its §24.5 entry case and remaining-work class>
SEMANTIC_BOUNDARY: <contract, supported paths and completion condition>
STATE_PIN: <repository, base, head/tree, PR state and source of the snapshot>
MODEL_RUNTIME_PROOF: <route and §24.3 case, §24.7 route admission for a candidate stage, host selection,
  required id/thinking, the §24.12 row and its execution proof>
ALLOWED_FILES: <exact scope or READ_ONLY>
INVARIANTS: <task-specific invariants and standing rails by reference>
BLOCKER_INVENTORY: <inherited identities and exact evidence, or NONE>
VALIDATION_MATRIX: <the §24.5 ladder case, required local checks, remote gates and owners>
GITHUB_AUTHORIZATION: <exact actions and limits>
FORBIDDEN: <standing rails and stage-specific exclusions>
STOP_CONDITIONS: <evidence failures, scope and authority boundaries>
HANDOFF: <§24.6 packet, controller-pinned actual cumulative count and one next safe action>
```

- **Secondary-routed writer stage:** under `MODEL_RUNTIME_PROOF` give the `SECONDARY_ROUTE_SELECTION` case, reason,
  grant and the stage-specific A–G record, including F's basis. Ask for both that source and the actual pre-mutation
  proof in `HANDOFF`.
- **Administrative publication recovery:** `TASK_INTENT` names `ADMINISTRATIVE_PUBLICATION_RECOVERY`; `STATE_PIN`
  carries the ended execution's validated commit, tree, branch, publication state and settled operations;
  `ALLOWED_FILES: NONE`;
  `GITHUB_AUTHORIZATION` grants only the push and the draft PR its case needs; `HANDOFF` names the case.
- **External decision:** put the §24.5 `APPROVAL_SOURCE_PACKET` in `STATE_PIN` and carry it into `HANDOFF`.
  Keep the direct grant and its limits in `GITHUB_AUTHORIZATION`. Link the exact accessible source to avoid
  replaying the surrounding conversation.
- **Audit:** place the §24.4 packet's check/thread snapshot and the material author set in `STATE_PIN` and known
  findings in `BLOCKER_INVENTORY`. Request the complete material P1/P2 set in one read-only pass. For a `REPAIR_ONLY`
  first audit, add the eligibility record and failure classification and request `CI_GATE_BLOCKERS` separately.
- **Repair:** name the §24.8 `REPAIR_PATH_DECISION` case (a valid complete first audit with material P1/P2, a valid
  `REPAIR_ONLY` first audit with a confirmed `CI_GATE_BLOCKER`, or after a re-audit an
  `ADDITIONAL_REPAIR_AND_REAUDIT` grant) and supply that entire blocker set, including confirmed `CI_GATE_BLOCKERS`,
  with the expected regression proof per defect.
- **Whole-contract re-audit:** supply both heads and inherited identities. Inspect the delta first, then the
  whole contract. The controller applies §24.8 `REPAIR_PATH_DECISION` to the result.
- **Root-cause escape:** the controller's architecture decision names the failed invariant, changed boundary
  and accepted starting point before a replacement implementation is routed.

## 4. Research packet and freshness

Research runs only when §24.9 `RESEARCH_SUFFICIENCY_DECISION` returns `ROUTINE_RESEARCH` or
`DEEP_RESEARCH_REQUIRED`. A CONTROLLER_TO_DEEP_RESEARCH packet carries the exact question, why current external facts
are required, the pinned repository state and files, primary-source requirements, prohibited weak sources, evidence
buckets, forbidden mutations and the expected output. Verified evidence is reused while its source quality, date and
source versions remain acceptable for the fact class, it applies to the current question and repository state, and no
conflicting evidence is known — also when a current external decision is being authorized; it is refreshed when it
is stale for its fact class, conflicting or carries a load-bearing `UNKNOWN`. The controller verifies repository
claims, inspects load-bearing citations, separates facts from inference, and converts accepted findings into at most
one bounded next-PR proposal — never merge authorization.

## 5. Non-regression

This guide changes prompting ergonomics only. It does not alter: one open PR; one repository writer; no
direct `main` push; standard merge only; explicit per-PR, exact-head human merge authorization; pending CI =
`NOT_READY`; current valid material P1/P2 threads block; `PROTECTED_AUDIT_ROUTES` for protected work;
post-merge verification; crypto_core-only scope; paper-first/fail-closed/deterministic rails; and the
validity of any open blocker until its own gates close it. A secondary route changes none of these: it takes the
replaced stage's slot and never adds a slot or a repair.
