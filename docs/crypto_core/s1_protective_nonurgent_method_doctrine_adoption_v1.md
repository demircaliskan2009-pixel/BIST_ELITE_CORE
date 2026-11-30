# S1 Protective Nonurgent Method Doctrine Adoption V1

> Adoption record of the human decision `S1_PROTECTIVE_NONURGENT_METHOD_DECISION_V1`, revision r1, of 2026-11-30 for
> the governed paper path of `LIMITED_S1_PAPER_V1`, contract `S1_PROTECTIVE_NONURGENT_METHOD_DOCTRINE_ADOPTION_V1`. It
> resolves the two protective methods that the companion (`docs/crypto_core/s1_approved_doctrine_adoption_v1.md`) left
> pending: the cumulative target path HC-11c (item 4.4, section 2) and the impact measure HC-11f (item 4.5, section 3),
> as Tier III construction methodology. It implements nothing and admits nothing. The participation method (HD-04) and
> DEC-1 authority stay unapproved, so no nonurgent protective child can be derived, and every governed S1 entry stays
> refused (sections 5 and 8).

## 0. Status, source and reading rules

### 0.1 Status and effect

- **Adoption merge.** This document and its phase-map entry take effect together, and only when four things hold:
  this change has passed its own independent protected acceptance audit by the `ACTIVE_SOL_AUDITOR`
  (`docs/crypto_core/agent_workflow.md` sections 24.3 and 24.4) with the required exact-head CI; the human has
  separately authorized its standard merge by naming the pull request, its exact head and the merge command (section
  24.5); that merge is done; and post-merge verification proves that `main` holds both changed files byte for byte as
  at that head. Until then this document has no force: the companion binds as written, and HC-11c and HC-11f stay
  `PENDING_HUMAN_DECISION` (companion sections 0.4, 11.2 and 12.1).
- **Role.** This document holds the decision record (section 1), the two adopted methods (sections 2 and 3), the
  forward-only supersession of the passages that state them as pending (section 4) and the acceptance trace for a
  later construction (section 6). It adds no doctrine beyond the decision. Between this document and PRDV4, PRDV4
  governs. Between this document and the companion, this document governs HC-11c, HC-11f and the status of items 4.4
  and 4.5 only; every other text of the companion binds as written, PROTECTIVE_OBLIGATION_LEDGER_V2 (companion section
  6) included. Between two safety rules the stricter one applies.
- **Tier.** III methodology: decisions A and B as decided, for construction only, under `LIMITED_S1_PAPER_V1`. IV
  implementation: not authorized.
- **Forward-only.** No other doctrine document is edited. PRDV4, the companion and every earlier adoption record stay
  byte-identical, and the phase map only gains its section 23. From the adoption merge the passages of section 4.1 are
  superseded to the extent stated there; they stay in their documents as history, and nothing earlier is erased,
  re-dated or re-read.

### 0.2 Status blocks

Every heading below carries one status block:

- **ADOPTED** — binding from the adoption merge, as written.
- **APPROVED_METHODOLOGY** — approved for construction only. It binds a later, separately authorized implementation
  contract and is not implemented; until then the accepted behaviour stays as it is.
- **PENDING_HUMAN_DECISION** — non-normative. No value, method, state or permission may be read, defaulted,
  implemented or admitted from it.
- **REFERENCE** — supporting record, index, analysis or acceptance criteria. It adds no rule.

### 0.3 Reading rules

- Section 1.2 reproduces the relayed packet word for word and line for line, blank lines included. Its only non-ASCII
  characters are the relayed `×` and `–`.
- The adopted methods bind in the decision's own words: the blocks `APPROVED_DECISION_A` and `APPROVED_DECISION_B` of
  section 1.2. Sections 2.2 and 3.2 map each term and requirement to the accepted doctrine it applies; a mapping adds
  no rule. Where the words leave an implementation-relevant point open, section 3.3 records it as pending instead of
  selecting an answer.
- "Companion" is `docs/crypto_core/s1_approved_doctrine_adoption_v1.md`, and "companion 6.4" is its section 6.4. Line
  references point into the blobs at the base of this change, `main` ab98f38e6b589b8b4969ec1aa4e17199ab649cda (section
  9.1); a bare `:N` continues the file named before it.
- Missing, unproven or unknown evidence stays BLOCKED or HOLD. No status block, quotation, trace or verification row of
  this document is a permission.

## 1. Decision record

> **Status: REFERENCE** — the decision this document adopts.

### 1.1 Record

```text
CONTROLLER_RELAYED_HUMAN_DECISION_RECORD_V1
RECORD            S1_PROTECTIVE_NONURGENT_METHOD_DECISION_V1, revision r1.
DATE              2026-11-30. The exact approval time is not recorded (UNKNOWN).
DECIDED BY        The human project owner, in the human's conversation with the ChatGPT controller. No repository
                  mechanism authenticates the approver.
RELAYED BY        The ChatGPT controller, in its implementation packet for contract
                  S1_PROTECTIVE_NONURGENT_METHOD_DOCTRINE_ADOPTION_V1. Section 1.2 reproduces the relayed decision.
HUMAN STATEMENT   "d'rekt her;ey' otomat'k oanylioyorum merge de yetk' vermeden ,nce sor sadecr bundan sonra"
                  (verbatim, Turkish, as relayed; section 1.3 gives a reading aid).
SCOPE             As relayed: the statement approves the complete controller methodology decision packet that
                  immediately preceded it, which the relay reproduces (APPROVED_DECISION_A, APPROVED_DECISION_B,
                  PRESERVED_INVARIANTS, EXPLICITLY NOT APPROVED, ADOPTION_BOUNDARY). It is not read as authorization
                  for unknown future methodology, policy exceptions or merge.
SUBJECT           Companion items 4.4 (HC-11c: target path and minimum spacing) and 4.5 (HC-11f: impact measure),
                  PENDING_METHOD on main ab98f38e6b589b8b4969ec1aa4e17199ab649cda, which was main from 2026-11-28
                  until after the decision was relayed.
DECISION          A: DETERMINISTIC_CUMULATIVE_PROTECTIVE_TARGET_V1 (HC-11c). B: AUTHENTICATED_PROTECTIVE_IMPACT_PAUSE_V1
                  (HC-11f). Both are methodology decisions for the S1 nonurgent v2 protective path.
AUTHORIZES        Preparation of a separate doctrine adoption candidate. This change is that candidate.
NOT AUTHORIZED    A doctrine change by the decision itself, implementation, a production policy artifact, merge, and
                  every item of its EXPLICITLY NOT APPROVED list.
SIGNATURE         None. The repository holds no signature, message identifier or permanent URL for this decision,
                  and this record claims none.
BINDING ACT       The human's separate exact-head standard-merge authorization of this change.
```

### 1.2 Relayed packet

The approval source packet as relayed, word for word and line for line, from its `APPROVAL_SOURCE_PACKET` line to the
last line of its `ADOPTION_BOUNDARY` block (138 lines). The decision part runs from `APPROVED_DECISION_A`
on (120 lines). Each digest is SHA-256 over the lines joined by line feeds, without a final line feed:

