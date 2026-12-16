# S1 Unified Protective Doctrine Adoption V1

> Adoption record of three human decisions for the governed paper path of `LIMITED_S1_PAPER_V1`, scope
> `S1_INTRADAY / FAMILY_B`, contract `S1_UNIFIED_PROTECTIVE_DOCTRINE_ADOPTION_V1`: `S1_TRAILING_STOP_METHOD_DECISION_V1`
> r1 (HC-11a and DEC-9), `S1_PROTECTIVE_REDUCTION_METHOD_DECISION_V1` r1 (HC-11b) and
> `S1_PROTECTIVE_EXIT_METHOD_DECISION_V1` r1 (HC-11e). It adopts them together, as Tier III construction methodology,
> because they describe one path: when protection triggers, how much of the position must be closed, and how that exit
> is simulated, attributed and proven offline. It implements nothing and admits nothing. Accepted main constructs no
> trailing stop, no partial reduction and no nonurgent protective child, no DEC-1 production authority and no source is
> approved, and every governed S1 entry stays refused (sections 7 and 8).

## 0. Status, source and reading rules

### 0.1 Status and effect

- **Adoption merge.** This document and its phase-map entry (section 25) take effect together, and only when four things
  hold: this change has passed its own independent protected acceptance audit by the `ACTIVE_SOL_AUDITOR`
  (`docs/crypto_core/agent_workflow.md` sections 24.3 and 24.4) with the required exact-head CI; the human has
  separately authorized its standard merge by naming the pull request, its exact head and the merge command (section
  24.5); that merge is done; and post-merge verification proves that `main` holds both changed files byte for byte as at
  that head. Until then this document has no force: the records it names bind as written, and HC-11a, HC-11b, HC-11e and
  DEC-9 stay pending.
- **Role.** This document holds the three decision records (sections 1 and 2), the methods they adopt (section 3), one
  integrated reading of them with the accepted protective doctrine (section 4), the forward-only supersession (section
  5), worked readings (section 6), what stays open (sections 7 and 8) and the traceability of every clause and
  requirement (section 9). It adds no doctrine beyond the decisions.
- **Precedence.** Between this document and PRDV4, PRDV4 governs. Between the quoted decisions of section 2 and any
  other text of this document, the quoted decisions govern. Between this document and the companion, the HC-11 record or
  the HD-04 record, this document governs HC-11a, HC-11b, HC-11e, DEC-9 and the extensions listed in section 5.2 only;
  every other text of those records binds as written. Between two safety rules the stricter one applies.
- **Tier.** III methodology: the decisions as decided, for construction only, under `LIMITED_S1_PAPER_V1`. IV
  implementation: not authorized.
- **Forward-only.** No other doctrine document is edited. PRDV4, the companion, the HC-11 record, the HD-04 record and
  every earlier adoption record stay byte-identical, and the phase map only gains its section 25. From the adoption
  merge the passages of section 5.1 are superseded to the extent stated there; they stay in their documents as history,
  and nothing earlier is erased, re-dated or re-read.

### 0.2 Status blocks

A section takes its own status block, or else the block of the section that contains it:

- **ADOPTED** — binding from the adoption merge, as written. Sections 0 and 5 are ADOPTED.
- **APPROVED_METHODOLOGY** — approved for construction only. It binds a later, separately authorized implementation
  contract and is not implemented; until then the accepted behaviour stays as it is.
- **PENDING_HUMAN_DECISION** — non-normative. No value, method, state or permission may be read, defaulted, implemented
  or admitted from it.
- **REFERENCE** — supporting record, reading, index, example or acceptance criteria. It adds no rule.

### 0.3 Reading rules

- Three kinds of text are kept apart. **Quotation:** section 2, the action grant of section 1.3 and the quoted passages
  of section 5.1, each in a `text` block. **Writer's reading:** everything else; it maps and explains, and where it
  differs from a quotation the quotation governs. **Controller statements:** the approval metadata of section 1.2, each
  marked as supplied by the controller.
- `TS`, `RE` and `EX` name the trailing-stop, reduction and exit decisions; `RE-F` is DECISION F of the reduction
  record. `T-nn`, `R-nn` and `E-nn` are the requirement ids of those three records and of no other document: the
  own-history record's R-1 and E-1, for example, are different items and are always cited with that record's name.
- "Companion" is `docs/crypto_core/s1_approved_doctrine_adoption_v1.md`. "The HC-11 record" is
  `docs/crypto_core/s1_protective_nonurgent_method_doctrine_adoption_v1.md`. "The HD-04 record" is
  `docs/crypto_core/s1_hd04_pe1_method_doctrine_adoption_v1.md`. "Companion 6.4" is its section 6.4, and so on. "v1" and
  "v2" obligations are those of companion section 6.
- Line references into other files point into the blobs at the base of this change, `main`
  f11c5ebb160fe9705cadcf3bb86a628213f9aa44 (section 10.1); a bare `:N` continues the file named before it. Engine,
  ledger and policy files without a path are in `src/crypto_core/validation/`.
- Missing, unproven or unknown evidence stays BLOCKED or HOLD. No status block, quotation, reading, example, trace or
  verification row of this document is a permission.

## 1. Decision records and provenance

> **Status: REFERENCE** — the decisions this document adopts, and what is and is not proven about them.

### 1.1 Records

| Field | TS | RE | EX |
|---|---|---|---|
| Decision id, revision | `S1_TRAILING_STOP_METHOD_DECISION_V1`, r1 | `S1_PROTECTIVE_REDUCTION_METHOD_DECISION_V1`, r1 | `S1_PROTECTIVE_EXIT_METHOD_DECISION_V1`, r1 |
| Pending item it decides | HC-11a (trailing semantics) and DEC-9 (time-decay stop) | HC-11b (KS-2 and SS-2 partial reduction, the SS-2 target included) | HC-11e (protective exit order type) |
| Method ids | `PRDV4_1_9_TIGHTEN_GEOMETRIC_0_8_PER_COMPLETE_8H_FROM_FIRST_OPEN_FILL_V1`, `MONOTONIC_STRICTEST_BOUND_TRAILING_STOP_V1` | `IMMUTABLE_ANCHOR_PROTECTIVE_REDUCTION_V1` | `DETERMINISTIC_CLOSE_ONLY_TAKER_EXIT_V1` |
| Decision clauses | A–K (11) | A–N (14) | A–S (19) |
| Acceptance requirements | T-01–T-28 (28) | R-01–R-35 (35) | E-01–E-40 (40) |
| Text here | Section 2.1, 267 lines | Section 2.2, 433 lines | Section 2.3, 441 lines |
| SHA-256 of the text | `3d6066bb19b64d156f66af32326b2f6aa676e836fd1819e0ec8ce6321cbe972d` | `89c999c2d55792c45e9ac5d13f89d35a7bca8fc392ed02bbfeb1899669f01e39` | `3de2fa1ace4a3525336a39b799096211035188cdff4517f2d6223f2495992788` |
| Approved for | Prospective doctrine adoption only | Prospective doctrine adoption only | Prospective doctrine adoption only |

Digest rule: SHA-256 over the lines from `DIRECT_HUMAN_DECISION_RECORD_V1` to `END_OF_DECISION_RECORD` inclusive, UTF-8,
joined by line feeds, without a final line feed and without the surrounding fence.

### 1.2 Approval evidence and its limits

| Decision | What the evidence shows | What it does not show |
|---|---|---|
| TS | The controller's continuity transfer records that a first packet was cut off and was not accepted as approval; that the complete A–K packet was then produced in the controller conversation, sent by the human and accepted by the controller; and that this came before the reduction decision was prepared on 2026-12-02 | The raw human message and its exact time were not recovered: both are `UNKNOWN` |
| RE | The complete A–N packet is controller message `4fad03e4-d5fd-44d2-b765-6a110fddc70b`. The human approved it at 2026-12-02T10:34:30.755Z (turn `4b6159f6-81bf-40bf-91c4-c3bb9cfa13b4`) with the words "Tam karar paketini sana attığımı say onaylıyorum". The controller's acceptance (turn `d9246dbb-74e0-4056-8642-b8300e905926`) binds that approval to the whole r1 packet | The approval message does not itself repeat the packet; the binding to its exact text is the controller's acceptance |
| EX | The human sent the complete A–S text at 2026-12-02T12:03:56.960Z (turn `d8ed5614-d1fa-4186-867e-0defc7a64376`); the controller accepted it (turn `f571a391-1f72-419e-8f3f-ecfb96c7c869`) | The turn identifiers and the time were supplied by the controller and not checked against platform metadata |

- Reading aid for the Turkish sentence (REFERENCE, no authority): approximately "Take it that I have sent you the
  complete decision packet; I approve."
- All turn identifiers and times above are controller-supplied metadata of conversations outside the repository. This
  record cites them without links, because those conversations are private.
- For TS and RE the recovered wording is accepted as normatively equivalent to the original packet. Byte identity with
  the original raw messages (blank lines, line endings, rendering) is `UNPROVEN`. The digests of section 1.1 therefore
  bind the recovered text that this record adopts, not a platform message.
- No signature exists for any of the three decisions, and this record claims none. The binding act is the human's
  separate exact-head standard-merge authorization of this change.

### 1.3 The action grant

The decisions authorize no change by themselves. The change rests on the following human grant, carried by the prompt
that opens this writer stage in the executing Claude Code session (2026-12-16T15:18:48.744Z; raw JSONL line SHA-256
`c8ed9cdcabfa7b67ad54401813f2de5c13228e093ca0fa59746c72287f770633`). Verbatim (74 lines, SHA-256
`7ae4ce7abc7e43d2bbb3f7600a8b52d6b7e7ac71a037aca63c1d32326b8c7997`):

```text
DIRECT_HUMAN_OPERATIONAL_AUTHORIZATION_V1

GRANT_ID=S1_UNIFIED_PROTECTIVE_DOCTRINE_ADOPTION_AUTHORITY_V1

ACTOR=HUMAN_PROJECT_OWNER

REPOSITORY=demircaliskan2009-pixel/BIST_ELITE_CORE

CONTRACT=S1_UNIFIED_PROTECTIVE_DOCTRINE_ADOPTION_V1

BASE=f11c5ebb160fe9705cadcf3bb86a628213f9aa44

BASE_TREE=efd6cf8013f53a6d54e749ed618615318291a911

BRANCH=chore/crypto-core-s1-unified-protective-doctrine-adoption-v1-pr1

SCOPE=S1_INTRADAY / FAMILY_B

I explicitly authorize the bounded prospective doctrine adoption of the following previously human-approved decisions, without changing their normative meanings:

- S1_TRAILING_STOP_METHOD_DECISION_V1 r1.
- S1_PROTECTIVE_REDUCTION_METHOD_DECISION_V1 r1.
- S1_PROTECTIVE_EXIT_METHOD_DECISION_V1 r1.

Preserve accepted HC-11c, HC-11f, HD-04 and PE-1 methodology and all applicable independent constraints.

AUTHORIZED_ROLES:

- ChatGPT controller — governance, evidence verification, stage admission, routing and adjudication.
- PRIMARY_WRITER — claude-opus-5-5, Claude Code, PATH_A.
- PRIMARY_AUDITOR — gpt-6.2-sol, supported adopted Codex host, protected audit at literal Ultra, subject to its applicable runtime and independence admission.

ALLOWED_FILES:

docs/crypto_core/s1_unified_protective_doctrine_adoption_v1.md

docs/crypto_core/paper_trading_phase_map.md

AUTHORIZED_OPERATIONS:

- Read-only preflight, evidence recovery and local ownership verification.
- Safe isolated workspace preparation from exact BASE, without modifying existing candidate workspaces.
- One controller-admitted primary writer construction stage.
- Markdown-only documentation changes within ALLOWED_FILES.
- Applicable canonical validation and offline checks.
- Scoped commits and normal pushes to the named topic branch.
- Creation of one draft PR into main.
- Controller CI and CodeQL verification.
- One independently admitted primary protected whole-contract audit.
- If and only if the canonical REPAIR_PATH_DECISION admits it, one consolidated primary writer repair and one independent primary protected whole-contract re-audit within the same candidate lifecycle.

Every specialist stage requires its own controller admission and applicable runtime proof before substantive work.

This grant does not waive ownership, operation settlement, source provenance, independent audit, validation, budget or safety requirements.

No secondary routing, budget extension, additional repair cycle or automatic continuation is authorized.

No ready-for-review action, PR closure, branch deletion or merge is authorized.

No executable product changes, test-file changes, governance redesign, source qualification, production policy approval, credentials, private APIs, real orders, scheduler activation, real paper execution, shadow/live trading, readiness promotion or capital deployment is authorized.

No historical candidate patch is authorized for import.

GRANT_EXPIRY=TERMINAL_CLOSURE_OF_THIS_EXACT_CANDIDATE_LIFECYCLE

REVOCATION=IMMEDIATE_UPON_ATTRIBUTABLE_HUMAN_REVOCATION

SUPERSESSION=ONLY_BY_A_LATER_APPLICABLE_ATTRIBUTABLE_HUMAN_GRANT

A changed base, branch, semantic boundary, allowed-file set or unauthorized operation invalidates applicability for the affected action.

Separate exact-head human merge authorization remains mandatory.

END_OF_HUMAN_GRANT
```

### 1.4 Authorship of the content

- **Decision texts (section 2).** Decided by the human. Their wording was prepared as decision packets in the ChatGPT
  controller conversation: the sources state this for TS and RE, and for EX they state it for the part of the proposal
  that could be compared (through most of DECISION Q). Section 2 reuses that wording verbatim, as quoted evidence. No
  evidence available to this change identifies the model that prepared it.
- **Everything else.** Written by Claude Opus 5.5 (`claude-opus-5-5`) in the executing writer session, without subagents
  or delegated execution. The writer's own checks are `SELF_AUDIT_ONLY_NOT_INDEPENDENT`.
- The controller determines the candidate's `MATERIAL_AUTHOR_SET` from these facts (`docs/crypto_core/agent_workflow.md`
  section 24.4) before any audit is dispatched. This section does not decide it.

### 1.5 Clauses about their own time

- **PR #461.** TS-K, RE-N and EX-S say that PR #461 "remains frozen at its existing exact head". That described the time
  of the decisions. PR #461 has since been closed unmerged (2026-12-03). The clauses authorized no repair, audit
  restart, closure or merge of it, and adopting them authorizes none and restores none.
- **Mutual references.** TS-H leaves HC-11b and HC-11e, and RE-N leaves HC-11e, pending "wherever not separately
  adopted"; RE-H does not decide HC-11e; and RE-J, EX-L, EX-M and EX-P call the other methods prospective until they are
  canonical. The three are adopted here together, so one and the same adoption merge meets each of those conditions.
- **Rejected candidates.** The closed, unmerged pull requests #456 and #461 are negative evidence only. No text, patch,
  validation result or claim of theirs is reused, and none of their findings is treated as closed. The independent audit
  of PR #461 stays incomplete and without a verdict.

## 2. Decision texts

> **Status: REFERENCE** — exact quotations. The methods they decide are adopted through section 3.

### 2.1 S1_TRAILING_STOP_METHOD_DECISION_V1 r1

