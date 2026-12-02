# S1 Protective Nonurgent Unified Construction V1

> **Contract:** `S1_PROTECTIVE_NONURGENT_UNIFIED_CONSTRUCTION_V1` — `PROTECTED_CLASS_C_CROSS_CONTRACT`, TIER IV
> construction, scope `LIMITED_S1_PAPER_V1` / S1 INTRADAY, `SYNTHETIC_CONSTRUCTION_ONLY`.
>
> **Status: CONSTRUCTION CANDIDATE.** It is not accepted. It takes effect only after the protected independent audit,
> green exact-head CI and the human's exact per-PR merge authorization. Base: `main` `08ca2c4c` (tree `1d22e7c3`).
>
> **Admission effect: none.** Every governed S1 entry stays refused. The production participation table admits no
> artifact and no DEC-1 production authority exists, so no nonurgent protective child is ever derived in production.

## 0. Authority and reading rules

| Authority | Role here |
|---|---|
| [S1 protective nonurgent method adoption](s1_protective_nonurgent_method_doctrine_adoption_v1.md) (`S1_PROTECTIVE_NONURGENT_METHOD_DECISION_V1` r1) | HC-11c, the cumulative target and demand; HC-11f, the authenticated impact pause. Acceptance trace PN-01..PN-20 |
| [S1 HD-04 and PE-1 method adoption](s1_hd04_pe1_method_doctrine_adoption_v1.md) (`S1_HD04_PE1_METHOD_DECISION_V1` r1) | HD-04, the layered participation method (A1..A7); PE-1, the half-open pause. Acceptance trace HP-01..HP-26 |
| [S1 approved doctrine adoption](s1_approved_doctrine_adoption_v1.md) §6 | `PROTECTIVE_OBLIGATION_LEDGER_V2`: obligations, anchor, deadlines, lifecycle events, IR-5 |
| PRDV4 §1.14, §1.17, §1.19, §1.29, §7.8, §9.3 | The caps, the regime, the impact and retry rules, the protective precedence |
| Phase map §12, §20, §23, §24 | The accepted ledger, the incubation lineage (seal v13), the two adoptions |

This record maps the adopted methods onto the one existing engine, its independently reconstructing verifier and the
existing day-seal lineage. It introduces no method, number or default. Every number here is a decision's text
(`1/50`, `1/100`, `1/20`, `N = 30`, `1/100` impact, `300 s`, `30 s`) or a synthetic test value.

## 1. What is constructed

One engine path, one verifier, one lineage. No second engine, registry or orchestration.

| Layer | Module | Successor |
|---|---|---|
| Methods and evidence boundary | `governed_paper_protective_nonurgent.py` (new) | Participation policy, approval, instrument specification, source qualification and capture (each `.v1`); the PRODUCTION and TEST-ONLY approval tables; the neutral participation facts; the one exact derivation the verifier evaluates |
| Engine | `historical_execution_economics.py` | Schedule v10, outcome v5; the nonurgent child derivation inside the governed re-run |
| Verifier and lifecycle | `governed_paper_protective_ledger.py` | Ledger rule v3, evidence v2: independent reconstruction of every nonurgent derivation and refusal; `PAUSED` event |
| Entry gate | `governed_paper_entry_safety.py` | Rule set v13: rule set v12 with PROTECTIVE-LEDGER read on the successor ledger |
| Day seal and lineage | `governed_admitted_variant_paper_execution.py` | Seal v14 and execution evidence v14; the causal fixed point of refusals, incubation bounds and nonurgent triggers |

## 2. Successor schema and rule version matrix