- whole block: `e0998e574e146ed39d074df65ffbf6c1cbe3cd736fc7b6baba73a8ef81a5e2a4`;
- decision part: `cc98a63b546bbdef0258ea6a92da4ea3d957dd9d11d69dc9ef5e85e3cdd77177`.

```text
APPROVAL_SOURCE_PACKET

DECISION_ID=S1_PROTECTIVE_NONURGENT_METHOD_DECISION_V1
REVISION=r1
APPROVAL_DATE=2026-11-30
ACTOR=human project owner in the controller conversation
SOURCE_TYPE=controller-relayed attributable human decision
EXACT_APPROVAL_TIME=UNKNOWN
SIGNATURE=UNKNOWN

Original human approval:

"d'rekt her;ey' otomat'k oanylioyorum merge de yetk' vermeden ,nce sor sadecr bundan sonra"

This approves the complete immediately preceding controller methodology decision packet reproduced below.

Do not interpret the statement as authorization for unknown future methodology, policy exceptions or merge.

APPROVED_DECISION_A

HC-11c

DETERMINISTIC_CUMULATIVE_PROTECTIVE_TARGET_V1

Approve one cumulative position-level target using the existing immutable position schedule anchor.

Definitions:

Q0 = ANCHOR_Q0
t0 = ANCHOR_OPENED
D(t) = earliest applicable deadline among open nonurgent obligations
C(t) = cumulative verified attributed close-only fills
Rem(t) = verified remaining position

For t >= t0, while a nonurgent obligation remains open:

If D(t) > t0:

TARGET(t) = Q0 × min(1, max(0, (t - t0) / (D(t) - t0)))

Otherwise:

TARGET(t) = Q0

DEMAND(t) = max(0, TARGET(t) - C(t))

Requirements:

1. Preserve the immutable schedule anchor.
2. A joining obligation may advance the effective deadline but never restart the schedule or resize its anchor.
3. TARGET is nondecreasing and bounded by Q0.
4. Every attributed close-only fill counts exactly once, including existing v1 STOP and MAX_HOLD fills.
5. In-flight requested quantities are not completed fills.
6. A newly known obligation changes the target only from its verified knowledge coordinate forward.
7. At or after the effective deadline, demand the verified remaining quantity, subject to every applicable cap and authority condition.
8. A missed deadline never proves discharge and never relaxes a cap.
9. Use exact rational arithmetic. Never use rounded display values for threshold decisions.
10. Preserve the accepted equal-instant event order.
11. Add no fixed child grid or new minimum-spacing parameter. Preserve the existing applicable 30-second retry rule.
12. Evaluate only at injected deterministic instants. No autonomous scheduler or loop.

APPROVED_DECISION_B

HC-11f

AUTHENTICATED_PROTECTIVE_IMPACT_PAUSE_V1

Approve the existing VWAP-to-mid impact methodology for S1 nonurgent v2 protective children.

For each verified nonzero child fill:

m = abs(fill_VWAP - decision_mid) / decision_mid

The decision_mid must be positive, authenticated, point-in-time visible at the child's decision coordinate and bound to its proving book evidence.

The fill VWAP must be independently reconstructed from the accepted paper fill model and attributed fill records.

If m > 0.01:

Block subsequent nonurgent v2 child derivation for 300 seconds of injected time after the fill.

If m = 0.01:

The strict impact threshold does not trigger a pause.

Requirements:

1. Compare the exact value, without premature rounding.
2. No missing, malformed, unauthenticated or future-visible book or fill evidence may establish a valid measurement.
3. Missing required impact evidence leaves the applicable cap unproven and prevents nonurgent child derivation.
4. An active pause never resets the schedule anchor, extends an obligation deadline or discharges an obligation.
5. Pause boundaries must be deterministic and replayable.
6. Preserve historical fill and pause records without rewriting their prior knowledge state.
7. Preserve the existing v1 STOP and MAX_HOLD precedence.
8. Preserve the existing integrity-class exemptions under IR-5 for proven KS-4 and SS-4 obligations.
9. Apply every other binding authority, depth, participation and position constraint independently.

PRESERVED_INVARIANTS

The existing PROTECTIVE_OBLIGATION_LEDGER_V2 contract remains binding.

No zero crossing.
No exposure increase.
No fabricated fill.
No duplicate attribution.
No re-anchoring.
No retrospective knowledge.
No unproven cap treated as PASS.
No discharge without verified zero position.
No weakening of existing protective obligations.

EXPLICITLY NOT APPROVED

HD-04 participation methodology.
ADV denominator or measurement window.
HC-05d operator raise channel.
HC-11a, HC-11b or HC-11e.
New risk parameters.
Source qualification.
DEC-1 production authority.
C1–C9.
Risk-policy production approval.
Any readiness transition.
Real paper execution.
Private API or real orders.
Scheduler or autonomous loop.
Shadow or live execution.
Capital mutation.

ADOPTION_BOUNDARY

The human authorizes these two exact methodology decisions for preparation of a separate doctrine adoption candidate.

This decision does not itself modify repository doctrine, authorize implementation, approve a production policy artifact or grant merge authority.

The methodology becomes canonical only after its own independent protected acceptance audit, required exact-head CI, separate human merge authorization and post-merge verification.

All earlier records, unresolved dependencies and historical evidence remain preserved.
```

### 1.3 Source and authority

| Record | Class | Establishes | Does not establish |
|---|---|---|---|
| The human statement of 2026-11-30, as relayed | Attributable human approval, relayed by the controller | As relayed, that the human approved the controller methodology decision packet that immediately preceded it | Exact text on its own, a signature, an approval time, or any authority for unknown future methodology, policy exceptions or merge |
| The controller's relay (section 1.2) | Controller relay of exact text | The exact wording of decisions A and B, the preserved invariants, the exclusions and the adoption boundary, and the limits on reading the statement | That the reproduced text equals, byte for byte, the packet the human saw: the controller conversation is outside the repository and the executing session, and the relay is the only evidence of that binding |
| The HC-11c and HC-11f bullets quoted in companion 6.4 (lines 652–656 and 685–687) | Historical proposal text, `PENDING_HUMAN_DECISION` until this adoption | The methods that decision A restates and decision B calls "the existing VWAP-to-mid impact methodology" | Any approval: the methods bind only in the decision's wording (section 4.4) |
| The `HUMAN_ACTION_GRANT` of the implementation packet (quoted below) | Human action grant to the executing session | The docs-only scope: one checkout, one branch, the two files, one commit, one push, one draft pull request | Any methodology approval, ready-for-review, review approval, merge, branch deletion or thread resolution |

Relay binding: the implementation packet is the opening user record of the executing Claude Code session
(2026-11-30T18:51:17.474Z), raw JSONL line SHA-256 `967ba92c170a1a0a1ea798f83234aba6232019450f90632244b2f7f42378a8c3`.