```text
DIRECT_HUMAN_DECISION_RECORD_V1

DECISION_ID=S1_TRAILING_STOP_METHOD_DECISION_V1
REVISION=r1
SCOPE=S1_INTRADAY / FAMILY_B
STATUS=HUMAN_APPROVED_FOR_PROSPECTIVE_DOCTRINE_ADOPTION

I explicitly approve the following complete methodology for prospective doctrine adoption only, subject to the accepted governance, independent audit and separate merge requirements.

DECISION A — DEC-9

Approve PRDV4_1_9_TIGHTEN_GEOMETRIC_0_8_PER_COMPLETE_8H_FROM_FIRST_OPEN_FILL_V1.

The opening-fill price B, opening-fill instant t0 and accepted DEC-7 ATR reading ATR0 remain immutable throughout one position excursion.

Define:

d_A = (3/2) × ATR0
d_I = (3/200) × B
W0 = min(d_A, d_I)
k(t) = min(2, floor((t − t0) / 8h)), for t ≥ t0.
d_DEC9(t) = d_A × (4/5)^k(t).

The DEC-9 milestones occur at exactly t0 + 8h and t0 + 16h.

The 24-hour maximum holding obligation remains independently binding at t0 + 24h.

DEC-9 tightens the ATR component alone. The original initial-stop component remains immutable.

The accepted CL2-10 nearer-stop interpretation remains binding.

No later fill, partial reduction, risk-state change, day boundary or restart resets these anchors or milestones.

DECISION B — HC-11a

Approve MONOTONIC_STRICTEST_BOUND_TRAILING_STOP_V1.

The normal trailing width is W0.

For LONG positions, maintain the running maximum of B and eligible favorable mark observations.

For SHORT positions, maintain the running minimum of B and eligible favorable mark observations.

Initialize both directional references at B.

Only authenticated, positive, exact-instrument, point-in-time eligible mark observations satisfying the accepted mark freshness and visibility rules may contribute.

An observation must belong to the current excursion. A pre-opening observation cannot contribute a favorable extreme.

Late-visible observations may affect only an eligible current or later evaluation. They must never rewrite previous stop states, decisions or outcomes.

Do not infer prices between observations, reconstruct unobserved extrema from OHLC aggregates or substitute unauthenticated prices.

DECISION C — RISK-STATE TIGHTENING

Use the following exact width factors:

KS proven lower bound ≥ KS-1: 3/4.
SS proven lower bound ≥ SS-1: 17/20.
SS proven lower bound ≥ SS-2: 1/2.

Without proven applicability, that factor contributes no additional tightening.

The absence of proven tightening applicability is not proof of KS-0, SS-0 or healthy operation.

Higher risk-state lower bounds retain the applicable tighter stop constraints while all independent closure, cancellation and halt obligations remain binding.

This decision does not invent stop multipliers for KS-2, KS-3, KS-4, SS-3 or SS-4 beyond the retained constraints above.

Concurrent tightening factors do not compound.

The strictest independently applicable width binds.

Repeated observations of the same state never apply another percentage reduction to an already tightened width.

DECISION D — INTEGRATED STOP CALCULATION

At each eligible evaluation coordinate define:

m_KS = 3/4 when its applicability is proven; otherwise 1 as an arithmetic identity only.

m_SS = 1/2 when SS ≥ SS-2 is proven; otherwise 17/20 when SS ≥ SS-1 is proven; otherwise 1 as an arithmetic identity only.

W(t) = min(d_I, d_DEC9(t), W0 × m_KS, W0 × m_SS).

For LONG positions:

H_L(t) = running favorable maximum.

S_L(t) = max(previous effective stop, B − d_I, B − d_DEC9(t), H_L(t) − W(t)).

For SHORT positions:

H_S(t) = running favorable minimum.

S_S(t) = min(previous effective stop, B + d_I, B + d_DEC9(t), H_S(t) + W(t)).

Initialize the previous effective stop at B − W0 for LONG and B + W0 for SHORT.

The previous effective stop means the last valid effective stop within the same excursion.

The existing fixed initial and ATR stop components remain independently represented.

The trailing component adds protection; it does not replace or weaken accepted protection.

Use exact rational arithmetic throughout derivation and comparison.

Rendering, serialization and display must not alter the exact comparison result.

DECISION E — MONOTONICITY AND RECOVERY

A LONG effective stop never decreases.

A SHORT effective stop never increases.

Risk-state recovery, missing subsequent readings, volatility changes and reduced position quantity cannot loosen the established stop.

A repeated identical input at the same coordinate is idempotent.

Risk-state recovery authority is outside this decision. Do not infer recovery from a lower observed risk bound.

Stop monotonicity continues across day boundaries and deterministic restart.

Only independently verified position closure to zero terminates the excursion.

A later opening fill creates a new excursion under fresh applicable entry admission.

DECISION F — MISSING AND PARTIAL EVIDENCE

Missing or unproven risk-state evidence cannot create an affirmative risk-state classification or recovery.

An unknown factor contributes no additional tightening but does not erase an already established stop.

A proven lower bound may justify its corresponding minimum tightening even when the exact risk state is unknown.

Missing, stale, invalid, conflicting or unauthenticated mark evidence cannot advance favorable extrema or establish a stop breach.

Time-decay milestones and independently proven risk-state changes may tighten the stop using the already established valid favorable reference.

Such tightening does not fabricate a current mark, executable price or fill.

If the authoritative stop state, anchor or excursion identity cannot be reconstructed, the successor evidence fails closed.

Do not initialize replacement state from caller assertions.

All existing NT-R01, SCALE-1, source, entry, readiness and protective-obligation constraints remain binding.

DECISION G — EVENT ORDER AND POINT-IN-TIME SEMANTICS

Preserve the accepted engine phase order and all existing higher-priority obligations.

Within an eligible protective evaluation, first determine the currently visible admissible facts, then update the favorable reference and applicable stop components, calculate the monotonic effective stop and evaluate the accepted STOP condition.

For LONG, a valid current mark at or below the effective stop triggers protection.

For SHORT, a valid current mark at or above the effective stop triggers protection.

Equality triggers.

A risk-state reading produced during the DECISION phase cannot retroactively affect an earlier PROTECTIVE phase of the same nanosecond. It may become effective only at a causally subsequent supported evaluation coordinate.

The later implementation contract must explicitly establish that coordinate, its producer/consumer ordering and independent reconstruction.

No arbitrary epsilon timestamp, invented market observation, unauthorized monitoring cadence or autonomous loop may substitute for this proof.

Any equal-instant dependency cycle or ambiguous ordering must fail closed rather than choose an arbitrary ordering.

Preserve existing MAX_HOLD and STOP obligation identity, ordering, retry and terminality.

A stop trigger is not a fill.

An established protective obligation cannot be withdrawn because a later mark recovers or a risk-state bound decreases.

DECISION H — EXECUTION AND LIFECYCLE BOUNDARY

The methodology computes protective stop levels and corresponding trigger conditions only.

Preserve the accepted close-only standing obligation, existing execution model, authority windows, authenticated book requirements, depth constraints, latency, partial-fill behavior and one-in-flight restrictions.

Never assume execution at the stop price. Never cross zero or reverse exposure. No parallel protective engine.

An existing mandatory closure obligation must not be delayed, replaced or discharged by trailing-stop calculations.

This decision does not authorize any new protective order type.

HC-11b, HC-11e, HC-05d, DEC-1, source qualification and all unrelated risk-policy decisions remain pending wherever not separately adopted.

DECISION I — VERSIONING AND INDEPENDENT VERIFICATION

Any subsequent implementation requires an explicitly versioned successor contract.

All accepted historical policy, schedule, outcome, rule-set, seal and evidence identities remain byte-identical.

The independent verifier must reconstruct the full stop-state sequence from authenticated, causally visible inputs.

The verifier must independently reconstruct anchors, favorable extrema, time-decay milestones, risk factors, effective stops, trigger coordinates and excursion terminality.

A self-consistent executor output or recomputed digest alone is insufficient.

Preserve deterministic replay, prefix invariance, append-only lineage and day-boundary continuity.

No silent reinterpretation of previously sealed evidence.

DECISION J — ACCEPTANCE REQUIREMENTS

The future construction contract must establish:

T-01: Exact initial-stop and ATR-stop compatibility.
T-02: DEC-9 at 8h − 1ns, 8h, 8h + 1ns, 16h − 1ns, 16h and 16h + 1ns.
T-03: Independent 24h MAX_HOLD obligation.
T-04: LONG and SHORT favorable-extreme symmetry.
T-05: No stop loosening after adverse price movement.
T-06: Exact KS-1 tightening.
T-07: Exact SS-1 and SS-2 tightening.
T-08: Concurrent KS and SS factors use the strictest bound without compounding.
T-09: Repeated identical risk-state observations are idempotent.
T-10: Recovery cannot loosen an established stop.
T-11: Unknown risk state is not healthy-state evidence.
T-12: Proven risk lower bounds cannot be silently discarded.
T-13: Missing, invalid, stale, conflicting and unauthenticated mark evidence.
T-14: Late-visible observations cannot rewrite historical protection.
T-15: Equal-instant causality and phase-order preservation.
T-16: Exact stop equality triggers for LONG and SHORT.
T-17: Gap behavior without fabricated stop-price execution.
T-18: Partial closure and immutable excursion anchors.
T-19: Verified-zero discharge and fresh excursion re-entry.
T-20: Day-boundary and restart continuity.
T-21: Independent engine/verifier equivalence.
T-22: Tampered and rehashed evidence rejection.
T-23: Exact arithmetic and deterministic replay.
T-24: Legacy byte preservation.
T-25: No production admission or readiness effect.
T-26: A complete synthetic engine-to-verifier positive path under separately authorized construction.
T-27: No interference with previously established closure obligations.
T-28: No unauthorized risk-state recovery or source qualification.

DECISION K — AUTHORITY AND NON-AUTHORIZATIONS

This approval authorizes prospective doctrine adoption of the exact methodology above, not immediate construction or production activation.

Doctrine adoption requires its own authorized candidate, protected independent audit, required CI and separate exact-head human merge authorization.

Implementation requires a subsequent separately authorized construction contract.

No production policy artifact, approval-table entry, source qualification or new production authority is approved.

No real paper execution, private API, credentials, real orders, fills, positions, PnL or capital mutation, scheduler, autonomous loop, shadow/live transition or readiness promotion is authorized.

No modification of the accepted Agent OS is authorized.

PR #461 remains frozen at its existing exact head, with its incomplete audit, consumed execution history and remaining replacement allowance preserved.

This decision does not authorize PR #461 repair, audit restart, closure or merge.

The one-open-PR requirement remains binding.

No new adoption PR may open until the applicable repository, ownership and admission preconditions are satisfied.

FINAL_HUMAN_APPROVAL

I approve DECISIONS A–K of S1_TRAILING_STOP_METHOD_DECISION_V1 r1 exactly as written.

I authorize the controller to preserve this decision as attributable human governance evidence and prepare its prospective adoption when all applicable prerequisites are satisfied.

No merge authority is granted.

END_OF_DECISION_RECORD
```

### 2.2 S1_PROTECTIVE_REDUCTION_METHOD_DECISION_V1 r1