| Artifact | Accepted (unchanged, byte-identical) | Successor | Added fields or rule |
|---|---|---|---|
| Admission schedule | v2..v9 | `historical-execution-admission-schedule.v10` | `nonurgent_triggers`, `participation` |
| Governed paper outcome | v1..v4 | `historical-execution-governed-paper-outcome.v5` | `nonurgent_children`, `nonurgent_child_ledger_digest`, `pending_nonurgent_child_time_ns`, `pending_nonurgent_child_digest`; the prefix digest gains `nonurgent_children` |
| Protective ledger rule | `governed-paper-protective-obligation-ledger.v2` | `governed-paper-protective-obligation-ledger.v3` | The nonurgent rule (HC-11c, HC-11f, HD-04, PE-1 method ids) |
| Protective ledger evidence | `governed-paper-protective-ledger-evidence.v1` | `governed-paper-protective-ledger-evidence.v2` | `nonurgent_rule_digest`, `participation_status`, `participation_bounds_digest`, `nonurgent_triggers`, `nonurgent_triggers_converged`; successor schedules add `participation` and `nonurgent_children` |
| Entry safety rule set | v1..v12 | `governed-paper-entry-safety.v13` | `protective_nonurgent_rule`; checks and order are v12's |
| Day seal | v2..v13 | `governed-paper-day-seal.v14` | `participation_artifact_digests`, `participation_capture_digests`, `participation_capture_counts`, `participation_bounds_digest`, `nonurgent_triggers_digest`, `nonurgent_child_count`, `pending_nonurgent_child_time_ns` |
| Execution evidence | v2..v13 | `governed-paper-execution-evidence.v14` | Binds the v14 seals |
| Participation artifacts | — | `governed-paper-participation-policy.v1`, `-approval.v1`, `governed-paper-instrument-specification.v1`, `governed-paper-participation-source-qualification.v1`, `governed-paper-participation-capture.v1` | New, digest-bound |

Legacy payloads never carry a successor field: each versioned payload filter drops the successor fields from every
accepted version, so every accepted payload and digest is recomputed byte for byte (V40).

## 3. Design mapping

### 3.1 HC-11c — cumulative target and demand

- The anchor `t0` is the instant the first nonurgent obligation of the open excursion opens. `ANCHOR_Q0` is the
  absolute position after every fill at or before `t0`; neither changes while the schedule is open.
- `D_eff` is the earliest deadline of the opened obligations: KS-3 30 minutes, SS-3 INTRADAY 15 minutes, each from its
  own opening. A later obligation appends `MERGED` and can only bring `D_eff` earlier; it never re-anchors.
- `TARGET(t) = ANCHOR_Q0 * min(1, max(0, (t - t0) / (D_eff - t0)))`, and `ANCHOR_Q0` from `D_eff` on.
  `DEMAND(t) = max(0, TARGET(t) - C(t))`. `C(t)` is the sum of the verified closed quantities after `t0`, from every
  fill: v1, flatten and nonurgent.
- History check: an exposure increase after `t0`, or `ANCHOR_Q0 - C(t)` different from the verified position, derives
  nothing (`POSITION_UNPROVEN`).

### 3.2 HD-04 — layered participation

- One instrument-native unit. The instrument specification binds the venue, instrument, specification revision, unit
  and the exact conversion from engine quantity (canonical positive rational). An unbound or missing conversion yields
  no reading.
- ADV (P-A denominator, A2): the mean of the 30 complete UTC days before the anchor's day. It is frozen at `t0` from
  trades and coverage known strictly before `t0`. A missing, uncovered or unfinal day, a fault, or ADV = 0 yields no
  reading. A verified zero day counts as zero.
- `V_market(t)` (A3): the unique trades with execution time in `[t0, t)`, known at or before `t`, under complete
  coverage of the interval. Otherwise there is no reading.
- Applicability: P-A (`A_ADV = r * ADV * (t - t0) / 86400 s`) applies when a KS-3 obligation is open. P-B
  (`A_RT = r * V_market(t)`) applies when `ANCHOR_Q0 > ADV / 20` (strict), tested on the immutable anchor only.
  Neither applicable is recorded as proven inapplicable, never as an infinite allowance.