Reading aid for the human statement (REFERENCE; not part of the decision and of no authority): typed with a keyboard
layout mismatch, it reads in standard Turkish "direkt herşeyi otomatik onaylıyorum merge de yetki vermeden önce sor
sadece bundan sonra", approximately "I directly approve everything automatically; from now on, only ask before
granting merge authority." The scope that binds is the relay's (section 1.1).

The action grant, verbatim (23 lines, SHA-256 `db71db0bc894a2fd1efd8676c2da4b807d9a3b077908b580119d4f7b4383a782`):

```text
HUMAN_ACTION_GRANT

By sending this prompt, I explicitly authorize this current specialist session, after successful mandatory preflight, to perform:

- Supported repository attachment with push capability.
- One isolated clean writer checkout from exact BASE.
- Creation of the named topic branch.
- Modification of only the two ALLOWED_FILES.
- One scoped commit.
- One normal push to the named branch.
- One draft PR into main.

This grant is confined to this contract, exact BASE, named branch and current executing session.

No additional routine confirmation is necessary when the grant and all preconditions are satisfied.

If host permissions deny an operation, stop. Do not circumvent the denial.

No ready-for-review, review approval, merge, branch deletion or thread resolution.

Writer ownership ends at publication handoff.

Controller owns terminal CI polling.
```

### 1.4 Clause mapping

| Block of section 1.2 | Applied in |
|---|---|
| `APPROVAL_SOURCE_PACKET` fields, the original human approval and its two reading limits | Sections 1.1 and 1.3 |
| `APPROVED_DECISION_A`: definitions, TARGET(t) and DEMAND(t) | Section 2.1 |
| `APPROVED_DECISION_A`: requirements 1–12 | Section 2.2 |
| `APPROVED_DECISION_B`: scope, m, decision_mid, fill VWAP, the strict threshold and the 300-second block | Section 3.1 |
| `APPROVED_DECISION_B`: requirements 1–9 | Section 3.2; requirement 5 also section 3.3 |
| `PRESERVED_INVARIANTS` | Section 4.3 |
| `EXPLICITLY NOT APPROVED` | Sections 7 and 8 |
| `ADOPTION_BOUNDARY` | Sections 0.1 and 8 |

### 1.5 Forward-only provenance

The decision is recorded as given on 2026-11-30 and is not backdated. The companion's statements that HC-11c and
HC-11f were pending stay true for their time, from that record's adoption merge until this one. The ledger
construction recorded in phase map section 12 stays a construction that reads neither method.

## 2. HC-11c — cumulative protective target (item 4.4)

> **Status: APPROVED_METHODOLOGY** — for construction only, under `LIMITED_S1_PAPER_V1`, from the adoption merge. Not
> implemented: the accepted ledger computes no TARGET(t) and derives no nonurgent child
> (`src/crypto_core/validation/governed_paper_protective_ledger.py:55-59`), and it stays byte-identical until a
> separately authorized construction builds this method.

### 2.1 Text

The method is the block `APPROVED_DECISION_A` of section 1.2, from its line `HC-11c` through its requirement 12, word
for word. It is not restated here. It resolves item 4.4 whole: the target path is TARGET(t) as decided, and the minimum
spacing is none (requirement 11).

### 2.2 Reading notes

> **Status: REFERENCE** — cross-references only; section 2.1 and the cited sections govern.

| Term or requirement | Accepted doctrine it applies | Note |
|---|---|---|
| Q0, t0 | Companion 6.2 `anchor_q0` and `anchor_opened` | Fixed by the first v2 obligation on the open position, an integrity-class one included; re-derived from the sealed position and trigger history, never supplied |
| D(t) | Companion 6.2 `effective_deadline` and 6.4 "Effective deadline": D_eff(t), the minimum of D_k over the open nonurgent obligations | Never increases. The accepted S1 deadlines are KS-3 at its trigger + 30 minutes and SS-3 at its trigger + 15 minutes (INTRADAY; `governed_paper_protective_ledger.py:124`, `:129-130`), each later than its trigger and so later than t0. On the S1 path TARGET therefore takes its first branch; the second (D(t) ≤ t0) is the method's rule for an immediate deadline (T-PROT-24) |
| C(t) | Companion 6.2 `closed`; 6.4 "No double counting" | Since ANCHOR_OPENED, each fill id once, from every source. The accepted ledger also counts close-only decision exits (`GovernedPaperProtectiveFillSource.DECISION`, `:210`) |
| Rem(t) | Companion 6.2 `remaining`: min(ANCHOR_Q0 − C(t), abs(the verified position)) | A difference between the two terms is `POSITION_UNPROVEN` and no child (6.4) |
| "while a nonurgent obligation remains open" | Companion 6.3 (obligations stay open until `DISCHARGED`); 6.4 "Integrity class"; 6.6 | Once a nonurgent obligation opens, TARGET(t) is defined until discharge. While a proven KS-4 or SS-4 obligation is open, DEMAND(t) = Rem(t) under IR-5 and TARGET does not pace the walk |
| DEMAND(t) and the child | Companion 6.4 "Child demand and size" | child = min(DEMAND(t), Rem(t), R(t), the depth cap), truncated toward zero at the canonical decimal scale, sent only when positive, with DEC-1 authority, at an admissible authenticated book instant and outside an impact pause. R(t) needs HD-04 (section 5) |
| Requirements 1 and 2 | Companion 6.2 (the anchor never moves or resizes); 6.4 (a joining trigger keeps or advances D_eff) | — |
| Requirement 3 | Companion 6.4 | D(t) never increases, so (t − t0) / (D(t) − t0) grows with t and with every earlier deadline, and min(1, ·) bounds it: TARGET(t) never decreases and never exceeds Q0 (T-PROT-32) |
| Requirements 4 and 5 | Companion 6.4 "No double counting" | A child or v1 attempt in flight adds nothing to C(t) until its fill is attributed |
| Requirement 6 | Companion 6.2 `opened` (τ_k, the injected PIT instant at which the trigger became known); 6.6 step 3 | A joining obligation enters D(t) at τ_k and later only; at τ_k it precedes that instant's derivation (6.6 step 4; T-PROT-26) |
| Requirement 7 | Companion 6.4: "at or after D_eff the whole remainder is demanded" | For t ≥ D(t), TARGET(t) = Q0 and DEMAND(t) = Q0 − C(t), which equals Rem(t) on a consistent history; every cap and DEC-1 authority still bind the child |
| Requirement 8 | Companion 6.3 (`UNFULFILLED_PROTECTIVE_OBLIGATION_V1`; `DISCHARGED` only on a verified zero position) | The obligation stays open and closing continues under the same caps |
| Requirement 9 | Companion 6.6 (exact rational arithmetic) | TARGET(t) and DEMAND(t) are exact rationals over integer nanosecond instants. The only rounding is the companion's truncation of the child quantity, which sizes an order and decides no threshold; a rendered amount never decides |
| Requirement 10 | Companion 6.6 "Equal instants"; the accepted ledger rule `equal_instant_order` (`governed_paper_protective_ledger.py:540-547`) | Unchanged |
| Requirement 11 | Companion 6.4: "There is no fixed grid; a minimum spacing would be a performance choice", and "Retry" (§1.19 item 4) | No grid and no spacing parameter. After a missing admissible book or proven exchange unavailability, the next attempt is at the first admissible instant at least 30 seconds later, as the accepted engine applies it to a book-rejected child (`historical_execution_economics.py:1508`, `:2320-2323`) |
| Requirement 12 | Companion 6.6: "There is no autonomous loop: every instant is injected" | A deadline is evaluated at the first injected instant at or after it |