```text
DIRECT_HUMAN_DECISION_RECORD_V1

DECISION_ID=S1_PROTECTIVE_REDUCTION_METHOD_DECISION_V1
REVISION=r1
SCOPE=S1_INTRADAY / FAMILY_B
STATUS=HUMAN_APPROVED_FOR_PROSPECTIVE_DOCTRINE_ADOPTION

I approve the following complete methodology for prospective doctrine adoption only, subject to accepted governance, independent audit and separate merge requirements.

DECISION A — SCOPE

Approve IMMUTABLE_ANCHOR_PROTECTIVE_REDUCTION_V1.

Construct the methodology for KS-2 and SS-2 partial position reduction within the supported S1 single-position path.

SS-1 allocation reduction does not itself authorize an immediate reduction of an existing position.

MICRO, SWING and multi-position mechanics are outside this decision.

Preserve all existing STOP, MAX_HOLD, KS-3, SS-3, KS-4 and SS-4 requirements.

DECISION B — IMMUTABLE ANCHOR

The first proven partial-reduction obligation on an excursion without an existing full-closure obligation establishes:

t0 = first obligation's causally eligible opening coordinate.

Q0 = absolute independently verified position at that coordinate, after every preceding applicable fill.

Q0 must be strictly positive.

Bind the schedule identity, excursion identity, instrument, trigger proof and position proof.

Neither later triggers, partial fills, recovery, replay nor restart may reset t0 or Q0.

Repeated triggers of the same reduction kind do not create a new obligation, target or deadline.

A later zero-to-nonzero excursion requires fresh entry admission and a new identity.

DECISION C — KS-2 TARGET

A proven applicable KS-2 lower bound opens the KS2_REDUCE obligation, unless full closure is already required.

Its cumulative close target is:

L = Q0 / 2.

Its desired residual position is at most Q0 / 2.

The target is based on the immutable anchor, not the shrinking position.

KS-2 makes its cumulative reduction target immediately applicable from its proven opening coordinate.

No new numerical KS-2 completion deadline is introduced.

Immediate demand does not authorize immediate execution without applicable constraints.

Every child remains subject to verified position, accepted execution authority and applicable participation, impact and depth requirements.

DECISION D — SS-2 TARGET AND PACING

A proven applicable SS-2 lower bound opens the SS2_REDUCE obligation, unless full closure is already required.

Its cumulative reduction target is Q0 / 2.

Approve 30 minutes of injected time from the first proven SS-2 opening instant ts as its proposed TWAP completion horizon.

D_SS2 = ts + 1800 seconds.

For t at or after ts:

TARGET_SS2(t) = (Q0 / 2) × min(1, max(0, (t − ts) / 1800 seconds)).

The target is cumulative, exact and nondecreasing.

At or after D_SS2 the full partial-reduction target remains demanded, subject to every applicable constraint.

The 50% SS-2 reduction and 30-minute completion horizon are newly approved methodology choices.

Neither is claimed to have been specified by PRDV4 or proven optimal or calibrated.

DECISION E — SHARED REDUCTION DEMAND

Each verified close-only fill attributed to the excursion since t0 contributes exactly once to C(t).

Requests, in-flight quantities, rejected children and cancelled remainders do not contribute.

Require:

Rem(t) = Q0 − C(t) = absolute independently verified position.

Contradictory, missing or duplicated attributed fill evidence gives POSITION_UNPROVEN.

No schedule re-anchoring repairs inconsistent history.

For applicable recorded reduction obligations:

TARGET_R(t) = maximum of their cumulative targets.
DEMAND_R(t) = max(0, TARGET_R(t) − C(t)).

An inapplicable obligation contributes no target.

When both KS-2 and SS-2 apply, the stricter cumulative reduction demand binds.

The targets are not summed.

No partial-reduction target alone may demand more than Q0 / 2 cumulatively.

Independent v1 and stronger full-closure obligations may require additional closure.

DECISION F — FULL-CLOSURE INTERACTION

Maintain one protective schedule, one execution engine and one in-flight close-only attempt per position.

Existing v1 STOP and MAX_HOLD precedence remains unchanged.

Proven integrity-class obligations retain all accepted IR-1 through IR-6 requirements and exemptions.

When full closure is already required, a subsequently proven lower-level reduction trigger records its applicability as covered by the stronger obligation and creates no competing reduction obligation.

At equal eligible coordinates, stronger full-closure triggers are processed before new partial-reduction triggers.

A previously established partial-reduction obligation remains recorded when full closure joins.

For a first full-closure obligation joining a partial-reduction schedule, bind an immutable full-closure reference:

tf = its first proven opening instant.
Cf = verified cumulative closed quantity at that instant.
Qf = Q0 − Cf = independently verified remaining position.

This is a subordinate reference within the same schedule, not a new schedule or budget.

Preserve the existing full-closure deadlines:

KS-3: 30 minutes from its own opening instant.
SS-3 INTRADAY: 15 minutes from its own opening instant.

Let DF be the earliest applicable full-closure deadline.

For DF > tf:

TARGET_F(t) = Cf + Qf × min(1, max(0, (t − tf) / (DF − tf))).

For DF ≤ tf:

TARGET_F(t) = Q0.

The full-closure reference is never reset by later joining obligations.

The full-closure deadline never increases while the applicable full-closure obligations remain open.

If full closure is the first obligation, the existing full-closure anchor and methodology remain unchanged.

For nonurgent concurrent obligations:

TARGET(t) = max(TARGET_R(t), TARGET_F(t)) over applicable targets.
DEMAND(t) = max(0, TARGET(t) − C(t)).

No joining obligation may decrease an established cumulative target, cancel an earlier obligation or delay a mandatory full-closure deadline.

Integrity-class demand retains the accepted Rem(t) reading.

DECISION G — PARTICIPATION AND IMPACT

Explicitly extend the accepted HD-04 participation evidence methodology and HC-11f/PE-1 impact protection to the newly defined S1 nonurgent partial-reduction path.

Preserve exact instrument identity, common quantity units, authenticated conversion, source qualification, the frozen 30-day ADV methodology and point-in-time market-volume completeness.

The shared allowance anchor remains the earliest schedule anchor.

Use immutable Q0 for shared P-B applicability.

P-B applies when Q0 > ADV / 20.

Do not test against a child, the partial target or a shrinking remainder.

P-A applies only when an open KS3_CLOSE obligation requires it.

KS-2 or SS-2 alone does not acquire the KS-3-specific P-A cap.

Preserve every existing applicable independent hard cap.

When full closure joins a partial-reduction schedule, independently establish the accepted HD-04 readings at the immutable full-closure reference tf as well.

The full-closure reference uses Qf for its unsplit-parent applicability test, its own frozen qualified ADV and the appropriate complete market-volume interval beginning at tf.

Where applicable, the accepted P-A formula is also independently evaluated with the full-closure reference.

Both the shared and full-closure-reference applicable caps independently bind.

Coincident identical references are not separate allowance budgets.

F(t) is the shared sum of every uniquely attributed verified v2 protective child fill since t0, including integrity-class child fills.

For every applicable cap j:

R_j(t) = max(0, A_j(t) − F(t)).

Earlier partial-reduction fills remain included when full closure joins.

No consumption reset, independent budget or retrospective credit is permitted.

The tightest applicable allowance binds.

Use the accepted r = 1/50 for proven applicable non-CRISIS liquidity and r = 1/100 for CRISIS or unknown liquidity.

If any applicable cap or applicability test is unproven, refuse the nonurgent child.

A cap proven inapplicable is omitted, not replaced by a fabricated reading.

Apply the accepted HC-11f impact formula:

m = abs(verified fill VWAP − authenticated decision_mid) / authenticated decision_mid.

A verified m > 1/100 blocks subsequent nonurgent child derivation for the half-open interval [tf_fill, tf_fill + 300 seconds).

Equality does not trigger a pause.

Missing required impact evidence blocks subsequent nonurgent derivation without invented expiry.

Preserve IR-5 and v1 exceptions exactly.

Do not claim production source qualification.

DECISION H — CHILD DERIVATION

Subject to accepted precedence and authority:

child = min(DEMAND, Rem, every applicable remaining participation allowance, every applicable authenticated depth bound).

Preserve strict depth semantics.

Truncate toward zero at the accepted canonical quantity scale.

Never round up to satisfy a reduction target.

A nonpositive or unrepresentable child is not sent.

A below-resolution remainder remains explicit evidence, not an automatic satisfaction or discharge.

Every child is close-only.

Never cross zero, reverse or increase exposure.

Require accepted DEC-1 authority and independently authenticated execution evidence.

Preserve the existing applicable 30-second retry rule.

Do not introduce a fixed child grid, new minimum spacing, scheduler or autonomous loop.

HC-11e protective order-type methodology remains pending and is not silently decided by this record.

DECISION I — PARTIAL SATISFACTION AND TERMINALITY

A partial-reduction obligation reaches REDUCTION_SATISFIED only when the verifier proves that its cumulative final reduction target has been met by actual attributed fills.

A submitted order, elapsed deadline or in-flight quantity never establishes satisfaction.

For SS-2, record a missed deadline if its final target was not satisfied by the deadline.

A fill occurring after the deadline cannot retrospectively establish on-time completion.

Use the accepted injected-instant evaluation convention while retaining the exact deadline and actual fill coordinates.

Record the exact unsatisfied reduction quantity and proven refusal reason.

Preserve missed-deadline evidence permanently.

Continue the remaining demand under unchanged caps.

REDUCTION_SATISFIED is not DISCHARGED.

The position schedule remains associated with the excursion while nonzero exposure exists.

When only satisfied reduction obligations remain, derive no additional reduction child.

Their immutable targets and attributed history remain available for later stronger obligations.

No full-closure obligation is satisfied merely because a partial target has been met.

DISCHARGED requires independently verified zero position.

DECISION J — RECOVERY AND TRAILING STOPS

Risk-state lower bounds are not complete risk-state or recovery proofs.

Do not infer recovery from a smaller lower bound.

Risk-state recovery does not erase an established reduction target, missed deadline or fill record.

No automatic exposure restoration is permitted.

For this bounded S1 methodology, once a protective reduction schedule opens, no exposure-increasing fill is admitted within that excursion until independently verified zero terminates it.

This is an explicitly approved conservative excursion-level restriction.

It is not a claim that PRDV4 universally requires this restriction or that it is performance-optimal.

A new excursion requires fresh admission.

Preserve the existing v1 stop and maximum-holding protection.

The separately human-approved S1_TRAILING_STOP_METHOD_DECISION_V1 r1 is prospective design context until canonical adoption.

When both methodologies become adopted and constructed, partial reduction must not reset opening anchors, ATR readings, favorable extrema, established stops or DEC-9 milestones.

No trailing-stop calculation delays, weakens or discharges an independent protective obligation.

DECISION K — CAUSALITY AND EQUAL INSTANTS

Preserve accepted engine phases and existing protective precedence.

Use only independently established risk-state lower bounds and applicable trigger proofs.

A trigger is recognized at its causally eligible knowledge coordinate.

No DECISION-phase reading may rewrite an earlier PROTECTIVE phase.

The successor construction must prove its exact supported producer-consumer ordering.

Within a causally eligible protective transition:

1. Attribute applicable fill outcomes that precede the trigger coordinate.
2. Preserve existing v1 STOP and MAX_HOLD precedence.
3. Process newly proven full-closure triggers in the accepted order.
4. Process newly applicable KS2_REDUCE, then SS2_REDUCE triggers.
5. Derive at most one eligible protective child.
6. Enforce applicable entry and exposure-increase refusals.

Within each kind use deterministic proof-identity ordering.

Do not invent timestamps, artificial market observations or an unsupported monitoring cadence.

Ambiguous causal dependencies fail closed.

No caller-provided trigger digest or risk-state assertion establishes independent authority.

DECISION L — VERSIONING AND VERIFICATION

Implement only under a separately authorized versioned successor contract.

Preserve every accepted historical policy, schedule, rule, outcome, evidence and seal identity byte-for-byte.

Independently reconstruct:

- excursion and schedule identity;
- immutable anchors and subordinate full-closure reference;
- applicable trigger proofs;
- partial and full cumulative targets;
- C(t), F(t) and verified position;
- participation and impact evidence;
- child derivation and execution attribution;
- partial satisfaction;
- missed deadlines;
- verified-zero discharge.

Self-consistent executor outputs and recomputed hashes alone are insufficient.

Preserve exact rational arithmetic, deterministic replay, point-in-time prefix invariance and append-only multi-day lineage.

DECISION M — ACCEPTANCE REQUIREMENTS

Future construction must establish:

R-01: Exact immutable KS-2 half-position target.
R-02: Exact SS-2 half-position target and 30-minute cumulative path.
R-03: SS-1 allocation reduction does not itself derive a position-reduction child.
R-04: LONG and SHORT close-only symmetry.
R-05: Repeated and duplicate triggers are idempotent.
R-06: Partial fills contribute exactly once.
R-07: Requests and in-flight quantities do not count as completed fills.
R-08: Concurrent KS-2 and SS-2 targets use maximum, not sum.
R-09: Earlier partial reduction does not reset when full closure joins.
R-10: Full-closure deadlines remain binding.
R-11: Full-closure reference reproduces accepted standalone full-closure behavior when no earlier reduction exists.
R-12: Shared and full-closure-reference caps cannot create independent consumption budgets.
R-13: Previously consumed participation remains accounted for.
R-14: Exact large-order threshold and no child-splitting circumvention.
R-15: Missing ADV, market-volume, conversion and applicability evidence refuse derivation.
R-16: Rate reduction and exact impact-pause boundaries.
R-17: Accepted DEC-1, depth, retry and one-in-flight behavior.
R-18: Exact partial satisfaction without full discharge.
R-19: Persistent missed SS-2 deadline evidence.
R-20: Late fills do not establish historical on-time satisfaction.
R-21: v1 STOP and MAX_HOLD precedence.
R-22: Proven integrity-class precedence and IR-5 exemptions.
R-23: Recovery cannot erase targets or restore exposure automatically.
R-24: Partial fills preserve opening-stop and trailing-stop anchors.
R-25: Missing or contradictory position history fails closed.
R-26: Equal-instant causal ordering and no retrospective trigger application.
R-27: Restart, day-boundary continuity and prefix invariance.
R-28: Independent engine/verifier equivalence.
R-29: Forged, duplicated and rehashed evidence rejection.
R-30: Exact arithmetic and legacy byte preservation.
R-31: Complete synthetic partial-reduction and subsequent full-closure engine-to-verifier positive path.
R-32: No production authority, admission or readiness effect.
R-33: No zero crossing or exposure increase.
R-34: A sub-resolution unsatisfied quantity is never silently discharged.
R-35: No weakening of previously applicable full-closure participation or impact constraints.

DECISION N — NON-AUTHORIZATIONS

This decision resolves HC-11b methodology only within the declared S1 scope.

It explicitly approves the partial-reduction interpretations and extensions stated above.

It does not independently authorize implementation.

HC-11e, HC-05d, DEC-1, production policy approval, source qualification and unrelated risk methodologies remain pending wherever not separately adopted.

No production policy artifact or approval-table entry is authorized.

No real paper execution, private API, credentials, real orders, fills, positions, PnL or capital mutation, scheduler, autonomous loop, shadow/live transition or readiness promotion is authorized.

No Agent OS modification is authorized.

PR #461 remains frozen at its existing exact head with its incomplete audit, consumed execution history and remaining replacement allowance preserved.

This decision authorizes no PR #461 repair, audit restart, closure or merge.

The one-open-PR requirement remains binding.

Prospective adoption requires a separately authorized candidate, protected independent audit, required CI and explicit exact-head human merge authorization.

FINAL_HUMAN_APPROVAL

I approve DECISIONS A–N of S1_PROTECTIVE_REDUCTION_METHOD_DECISION_V1 r1 exactly as written.

I authorize preservation of this attributable human decision and preparation of its prospective doctrine adoption when all applicable prerequisites are satisfied.

No merge authority is granted.

END_OF_DECISION_RECORD
```

### 2.3 S1_PROTECTIVE_EXIT_METHOD_DECISION_V1 r1