- Rate (A5): `r = 1/50` for a proven non-CRISIS regime, `1/100` for CRISIS or unknown. No §1.17 liquidity-regime
  producer exists, so the engine and verifier always read the regime as unknown and apply `1/100`. The `1/50` branch
  is constructed and tested in the pure function only.
- Shared consumption `F(t)` (A6): every verified v2 child fill (nonurgent and flatten) executed after `t0`, each fill
  once. `F` is kept distinct from `C`: v1 fills count in `C`, never in `F`. Each applicable remaining allowance is
  `A_j - F(t)`.

### 3.3 HC-11f and PE-1 — authenticated impact pause

- The impact of a verified nonzero nonurgent child fill is `m = |VWAP - mid| / mid`. `mid` is the exact mid of the
  child's authenticated decision book, and `VWAP` comes from the child's own attributed fills.
- `m > 1/100` (strict) blocks every nonurgent derivation over `[t_f, t_f + 300 s)`. At exactly `t_f + 300 s` the block
  has expired, which by itself authorizes nothing. An unmeasurable impact blocks every later derivation (`CAP_UNPROVEN`).
- The block never delays a v1 attempt or an integrity-class flatten (IR-5).

### 3.4 The derivation instant, the decision book and the child

- **Book-instant derivation.** HC-11c fixes no grid or spacing. A nonurgent child is therefore derived only at an
  authenticated book-visibility instant of the re-run's dataset, while a nonurgent obligation of the excursion is open.
  That is the instant new authenticated market information arrives. The verifier enumerates the same instants from
  the sealed dataset.