## 3. HC-11f — authenticated impact pause (item 4.5)

> **Status: APPROVED_METHODOLOGY** — for construction only, under `LIMITED_S1_PAPER_V1`, from the adoption merge,
> except the one point of section 3.3, which is `PENDING_HUMAN_DECISION`. Not implemented: the accepted ledger produces
> no `PAUSED` event and no `IMPACT_PAUSE` reason (`governed_paper_protective_ledger.py:52-53`, `:65`), and it stays
> byte-identical until a separately authorized construction builds this method.

### 3.1 Text

The method is the block `APPROVED_DECISION_B` of section 1.2, from its line `HC-11f` through its requirement 9, word
for word. It is not restated here. It resolves item 4.5: the impact measure is m as decided, and the §1.19 pause is the
300-second block of nonurgent v2 child derivation, apart from the boundary instant of section 3.3.

### 3.2 Reading notes

> **Status: REFERENCE** — cross-references only; section 3.1 and the cited sections govern.

| Term or requirement | Accepted doctrine it applies | Note |
|---|---|---|
| Source rule and scope | PRDV4 §1.19 Position Closure Protocol item 3 ("If market impact > 1% during closure → pause 5 minutes, reassess"); companion 6.4, which sends a child only "outside an impact pause"; D13 (PRDV4 §1.29 CRISIS) | Decision B applies to every S1 nonurgent v2 child: of a `KS3_CLOSE`, of an `SS3_CLOSE` or of a schedule that holds both |
| "the existing VWAP-to-mid impact methodology" | The HC-11f proposal quoted in companion 6.4 (lines 685–687) | Decision B restates it with its own conditions, and its wording governs (section 4.4) |
| "verified nonzero child fill" | Companion 6.2 `children`; 6.3 (fills only from the accepted paper fill model on an authenticated PIT book) | A child with zero filled quantity (rejected, unfilled or still in flight) has no fill: nothing is measured, no block opens and no measurement is left unproven. A partial fill is nonzero and is measured on its own VWAP |
| "the fill" and its instant t_f | Companion 6.7 (a fill may be partial, its remainder cancelled) | The accepted engine executes a child against one book (`historical_execution_economics.py:2302-2311`), so a child's fill has one instant t_f, its FILL-phase event |
| fill_VWAP | Companion 6.2 `children` (filled quantity and VWAP) | Σ q_i · p_i / Σ q_i over the child's attributed fill records. The accepted ledger computes this ratio exactly and then renders it for its record (`governed_paper_protective_ledger.py:1320-1340`); the rendering is artifact output only and never the measured value |
| decision_mid | Companion 6.4 (a child is sent only at an admissible authenticated book instant); the accepted fill model's mid = (bid + ask) / 2 (`historical_execution_economics.py:52-53`) | The mid of the authenticated book that proves the child's admissibility at its decision coordinate. A construction binds exactly one such book through that proof; without one bound, positive and visible book the measurement is unproven (requirement 3) |
| m > 0.01 and m = 0.01 | — | A strict comparison of exact rationals: m = 1/100 opens no block |
| "subsequent ... after the fill" | Companion 6.6 equal-instant order (step 1, the fill outcome, before step 4, the one derivation); the engine runs the protective step in the fill's own continuation (`historical_execution_economics.py:2324-2327`) | The block starts at t_f: a derivation at t_f follows the fill and is subsequent to it. It covers every injected instant t with t_f ≤ t < t_f + 300 s; the instant t_f + 300 s is section 3.3 |
| What the block covers; requirements 7 and 8 | Companion 6.4 "v1 precedence"; IR-5 | It blocks nonurgent v2 child derivation only: never a v1 STOP or MAX_HOLD attempt, and never an integrity-class child. A proven KS-4 or SS-4 obligation stays open until `DISCHARGED`, so once one opens the schedule derives no nonurgent child and the block has nothing left to stop. In S1 the engine holds one net position per lineage, so one schedule is open at a time; whether a block reaches a concurrent schedule does not arise in S1 and is not decided here |
| Requirement 4 | Companion 6.2 and 6.3 | During a block TARGET(t) keeps rising (it depends only on t, t0 and D(t); compare T-PROT-29), and no anchor, deadline or obligation changes. A deadline reached with Rem(t) > 0 during a block is recorded unfulfilled, and `IMPACT_PAUSE` becomes a producible reason of 6.3. Where several reasons apply, the accepted construction records the first failing link of its `unfulfilled_reason_order` (`governed_paper_protective_ledger.py:550`); where `IMPACT_PAUSE` enters that order is a construction mapping for its own audit, and no outcome depends on it |
| Requirements 2 and 3 | Companion 0.3 and 6.4 (`CAP_UNPROVEN`: an unproven cap sends nothing) | A valid measurement needs a positive authenticated decision mid, visible at the decision coordinate and bound to its proving book, and a VWAP reconstructed from the accepted fill model and attributed fill records. Missing, zero, malformed, unauthenticated or future-visible evidence leaves m unproven: the impact cap is `CAP_UNPROVEN`, and no nonurgent child is derived. A child that cannot be bound to a valid decision mid at its decision coordinate is therefore not derived. The decision sets no end to this refusal and this document adds none; no expiry is inferred from the 300 seconds of a block |
| Late evidence; requirements 5 and 6 | Companion 6.3 (append-only events) and 6.6 (history is permanent); phase map section 12 (the ledger prefix before E_k is replay-stable, X1) | Evidence counts only from its own verified knowledge coordinate and never changes a derivation, block or record at an earlier coordinate. A decision mid that becomes visible after the child's decision coordinate never qualifies for that child |
| Requirement 9 | Companion 6.1, 6.4, 6.5 and section 7 | R(t) (HD-04), the fill model's depth cap, the liquidity-regime halving, DEC-1 authority, the authenticated book and position, one child in flight and v1 precedence each bind on their own. The block relaxes none of them and none of them relaxes the block |

### 3.3 Pending: the pause end instant (PE-1)

> **Status: PENDING_HUMAN_DECISION** — non-normative. No instant, value, method or permission may be read from it.

Decision B blocks nonurgent v2 child derivation "for 300 seconds of injected time after the fill" and requires
deterministic and replayable pause boundaries (its requirement 5). Its words do not say whether the injected instant
exactly t_f + 300 s lies inside the block or after it, and both readings are deterministic. This document selects
neither.