```text
DIRECT_HUMAN_DECISION_RECORD_V1

DECISION_ID=S1_PROTECTIVE_EXIT_METHOD_DECISION_V1
REVISION=r1
SCOPE=S1_INTRADAY / FAMILY_B
STATUS=HUMAN_APPROVED_FOR_PROSPECTIVE_DOCTRINE_ADOPTION

I explicitly approve the following methodology for prospective doctrine adoption only, subject to accepted governance, independent audit and separate merge requirements.

DECISION A — METHOD AND SCOPE

Approve DETERMINISTIC_CLOSE_ONLY_TAKER_EXIT_V1.

Every newly constructed S1 protective exit uses the existing deterministic economics engine and its independently reconstructible taker fill model.

The method covers:

* STOP.
* MAX_HOLD.
* KS2_REDUCE.
* SS2_REDUCE.
* KS3_CLOSE.
* SS3_CLOSE.
* Proven KS4_FLATTEN.
* Proven SS4_FLATTEN.

The method interprets PRDV4 protective market exits as offline simulated close-only taker instructions.

It does not establish exchange-native order support.

No second execution engine or order-routing subsystem is introduced.

DECISION B — VENUE-NEUTRAL ORDER SEMANTICS

A simulated protective instruction identifies the applicable excursion, verified position, obligation, direction, requested quantity, decision coordinate and proving authority.

A LONG position closes by SELL.

A SHORT position closes by BUY.

Every protective instruction must reduce the absolute position or close it to zero.

No instruction may open, increase, reverse or cross zero exposure.

The simulation does not claim native MARKET, LIMIT, IOC, FOK, GTC, reduce-only flags, exchange cancellation acknowledgments or venue matching guarantees.

Those capabilities require separate production qualification.

No maker or passive limit-order fallback is authorized by this method.

DECISION C — OBLIGATION AND REQUEST SEPARATION

A protective obligation is not an order request.

An order request is not an accepted execution.

An accepted execution is not a complete obligation discharge.

Keep the underlying protective obligation, individual attempt, verified outcome and residual exposure independently represented.

A request that is blocked, rejected, cancelled, partially filled or pending cannot erase the underlying obligation.

Every outcome remains append-only and independently attributable.

DECISION D — REQUEST QUANTITY

Preserve accepted v1 STOP and MAX_HOLD full-remaining-position attempt semantics and precedence.

Do not reinterpret historical v1 attempts, fills or digests.

For newly constructed nonurgent v2 children:

requested quantity = min(
independently reconstructed applicable cumulative demand,
independently verified remaining position,
every applicable remaining participation allowance,
every applicable authenticated order-size and depth bound
).

Use the accepted canonical quantity grid.

Truncate toward zero.

A strict upper bound must remain strict after quantization.

Never round up to satisfy a target.

A nonpositive or unrepresentable quantity derives no child.

A residual below the quantity resolution remains an explicit unsatisfied obligation.

For proven integrity-class children, preserve accepted full-remaining-position demand and IR-5 exemptions, subject to the independently authenticated book, fill model and every applicable non-exempt constraint.

No new risk threshold or numerical execution parameter is introduced.

DECISION E — EXECUTION COORDINATE

A trigger establishes demand at its proven causal knowledge coordinate.

It never establishes an immediate fill.

Preserve the existing injected-time execution model.

The earliest execution instant is the attempt instant plus the applicable admitted execution-policy latency.

The execution book must satisfy the accepted event-time, visibility, identity and evaluation-boundary requirements.

For the existing standing protective model, the book observation must occur after the attempt event time and become visible no earlier than the earliest eligible execution instant.

Do not fill using the trigger price, stop price, stale substituted book or a fabricated future observation.

Preserve the existing evaluation-end pending semantics.

No independent monitoring cadence or new timing parameter is authorized.

DECISION F — DECISION AND EXECUTION BOOK EVIDENCE

For newly constructed nonurgent v2 children, bind the decision book and its positive authenticated mid to the child derivation.

Independently qualify the actual execution book.

The decision book and execution book may be different authenticated observations.

Preserve all applicable existing book, spread, depth, latency, source, venue and instrument constraints.

Do not treat decision-time eligibility as proof of execution-time eligibility.

Where accepted doctrine requires a constraint at both coordinates, independently establish it at both.

Do not resize, reseal or reinterpret an already submitted request to conceal a failed execution-time admission condition.

Apply the appropriate typed refusal or accepted fill-model outcome.

Missing evidence is not a positive reading.

DECISION G — STRICT DEPTH BOUNDARY

Distinguish requested-order depth admission from executable fill-model quantity limitation.

The latter does not itself establish the former.

Preserve the accepted strict PRDV4 order-size bound wherever applicable, including the applicable authenticated CTR adjustment under companion section 5.

An applicable strict order-size threshold must be satisfied by the request quantity, not merely the eventual filled quantity.

At equality the strict bound fails.

An applicable but unproven depth or CTR reading refuses the affected successor derivation.

Do not substitute top-of-book quantity for a required independently proven five-basis-point depth reading.

Do not retroactively apply successor rules to historical v1 artifacts.

Preserve existing v1 precedence and the existing historical fill model.

This decision does not create an exemption from depth, spread, book authenticity or authority for integrity-class execution.

The subsequent construction must resolve the exact applicability and producer-consumer boundary of each existing depth constraint.

If that applicability cannot be reconciled with accepted legacy or integrity rules, stop before construction.

DECISION H — FILL MODEL

Use the existing accepted exact-rational taker fill-model arithmetic.

Preserve its:

* positive and non-crossed book validation;
* applicable maximum spread;
* side-specific visible quantity;
* admitted visible-depth fill cap;
* canonical quantity and price quantization;
* slippage floor;
* spread and participation-dependent impact;
* applicable taker fee;
* position-transition validation.

The existing fill-model execution price is not the stop price.

The accepted fill-model output is reconstructed independently from the authenticated book and admitted policy.

No new fee, latency, spread, slippage or impact calibration is approved.

Do not claim that synthetic execution prices represent actual venue fills.

DECISION I — OUTCOME STATE MACHINE

Preserve the existing modeled outcomes:

FILLED:
The verified filled quantity equals the request.

PARTIALLY_FILLED:
A strictly positive verified quantity smaller than the request fills, and the model records the cancelled request remainder.

REJECTED:
No admitted fill occurs. No simulated fill fee or position transition is manufactured.

UNFILLED:
No execution occurred under the applicable evaluation evidence.

PENDING:
An evaluation-boundary representation of an unresolved standing attempt, not proof of rejection, cancellation or fill.

Do not treat a cancelled request remainder as a fulfilled protective quantity.

Only verified attributed fills contribute to C and, where applicable, F.

Reconstruct the resulting position independently.

Partial-reduction satisfaction and full-position discharge remain separate.

DECISION J — PARTIAL-FILL AND CANCELLATION RECONCILIATION

For this offline protective simulation, preserve the existing model’s single eligible book outcome and immediate cancellation of its unfilled request remainder after a partial fill.

The standing protective obligation survives.

This is an explicitly approved bounded simulator interpretation, not a claim of venue-native IOC support.

PRDV4 section 7.7’s general order timeout and cancel/replace requirements are not represented as exchange-native behavior by this simulation.

This decision introduces no additional resting-order or partial-order timer.

A future venue execution contract must separately reconcile its timeout, cancellation and acknowledgment semantics.

Do not manufacture a cancellation acknowledgment to free the one-in-flight slot.

DECISION K — RETRY AND IN-FLIGHT RULES

Maintain one close-only attempt in flight per position.

Preserve accepted v1 retry behavior.

Preserve the applicable v2 30-second retry after missing admissible book or proven exchange unavailability.

Do not apply that 30-second interval as a universal minimum child spacing.

A successful partial fill, normal eligible cumulative demand or newly available authority is handled by the applicable accepted retry and precedence rules.

A governed authority refusal may resume only at an independently established eligible protective authority coordinate.

No retry occurs solely because a previous request exists.

An evaluation-ending pending attempt remains pending in the prefix until a causally supported outcome resolves it.

No busy loop, scheduler, arbitrary epsilon or autonomous execution cycle is introduced.

DECISION L — STRONGER OBLIGATIONS AND PRECEDENCE

Preserve the accepted v1 STOP and MAX_HOLD precedence.

Preserve the accepted KS4, SS4, KS3 and SS3 trigger order.

When the prospective partial-reduction methodology becomes canonical, apply its KS2_REDUCE and SS2_REDUCE ordering after stronger full-closure triggers.

A newly proven stronger protective obligation must not create a second in-flight close-only attempt.

Retain the prior attempt’s identity, actual outcome and fill attribution.

Where no accepted cancellation mechanism exists, do not assume that the prior attempt has been cancelled.

After the preceding attempt resolves, apply the strongest applicable remaining obligation at the next supported causal coordinate.

At a stronger integrity halt, preserve all applicable exposure-increase refusal, cancellation and engine-disable requirements.

If a required cancellation cannot be represented or proven, record that limitation and fail closed.

Do not claim that an offline in-flight record proves external venue cancellation.

No later trigger resets anchors, participation consumption or missed-deadline history.

DECISION M — PARTICIPATION AND IMPACT

Preserve adopted HC-11c, HC-11f, HD-04 and PE-1 within their accepted scope.

For partial reduction, apply the separately approved prospective extensions of S1_PROTECTIVE_REDUCTION_METHOD_DECISION_V1 only after canonical adoption.

Use the adopted immutable shared quantity and time references.

Preserve shared F accounting and keep it distinct from C.

Do not create separate allowance budgets for obligation kinds.

For each applicable verified nonzero nonurgent child fill:

m = abs(fill_VWAP - decision_mid) / decision_mid.

The exact positive decision mid and independently reconstructed fill VWAP are mandatory.

A strict m > 1/100 establishes the adopted half-open 300-second pause.

Equality does not establish a pause.

Missing impact evidence remains blocking without invented expiry.

Preserve the accepted v1 exemptions and proven IR-5 pacing, participation and impact-pause exemptions.

Do not extend IR-5 to an unproven integrity trigger or to ordinary nonurgent exits.

DECISION N — ADDITIONAL SPLITTING REQUIREMENTS

Preserve PRDV4 section 1.27’s INTRADAY splitting threshold above 1% ADV independently of the adopted section 1.14 and 7.8 participation threshold above 5% ADV.

Do not conflate the two thresholds.

The existing HD-04 method resolves its stated participation applicability; it does not by itself establish complete compliance with every horizon-specific splitting requirement.

This decision authorizes no new splitting grid, child-count parameter, randomized delay or execution schedule.

Where an additional splitting requirement is applicable but its complete compliant construction remains unproven, the affected successor derivation remains blocked.

The later construction preflight must identify the exact unresolved method or authority and return it to the controller.

No unresolved splitting constraint is silently bypassed.

Preserve historical v1 semantics and proven integrity exemptions as separately authorized.

DECISION O — AUTHORITY AND FAIL-CLOSED CONDITIONS

Every newly constructed governed protective attempt and fill requires independently verified applicable DEC-1 authority.

Preserve the admitted half-open authority windows and forward-effective revocation.

No entry-side direction ceiling, ordinary cycle permission or entry refusal can itself substitute for protective authority.

Entry admission remains separate.

An expired, revoked, missing or contradictory required authority refuses the affected action and preserves its obligation.

A proven integrity-class action additionally requires the accepted IR-2, IR-3 and IR-4 independent evidence.

A threatened or unproven book cannot produce a synthetic integrity fill.

No actual production authority is established by this decision.

DECISION P — INTERACTION WITH TRAILING AND REDUCTION

S1_TRAILING_STOP_METHOD_DECISION_V1 r1 and S1_PROTECTIVE_REDUCTION_METHOD_DECISION_V1 r1 remain prospective until canonically adopted.

When adopted and constructed:

* Trailing stops establish STOP trigger conditions, not fills.
* Partial reduction preserves the excursion’s opening-fill price, opening time, ATR anchor, favorable extrema and stop history.
* Partial satisfaction never discharges an independent full-closure obligation.
* No recovery automatically restores exposure.
* Only verified zero terminates the excursion.
* New excursions require fresh applicable admission.

Preserve all previously established mandatory closure requirements.

DECISION Q — VERSIONING AND VERIFICATION

Every new behavior requires an explicitly versioned successor contract.

Preserve all accepted historical policy, schedule, outcome, rule-set, seal and evidence identities byte-identically.

Independently reconstruct the instruction, authority, request quantity, causal execution coordinate, decision book, execution book, fill-model arithmetic, actual synthetic outcome, fill attribution, remaining position and applicable obligation state.

A recomputed hash or internally consistent executor record alone is insufficient.

Preserve exact arithmetic, deterministic replay, prefix invariance, append-only history and multi-day continuity.

DECISION R — ACCEPTANCE REQUIREMENTS

Future construction must establish:

E-01: All eight obligation classes use the correct exit semantics.
E-02: LONG SELL and SHORT BUY symmetry.
E-03: Verified position and no zero crossing.
E-04: No exposure increase or reversal.
E-05: Immediate demand is not an immediate fill.
E-06: Exact latency and book eligibility boundaries.
E-07: Decision and execution book identity binding.
E-08: Missing, invalid, crossed and unauthenticated book refusal.
E-09: Accepted maximum-spread boundaries.
E-10: Strict requested-order depth bound and equality refusal.
E-11: Applicable CTR evidence and no depth substitution.
E-12: Independent fill-model depth-cap enforcement.
E-13: Exact slippage, price and fee reconstruction.
E-14: Full fill and correct attribution.
E-15: Partial fill and cancelled request remainder.
E-16: Rejected and unfilled attempts produce no fabricated fill.
E-17: Evaluation-boundary pending continuity.
E-18: Applicable 30-second retry boundaries.
E-19: No unauthorized universal retry spacing.
E-20: One-in-flight invariant.
E-21: Stronger obligation arrival during an in-flight attempt.
E-22: v1 precedence and unchanged historical retry semantics.
E-23: DEC-1 validity, expiry and revocation.
E-24: Proven IR-5 exemptions and refusal without integrity proof.
E-25: Shared participation consumption and exact applicability.
E-26: Impact threshold below, equal and above 1%.
E-27: Exact half-open pause expiry boundaries.
E-28: Missing impact evidence remains blocking.
E-29: Exact quantity truncation and below-resolution residual.
E-30: Partial satisfaction versus verified-zero discharge.
E-31: Immutable trailing and reduction anchors.
E-32: Permanent missed-deadline evidence.
E-33: Equal-instant causal precedence.
E-34: Applicable additional splitting constraints remain enforced.
E-35: Independent verifier and tampered evidence rejection.
E-36: Deterministic replay and multi-day prefix preservation.
E-37: Legacy byte preservation.
E-38: Complete supported synthetic positive and negative paths.
E-39: No fabricated exchange-native capability or cancellation acknowledgment.
E-40: No production admission, execution authority or readiness effect.

DECISION S — NON-AUTHORIZATIONS

This decision resolves the bounded offline protective exit-order interpretation.

It does not claim that every required execution or source dependency is constructed.

HC-05d, production DEC-1 authority, unresolved splitting mechanics, source qualification, venue-specific execution facts and unrelated risk-policy requirements remain pending.

No production policy artifact or approval-table entry is authorized.

No real paper execution, private API, credentials, real orders, fills, positions, PnL or capital mutation, scheduler, autonomous loop, shadow/live transition or readiness promotion is authorized.

No modification of accepted Agent OS is authorized.

PR #461 remains frozen at its existing exact head, with its incomplete audit, consumed execution history and remaining replacement allowance preserved.

This decision does not authorize PR #461 repair, audit restart, closure or merge.

The one-open-PR requirement remains binding.

Doctrine adoption requires its own authorized candidate, protected independent audit, required CI and separate exact-head human merge authorization.

Implementation requires a subsequent separately authorized construction contract.

FINAL_HUMAN_APPROVAL

I approve DECISIONS A–S of S1_PROTECTIVE_EXIT_METHOD_DECISION_V1 r1 exactly as written.

I authorize preservation of this attributable human decision and preparation of its prospective doctrine adoption when all applicable prerequisites are satisfied.

No merge authority is granted.

END_OF_DECISION_RECORD
```

## 3. Adopted methods

> **Status: APPROVED_METHODOLOGY** — for construction only, under `LIMITED_S1_PAPER_V1`, from the adoption merge. Not
> implemented: accepted main stays byte-identical until a separately authorized successor contract builds these methods
> (OD-01).

### 3.1 HC-11a and DEC-9 — trailing stop and time decay

The method is DECISIONS A to I of section 2.1 (lines 229–421), word for word, with the acceptance requirements of
DECISION J. It resolves both open readings: DEC-9 is the geometric tightening by 4/5 after each complete 8 hours, at
most twice, applied to the ATR distance alone; HC-11a is the monotonic stop that trails the running favorable mark by
the strictest applicable width. The initial stop, the ATR stop and the 24-hour maximum hold keep their own force.

### 3.2 HC-11b — partial protective reduction

The method is DECISIONS A to L of section 2.2 (lines 501–850), word for word, with the acceptance requirements of
DECISION M. It resolves the KS-2 and SS-2 partial reductions of one S1 position: a cumulative target of half the
immutable anchor quantity, immediate for KS-2 and over 1,800 seconds for SS-2, and how it combines with every full
closure.

### 3.3 HC-11e — protective exit

The method is DECISIONS A to Q of section 2.3 (lines 939–1291), word for word, with the acceptance requirements of
DECISION R. It resolves the protective exit order type for the offline simulation only: a deterministic close-only taker
instruction executed by the one existing economics engine. It claims no exchange-native order type, flag, cancellation
or acknowledgment.

### 3.4 Values

These values are fixed by the decisions. None is claimed to be calibrated or optimal.

| Value | Where it comes from |
|---|---|
| 3/2 × ATR0; 3/200 × B; factor 4/5; periods of 8 h, at most two; 24 h | PRDV4 §1.9 (lines 692–694), §1.27 (line 1704) and §8.3 (lines 2186, 2188, 2189). TS-A fixes the reading: geometric, from the opening fill, on the ATR component alone |
| Width factors 3/4, 17/20, 1/2 | PRDV4 §1.19 KS-1 "tighten stops by 25%" (line 1117); §8.3 trailing stop ×0.85 and ×0.50 (line 2187); §1.29 SS-2 (lines 1791, 1853). TS-C and TS-D fix their base W0 and the rule that they never compound |
| KS-2 target Q0 / 2 | PRDV4 §1.19 "reduce positions to 50%" (line 1118). RE-B and RE-C fix the base, the immutable anchor |
| SS-2 target Q0 / 2 and 1,800 s | New methodology choices of the human (RE-D). PRDV4 §1.29 asks for a TWAP reduction (line 1853) and names neither an amount nor a horizon |
| 1/50, 1/100, 1/20, 30 days, 1/100 impact, 300 s, 30 s | Already adopted or doctrine: HD-04 record section 2, HC-11 record section 3, HD-04 record section 3, PRDV4 §1.19 item 4 (line 1156). RE-G and EX-M extend their scope and change no number |

No other number is adopted. The decisions name no child grid, no minimum spacing, no KS-2 deadline, no cadence, no fee,
no latency, no slippage or impact calibration and no splitting parameter, and this record adds none.

## 4. Integrated reading

> **Status: REFERENCE** — the writer's reading of how the three decisions work together and with the accepted doctrine.
> It adds no rule. Every row names the clause it reads, and that clause governs.

### 4.1 Names

The records use some symbols for different things. This document uses one name each:

| Name here | In the records | Meaning | Fixed at |
|---|---|---|---|
| T_open, B, ATR0 | TS-A `t0`, `B`, `ATR0` | The excursion's opening-fill instant and price, and the accepted DEC-7 ATR_4h reading at the opening intent's decision instant (`historical_execution_economics.py:144-148`) | The opening fill |
| T_sched, Q0 | RE-B `t0`, `Q0`; HC-11c `t0`, `Q0`; companion 6.2 ANCHOR_OPENED, ANCHOR_Q0 | The opening instant of the first v2 obligation of any kind, and the absolute verified position there after every preceding fill | The first v2 obligation |
| T_ss2, D_SS2 | RE-D `ts`, `D_SS2` | The first proven SS-2 opening instant, and T_ss2 + 1,800 s | The SS2_REDUCE obligation |
| T_full, Cf, Qf | RE-F, RE-G `tf`, `Cf`, `Qf` | The opening instant of the first full-closure obligation that joins a partial-reduction schedule; the verified closed quantity there; Q0 − Cf | That obligation |
| DF | RE-F `DF` | The earliest deadline of the applicable full-closure obligations | Never increases |
| T_fill | RE-G `tf_fill`; PE-1 `t_f` | The fill instant of a measured nonurgent child | Each child |
| ADV_S, ADV_F | RE-G "frozen 30-day ADV"; "its own frozen qualified ADV" | The HD-04 ADV frozen at T_sched, and the one frozen at T_full | T_sched; T_full |
| C(t) | RE-E; companion 6.2 `closed` | Every verified close-only fill of the excursion since T_sched, v1 fills included, each once | — |
| F(t) | RE-G; HD-04 record 2, A6 | Every verified v2 protective child fill since T_sched, integrity-class ones included, v1 fills excluded | — |
| Rem(t) | RE-E; companion 6.2 `remaining` | Q0 − C(t), equal to the absolute verified position, or else `POSITION_UNPROVEN` | — |

TS-A and RE-B both write `t0`, but T_open and T_sched are different anchors, even where they coincide. Reading one as
the other would move the DEC-9 milestones or the participation interval.

### 4.2 One path

The path is a chain of meaning, not a new architecture: it replaces no accepted engine phase and adds no engine.

| Step | Governed by | What stands on accepted main | Still missing |
|---|---|---|---|
| 1. Authenticated opening fill and excursion anchors | TS-A, EX-P | Protection armed from the opening fill (`historical_execution_economics.py:2108-2152`) | OD-01, OD-10 |
| 2. PIT favorable extremes and the monotonic stop | TS-B to TS-G | Fixed initial, ATR and DEC-9 levels only; no trailing component | OD-01, OD-02, OD-10 |
| 3. Independently proven triggers | TS-G, RE-K, EX-E | v1 STOP and MAX_HOLD; the proven KS-3, SS-3, KS-4 and SS-4 triggers of the ledger (`governed_paper_protective_ledger.py:527-532`); no KS-2 or SS-2 position trigger | OD-01, OD-02, OD-04 |
| 4. Obligation identity, precedence, cumulative demand | RE-B to RE-F, EX-C, EX-L, HC-11c | One schedule per position, a fixed anchor, no TARGET(t) (`governed_paper_protective_ledger.py:55-59`) | OD-01 |
| 5. Shared reduction and full-closure references | RE-F, RE-G | None | OD-01, OD-05 |
| 6. Participation, depth and impact admission | RE-G, EX-G, EX-M, EX-N, HC-11f, HD-04, PE-1 | None computed: every nonurgent obligation is `CAP_UNPROVEN` | OD-05 to OD-08 |
| 7. Independently verified DEC-1 authority | EX-O, RE-H | The protective-authority contract; no production authority | OD-03 |
| 8. A close-only taker request | EX-B to EX-F, RE-H | v1 attempts and the integrity-class flatten child, whole position only | OD-01 |
| 9. A reconstructed outcome and attributed fills | EX-H to EX-K | The exact taker fill model (`historical_execution_economics.py:2495-2632`) | OD-01, OD-10 |
| 10. Residual, satisfaction and discharge | RE-I, EX-I, EX-J, TS-E | `DISCHARGED` on a verified zero; no partial satisfaction | OD-01 |
| 11. Versioned verification and replay | TS-I, RE-L, EX-Q | Independent verification of the accepted versions | OD-01, OD-02 |

### 4.3 The stop level

- **Three components, one level (TS-D).** The initial component B ∓ d_I, the DEC-9 component B ∓ d_DEC9(t) and the
  trailing component H ∓ W(t) (minus for LONG, plus for SHORT) are each represented, and the stop in force is the one
  nearest the market, never behind the previous effective stop. Because the favorable extreme starts at B and W(t) is at
  most d_I and d_DEC9(t), the trailing component is never behind the other two. That is arithmetic, not a permission to
  drop them: TS-D keeps them represented, and the verifier reconstructs each.
- **The favorable extreme (TS-B, TS-F).** It starts at B and moves only on authenticated, positive, fresh marks of the
  exact instrument that were visible at the evaluation and belong to this excursion. No mark from before the opening, no
  price between observations and no OHLC high or low contributes, and a late-visible mark changes no earlier state.