- **Decision book.** The latest authenticated book visible at the instant, by event time and sequence (the visible
  observations' order-book rule). It is admitted only under the fill model's own book gates: positive prices, ask
  above bid, the governed maximum spread, positive depth on the closing side. It carries no separate freshness window,
  because no doctrine value for one exists. The fill itself goes through the one fill model with its accepted book
  selection, latency and checks.
- **Child.** `trunc18(min(DEMAND, Rem, R, depth cap))`. `R` is the least applicable remaining allowance. The depth cap is
  the fill model's `visible_depth_cap_fraction` of the closing-side depth: a LONG sells against the bids, a SHORT buys
  against the asks. The binding term is the first minimum in the order `DEMAND`, `REMAINING`, `PARTICIPATION`, `DEPTH`.
  A least bound below `10^-18` sends nothing. The child is close-only and never crosses zero.
- **Gates, in the equal-instant order.** Fills of the instant first, then every v1 rule, then the flatten rule, then
  at most one nonurgent child. No child is derived:
  - while any order is in flight;
  - while a v1 STOP or MAX_HOLD obligation is outstanding (precedence);
  - once an integrity trigger halts exposure (IR-5);
  - before a 30-second retry instant (§1.19 item 4: an inadmissible decision book, or a book rejection at the fill);
  - before the next protective window start after a DEC-1 refusal;
  - inside an impact pause.

### 3.5 DEC-1

A nonurgent child needs the accepted protective close-only window (`governed_paper_protective_window`, DEC-1) at its
decision and at its fill. This construction adds no authority. In production no `HUMAN_GOVERNANCE` DEC-1 authority
exists, so every nonurgent obligation records `AUTHORITY_UNPROVEN` once its participation is proven. The synthetic
tests declare synthetic windows only.

### 3.6 Triggers and the causal fixed point

Schedule v10 declares the nonurgent triggers. The successor ledger derives them independently from the same re-run's
kill-switch ladder (KS-3: the first transition to level 3 or higher) and system-state readings (SS-3 INTRADAY:
`state_lower_bound >= 3`). The triggers depend on the admissions, and the admissions depend on the triggers. The day
seal therefore settles one causal fixed point of the refusals, the incubation bounds and the triggers together (at
most `2 * entries + 3` rounds). While declared and derived triggers differ, the ledger evidence is explicitly
unconverged: it reconstructs nothing, records `CAP_UNPROVEN` (`nonurgent_triggers_not_converged`) and is never
sealable.

### 3.7 The independent verifier

On a converged schedule the successor ledger walks every authenticated book instant of each open schedule. From the
sealed inputs alone it recomputes:

- busy and in-flight state, v1 precedence, the integrity halt, and the retry, refusal and impact gates;
- the full derivation (`governed_paper_nonurgent_derivation`);
- every child field the engine sealed.

A missing due child, a child the gates forbid, a moved child or any differing field raises
`nonurgent_child_not_reconstructed:*`, so a rehashed forgery never passes. A nonurgent obligation's unfulfilled reason
at its deadline is the first failing link, in this order: `POSITION_UNPROVEN`, `V1_PRECEDENCE`, `CAP_UNPROVEN`,
`AUTHORITY_UNPROVEN`, `IMPACT_PAUSE`, `BOOK_UNAVAILABLE`, `CAP_BINDING`, `ENGINE_UNREPRESENTABLE`. `DISCHARGED` is
recorded only on a verified zero position.

### 3.8 Day seal v14

- An incubation lineage may carry a nonurgent context from day 0 only, and it never switches.
- The policy, approval, specification and qualifications are fixed across the lineage. Captures are append-only: every
  record is known at or before `E_{k+1}`, and every new record is known inside its own day.
- The seal binds the artifact digests, capture digests and counts, the bounds digest, the triggers digest, the child
  count and the in-flight child.
- The seal's replay re-derives the schedule v10 through the fixed point, and the ledger re-derives every child.

## 4. Invariant trace

| Invariant | Producer | Consumer | Verifier | Tests |
|---|---|---|---|---|
| I1 legacy bytes preserved | Versioned payload filters (`_VERSIONED_PAYLOADS`, `_LEGACY_PAYLOADS`) | Every accepted serializer | BASE pins | V40 |
| I2 one immutable schedule | `_nonurgent_opened` (anchor, one per kind) | `_derive_nonurgent` | Ledger `MERGED`, anchor binding | V01..V03 |
| I3 TARGET / DEMAND | `historical_execution_nonurgent_target` | Engine child | Ledger derivation | V01, V02, V39 |
| I4 ADV N = 30, coverage and finality before t0 | `historical_execution_participation_adv` | Participation reading | Ledger, from the context's bounds | V06, V07, V09, V11, V12 |
| I5 V_market over [t0, t) at the knowledge coordinate | `historical_execution_participation_volume` | Participation reading | Same | V10, V11 |
| I6 A_ADV, A_RT and strict applicability | `historical_execution_participation_reading` | Engine child | Same | V13..V15, V18, V19 |
| I7 r = 1/50 or 1/100 | `historical_execution_nonurgent_rate` | Reading (regime unknown) | Same | V16, V17 |
| I8 F distinct from C | `_child_consumption`, transitions | Reading, DEMAND | Ledger consumption | V04, V18 |
| I9 impact m > 1/100 pauses [t_f, t_f + 300 s) | `historical_execution_nonurgent_impact`, `_execute_nonurgent` | Engine gates | Ledger `PAUSED`, walk | V20..V25 |
| I10 truncation on the grid | `_quantity_on_grid` | Child | Ledger derivation | V29, V39 |
| I11 equal-instant order | `_protective_step` | Engine | Ledger walk | V25..V27, V30 |
| I12 engine/verifier equivalence; production refusal | Engine | Seal, gate | Ledger reconstruction; PRODUCTION table | V05, V23, V37, V41, V42 |

## 5. Validation matrix

All tests are in `tests/crypto_core/validation/test_governed_paper_protective_nonurgent.py` unless named.

| Id | Case | Test(s) |
|---|---|---|
| V01, V02 | Ordinary target; earlier joining deadline | `test_v01_v02_*`, `test_v02_v19_*` |
| V03 | Later joining deadline, duplicate trigger | `test_v01_v02_*`, `test_v03_*` |
| V04 | Verified fills versus in-flight quantity | `test_v04_v18_*`, `test_v42_*` |
| V05 | Position/history inconsistency, duplicate sealed fill | `test_v05_v37_*` |
| V06, V07 | ADV with verified zero days; missing day, zero ADV, wrong instrument or unit | `test_v06_v07_*`, `test_v07_v08_*` |
| V08 | Missing or ambiguous conversion | `test_v07_v08_*` |
| V09, V11, V12 | Frozen ADV, late correction; gaps, finality, late publication; duplicates | `test_v09_v11_v12_*`, `test_the_neutral_facts_*` |
| V10 | Execution-time versus knowledge-time volume boundary | `test_v10_v11_*` |
| V13..V15 | Applicability; threshold below, at and above ADV/20; child splitting | `test_v13_v14_v15_*` |
| V16, V17 | Normal, CRISIS and unknown rate; reduction below consumption | `test_v16_v17_*` |
| V18 | Shared F, distinct C, partial fills | `test_v04_v18_*` |
| V19 | Shared allowance across joining obligations | `test_v02_v19_*` |
| V20, V24, V25 | Impact around 1 %; pause boundaries; same-instant fill and pause | `test_v20_v24_v25_*`, `test_v39_*` |
| V21 | Exact VWAP of several attributed fills | `test_v39_*` (measure level) |
| V22 | Missing, zero or invalid mid | `test_v22_*` |
| V23 | Forged fill evidence, unproven impact | `test_v23_v37_*` |
| V26 | v1 precedence while a child is pending | `test_v26_*` |
| V27 | Integrity exemption during an active pause | `test_v27_*` |
| V28, V30 | DEC-1 refusal; 30-second retry | `test_v30_v28_*` |
| V29 | Depth, exact truncation, sub-grid quantity | `test_the_derivation_bounds_the_child_*` |
| V31, V32 | Missed deadline; verified-zero discharge only | `test_v31_*`, `test_v42_*` |
| V33, V34 | Long and short symmetry; no zero crossing or reversal | `test_v33_v34_*` |
| V35, V38 | Replay and restart; prefix invariance | `test_v35_v38_*` |
| V36 | Day-seal and lineage continuity | `test_v36_*` (both) |
| V37 | Rehashed forgeries | `test_v23_v37_*`, `test_v05_v37_*`, `test_v37_a_seal_*` |
| V39 | Exact-rational boundaries | `test_v39_*`, `test_the_derivation_bounds_the_child_*` |
| V40 | Legacy schema, digest and behaviour | `test_v40_*` (three), plus the unchanged accepted suites |
| V41 | Production gates stay fail-closed | `test_v41_*` (three) |
| V42 | Synthetic engine-to-verifier positive path | `test_v42_*` |

**V42.** A SYNTHETIC SS-3 INTRADAY reading opens a nonurgent obligation on an authentically filled SHORT of 1.
Everything below runs through the one engine's governed re-run, unpatched:

1. On the authenticated decision book (mid 100), the engine derives a close-only BUY child. Its target is `7/300` and
   its request `0.023333333333333333`, bound by `DEMAND`. P-A does not apply (SS-3 alone), and P-B does not apply
   (`ANCHOR_Q0 = 1` is at most `ADV / 20 = 240`).
2. The fill model fills it at the next book instant.
3. At that same instant, after the fill outcome, a second child takes the remainder `0.976666666666666667`. The
   15-minute deadline has passed, so the target is `ANCHOR_Q0`.
4. The position reaches a verified zero.

The successor ledger reconstructs both children field by field from the sealed inputs. Its records:

- the frozen ADV `4800` and the rate `1/100` (regime unknown);
- `DEADLINE_MISSED` with `ENGINE_UNREPRESENTABLE` at the first injected instant after the deadline, while the remainder
  is in flight;
- `DISCHARGED` on the verified zero.

The participation context is admitted only by the TEST-ONLY table. The same world under the PRODUCTION table derives no
child. No child is injected, and no allowance is precomputed. The real-time scenario of `test_v04_v18_*` binds
`PARTICIPATION` on the same path.

**Supported and blocked cases.**

- The S1 path supports KS-3 and SS-3 INTRADAY. MICRO and SWING deadlines are not S1 cases and are not constructed.
- The engine-level worlds open their position under a TEST-ONLY permissive admission of the entry fill alone,
  because entry rule sets v7..v13 refuse every synthetic entry. The protective path under test runs unpatched.
- KS-3 (P-A) is verified on declared triggers and by direct derivation equivalence. An authentic KS-3 without an
  earlier v1 STOP is not cheaply available in the accepted worlds: the crash world's STOP fires first.

## 6. Disposition of the adoption acceptance traces

| Rows | Disposition |
|---|---|
| PN-01..PN-08, PN-10..PN-14, PN-17, PN-19, PN-20 | Constructed and tested (V01..V05, V18, V20..V25, V31, V35, V38, V39). PN-11's boundary instant follows PE-1: expired at `t_f + 300 s` |
| PN-02 (immediate deadline) | No S1 nonurgent trigger has a zero deadline; the target function's second branch is tested directly |
| PN-09, PN-15, PN-18 | UNCHANGED behaviour preserved (V26, V27, V32) |
| PN-16, HP-26 | Production: `CAP_UNPROVEN` (no admitted participation artifact) and no DEC-1 authority. No production child (V41) |
| HP-01..HP-25 | Constructed and tested (V06..V19, V24, V29, V31, V35, V38, V39); HP-13's non-CRISIS branch at the pure-function level only (no §1.17 producer) |
| T-PROT-04, 05, 18..24, 26, 28, 29, 31, 32 | Acceptance criteria met at synthetic level through the rows above |
| T-PROT-12, 13 | Unchanged in production: no qualified source, no DEC-1 authority |
| Other T-PROT rows | The accepted ledger's criteria, unchanged |
| T-PART-01..T-PART-06 | Read as HP-02..HP-06, HP-16, HP-13, HP-10..HP-12 and HP-24, all constructed |

## 7. Production boundary and non-claims

- `GOVERNED_PAPER_PARTICIPATION_PRODUCTION_APPROVAL_TABLE` admits only a `HUMAN_GOVERNANCE` artifact whose digest a
  separate human authorization lists. It lists none.
- The TEST-ONLY table admits only `TEST_ONLY_SYNTHETIC` artifacts and is installed by tests alone.
- Building a fixture never qualifies a source.
- **Not claimed:** a qualified participation source (X-D1-D, X-M1-A); the S1 venue, instrument or conversion; an
  approved participation policy or approval-table entry; DEC-1 authority; a §1.17 regime producer; calibration of any
  number; an executable production nonurgent path; readiness, Stage-4, profitability or edge.
- **No authority** for real paper execution, shadow, live, orders, fills, positions, PnL or capital, credentials, a
  scheduler, readiness or connector transitions.

## 8. Pending dependencies (preserved)

| Item | State |
|---|---|
| Participation sources X-D1-D, X-M1-A | Pending external qualification |
| S1 instrument identity and conversion evidence | `UNKNOWN` |
| Participation policy artifact holding N = 30, production approval | Not created; production table empty |
| §1.17 liquidity-regime producer | None; the regime is read as unknown |
| DEC-1 close-only production authority | Pending |
| HC-05d, HC-11a, HC-11b, HC-11e, C1..C9, CTR qualification | Pending |
| REAL_PAPER_EXECUTION, shadow, live, readiness, Stage-4 | BLOCKED |