- **PE-1.** Whether a nonurgent v2 child may be derived at the injected instant t_f + 300 s exactly.
- **While pending.** That instant is not proven to lie outside the block, so no nonurgent v2 child is derived at it: a
  child is sent only outside an impact pause (companion 6.4), and an unproven condition stays BLOCKED (companion 0.3).
  This is the fail-closed handling of an unproven condition, not a selection of either reading. Every instant t with
  t_f ≤ t < t_f + 300 s is inside the block (section 3.2), and every instant after t_f + 300 s is outside it.
- **Resolution.** Only a later human decision that states the boundary in exact text resolves PE-1, through its own
  adoption change.
- **Reach.** PE-1 changes no current result: while HD-04 and DEC-1 stay unapproved, no nonurgent child is derived at
  any instant (section 5).

## 4. Forward-only supersession and unchanged doctrine

> **Status: ADOPTED** — binding from the adoption merge.

### 4.1 Superseded passages

From the adoption merge these passages of the companion (blob `d351b4fb`) are superseded to the extent stated, and to
that extent keep no force. The companion is not edited.

| Companion passage | Lines | Status before | From the adoption merge |
|---|---|---|---|
| Section 0.4, lead | 72–75 | HC-11c and HC-11f `PENDING_HUMAN_DECISION` | Both decided (sections 2 and 3). The condition "until a later human decision approves a method and a separate change adopts it" is met for items 1 and 2 |
| Section 0.4, item 1 "No target path" | 77–79 | TARGET(t) undefined; none computed, recorded or bound | TARGET(t) and the nonurgent DEMAND(t) are defined (section 2). A construction may compute, record and bind them, the TARGET(t) binding of `MERGED` included |
| Section 0.4, item 2 "No impact measure" | 80–81 | The §1.19 pause stands with its measure undefined | The measure and the block are defined (section 3; PE-1 pending) |
| Section 0.4, item 3 "No nonurgent child" | 82–87 | Each undefined bound handled as an unproven cap | Superseded only as far as it treats TARGET(t) and the impact measure as undefined bounds. Its consequences continue through its last sentence: while HD-04 or its sources are unapproved (`CAP_UNPROVEN`) or DEC-1 authority is absent (`AUTHORITY_UNPROVEN`), no nonurgent v2 child is derived, a passed deadline appends `UNFULFILLED_PROTECTIVE_OBLIGATION_V1`, the obligation stays open and entries stay refused |
| Section 0.4, qualification paragraph | 100–103 | The listed terms read with section 0.4 | The qualification ends for the HC-11c and HC-11f terms: the impact measure id of `caps`, the target path of 6.2, `PAUSED`, the TARGET(t) binding of `MERGED`, `IMPACT_PAUSE`, the TARGET and impact-pause terms of 6.4, the paced target of 6.6 and the section 10.5 results that test them. The child-demand term still reads R(t) and DEC-1 authority (item 3) |
| Section 0.6, last sentence | 140 | Every HC choice pending | HC-11c and HC-11f decided; every other HC choice stays pending |
| Section 6, status block | 567 | The HC-11c and HC-11f bullets of 6.4 pending | Decided; the bullets stay as history (section 4.4) |
| Section 6.4, status block | 642–643 | The two quoted bullets `PENDING_HUMAN_DECISION`; the child-demand and impact-pause terms read with section 0.4 | The methods bind as decided; those terms are read with section 0.4 as superseded here |
| Section 6.4, the two quote headers | 650, 683 | `PENDING_HUMAN_DECISION`, not adopted | Resolved by the decision; the quoted proposals keep no force (section 4.4) |
| Section 7.2, row "§1.19 item 3" | 775 | Impact measure pending | Decided (section 3). Section 7 stays `PENDING_HUMAN_DECISION` for HD-04 |
| Section 10.5, status block | 1009–1013 | The TARGET(t), nonurgent DEMAND(t) and T-PROT-04 results do not apply | They are acceptance criteria for a construction of the decided methods (section 6). No nonurgent child is derived while HD-04 or DEC-1 is unapproved, and T-PROT-05 and T-PROT-28 still need HD-04 |
| Section 11.2, item 4.2 | 1144 | APPROVED, except the HC-11c and HC-11f bullets | The exception ends; the methods bind as decided here |
| Section 11.2, items 4.4 and 4.5 | 1146–1147 | `PENDING_METHOD` | Decided by `S1_PROTECTIVE_NONURGENT_METHOD_DECISION_V1` r1; PE-1 pending |
| Section 12.1, items 4.4 and 4.5 | 1206–1207 | `PENDING_HUMAN_DECISION` | Decided; PE-1 pending (section 3.3) |

The superseded text, quoted from blob `d351b4fb` (line, then text):

```text
  72  The human approved PROTECTIVE_OBLIGATION_LEDGER_V2 (section 6) without its two HC-labelled methods: the target path
  73  (HC-11c) and the impact measure (HC-11f), each stated in one bullet of section 6.4. Both stay
  74  `PENDING_HUMAN_DECISION`, and section 6.4 quotes both bullets as non-normative reference. Until a later human decision
  75  approves a method and a separate change adopts it:

  77  1. **No target path.** TARGET(t) is undefined. No value of it is computed, recorded or bound, including the TARGET(t)
  78     that a `MERGED` event would bind (section 6.3), and DEMAND(t) of a nonurgent obligation is undefined, at or after
  79     D_eff included.

  80  2. **No impact measure.** The §1.19 pause (market impact above 1% pauses the closure for 5 minutes) stands as written,
  81     but its measure is undefined, so no child can be proven to lie outside an impact pause.

  82  3. **No nonurgent child.** Each undefined bound is handled as an unproven cap (section 6.4): no nonurgent v2 child is
  83     derived or sent, the ledger records `CAP_UNPROVEN`, and a deadline that passes with Rem(t) > 0 appends
  84     `UNFULFILLED_PROTECTIVE_OBLIGATION_V1` with that reason. The obligation stays open, the schedule anchor and every
  85     deadline stay unchanged, and entries stay refused (section 6.1). The same holds while the participation method
  86     (HD-04, section 7) or its sources are unapproved (`CAP_UNPROVEN`) and while DEC-1 close-only authority is absent
  87     (`AUTHORITY_UNPROVEN`).

 100  This section qualifies, and only to this extent: the impact measure id of the `caps` field and the target path of
 101  section 6.2; the `PAUSED` event, the TARGET(t) binding of `MERGED` and the `IMPACT_PAUSE` reason of section 6.3; the
 102  child-demand and impact-pause terms of section 6.4; the paced target of section 6.6; and the rows of section 10.5
 103  named in its status block.

 140  Every other FCD decision, and every HC choice, stays pending (section 12.1).

 567  > **Status: APPROVED, read with section 0.4** — item 4.2 (section 11); the HC-11c and HC-11f bullets of section 6.4 are pending.

 642  > **Status: APPROVED, except the two quoted bullets** — those (HC-11c, HC-11f) are PENDING_HUMAN_DECISION, and the
 643  > child-demand and impact-pause terms are read with section 0.4 (item 4.2, section 11).

 650  > **PENDING_HUMAN_DECISION (HC-11c, item 4.4): non-normative reference, not adopted (section 0.4).**

 683  > **PENDING_HUMAN_DECISION (HC-11f, item 4.5): non-normative reference, not adopted (section 0.4).**

 775  | §1.19 item 3 | Impact above 1% pauses 5 minutes | KS-3 closure | Impact measure (HC-11f) | Pending |

1009  > **Status: REFERENCE** — acceptance criteria of the approved ledger (items 4.1 and 4.2). The TARGET(t) and
1010  > nonurgent DEMAND(t) results of T-PROT-18 to T-PROT-24, T-PROT-26, T-PROT-28, T-PROT-29, T-PROT-31 and T-PROT-32,
1011  > and the impact pause of T-PROT-04, test the pending HC-11c and HC-11f methods: until both are approved those
1012  > results do not apply and no nonurgent child is derived (`CAP_UNPROVEN`, section 0.4). T-PROT-05 and T-PROT-28
1013  > also need the pending participation method (HD-04).

1144  | 4.2 | PROTECTIVE_OBLIGATION_LEDGER_V2 (FCD-11) | Section 6 | APPROVED, except the HC-11c and HC-11f bullets (section 0.4) |

1146  | 4.4 | HC-11c: target path and minimum spacing | Section 6.4 (quoted) | PENDING_METHOD |
1147  | 4.5 | HC-11f: impact measure | Section 6.4 (quoted) | PENDING_METHOD |

1206  | 4.4, HC-11c | Target path and minimum spacing | Section 6.4 (quoted) |
1207  | 4.5, HC-11f | Impact measure | Section 6.4 (quoted) |
```