- **One reference width (TS-C, TS-D).** The risk factors 3/4, 17/20 and 1/2 multiply W0, never the current width. Each
  applicable width is computed on its own and the smallest binds, so factors, and factors with a DEC-9 milestone, never
  compound (UP-03).
- **A proven lower bound is enough (TS-C, TS-F).** At KS-1 or higher the factor 3/4 applies, at SS-1 or higher 17/20, at
  SS-2 or higher 1/2. The value 1 for an unproven factor is arithmetic only; it proves neither KS-0 nor SS-0.
- **No loosening (TS-E).** Recovery, a missing reading, a lower bound that falls, a partial close, a day boundary or a
  restart never moves the stop away from the market. The excursion ends only at a verified zero.
- **PRDV4 wording.** §1.29 says "tighten all stops by 50%" (line 1791) and "tighten trailing stops to 50% of normal
  width" (line 1853). Halving the trailing width moves the one effective stop, so every stop that can trigger is
  tightened; the fixed components stay represented. §1.17's "widen stops" in EXTREME_LEVERAGE (line 1011) never loosens
  an established stop: TS-E forbids it and the stricter rule applies. Accepted main has no leverage-regime producer.
- **Trigger (TS-G).** A valid current mark at or beyond the effective stop triggers: at or below it for LONG, at or
  above it for SHORT; equality triggers. A milestone or a proven risk change may tighten the level without a new mark,
  but only a valid mark establishes the breach. A trigger is demand, never a fill (EX-E).

### 4.4 Obligation kinds and their order

| Kind | Class | Demand | Own deadline | Nonurgent caps and impact pause |
|---|---|---|---|---|
| `STOP` | v1 full closure | The whole remaining position | None; a standing obligation | Exempt |
| `MAX_HOLD` | v1 full closure | The whole remaining position | Due at T_open + 24 h | Exempt |
| `KS4_FLATTEN` | Integrity | Rem(t) | Its own opening instant | Exempt only when proven (IR-5) |
| `SS4_FLATTEN` | Integrity | Rem(t) | Its own opening instant | Exempt only when proven (IR-5) |
| `KS3_CLOSE` | Nonurgent full closure | Paced to Q0 | Opening + 30 min | P-A; P-B where applicable; impact pause |
| `SS3_CLOSE` | Nonurgent full closure | Paced to Q0 | Opening + 15 min (INTRADAY) | P-B where applicable; impact pause |
| `KS2_REDUCE` | Nonurgent partial reduction | Q0 / 2, at once | None, and recorded as none | P-B where applicable; impact pause |
| `SS2_REDUCE` | Nonurgent partial reduction | Q0 / 2, paced over 1,800 s | D_SS2 | P-B where applicable; impact pause |

Order at one eligible coordinate (RE-K, EX-L, companion 6.6): first the outcomes of fills at that instant; then v1 STOP
and MAX_HOLD; then newly proven `KS4_FLATTEN`, `SS4_FLATTEN`, `KS3_CLOSE`, `SS3_CLOSE`, `KS2_REDUCE` and `SS2_REDUCE`,
and within a kind by ascending trigger proof digest; then at most one child, only when nothing is in flight; and no
exposure increase. The accepted ledger evaluates a deadline after the derivation of its instant
(`governed_paper_protective_ledger.py:540-547`), and that stays.

- **Covered triggers (RE-C, RE-D, RE-F).** A KS-2 or SS-2 trigger proven while full closure is already required opens no
  obligation; it is recorded as covered by the stronger one. An outstanding v1 STOP or MAX_HOLD obligation is such a
  requirement, because it closes the whole position. A covered KS-2 therefore adds no immediate demand to a paced KS-3
  or SS-3 closure, while a KS-2 obligation that opened first keeps its immediate target when full closure joins. The
  decisions settle both cases in these words, so the general stricter-rule sentence of section 0.1 does not reopen them.
- **Repeated triggers (RE-B).** A second proof of a kind that already has an obligation on the excursion opens nothing,
  also after that obligation was satisfied.
- **SS-1 (RE-A).** The 30% allocation reduction derives no child. Its stop factor (TS-C) is separate and applies.

### 4.5 Cumulative demand

| Obligations on the schedule | Target | Demand | Source |
|---|---|---|---|
| Partial reductions only | TARGET_R(t): the greater of Q0 / 2 for a recorded KS-2 and (Q0 / 2) × the elapsed share of 1,800 s for a recorded SS-2 | max(0, TARGET_R(t) − C(t)) | RE-C, RE-D, RE-E |
| `KS3_CLOSE` or `SS3_CLOSE` first | HC-11c's TARGET(t), unchanged | HC-11c's DEMAND(t), unchanged | HC-11 record 2; RE-F |
| Partial reduction first, then a nonurgent full closure | max(TARGET_R(t), TARGET_F(t)), where TARGET_F(t) runs from Cf at T_full to Q0 at DF | max(0, TARGET(t) − C(t)) | RE-F |
| A proven integrity class open | — | Rem(t) | Companion 6.4, IR-5; RE-F |
| A v1 obligation outstanding | — | The v1 attempt is the whole remaining position, and no v2 child is derived | Companion 6.4; RE-F; EX-D |

- **Maximum, never a sum (RE-E, RE-F).** Partial targets alone never demand more than Q0 / 2, and no target exceeds Q0.
- **D_SS2 is not a full-closure deadline.** HC-11c's D(t) is the earliest deadline of the open nonurgent obligations,
  and when it was adopted those were KS3_CLOSE and SS3_CLOSE only. The reduction kinds have their own target (RE-D,
  RE-E). Reading D_SS2 into D(t) would demand all of Q0 at D_SS2, which RE-E excludes, so it never enters D(t) or DF.
- **Nothing resets (RE-B, RE-F).** T_full, Cf and Qf are a reference inside the one schedule. T_sched, Q0, C(t) and F(t)
  go on unchanged. With Cf = 0 and T_full = T_sched, TARGET_F(t) is exactly HC-11c's target (UP-13).
- **v1 is outside the schedule.** A STOP or MAX_HOLD obligation is not a v2 obligation and binds no T_full; its fills
  count in C(t). If the first v2 full closure to join is a proven integrity class, it binds T_full by RE-F's words, and
  no outcome depends on that, because Rem(t) governs until zero.

### 4.6 Participation and impact

The HD-04 formulas, evidence rules and refusals apply as adopted. RE-G extends them to the partial-reduction path and,
for a full closure that joins one, adds a second set of readings:

| Cap | Applies when | Allowance | Interval and ADV |
|---|---|---|---|
| P-A, shared | A `KS3_CLOSE` is open | r(t) × ADV_S × (t − T_sched) / 86,400 s | From T_sched, ADV_S |
| P-B, shared | Q0 > ADV_S / 20 | r(t) × V_market over [T_sched, t) | From T_sched |
| P-A, full-closure reference | A `KS3_CLOSE` is open and full closure joined a partial schedule | r(t) × ADV_F × (t − T_full) / 86,400 s | From T_full, ADV_F |
| P-B, full-closure reference | Full closure joined a partial schedule and Qf > ADV_F / 20 | r(t) × V_market over [T_full, t) | From T_full |

- **One consumption (RE-G, EX-M).** Each remaining allowance is max(0, A_j(t) − F(t)) with the same F(t) since T_sched.
  Earlier reduction fills are not credited back, so a reference allowance can stay at zero until it has accrued past
  them (UP-15). The tightest applicable allowance binds, also after a deadline.
- **The second ADV is not an alternate baseline.** HD-04 A2 forbids repairing or replacing the reading of one anchor.
  ADV_F is the reading of a different, newly defined reference, and ADV_S stays frozen and stays binding.
- **KS-2 or SS-2 alone has no P-A cap (RE-G).** The P-B test still needs a proven ADV_S, so without a qualified ADV
  source every nonurgent child is refused.
- **Rate.** r(t) = 1/50 for a proven non-CRISIS §1.17 liquidity state; 1/100 in CRISIS or when the state is unknown.
- **Impact (RE-G, EX-M).** For every verified nonzero nonurgent child fill, m = abs(VWAP − decision_mid) / decision_mid;
  m > 1/100 blocks further nonurgent derivation over [T_fill, T_fill + 300 s); equality does not. Missing evidence
  blocks without expiry. The v1 and proven IR-5 exemptions stay exactly as they are.

### 4.7 From demand to fill

- **Request (RE-H, EX-D).** child = min(DEMAND(t), Rem(t), every applicable remaining allowance, every applicable
  authenticated order-size and depth bound), truncated toward zero on the canonical quantity grid and never rounded up.
  A nonpositive or unrepresentable quantity is not sent. v1 attempts and proven integrity-class children keep the whole
  remaining position as their request. A LONG closes by SELL and a SHORT by BUY, and no instruction opens, increases,
  reverses or crosses zero (EX-B).
- **Two different depth limits (EX-G).** The strict order-size bound tests the requested quantity: below 2% of the
  authenticated depth within 5 bps of mid, scaled by α_CTR (PRDV4 §1.12 lines 765–767, §7.2 lines 2116 and 2119;
  companion section 5), and equality fails. The fill model's cap limits the executed quantity to a fraction of the
  side's visible best quantity (`historical_execution_economics.py:2539-2545`). Passing the second never proves the
  first. On accepted main the strict bound is read only for exposure-increasing fills; which protective classes it
  applies to is open (OD-07).
- **Two books (EX-F).** The decision book gives the child's decision mid and admissibility; the execution book is the
  first eligible later observation. Each is proven on its own, and a request is never resized after it was sent.
- **Coordinates (EX-E).** The earliest execution instant is the attempt instant plus the admitted latency. The book's
  event time lies after the attempt, its visibility is at or after the earliest execution instant, and a book at or
  after the evaluation end leaves the attempt pending (`historical_execution_economics.py:2376-2391`).
- **Fill (EX-H, EX-I, EX-J).** The existing exact fill model decides, with its checks for a valid, non-crossed book and
  the maximum spread, its visible-quantity cap, its quantization, slippage floor and impact, and its taker fee:
  `FILLED`, `PARTIALLY_FILLED` with the request remainder cancelled in the model, `REJECTED` or `UNFILLED`; `PENDING` is
  an unresolved attempt at the evaluation end. The price is the model's price, never the stop or trigger price. The
  cancelled remainder is model bookkeeping, not a venue acknowledgment, and the obligation survives it.
- **Retry (EX-K, RE-H).** 30 seconds after a missing admissible book or proven exchange unavailability, for v2 children.
  It is no general spacing. v1 attempts keep their own retry, and a governed refusal resumes at the next proven
  protective authority.
- **One attempt in flight (EX-K, EX-L).** A stronger trigger never cancels an attempt, replaces it or adds a second one.
  It is recorded at once, the attempt resolves with its own outcome and attribution, and the strongest remaining
  obligation goes next.
- **Splitting (EX-N).** The §1.27 INTRADAY threshold (above 1% ADV, line 1711) is not the §1.14 and §7.8 threshold
  (above 5% ADV). HD-04 settles the second only. Where the first applies, derivation stays blocked until its
  construction is decided (OD-08).

### 4.8 Authority

Every new governed protective attempt and every fill needs independently verified DEC-1 close-only authority at its own
instant, in half-open windows [valid_from, valid_until), with forward-effective revocation (EX-O, RE-H, companion 6.1).
No cycle permission, direction ceiling, entry admission or entry refusal stands in for it. An integrity-class action
also needs the IR-2, IR-3 and IR-4 evidence. A refusal keeps the obligation. No production authority exists (OD-03), and
none is established here.

### 4.9 Satisfaction, deadlines, discharge and admission

- **Two different ends (RE-I, EX-I).** `REDUCTION_SATISFIED` needs attributed fills that reach the final target Q0 / 2.
  It ends the derivation of reduction children and nothing else. `DISCHARGED` needs an independently verified zero
  position.
- **SS-2 deadline (RE-I).** On-time completion counts the fills with a fill instant at or before D_SS2. A fill at D_SS2
  counts, because fills of an instant come before its deadline evaluation; a later fill never does. When the first
  injected instant after D_SS2 is later, the record still uses the exact deadline and the exact fill coordinates. A miss
  is recorded permanently with the unsatisfied quantity and the proven reason, and the demand goes on under the same
  caps.
- **The companion's unfulfilled record.** `UNFULFILLED_PROTECTIVE_OBLIGATION_V1` (companion 6.3) is written for a
  deadline with Rem(t) > 0, which fits full closure. For SS2_REDUCE the condition is an unmet final target, not Rem(t) >
  0: a satisfied reduction leaves half the position open and has missed nothing.
- **Residuals (RE-H, EX-D).** A target that the quantity grid cannot represent leaves an explicit unsatisfied residual
  (UP-23). It is never rounded, satisfied or discharged.
- **No re-opening (RE-J).** After any protective reduction schedule opens, no exposure-increasing fill is admitted in
  that excursion until a verified zero, also after `REDUCTION_SATISFIED`. Companion 6.1 refuses entries while an
  obligation is open; RE-J is the stricter rule and applies. PRDV4's automatic recovery from KS-1 and KS-2 (lines
  1117, 1118) restores no exposure and erases no target, deadline or fill.
- **A new excursion** starts only with a fresh entry admission, with new anchors, references and identities (TS-E,
  RE-B).

### 4.10 Causality, replay and verification

- A reading made in the DECISION phase never affects an earlier PROTECTIVE phase, the same nanosecond included (TS-G,
  RE-K). Accepted main reads the system-state bound only at entry decisions (`governed_paper_system_state.py:44-48`),
  and no monitoring cadence is decided. The successor contract must prove the first coordinate at which each reading can
  act (OD-02); an ambiguous or circular order fails closed, and no epsilon, cadence or event is invented.
- Everything is exact rational arithmetic over integer-nanosecond instants. The only rounding is the accepted
  quantization of quantity and price.
- The verifier rebuilds the whole state from authenticated, causally visible inputs: anchors, extremes, levels,
  triggers, targets, C(t), F(t), allowances, books, outcomes and discharge. A matching digest or a self-consistent
  executor record is not enough (TS-I, RE-L, EX-Q).
- Replay, prefix invariance, append-only history and day-boundary continuity hold for every new record. A later
  observation changes no earlier one.

### 4.11 Points examined for conflict

No contradiction was found that needs a new human decision before adoption. The points that looked like one:

| Point | Provisions | Why they agree |
|---|---|---|
| HC-11c's deadline and the SS-2 horizon | HC-11 record 2; RE-D, RE-E, RE-F | Section 4.5: D_SS2 bounds the partial target only |
| HC-11c's anchor and TARGET_F | HC-11 record 2; RE-F | RE-F keeps HC-11c when full closure is first and otherwise adds a reference inside the same schedule. For the position Qf at T_full it demands what HC-11c would demand of a schedule opened there, so it is no weaker |
| HD-04's frozen ADV and the ADV at T_full | HD-04 record 2, A2; RE-G | Section 4.6: a second reference that binds beside the first |
| HD-04's scope and IR-5 | HD-04 record 2, A1 and A6; RE-G | The extension reaches nonurgent S1 reductions only; integrity children stay exempt and still count in F(t) |
| "Tighten all stops" and one trailing width | PRDV4 §1.29; TS-C, TS-D | Section 4.3: the effective stop is tightened |
| "Widen stops" and monotonicity | PRDV4 §1.17; TS-E | Section 4.3: the stricter rule applies |
| §1.27 "market for exits" and an offline taker | PRDV4 §1.27, §7.4; EX-A, EX-B | The simulation takes liquidity and claims no native order type; venue order handling stays open (OD-09) |
| §7.7 timeout, cancel and replace | PRDV4 §7.7; EX-J | Not represented as venue behaviour. The modeled remainder is cancelled at once and the obligation stands; a venue contract must reconcile it (OD-09) |
| The strict depth bound and v1 or integrity attempts of the whole position | PRDV4 §7.2; companion 5, 6.1, 6.5; EX-D, EX-G | Historical v1 behaviour is untouched. EX-G leaves the exact applicability to the successor and stops construction if it cannot be reconciled (OD-07) |
| §1.25 size jitter, iceberg children and delays | PRDV4 §1.25, §7.6, §7.8; EX-N | No parameter is authorized here; where they apply, derivation stays blocked (OD-08) |
| §1.26 margin and liquidation bands | PRDV4 §1.26 | Independent obligations, neither decided nor weakened here, and unmeasured on the paper path |
| §1.19 and §1.29 order cancellation and engine disable | PRDV4 §1.19, §1.29; EX-L | Preserved as requirements. They are not representable today; a construction records that and fails closed (OD-09) |

## 5. Forward-only supersession and unchanged doctrine

> **Status: ADOPTED.**