### 4.2 Passages not superseded

These passages mention the target path or the impact pause without stating either method pending, or record their own
time. None has force against sections 2 and 3, and none is edited.

| Document (blob) | Lines | What it states | After this adoption |
|---|---|---|---|
| Companion (`d351b4fb`) | 92 | IR-5's DEMAND(t) = Rem(t) "reads neither pending method" | Still true: the integrity walk reads neither decided method |
| Companion | 117 | Section 0.5: nonurgent v2 protective child "None", by section 0.4 | Still none, now through HD-04 and DEC-1 (section 0.4 item 3, last sentence) |
| Companion | 588, 599, 623, 630–631, 633 | Approved fields and events: the target path on the schedule, the impact measure id of `caps`, `PAUSED`, the `MERGED` binding and `IMPACT_PAUSE` | Approved text, now definable by a construction (section 4.1, lines 100–103) |
| Companion | 658–665 | The approved child rule: "outside an impact pause", no fixed grid, no spacing | Approved text; decision A requirement 11 confirms it |
| Companion | 793 | Section 7.3's constraint list naming the impact pause | Section 7 stays pending (HD-04) |
| Companion | 1154, 1212 | HC-11a, HC-11b and HC-11e pending | Unchanged: pending |
| Companion | 1348 | Check V-08 of that change: method text only inside the two quoted blocks | Still true of the companion, which is not edited |
| Phase map (`04fe791c`) | 538–541 | Dated record (section 12, 2026-11-10): the construction leaves TARGET(t), the impact measure, HD-04 and HC-05d unread and derives no nonurgent child | Still true of that construction; the methods are now decided, not constructed |

Source references outside this docs-only change stay unchanged. They describe and digest-bind the accepted
construction (ledger rule `governed-paper-protective-obligation-ledger.v2`, ledger evidence schema
`governed-paper-protective-ledger-evidence.v1` and the entry gate's protective-ledger rule content):
`src/crypto_core/validation/governed_paper_protective_ledger.py:52-53`, `:55-61`, `:65`, `:189`, `:324`, `:443-444`,
`:455-456`, `:526`, `:548` and `:1253`; `src/crypto_core/validation/governed_paper_entry_safety.py:2599`; and
`tests/crypto_core/validation/test_governed_paper_protective_ledger.py:8`, `:1014-1015` and `:1472`. A later,
separately authorized construction decides any change to them, through new versions that leave every accepted version
byte-identical.

### 4.3 Unchanged doctrine

As the decision states (`PRESERVED_INVARIANTS`), PROTECTIVE_OBLIGATION_LEDGER_V2 (companion section 6, IR-1..IR-6
included) binds as written, and this document decides only its two methods. Each preserved invariant is existing
doctrine:

| Invariant | Where it binds |
|---|---|
| No zero crossing | Companion 6.1; IR-6 |
| No exposure increase | Companion 6.1 (entries refused while an obligation is open) and 6.2 |
| No fabricated fill | Companion 6.3; IR-6 |
| No duplicate attribution | Companion 6.4 "No double counting" |
| No re-anchoring | Companion 6.2; 6.4 "History inconsistency" |
| No retrospective knowledge | Companion 6.6; phase map section 12 (X1) |
| No unproven cap treated as PASS | Companion 0.3; 6.4 (`CAP_UNPROVEN`) |
| No discharge without verified zero position | Companion 6.3; IR-5 |
| No weakening of existing protective obligations | This document removes no deadline, cap, obligation or precedence |

Also unchanged: PRDV4, its §1.19 and §1.29 with D10, D11, D13 and D14 included; the accepted v1 STOP and MAX_HOLD
lifecycle; the companion's sections 7, 11 and 12 apart from items 4.4 and 4.5; and every earlier adoption record.

### 4.4 The quoted proposals

> **Status: REFERENCE** — historical text with no operative authority.

The bullets quoted in companion 6.4 (lines 652–656 and 685–687) stay where they are as the historical proposals. They
have no force of their own: HC-11c binds in the wording of decision A, and HC-11f in the wording of decision B. Where
the wordings differ, the decision governs. Decision A adds its requirements 1–12. Decision B measures each verified
nonzero child fill, states the strict threshold and the evidence conditions, names its scope (S1 nonurgent v2
protective children) and blocks derivation instead of sending.

## 5. Effect on the nonurgent protective path and on admission

> **Status: REFERENCE.**

- **Construction-ready as methodology:** TARGET(t) and DEMAND(t) (section 2); the impact measure and the block
  (section 3), with PE-1 pending.
- **Still no nonurgent child.** R(t) needs HD-04 (the participation reading, the ADV denominator and its window, and
  qualified sources), which is unapproved, so every nonurgent child's participation cap is `CAP_UNPROVEN` (companion
  0.4 item 3 and 7.1; T-PROT-12, T-PROT-28). No DEC-1 close-only production authority is approved
  (`AUTHORITY_UNPROVEN`; T-PROT-13). The two decided methods therefore do not establish an executable nonurgent
  protective path.
- **Accepted behaviour unchanged.** The accepted ledger still records `CAP_UNPROVEN` for every nonurgent obligation,
  with the reason `nonurgent_demand_undefined_target_hc_11c_impact_hc_11f_participation_hd_04`
  (`governed_paper_protective_ledger.py:1253`). From the adoption merge that string is the label of the accepted
  construction, not a statement of doctrine status. The integrity-class flatten, v1 STOP and MAX_HOLD and the exposure
  halt are unchanged.