### 5.1 Superseded passages

Only the pending status of HC-11a, HC-11b, HC-11e and DEC-9 is superseded, and only in these passages. Each is quoted
from its blob, with line numbers.

Companion, section 0.6 (line 140):

```text
 140  Every other FCD decision, and every HC choice, stays pending (section 12.1).
```

After this adoption: HC-11a, HC-11b and HC-11e are decided, beside HC-11c, HC-11f and HD-04, which their own records
decided. Every other FCD decision and every other HC choice named there stays pending.

Companion, section 6.7 "Outside this version" (lines 745–748):

```text
 745  - **Outside this version.** The reductions of KS-1 (tighten stops by 25%), KS-2 (reduce positions to 50%), SS-1
 746    (reduce allocation by 30%) and SS-2 (tighten stops, reduce MICRO and INTRADAY positions) stay BLOCKED until HC-11a
 747    (trailing semantics) and HC-11b (the SS-2 target) are approved and the engine can represent them. Entries are
 748    refused meanwhile (NT-R01 and SCALE-1). The protective exit order type stays HC-11e.
```

After this adoption: the first condition, approval of HC-11a and HC-11b, is met for the S1 INTRADAY path. The second,
that the engine can represent the reductions, is not. All four therefore stay BLOCKED, and entries stay refused. HC-11a
supplies the KS-1, SS-1 and SS-2 stop tightening and HC-11b the KS-2 and SS-2 position reductions. The SS-1 allocation
reduction gets no position mechanics (RE-A) and stays an entry-side refusal. MICRO is outside all three decisions. The
exit order type is decided as HC-11e.

Companion, sections 11.2 and 12.1 (lines 1154 and 1212):

```text
1154  | Other | HD-07, HC-11a, HC-11b, HC-11e, HC-13a..c, HC-14a..b, HC-16a, HC-16c, HC-16d, every other FCD decision | Section 12.1 | PENDING_METHOD |
1212  | HC-11a, HC-11b, HC-11e | Trailing semantics, the SS-2 target, the protective exit order type | Section 6.7 |
```

HC-11 record, sections 4.1, 4.2 and 7 (lines 411, 488 and 608):

```text
 411  | Section 0.6, last sentence | 140 | Every HC choice pending | HC-11c and HC-11f decided; every other HC choice stays pending |
 488  | Companion | 1154, 1212 | HC-11a, HC-11b and HC-11e pending | Unchanged: pending |
 608  | HC-11a, HC-11b and HC-11e | Pending: trailing semantics, the SS-2 target and the protective exit order type. The KS-1, KS-2, SS-1 and SS-2 reductions stay BLOCKED (companion 6.7) |
```

HD-04 record, section 7 (line 872):

```text
 872  | HC-11a, HC-11b and HC-11e | Pending: trailing semantics, the SS-2 target and the protective exit order type. The KS-1, KS-2, SS-1 and SS-2 reductions stay BLOCKED (companion 6.7) |
```

After this adoption, in each of these rows HC-11a, HC-11b and HC-11e are decided as methodology, and every other item
keeps its status. The last sentence of HC-11 record line 608 and of HD-04 record line 872 stays true: the reductions
stay BLOCKED, now because nothing constructs them.

DEC-9 has no pending passage in an adoption record. Its status is stated in the phase map's dated record (lines 357–359)
and in code labels, which section 5.3 covers. The methodology approval that DEC-9 lacked is supplied by TS-A from the
adoption merge. It approves no policy artifact and no protective authority that would apply it.

### 5.2 Extended passages

These passages keep their full force for the obligations they were written for. The decisions add the partial-reduction
kinds, or a stricter rule, beside them. A successor contract applies both.

| Document | Lines | What it states | Extended by |
|---|---|---|---|
| Companion 6.1 | 573–574 | The ledger covers KS-3, SS-3, KS-4 and SS-4 | KS2_REDUCE and SS2_REDUCE (RE-A, EX-A) |
| Companion 6.1 | 581 | Entries refused while any obligation is open | No exposure increase until verified zero after any reduction schedule opened (RE-J) |
| Companion 6.2 | 587–588, 603–606 | The first v2 obligation fixes the anchor | The first may be a partial reduction (RE-B) |
| Companion 6.2 | 593, 597 | Trigger kinds and their deadlines | Two kinds; D_SS2; KS-2 has no deadline (RE-C, RE-D) |
| Companion 6.2, 6.4 | 607, 645–648 | D_eff over the open nonurgent obligations | Read over KS3_CLOSE and SS3_CLOSE; DF for a joined full closure (RE-F) |
| Companion 6.3 | 632–636 | Unfulfilled record at a deadline; discharge at zero | Missed SS-2 target; `REDUCTION_SATISFIED`, which is not `DISCHARGED` (RE-I) |
| Companion 6.4 | 658–665 | The child's bounds | TARGET_R and TARGET_F; both reference allowances; strict order-size bound (RE-F, RE-G, EX-D, EX-G) |
| Companion 6.6 | 713–714 | A repeated kind opens nothing while its obligation is open | Also after satisfaction, for the reduction kinds (RE-B) |
| Companion 6.6 | 715–724 | Equal-instant order of triggers | KS2_REDUCE, then SS2_REDUCE, after SS3_CLOSE (RE-K, EX-L) |
| Companion 6.6 | 725 | One shared participation allowance | The full-closure reference binds beside it (RE-G) |
| Companion 10.5 | 1015–1055 | Acceptance rows T-PROT-01 to T-PROT-32 | Unchanged as criteria; the rows of section 9 come beside them |
| HC-11 record 2.2 | 326–331 | Q0, t0, D(t), C(t) and DEMAND for the first obligation | As the companion 6.2 and 6.4 rows above |
| HC-11 record 3.2 | 362 | The impact rule covers children of KS3_CLOSE and SS3_CLOSE | Also of KS2_REDUCE and SS2_REDUCE (RE-G, EX-M) |
| HD-04 record 1.2 | 112–122 (A1), 124–150 (A2), 168–200 (A4), 214–245 (A6) | Participation for the nonurgent v2 path on one anchor | The same method for partial reduction, plus the readings at T_full (RE-G) |
| HD-04 record 2.2 | 442, 446, 462 | The mapping of A1, A2 and A6 to KS3_CLOSE, SS3_CLOSE and one anchor | As above |

### 5.3 Passages not superseded

| Passage | What it states | After this adoption |
|---|---|---|
| Companion 136–138, 152, 741 | KS and SS actions are `BLOCKED_UNREPRESENTABLE`; the ledger is a specification | Still true of accepted main |
| HC-11 record 216–219 | That decision did not approve HC-11a, HC-11b or HC-11e | The earlier decision's text, unchanged; these later decisions approve them |
| Phase map 357–359 | Dated record: DEC-9 needs an approval no one has given | True of its date and of that construction; section 25 records this adoption |
| Phase map 481, 538–541 | Dated records of the constructed stop levels and ledger | Still true of those constructions |
| Phase map 796–797, 812–814 | Dated records: HC-11a, HC-11b and HC-11e pending | True of their dates |
| `historical_position_management_policy.py:31-38`, `:51-52`, `:136` | DEC-9 is `HUMAN_APPROVAL_REQUIRED` and runs only under test-only synthetic approval | The label and behaviour of the accepted version. Unchanged until a successor version |
| `governed_paper_entry_safety.py:63-64`, `:2105`, `:2364` | `FB-STOP-TIGHTENING` blocked, pending a human approval | As above: the check stays BLOCKED |
| `governed_paper_protective_authority.py:16-17` | A policy that applies DEC-9 never becomes AUTHORIZED | As above |
| `governed_paper_protective_ledger.py:52-61`, `:65`, `:526`, `:548`, `:1253`; `governed_paper_entry_safety.py:2599` | Pending methods never read; no nonurgent child | As above. They are labels of accepted rule content, not statements of doctrine status |

A later, separately authorized construction decides any change to code or tests, through new versions that leave every
accepted version byte-identical.

### 5.4 Unchanged doctrine

Each code names what the successor must preserve; section 9 cites them.

| Code | Unchanged |
|---|---|
| L-01 | Position-management policies v1 and v2: the initial stop, the ATR stop, the nearer-stop rule CL2-10 and the 24 h maximum hold, with their identities and results |
| L-02 | The v1 STOP and MAX_HOLD lifecycle: one obligation per excursion, whole-position attempts, precedence, its own retry and refusal rules, terminality, artifacts (`historical_execution_economics.py:155-175`; companion 6.1) |
| L-03 | PROTECTIVE_OBLIGATION_LEDGER_V2 (companion section 6) and its accepted construction: schedule, events, equal-instant order, unfulfilled records, discharge |
| L-04 | The integrity-class rules IR-1 to IR-6 (companion 6.5) |
| L-05 | HC-11c (HC-11 record section 2) |
| L-06 | HC-11f and PE-1 (HC-11 record section 3; HD-04 record section 3) |
| L-07 | HD-04 (HD-04 record section 2) |
| L-08 | The one economics engine: phases, latency, book selection, fill model, evaluation-end pending, no zero crossing |
| L-09 | DEC-1 authority semantics, entry refusals, NT-R01, SCALE-1 and entry admission |
| L-10 | Every accepted policy, schedule, rule-set, outcome, evidence and seal identity, replay result and sealed prefix, byte for byte |

Also unchanged: PRDV4 whole; CTR_SOURCE_QUALIFICATION_V1 (companion section 5); every other adoption record; and every
accepted rule about sources, admission, readiness and the paper-only boundary.

## 6. Worked readings

> **Status: REFERENCE** — illustrations of the decided methods and targets for a later construction's tests. They are
> not tests of this change and not completed product tests.

Unless a row says otherwise: positions are LONG with a SHORT mirror; prices and quantities are in one unit; minutes are
injected time after T_sched = minute 0; Q0 = 10; evidence, books and DEC-1 authority are valid; and no unnamed bound
binds. The numbers are examples, not values.

| Id | Case | Result under the adopted methods | Requirements |
|---|---|---|---|
| UP-01 | B = 100, ATR0 = 4/5 | d_A = 6/5, d_I = 3/2, W0 = 6/5. Width 6/5 up to T_open + 8 h − 1 ns, 24/25 from exactly + 8 h, 96/125 from exactly + 16 h. LONG levels without a favorable move: 98.8, 99.04, 99.232; SHORT: 101.2, 100.96, 100.768. MAX_HOLD is due at + 24 h whatever the level | T-01, T-02, T-03 |
| UP-02 | B = 100, ATR0 = 2 | d_A = 3, d_I = 3/2, W0 = 3/2. The DEC-9 distances 3, 12/5 and 48/25 stay wider than d_I, so the width stays 3/2 at every milestone | T-01, T-02 |
| UP-03 | UP-02 with proven risk bounds | KS-1: 9/8. SS-1: 51/40. SS-2: 3/4. KS-1 with SS-1: 9/8, not 153/160. KS-2 with SS-2: 3/4, not 9/16. In UP-01, KS-1 at + 8 h: min(24/25, 9/10) = 9/10, not 18/25. The same proof again changes nothing | T-06, T-07, T-08, T-09, T-12 |
| UP-04 | UP-02; marks 100, 104, then SS-2 proven, then 103.5 with the bound unproven, then 103.25 | LONG stop: 98.5, 102.5, 103.25, 103.25, 103.25; the last mark equals the stop and triggers. SHORT mirror with marks 100, 96, 96.5, 96.75: 101.5, 97.5, 96.75, 96.75, 96.75, and it triggers at 96.75 | T-04, T-05, T-10, T-11, T-16 |
| UP-05 | UP-01 with H = 102 before + 8 h and no valid mark at + 8 h | The stop rises from 100.8 to 101.04 from the established reference. No breach is established and nothing is filled until a valid mark is at or below it | T-13 |
| UP-06 | UP-04 after the SS-2 step; the next valid mark is 101 | STOP triggers on the mark 101 against the level 103.25. The exit price is whatever the fill model gives from the first eligible later book, never 103.25 and never 101 by assumption | T-17, E-05, E-13 |
| UP-07 | KS-2 proven at minute 0 | Target 5 at once and a residual of at most 5. No deadline exists, and none is reported as missed. Every cap and DEC-1 still bound each child | R-01, E-05 |
| UP-08 | SS-2 proven at minute 0; C = 3 at minute 30 | Targets 2, 5 and 5 at minutes 12, 30 and 45. At D_SS2 the miss is recorded for good with the unsatisfied quantity 2; the demand goes on | R-02, R-18, R-19, E-32 |
| UP-09 | UP-08, but fills of 3 at minute 29, 1 at exactly minute 30 and 1 at minute 30 + 1 ns | On-time C = 4, so 1 was missing at the deadline. The last fill makes the reduction satisfied, never on time | R-20, E-30 |
| UP-10 | SS-2 from minute 0; KS-2 proven at minute 12; a second KS-2 proof later | Target max(5, 2) = 5, not 7. The second proof opens nothing, also after satisfaction | R-05, R-08 |
| UP-11 | SS-2 from minute 0; C = 1; KS-3 proven at minute 10 | T_full = 10, Cf = 1, Qf = 9, DF = 40. At minute 10: TARGET_F = 1, TARGET_R = 5/3, demand 2/3. At minute 25: TARGET_F = 11/2, TARGET_R = 25/6. At minute 40: 10. T_sched, Q0 and C are unchanged | R-09, R-10, E-31 |
| UP-12 | UP-11, then SS-3 proven at minute 12 | DF = min(40, 27) = 27. T_full, Cf and Qf are unchanged; TARGET_F(25) = 152/17 and TARGET_F(27) = 10 | R-10 |
| UP-13 | KS-3 or SS-3 first; KS-2 proven later | HC-11c unchanged: T_full, Cf and Qf are not needed, and with Cf = 0 and T_full = T_sched the formula of TARGET_F equals HC-11c's at every instant. KS-2 is recorded as covered and opens nothing | R-11, R-35 |
| UP-14 | Q0 = 10, C = F = 2; then STOP triggers, or KS-4 is proven | STOP: the v1 attempt is the whole remaining 8; it fills 3, so C = 5, F = 2, remaining 5, and no v2 child is derived while it is outstanding. KS-4: demand is Rem = 8 without pacing, participation or pause; its fills count in C and F. Without the IR-2 to IR-4 proof there is no exemption and no fill | R-21, R-22, E-22, E-24, T-27 |
| UP-15 | UP-11 with F = 1, ADV_S = 4,800, ADV_F = 4,320, r = 1/50 | P-B is inapplicable on both references. Minute 25: shared 5/3 − 1 = 2/3, reference max(0, 9/10 − 1) = 0, so no child. Minute 40: shared 5/3, reference 9/5 − 1 = 4/5, so at most 4/5; the missed full-closure deadline is recorded and no cap relaxes | R-12, R-13, R-16, E-25 |
| UP-16 | ADV_S = 4,800; ADV_F = 4,320 | Shared P-B: Q0 = 240 is not above 1/20 of ADV, 241 is, whatever the child or remainder. Q0 = 241 with Cf = 30: Qf = 211 is not above 216, so the reference P-B does not apply, and the shared one still binds. Separately, an order of 49 is above 1% of ADV (48) and below 5%: the §1.27 threshold is crossed although P-B is not, and derivation waits for OD-08 | R-14, E-25, E-34 |
| UP-17 | Authenticated depth within 5 bps of mid = 100 | CTR at most 5: the bound is 2, so a request of 2 fails and 1.999999999999999999 is the largest admissible. CTR = 10: α = 1/2 and the bound is 1. A bound of 4/3 admits 1.333333333333333333. Without a qualified CTR or depth reading the affected derivation is refused; the best quantity of the book never replaces it | E-10, E-11, R-17 |
| UP-18 | Request 2; side best quantity 10; fill cap fraction 1/10 | 1 fills, 1 is cancelled in the model, outcome `PARTIALLY_FILLED`. C and F rise by 1 once the fill is attributed, not by 2 and not while it is in flight. A rejected or unfilled attempt adds nothing, costs no fill fee and moves no position | R-06, R-07, E-12, E-14, E-15, E-16 |
| UP-19 | decision_mid = 100 | VWAP 101 or 99: m = 1/100, no pause. 101.01 or 98.99: nonurgent derivation blocked at T_fill and at T_fill + 300 s − 1 ns; expired at T_fill + 300 s, which alone authorizes nothing | R-16, E-26, E-27 |
| UP-20 | One piece of evidence missing | No ADV_S, no ADV_F after a joined full closure, an incomplete market volume, no unit conversion, or an unproven applicability test: `CAP_UNPROVEN`, no nonurgent child. No decision mid or VWAP: blocked without expiry. Missing, crossed, unauthenticated or too wide book: no fill | R-15, E-08, E-09, E-28 |
| UP-21 | SS-2 from minute 0; child of 2 sent at minute 12; KS-3 proven at minute 13; the child fills 2 at minute 14 | KS-3 is recorded at minute 13 with T_full = 13, Cf = 0, Qf = 10 and the child as in flight, not closed. No second attempt. At minute 14 C = 2, TARGET_R = 7/3, TARGET_F = 1/3 and the demand is 1/3 | E-20, E-21, R-09 |
| UP-22 | DEC-1 window [0, 20 min) | An attempt at minute 20 − 1 ns is admissible; a fill at minute 20 is refused, and so is an attempt there. The obligation stays. A revocation acts from its own instant and undoes no earlier fill | E-23, R-17 |
| UP-23 | Q0 = 3 units of the smallest grid quantity | The target is 3/2 units; one unit can be closed. Half a unit stays as an explicit unsatisfied residual, never `REDUCTION_SATISFIED` and never rounded up | R-34, E-29 |
| UP-24 | Verified zero, then a new opening fill | Every obligation is discharged and the excursion ends. The new one has its own admission, B, T_open, ATR0, extremes and schedule; nothing carries over | T-19, E-30 |
| UP-25 | A UTC day boundary or a restart inside UP-04, UP-08 or UP-11 | The same inputs rebuild the same anchors, extremes, levels, targets, C, F, pauses and misses. A later-visible observation changes no earlier prefix | T-14, T-20, R-27, E-36 |
| UP-26 | An accepted v1 or v2 artifact is verified after a successor exists | It verifies under its own version with identical bytes. The successor's new behaviour never appears in it, and no successor record grants admission or readiness | T-24, T-25, R-30, R-32, E-37, E-40 |
| UP-27 | SS-2 from minute 0; a child of 1 sent at minute 6 fills 1 at minute 10, where KS-3 and KS-2 are also first proven | Fill first: C = 1. Then KS-3: T_full = 10, Cf = 1, Qf = 9. Then KS-2, covered, opens nothing. Then one derivation: TARGET_R = 5/3, TARGET_F = 1, demand 2/3. Had either proof come from a DECISION phase at minute 10, it would act only from a later supported coordinate. An order that cannot be proven fails closed | T-15, R-26, E-33 |