- **Admission.** Entries stay refused while any obligation is open (companion 6.1), and every governed S1 entry stays
  refused as before (phase map sections 12 to 22).

## 6. Acceptance trace for a future construction

> **Status: REFERENCE** — acceptance criteria for a later, separately authorized construction; not tests of this
> change. Class METHOD: the result follows from the decided methods and accepted doctrine and can be tested once they
> are constructed. BLOCKED: the end-to-end result also needs an item that is still pending (HD-04, DEC-1 or PE-1).
> UNCHANGED: accepted behaviour that the methods must preserve.

Unless stated, as in companion section 10.5: KS-3 opens at minute 0 on a position of 10 (ANCHOR_Q0 = 10, deadline
minute 30), books are authenticated, DEC-1 authority holds, the allowance does not bind, and only the named instants
have child activity. A result that names DEMAND(t) or a block is the methodology's result; an actual child still needs
a valid book, authority and every cap, and so stays BLOCKED by HD-04 and DEC-1 (PN-16).

| Id | Case | Required result | T-PROT | Class |
|---|---|---|---|---|
| PN-01 | Ordinary target before, at and after the deadline | TARGET(0) = 0, TARGET(12) = 4, TARGET(30) = 10 and TARGET(45) = 10. With C = 0, DEMAND(12) = 4. From minute 30, DEMAND(t) = 10 − C(t), which is Rem(t) on a consistent history | 32 | METHOD |
| PN-02 | Immediate deadline | A first nonurgent deadline at t0 gives TARGET = ANCHOR_Q0 from t0 (the second branch); an SS-3 MICRO joining at minute 10 gives D = 10 and TARGET(10) = 10. Neither arises on the S1 path (section 2.2) | 23, 24 | METHOD |
| PN-03 | Earlier joining deadline | SS-3 INTRADAY joins at minute 10 (deadline 25): anchor kept; D = 25; TARGET(10) = 4, up from 10/3 before the join applies; DEMAND 4, 2 and 0 for C = 0, 2 and 4 | 18 | METHOD |
| PN-04 | Later joining deadline | SS-3 joins at minute 20 (deadline 35): `MERGED` appended; D stays 30; TARGET(20) = 20/3 | 22 | METHOD |
| PN-05 | Duplicate trigger | A second KS-3 proof at minute 5, or a repeat of the recorded one: nothing opened or appended; TARGET(10) = 10/3 | 21 | METHOD |
| PN-06 | Partial fill | A child of 2 decided at minute 6 fills 1 at minute 7, and SS-3 joins at minute 10: C = 1, DEMAND(10) = 3, the earlier fill unchanged. The partial fill is nonzero, so its m is measured | 07, 20 | METHOD |
| PN-07 | In-flight requested quantity | A requested quantity in flight is not in C(t): before the first fill DEMAND = TARGET; `MERGED` records the child in flight, and no derivation follows until its outcome | 19, 27 | METHOD |
| PN-08 | Equal-instant fill and joining trigger | A child of 2 in flight fills at minute 10 as SS-3 joins: the fill first (C = 2), then `MERGED` (TARGET 4), then one derivation (DEMAND 2). If that fill's m exceeds 1/100, the block of section 3.2 prevents the derivation at minute 10 | 26 | METHOD |
| PN-09 | v1 STOP and MAX_HOLD precedence | v1 fills count in C(t) and are not measured; no v2 child while a v1 obligation is outstanding; a v2 deadline passed meanwhile records `V1_PRECEDENCE`; a v1 close to zero discharges every v2 obligation; a block never delays a v1 attempt | 11, 25 | UNCHANGED |
| PN-10 | Impact below, at and above 1% | With decision_mid 100: VWAP 100.99 gives m = 99/10000, and VWAP 101 or 99 gives m = 1/100: no block. VWAP 101.01 gives m = 101/10000: block. Fills of 1 at 101 and 2 at 101.005 give VWAP 303.01/3 and m = 301/30000: block | 04 | METHOD |
| PN-11 | Five-minute block boundaries | A fill at t_f with m > 1/100: no nonurgent derivation at t_f after the fill, nor at any instant before t_f + 300 s; none at t_f + 300 s exactly while PE-1 is pending (section 3.3); at t_f + 300 s + 1 ns this block no longer applies | 04 | METHOD; the boundary instant BLOCKED (PE-1) |
| PN-12 | Missing, zero, malformed or unauthenticated decision mid | No valid measurement: `CAP_UNPROVEN`, and the nonurgent child is not derived | — | METHOD |
| PN-13 | Unproven fill VWAP | m unproven: `CAP_UNPROVEN`, and no later nonurgent child while it stays unproven. A fill that does not recompute from the sealed history also gives `POSITION_UNPROVEN` (companion 6.4) | 02, 30 | METHOD |
| PN-14 | Late evidence and prefix stability | Evidence counts from its own knowledge coordinate only. Every derivation, block, refusal and ledger prefix before it is the same with or without it; a decision mid visible only after the decision coordinate never qualifies | 16, 31 | METHOD |
| PN-15 | Proven integrity-class exemption | DEMAND(t) = Rem(t) under IR-5: no TARGET pacing, participation cap or block, even while a block from an earlier nonurgent fill holds; its fills are not measured; it stays bounded by the authenticated book, the fill model and DEC-1 authority | 09, 10, 17 | UNCHANGED |
| PN-16 | Unproven participation or DEC-1 authority | `CAP_UNPROVEN` or `AUTHORITY_UNPROVEN`: no nonurgent child, whatever TARGET(t), DEMAND(t) or m | 05, 12, 13, 28 | BLOCKED (HD-04, DEC-1) |
| PN-17 | Missed deadline without discharge | `UNFULFILLED_PROTECTIVE_OBLIGATION_V1` with the exact remaining exposure; the obligation stays open; TARGET = ANCHOR_Q0 from then on; no cap relaxes; a block never extends the deadline | 06 | METHOD |
| PN-18 | Verified zero-position discharge | `DISCHARGED` only on a verified zero position from the sealed ledger; never on an elapsed deadline, a block, a zero DEMAND, a restart or a partial fill | 14, 25 | UNCHANGED |
| PN-19 | Exact arithmetic | TARGET, DEMAND and m are exact rationals (4, 10/3 and 20/3 above). Against a decision mid of 7, a VWAP of 7.07 + 10^-30 opens a block, although a rendering of it as 7.07 would give m = 1/100. Only the child quantity is truncated toward zero (companion 6.4) | 18, 21, 22 | METHOD |
| PN-20 | Replay determinism and history | A replay from the same sealed inputs and injected instants reproduces every event, anchor, D, C, TARGET, measurement and block byte for byte; no event is rewritten | 16, 31 | METHOD |

After this adoption the T-PROT rows of companion section 10.5 divide as follows:

| T-PROT rows | After this adoption |
|---|---|
| 04, 18–24, 26, 29, 31 and 32 | Their TARGET(t), DEMAND(t) and block results are acceptance criteria for a construction of the decided methods; T-PROT-04 is read with section 3 and PE-1 |
| 05 and 28 | They also need HD-04: BLOCKED until it is decided |
| 12 and 13 | The pending HD-04 and the absent DEC-1 authority keep every nonurgent child unsent |
| 01–03, 06–11, 14–17, 25, 27 and 30 | Acceptance criteria of the approved ledger, unchanged |

## 7. Pending decisions and gates after this adoption

> **Status: REFERENCE** — every entry not marked decided stays `PENDING_HUMAN_DECISION` or BLOCKED.

| Item | After this adoption |
|---|---|
| HC-11c (item 4.4) | Decided (section 2); binding only from the adoption merge |
| HC-11f (item 4.5) | Decided (section 3), apart from PE-1 |
| PE-1 | Pending (section 3.3); its instant stays unproven outside the block until it is decided |
| Construction of decisions A and B | Not authorized. It needs a separately authorized implementation contract with its own protected audit, whose successor versions leave every accepted rule set, schedule, seal and evidence byte-identical |
| HD-04 (item 4.3) | Pending: the participation reading, the ADV denominator and its window; its sources need external qualification. Every nonurgent child stays `CAP_UNPROVEN` |
| DEC-1 | Pending: close-only authority and its window; no production authority |
| HC-05d (item 4.6) | Pending: the scope of the KS-4 operator raise channel |
| HC-11a, HC-11b and HC-11e | Pending: trailing semantics, the SS-2 target and the protective exit order type. The KS-1, KS-2, SS-1 and SS-2 reductions stay BLOCKED (companion 6.7) |
| Remaining kill-switch and system-state actions | Of the KS-4 and SS-4 actions only the exposure halt and the flatten are represented (phase map section 12); cancelling orders and disabling engines are not |
| C1–C9 | Pending |
| Source qualification, M1 and D1 venue facts | Pending external proof (companion 12.2) |
| Risk-policy production approval, policy artifacts and approval-table entries | Not approved; none created |
| New risk parameters | None |
| REAL_PAPER_EXECUTION, shadow, live, readiness and Stage-4 | BLOCKED, not authorized |

## 8. Non-claims and admission effect

> **Status: REFERENCE.**

- **Admission effect: none.** This change edits no code, test, script, policy artifact, approval table, workflow or
  host adapter. Every governed S1 entry stays refused.
- **Not claimed:** an executable nonurgent protective path; a constructed target, measure or block; that the 1%
  threshold or the 300 seconds are calibrated; a qualified source, a participation allowance or DEC-1 authority;
  production authority, readiness, Stage-4 eligibility or credit, profitability or edge.
- **No authority** for implementation, production policy or approval-table entries, source qualification, real paper
  (`REAL_PAPER_EXECUTION`), shadow, live, private API access, orders, fills, positions, PnL or capital, a scheduler or
  autonomous loop, readiness or connector transitions, ready-for-review or merge.
- **No value.** No number, default, policy artifact or approval-table entry is created. The 0.01 and the 300 seconds
  are the decision's text for PRDV4 §1.19 item 3, and the 30 seconds is §1.19 item 4; none is a new parameter.

## 9. Adoption verification matrix

> **Status: REFERENCE.**

### 9.1 Content binding

The base of this change is `main` ab98f38e6b589b8b4969ec1aa4e17199ab649cda (tree
5a316558220955ce9eeb2ebf9e840308fdf17aeb).

| File | Base blob | At the head of this change |
|---|---|---|
| `docs/PRDV4_MULTI_MARKET_CRYPTO.md` | `455cdc1c988ad2d4af2767f0233c4e9cc6406316` | Unchanged |
| `docs/crypto_core/s1_approved_doctrine_adoption_v1.md` | `d351b4fb0f92e03ab96e11f71708b733f9c3cb16` | Unchanged |
| `docs/crypto_core/s1_kelly_da1_doctrine_adoption_v1.md` | `86d4586cca94a1f53b29aaaeeb27f4c8d945490a` | Unchanged |
| `docs/crypto_core/s1_own_history_residual_doctrine_adoption_v1.md` | `0d3e140f041d1f39da018e533a0319b04929f17d` | Unchanged |
| `src/crypto_core/validation/governed_paper_protective_ledger.py` | `c80fd61e5eda8211e4ebb7acd9d6e695cc8b3c18` | Unchanged |
| `src/crypto_core/validation/governed_paper_entry_safety.py` | `107f7376fb7b80d1deca5bd46622b05ff72a2fa7` | Unchanged |
| `src/crypto_core/validation/historical_execution_economics.py` | `00dcb2d72af8a0e17f86d2279303cc2c9b7df60a` | Unchanged |
| `tests/crypto_core/validation/test_governed_paper_protective_ledger.py` | `202c3cdc8b6c0843461a59bd5602aca072e756d0` | Unchanged |
| `docs/crypto_core/paper_trading_phase_map.md` | `04fe791c04c39f816d8a19c7ce59c6a5695a55a7` | `699940ecfd9f2df1af9fd1da28fe40bae8fdc92a`: the base bytes, then section 23 |

### 9.2 Checks

| Id | Check | Required result |
|---|---|---|
| T-PNM-01 | Section 1.2 | The relayed packet line for line: SHA-256 `e0998e574e146ed39d074df65ffbf6c1cbe3cd736fc7b6baba73a8ef81a5e2a4` for the whole block and `cc98a63b546bbdef0258ea6a92da4ea3d957dd9d11d69dc9ef5e85e3cdd77177` for the decision part |
| T-PNM-02 | Action grant | Verbatim: SHA-256 `db71db0bc894a2fd1efd8676c2da4b807d9a3b077908b580119d4f7b4383a782` |
| T-PNM-03 | Section 1.4 | Every top-level block of section 1.2 is mapped |
| T-PNM-04 | Section 4.1 quotations | Byte-identical to the cited lines of blob `d351b4fb` |
| T-PNM-05 | Citations | Every cited file line exists at the base and says what is cited |
| T-PNM-06 | PRDV4, the companion, earlier adoption records, code and tests | Base blobs, unchanged |
| T-PNM-07 | Phase map | The base blob's bytes are an exact prefix of the head's; only section 23 is added |
| T-PNM-08 | Changed paths | Exactly this document and the phase map |
| T-PNM-09 | Values | No new number, default, policy artifact or approval-table entry |
| T-PNM-10 | PE-1 | Pending; no passage selects a pause end instant |
| T-PNM-11 | Format | `git diff --check` reports nothing, and every relative link resolves |
| T-PNM-12 | Exact-head CI and audit | Required CI succeeds on the head; the protected independent audit by the `ACTIVE_SOL_AUDITOR` runs on that head, and a self-audit never satisfies it |
| T-PNM-13 | Merge and post-merge | Only after the human's exact-head standard-merge authorization; then `main` holds both files with their blobs at that head |