## 7. Open dependencies after this adoption

> **Status: PENDING_HUMAN_DECISION or BLOCKED, as stated per row.**

None of these blocks the adoption of the methodology, because none leaves the decided text ambiguous. Each blocks what
its last column names.

| Code | Dependency | State | Blocks |
|---|---|---|---|
| OD-01 | A separately authorized, versioned successor contract for the policy, schedule, engine path, ledger, rule set, outcome, evidence and seal | Not authorized. This record selects and reserves no serialized version number: the rejected candidates #456 and #461 each used the same next numbers with different meanings | All construction |
| OD-02 | The exact producer-consumer order of risk-state readings and protective evaluations, with an independent verifier; `MONITORING_CADENCE` | Pending. The state bound is read only at entry decisions today | Construction of steps 2, 3 and 11 of section 4.2 |
| OD-03 | DEC-1 production close-only authority and its window | Pending human decision | Every production attempt and fill |
| OD-04 | HC-05d: the scope of the KS-4 operator raise channel that IR-2 names | Pending human decision | That channel only; the independent-verifier path of IR-2 stays as adopted |
| OD-05 | Qualified ADV (X-D1-D) and market-volume (X-M1-A) sources; the S1 instrument identity, quantity unit and conversion | `UNKNOWN` (companion 12.2) | Every nonurgent child outside synthetic tests |
| OD-06 | A producer of the §1.17 liquidity regime | None; none authorized | Nothing alone: the rate stays 1/100 |
| OD-07 | Which protective classes the strict order-size bound and its CTR adjustment apply to, at which coordinate, and who produces and consumes the reading; a qualified CTR source (X-M1-C) | Open by EX-G. PRDV4 §1.2 A.4 passes no order without a qualified CTR where the bound applies (lines 244–249) | Construction preflight; it stops if the applicability cannot be reconciled |
| OD-08 | Splitting above 1% ADV (§1.25 lines 1573–1580, §1.27 line 1711) with its jitter and delays, and the §7.8 inter-child delay (line 2159) | Open by EX-N; no method is authorized | Derivation wherever it applies; preflight returns it to the controller |
| OD-09 | Venue-native order types, cancellation, acknowledgments, late fills, §7.7 timeouts, KS-4 and SS-4 order cancellation and engine disable | Open by EX-B, EX-J and EX-L | Any venue execution |
| OD-10 | Qualified mark, book, OHLC and venue sources (M1, D1 and every X-\* item) | `UNKNOWN`; none qualified | Every non-synthetic use |
| OD-11 | Policy artifacts, approval-table entries and the production approval of any policy that applies DEC-9, the trailing stop, the reductions or the exits; the artifact that will hold N = 30 | None created, none approved | Production admission |
| OD-12 | Own-history record: C-1 to C-7 (lines 726–732); its R-1, the representation of irrational EHS and Sharpe (line 736), and its R-2 and R-3 (lines 737–738) | Missing construction; pending human decision | Family B entry admission; not the protective methods |
| OD-13 | C1–C9 (`docs/crypto_core/governance_decision_framework.md:79-87`) and risk-policy production approval | Pending | Production admission |
| OD-14 | `REAL_PAPER_EXECUTION`, shadow, live, readiness and Stage-4 | BLOCKED, not authorized | Themselves |

## 8. Effect and non-claims

> **Status: REFERENCE.**

- **Three separate states.** *Doctrine:* HC-11a, HC-11b, HC-11e and DEC-9 are decided methodology from the adoption
  merge. *Construction:* none; every one of the 103 requirements is a future obligation. *Production:* none; no
  authority, source, policy or approval exists for these methods.
- **Admission effect: none.** This change edits no code, test, script, workflow, policy artifact, approval table or host
  adapter. Every governed S1 entry stays refused, `FB-STOP-TIGHTENING` stays BLOCKED, and the accepted ledger still
  derives no nonurgent child.
- **Not claimed:** a trailing stop, reduction or exit that runs; a computed allowance, target or pause; a venue
  capability; a qualified source; calibration, optimality, profitability or edge; production authority, readiness or
  Stage-4 eligibility. The traceability of section 9 is documentary. It verifies no behaviour.
- **No authority** for implementation, production policy or approval-table entries, source qualification, real paper
  (`REAL_PAPER_EXECUTION`), shadow, live, private API access, credentials, orders, fills, positions, PnL or capital, a
  scheduler or autonomous loop, readiness or connector transitions, changes to the Agent OS, ready-for-review or merge.

## 9. Traceability

> **Status: REFERENCE** — every decision clause and acceptance requirement, with its exact source and its place here.

- **Source** is the decision of section 2 with its digest (section 1.1). **Record line** counts from that record's first
  line; **line here** is the line of this file.
- **Read in** names sections of this document. **Preserve** names codes of section 5.4, **open** names codes of
  section 7.
- **Adoption** `DOC_TRACED` means only that the text is quoted exactly, has a place and a reading here, and contradicts
  no accepted provision found. **Executable** `NOT_EXECUTED / NOT_IMPLEMENTED` means that no test of the requirement
  exists or ran for this change and nothing constructs it as decided. A `DOC_TRACED` row is never a PASS of behaviour.
- The requirement text is copied from the record. Every requirement also depends on OD-01, and every production use also
  on OD-03, OD-10, OD-11, OD-13 and OD-14; the tables list what a row needs beyond these, and OD-03 where DEC-1 is its
  subject.

### 9.1 Decision clauses

| Clause | Title | Record line | Line here | Read in | Preserve | Open | Adoption | Executable |
|---|---|---|---|---|---|---|---|---|
| TS-A | DEC-9 | 10–32 | 229–251 | 3.1, 3.4, 4.1, 4.3 | L-01, L-02 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| TS-B | HC-11a | 34–52 | 253–271 | 3.1, 4.3 | L-01 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| TS-C | RISK-STATE TIGHTENING | 54–74 | 273–293 | 3.4, 4.3 | L-09 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| TS-D | INTEGRATED STOP CALCULATION | 76–108 | 295–327 | 4.3 | L-01 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| TS-E | MONOTONICITY AND RECOVERY | 110–126 | 329–345 | 4.3, 4.9 | L-01, L-09 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| TS-F | MISSING AND PARTIAL EVIDENCE | 128–146 | 347–365 | 4.3, 4.10 | L-09 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| TS-G | EVENT ORDER AND POINT-IN-TIME SEMANTICS | 148–172 | 367–391 | 4.3, 4.4, 4.10 | L-02, L-08 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| TS-H | EXECUTION AND LIFECYCLE BOUNDARY | 174–186 | 393–405 | 4.4, 4.7, 4.11 | L-02, L-08, L-09 | OD-03, OD-04 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| TS-I | VERSIONING AND INDEPENDENT VERIFICATION | 188–202 | 407–421 | 4.10, 5.4 | L-10 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| TS-J | ACCEPTANCE REQUIREMENTS | 204–235 | 423–454 | 9.2 | As 9.2 | As 9.2 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| TS-K | AUTHORITY AND NON-AUTHORIZATIONS | 237–257 | 456–476 | 1.5, 7, 8 | — | OD-11, OD-14 | `DOC_TRACED` | `N/A (boundary)` |
| RE-A | SCOPE | 10–20 | 501–511 | 4.4, 5.1, 5.2 | L-02, L-03, L-04 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| RE-B | IMMUTABLE ANCHOR | 22–38 | 513–529 | 4.1, 4.4, 4.5 | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| RE-C | KS-2 TARGET | 40–58 | 531–549 | 3.4, 4.4, 4.5 | L-03 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| RE-D | SS-2 TARGET AND PACING | 60–80 | 551–571 | 3.4, 4.4, 4.5 | L-03 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| RE-E | SHARED REDUCTION DEMAND | 82–109 | 573–600 | 4.1, 4.5 | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| RE-F | FULL-CLOSURE INTERACTION | 111–161 | 602–652 | 4.4, 4.5, 4.11 | L-02, L-03, L-04, L-05 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| RE-G | PARTICIPATION AND IMPACT | 163–223 | 654–714 | 4.6, 4.11 | L-04, L-06, L-07 | OD-05, OD-06 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| RE-H | CHILD DERIVATION | 225–251 | 716–742 | 4.7, 4.8, 4.9 | L-03, L-08, L-09 | OD-03, OD-07 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| RE-I | PARTIAL SATISFACTION AND TERMINALITY | 253–281 | 744–772 | 4.9 | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| RE-J | RECOVERY AND TRAILING STOPS | 283–307 | 774–798 | 4.3, 4.9 | L-01, L-02, L-09 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| RE-K | CAUSALITY AND EQUAL INSTANTS | 309–336 | 800–827 | 4.4, 4.10 | L-03, L-08 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| RE-L | VERSIONING AND VERIFICATION | 338–359 | 829–850 | 4.10, 5.4 | L-10 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| RE-M | ACCEPTANCE REQUIREMENTS | 361–399 | 852–890 | 9.3 | As 9.3 | As 9.3 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| RE-N | NON-AUTHORIZATIONS | 401–423 | 892–914 | 1.5, 7, 8 | — | OD-03, OD-04, OD-10, OD-11, OD-14 | `DOC_TRACED` | `N/A (boundary)` |
| EX-A | METHOD AND SCOPE | 10–31 | 939–960 | 3.3, 4.4 | L-02, L-04, L-08 | OD-04 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-B | VENUE-NEUTRAL ORDER SEMANTICS | 33–49 | 962–978 | 3.3, 4.7, 4.11 | L-08 | OD-09 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-C | OBLIGATION AND REQUEST SEPARATION | 51–63 | 980–992 | 4.7, 4.9 | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-D | REQUEST QUANTITY | 65–94 | 994–1023 | 4.7, 4.9 | L-02, L-04, L-08 | OD-07 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-E | EXECUTION COORDINATE | 96–114 | 1025–1043 | 4.3, 4.7 | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-F | DECISION AND EXECUTION BOOK EVIDENCE | 116–134 | 1045–1063 | 4.7 | L-06, L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-G | STRICT DEPTH BOUNDARY | 136–160 | 1065–1089 | 4.7, 4.11 | L-02, L-04, L-08 | OD-07 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-H | FILL MODEL | 162–184 | 1091–1113 | 4.7 | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-I | OUTCOME STATE MACHINE | 186–211 | 1115–1140 | 4.7, 4.9 | L-03, L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-J | PARTIAL-FILL AND CANCELLATION RECONCILIATION | 213–227 | 1142–1156 | 4.7, 4.11 | L-08 | OD-09 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-K | RETRY AND IN-FLIGHT RULES | 229–247 | 1158–1176 | 4.7 | L-02, L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-L | STRONGER OBLIGATIONS AND PRECEDENCE | 249–271 | 1178–1200 | 4.4, 4.7, 4.11 | L-02, L-03, L-04 | OD-09 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-M | PARTICIPATION AND IMPACT | 273–299 | 1202–1228 | 4.6 | L-04, L-05, L-06, L-07 | OD-05, OD-06 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-N | ADDITIONAL SPLITTING REQUIREMENTS | 301–317 | 1230–1246 | 4.7, 4.11 | L-07 | OD-08 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-O | AUTHORITY AND FAIL-CLOSED CONDITIONS | 319–335 | 1248–1264 | 4.8 | L-04, L-09 | OD-03, OD-04 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-P | INTERACTION WITH TRAILING AND REDUCTION | 337–350 | 1266–1279 | 4.3, 4.5, 4.9 | L-01, L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-Q | VERSIONING AND VERIFICATION | 352–362 | 1281–1291 | 4.10, 5.4 | L-10 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-R | ACCEPTANCE REQUIREMENTS | 364–407 | 1293–1336 | 9.4 | As 9.4 | As 9.4 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| EX-S | NON-AUTHORIZATIONS | 409–431 | 1338–1360 | 1.5, 7, 8 | — | OD-03, OD-04, OD-08, OD-09, OD-10, OD-11, OD-14 | `DOC_TRACED` | `N/A (boundary)` |

`N/A (boundary)` marks a clause that only limits scope or authority: there is nothing to execute, and the limit binds.
For TS-A, accepted main does hold a DEC-9 level calculation, which runs only under a test-only synthetic approval; it is
evidence of no requirement here.

### 9.2 Trailing-stop requirements (TS-J)

| Id | Requirement | Record line | Line here | Read in | Worked | Preserve | Open | Adoption | Executable |
|---|---|---|---|---|---|---|---|---|---|
| T-01 | Exact initial-stop and ATR-stop compatibility. | 208 | 427 | 3.1, 4.3 | UP-01, UP-02 | L-01, L-10 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-02 | DEC-9 at 8h − 1ns, 8h, 8h + 1ns, 16h − 1ns, 16h and 16h + 1ns. | 209 | 428 | 3.4, 4.3 | UP-01, UP-02 | L-01 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-03 | Independent 24h MAX_HOLD obligation. | 210 | 429 | 3.1, 4.4 | UP-01 | L-01, L-02 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-04 | LONG and SHORT favorable-extreme symmetry. | 211 | 430 | 4.3 | UP-04 | L-01 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-05 | No stop loosening after adverse price movement. | 212 | 431 | 4.3 | UP-04 | L-01 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-06 | Exact KS-1 tightening. | 213 | 432 | 3.4, 4.3 | UP-03 | L-09 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-07 | Exact SS-1 and SS-2 tightening. | 214 | 433 | 3.4, 4.3 | UP-03 | L-09 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-08 | Concurrent KS and SS factors use the strictest bound without compounding. | 215 | 434 | 4.3 | UP-03 | L-01 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-09 | Repeated identical risk-state observations are idempotent. | 216 | 435 | 4.3 | UP-03 | L-10 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-10 | Recovery cannot loosen an established stop. | 217 | 436 | 4.3, 4.9 | UP-04 | L-09 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-11 | Unknown risk state is not healthy-state evidence. | 218 | 437 | 4.3 | UP-04 | L-09 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-12 | Proven risk lower bounds cannot be silently discarded. | 219 | 438 | 4.3, 4.10 | UP-03 | L-09 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-13 | Missing, invalid, stale, conflicting and unauthenticated mark evidence. | 220 | 439 | 4.3, 4.10 | UP-05 | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-14 | Late-visible observations cannot rewrite historical protection. | 221 | 440 | 4.10 | UP-25 | L-10 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-15 | Equal-instant causality and phase-order preservation. | 222 | 441 | 4.4, 4.10 | UP-27 | L-08 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-16 | Exact stop equality triggers for LONG and SHORT. | 223 | 442 | 4.3 | UP-04 | L-02 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-17 | Gap behavior without fabricated stop-price execution. | 224 | 443 | 4.3, 4.7 | UP-06 | L-02, L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-18 | Partial closure and immutable excursion anchors. | 225 | 444 | 4.1, 4.3 | — | L-01, L-02 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-19 | Verified-zero discharge and fresh excursion re-entry. | 226 | 445 | 4.3, 4.9 | UP-24 | L-02, L-09 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-20 | Day-boundary and restart continuity. | 227 | 446 | 4.3, 4.10 | UP-25 | L-10 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-21 | Independent engine/verifier equivalence. | 228 | 447 | 4.10 | — | L-10 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-22 | Tampered and rehashed evidence rejection. | 229 | 448 | 4.10 | — | L-10 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-23 | Exact arithmetic and deterministic replay. | 230 | 449 | 4.10 | — | L-08, L-10 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-24 | Legacy byte preservation. | 231 | 450 | 5.3, 5.4 | UP-26 | L-01, L-10 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-25 | No production admission or readiness effect. | 232 | 451 | 8 | UP-26 | L-09 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-26 | A complete synthetic engine-to-verifier positive path under separately authorized construction. | 233 | 452 | 4.2, 4.10 | — | L-08 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-27 | No interference with previously established closure obligations. | 234 | 453 | 4.4, 4.7 | UP-14 | L-02, L-03, L-04 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| T-28 | No unauthorized risk-state recovery or source qualification. | 235 | 454 | 4.3, 7, 8 | — | L-09 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |

### 9.3 Reduction requirements (RE-M)

| Id | Requirement | Record line | Line here | Read in | Worked | Preserve | Open | Adoption | Executable |
|---|---|---|---|---|---|---|---|---|---|
| R-01 | Exact immutable KS-2 half-position target. | 365 | 856 | 4.1, 4.5 | UP-07 | L-03 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-02 | Exact SS-2 half-position target and 30-minute cumulative path. | 366 | 857 | 3.4, 4.5 | UP-08 | L-03 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-03 | SS-1 allocation reduction does not itself derive a position-reduction child. | 367 | 858 | 4.4, 5.1 | — | L-09 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-04 | LONG and SHORT close-only symmetry. | 368 | 859 | 4.7 | — | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-05 | Repeated and duplicate triggers are idempotent. | 369 | 860 | 4.4 | UP-10 | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-06 | Partial fills contribute exactly once. | 370 | 861 | 4.1, 4.7 | UP-18 | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-07 | Requests and in-flight quantities do not count as completed fills. | 371 | 862 | 4.1, 4.7 | UP-18 | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-08 | Concurrent KS-2 and SS-2 targets use maximum, not sum. | 372 | 863 | 4.5 | UP-10 | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-09 | Earlier partial reduction does not reset when full closure joins. | 373 | 864 | 4.5 | UP-11, UP-21 | L-03, L-05 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-10 | Full-closure deadlines remain binding. | 374 | 865 | 4.5 | UP-11, UP-12 | L-03, L-05 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-11 | Full-closure reference reproduces accepted standalone full-closure behavior when no earlier reduction exists. | 375 | 866 | 4.5, 4.11 | UP-13 | L-05 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-12 | Shared and full-closure-reference caps cannot create independent consumption budgets. | 376 | 867 | 4.6 | UP-15 | L-07 | OD-05 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-13 | Previously consumed participation remains accounted for. | 377 | 868 | 4.6 | UP-15 | L-07 | OD-05 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-14 | Exact large-order threshold and no child-splitting circumvention. | 378 | 869 | 4.6, 4.7 | UP-16 | L-07 | OD-05, OD-08 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-15 | Missing ADV, market-volume, conversion and applicability evidence refuse derivation. | 379 | 870 | 4.6 | UP-20 | L-07 | OD-05 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-16 | Rate reduction and exact impact-pause boundaries. | 380 | 871 | 4.6 | UP-15, UP-19 | L-06, L-07 | OD-05, OD-06 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-17 | Accepted DEC-1, depth, retry and one-in-flight behavior. | 381 | 872 | 4.7, 4.8 | UP-17, UP-22 | L-08, L-09 | OD-03, OD-07 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-18 | Exact partial satisfaction without full discharge. | 382 | 873 | 4.9 | UP-08 | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-19 | Persistent missed SS-2 deadline evidence. | 383 | 874 | 4.9 | UP-08 | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-20 | Late fills do not establish historical on-time satisfaction. | 384 | 875 | 4.9 | UP-09 | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-21 | v1 STOP and MAX_HOLD precedence. | 385 | 876 | 4.4, 4.5 | UP-14 | L-02 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-22 | Proven integrity-class precedence and IR-5 exemptions. | 386 | 877 | 4.4, 4.5 | UP-14 | L-04 | OD-04 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-23 | Recovery cannot erase targets or restore exposure automatically. | 387 | 878 | 4.9 | — | L-09 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-24 | Partial fills preserve opening-stop and trailing-stop anchors. | 388 | 879 | 4.3, 4.5 | — | L-01 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-25 | Missing or contradictory position history fails closed. | 389 | 880 | 4.1, 4.5 | — | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-26 | Equal-instant causal ordering and no retrospective trigger application. | 390 | 881 | 4.4, 4.10 | UP-27 | L-03, L-08 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-27 | Restart, day-boundary continuity and prefix invariance. | 391 | 882 | 4.10 | UP-25 | L-10 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-28 | Independent engine/verifier equivalence. | 392 | 883 | 4.10 | — | L-10 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-29 | Forged, duplicated and rehashed evidence rejection. | 393 | 884 | 4.10 | — | L-10 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-30 | Exact arithmetic and legacy byte preservation. | 394 | 885 | 4.10, 5.4 | UP-26 | L-10 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-31 | Complete synthetic partial-reduction and subsequent full-closure engine-to-verifier positive path. | 395 | 886 | 4.2, 4.5 | — | L-05, L-08 | OD-02, OD-05, OD-07, OD-08 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-32 | No production authority, admission or readiness effect. | 396 | 887 | 8 | UP-26 | L-09 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-33 | No zero crossing or exposure increase. | 397 | 888 | 4.7, 4.9 | — | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-34 | A sub-resolution unsatisfied quantity is never silently discharged. | 398 | 889 | 4.9 | UP-23 | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| R-35 | No weakening of previously applicable full-closure participation or impact constraints. | 399 | 890 | 4.6, 4.11 | UP-13 | L-05, L-06, L-07 | OD-05 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |

### 9.4 Exit requirements (EX-R)

| Id | Requirement | Record line | Line here | Read in | Worked | Preserve | Open | Adoption | Executable |
|---|---|---|---|---|---|---|---|---|---|
| E-01 | All eight obligation classes use the correct exit semantics. | 368 | 1297 | 3.3, 4.4 | — | L-02, L-03, L-04 | OD-04 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-02 | LONG SELL and SHORT BUY symmetry. | 369 | 1298 | 4.7 | — | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-03 | Verified position and no zero crossing. | 370 | 1299 | 4.1, 4.7 | — | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-04 | No exposure increase or reversal. | 371 | 1300 | 4.7, 4.9 | — | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-05 | Immediate demand is not an immediate fill. | 372 | 1301 | 4.3, 4.7 | UP-06, UP-07 | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-06 | Exact latency and book eligibility boundaries. | 373 | 1302 | 4.7 | — | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-07 | Decision and execution book identity binding. | 374 | 1303 | 4.7 | — | L-06, L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-08 | Missing, invalid, crossed and unauthenticated book refusal. | 375 | 1304 | 4.7 | UP-20 | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-09 | Accepted maximum-spread boundaries. | 376 | 1305 | 4.7 | UP-20 | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-10 | Strict requested-order depth bound and equality refusal. | 377 | 1306 | 4.7 | UP-17 | L-08 | OD-07 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-11 | Applicable CTR evidence and no depth substitution. | 378 | 1307 | 4.7 | UP-17 | L-08 | OD-07 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-12 | Independent fill-model depth-cap enforcement. | 379 | 1308 | 4.7 | UP-18 | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-13 | Exact slippage, price and fee reconstruction. | 380 | 1309 | 4.7 | UP-06 | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-14 | Full fill and correct attribution. | 381 | 1310 | 4.1, 4.7 | UP-18 | L-03, L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-15 | Partial fill and cancelled request remainder. | 382 | 1311 | 4.7 | UP-18 | L-08 | OD-09 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-16 | Rejected and unfilled attempts produce no fabricated fill. | 383 | 1312 | 4.7 | UP-18 | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-17 | Evaluation-boundary pending continuity. | 384 | 1313 | 4.7, 4.10 | — | L-08, L-10 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-18 | Applicable 30-second retry boundaries. | 385 | 1314 | 4.7 | — | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-19 | No unauthorized universal retry spacing. | 386 | 1315 | 4.7 | — | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-20 | One-in-flight invariant. | 387 | 1316 | 4.7 | UP-21 | L-02, L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-21 | Stronger obligation arrival during an in-flight attempt. | 388 | 1317 | 4.7 | UP-21 | L-02, L-03 | OD-09 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-22 | v1 precedence and unchanged historical retry semantics. | 389 | 1318 | 4.4, 4.7 | UP-14 | L-02 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-23 | DEC-1 validity, expiry and revocation. | 390 | 1319 | 4.8 | UP-22 | L-09 | OD-03 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-24 | Proven IR-5 exemptions and refusal without integrity proof. | 391 | 1320 | 4.4, 4.8 | UP-14 | L-04 | OD-04 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-25 | Shared participation consumption and exact applicability. | 392 | 1321 | 4.6 | UP-15, UP-16 | L-07 | OD-05, OD-06 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-26 | Impact threshold below, equal and above 1%. | 393 | 1322 | 4.6 | UP-19 | L-06 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-27 | Exact half-open pause expiry boundaries. | 394 | 1323 | 4.6 | UP-19 | L-06 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-28 | Missing impact evidence remains blocking. | 395 | 1324 | 4.6 | UP-20 | L-06 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-29 | Exact quantity truncation and below-resolution residual. | 396 | 1325 | 4.7, 4.9 | UP-23 | L-08 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-30 | Partial satisfaction versus verified-zero discharge. | 397 | 1326 | 4.9 | UP-09, UP-24 | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-31 | Immutable trailing and reduction anchors. | 398 | 1327 | 4.1, 4.5 | UP-11 | L-01, L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-32 | Permanent missed-deadline evidence. | 399 | 1328 | 4.9 | UP-08 | L-03 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-33 | Equal-instant causal precedence. | 400 | 1329 | 4.4, 4.10 | UP-27 | L-03, L-08 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-34 | Applicable additional splitting constraints remain enforced. | 401 | 1330 | 4.7, 4.11 | UP-16 | L-07 | OD-08 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-35 | Independent verifier and tampered evidence rejection. | 402 | 1331 | 4.10 | — | L-10 | OD-02 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-36 | Deterministic replay and multi-day prefix preservation. | 403 | 1332 | 4.10 | UP-25 | L-10 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-37 | Legacy byte preservation. | 404 | 1333 | 5.3, 5.4 | UP-26 | L-10 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-38 | Complete supported synthetic positive and negative paths. | 405 | 1334 | 4.2, 4.7 | — | L-08 | OD-02, OD-04, OD-05, OD-07, OD-08 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-39 | No fabricated exchange-native capability or cancellation acknowledgment. | 406 | 1335 | 3.3, 4.7 | — | L-08 | OD-09 | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |
| E-40 | No production admission, execution authority or readiness effect. | 407 | 1336 | 8 | UP-26 | L-09 | — | `DOC_TRACED` | `NOT_EXECUTED / NOT_IMPLEMENTED` |

## 10. Adoption verification matrix

> **Status: REFERENCE.**

### 10.1 Content binding

The base of this change is `main` f11c5ebb160fe9705cadcf3bb86a628213f9aa44 (tree
efd6cf8013f53a6d54e749ed618615318291a911).

| File | Base blob | At the head of this change |
|---|---|---|
| `docs/PRDV4_MULTI_MARKET_CRYPTO.md` | `455cdc1c988ad2d4af2767f0233c4e9cc6406316` | Unchanged |
| `docs/crypto_core/agent_workflow.md` | `6c151f0daccb017db355a16f65b3666eff6d483b` | Unchanged |
| `docs/crypto_core/governance_decision_framework.md` | `80505c26904c9d6f591051eba6187479da4699db` | Unchanged |
| `docs/crypto_core/s1_approved_doctrine_adoption_v1.md` | `d351b4fb0f92e03ab96e11f71708b733f9c3cb16` | Unchanged |
| `docs/crypto_core/s1_protective_nonurgent_method_doctrine_adoption_v1.md` | `17e7e6eb4aba8a501aa7e84d5582bcb065da2ec0` | Unchanged |
| `docs/crypto_core/s1_hd04_pe1_method_doctrine_adoption_v1.md` | `b7ea2363b76f27ef20e8d3a7269eb26be94d6ef2` | Unchanged |
| `docs/crypto_core/s1_own_history_residual_doctrine_adoption_v1.md` | `0d3e140f041d1f39da018e533a0319b04929f17d` | Unchanged |
| `src/crypto_core/validation/historical_execution_economics.py` | `00dcb2d72af8a0e17f86d2279303cc2c9b7df60a` | Unchanged |
| `src/crypto_core/validation/historical_position_management_policy.py` | `ef97546833d75ee589dbb90858795316c24393ad` | Unchanged |
| `src/crypto_core/validation/governed_paper_protective_ledger.py` | `c80fd61e5eda8211e4ebb7acd9d6e695cc8b3c18` | Unchanged |
| `src/crypto_core/validation/governed_paper_protective_authority.py` | `ac7ce24f6437bda03c6a0925f01eec37168653dc` | Unchanged |
| `src/crypto_core/validation/governed_paper_entry_safety.py` | `107f7376fb7b80d1deca5bd46622b05ff72a2fa7` | Unchanged |
| `src/crypto_core/validation/governed_paper_system_state.py` | `5bb57a0210698ffb5f386cc60c1523e477100d74` | Unchanged |
| `docs/crypto_core/paper_trading_phase_map.md` | `a6c630817f29a5839de2d8a110c21d592ce528c7` | `cde03aad06f160e7ea8c14c62d2ad038d47222df`: the base bytes, then section 25 |
| `docs/crypto_core/s1_unified_protective_doctrine_adoption_v1.md` | Absent | New: this document |

### 10.2 Checks

Checks T-UPD-01 to T-UPD-12 are the writer's documentary checks of this change. They are not an independent audit.

| Id | Check | Required result |
|---|---|---|
| T-UPD-01 | Sections 2.1 to 2.3 | The three records, line for line: the digests of section 1.1 |
| T-UPD-02 | Clause and requirement counts | 11, 14 and 19 clauses (44); 28, 35 and 40 requirements (103); each in section 9 exactly once |
| T-UPD-03 | Requirement text in sections 9.2 to 9.4 | Equal to the record line it cites, and both line numbers are right |
| T-UPD-04 | Action grant | Verbatim: SHA-256 `7ae4ce7abc7e43d2bbb3f7600a8b52d6b7e7ac71a037aca63c1d32326b8c7997` |
| T-UPD-05 | Section 5.1 quotations | Byte-identical to the cited lines of the base blobs |
| T-UPD-06 | Citations | Every cited file line exists at the base and says what is cited; every section, UP, L and OD code resolves |
| T-UPD-07 | Section 6 numbers | Recomputed with exact rationals |
| T-UPD-08 | Cross-contract reading | Symmetry and monotonicity (UP-01 to UP-05); thresholds and strictness (UP-16, UP-17, UP-19); anchors (UP-11 to UP-13, UP-24); concurrent demand (UP-10 to UP-14); shared and reference participation (UP-15, UP-16); fills and requests (UP-18); an attempt in flight (UP-21); partial and zero (UP-08, UP-09, UP-23, UP-24); authority (UP-22); missing evidence (UP-05, UP-17, UP-20); deadlines and replay (UP-08, UP-09, UP-25); equal instants (UP-27); legacy and successor, production refusal (UP-26): no contradiction with the cited provisions |
| T-UPD-09 | Unchanged files | PRDV4, every other doctrine record and all code and tests: base blobs |
| T-UPD-10 | Phase map | The base blob's bytes are an exact prefix of the head's; only section 25 is added |
| T-UPD-11 | Changed paths and format | Exactly this document and the phase map; `git diff --check` reports nothing; every relative link resolves |
| T-UPD-12 | Values and pending set | No number beyond the decisions; every item of section 7 stays open; no text qualifies a source or grants authority |
| T-UPD-13 | Exact-head CI and audit | Required CI succeeds on the head; the protected independent audit runs on that head. A self-audit never satisfies it |
| T-UPD-14 | Merge and post-merge | Only after the human's exact-head standard-merge authorization; then `main` holds both files with their blobs at that head |
