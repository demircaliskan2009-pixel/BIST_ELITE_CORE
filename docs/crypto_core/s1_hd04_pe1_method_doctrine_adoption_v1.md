# S1 HD-04 and PE-1 Method Doctrine Adoption V1

> Adoption record of the human decision `S1_HD04_PE1_METHOD_DECISION_V1`, revision r1, of 2026-12-01 for the governed
> paper path of `LIMITED_S1_PAPER_V1`, contract `S1_HD04_PE1_METHOD_DOCTRINE_ADOPTION_V1`. It resolves, as Tier III
> construction methodology for the S1 INTRADAY nonurgent v2 protective path, the participation method HD-04 that the
> companion (`docs/crypto_core/s1_approved_doctrine_adoption_v1.md`) left pending (its item 4.3; section 2 here)
> and the impact pause end instant PE-1 that the HC-11 record
> (`docs/crypto_core/s1_protective_nonurgent_method_doctrine_adoption_v1.md`) left pending (its section 3.3; section 3
> here). It implements nothing and admits nothing. No participation source is qualified and DEC-1 authority stays
> unapproved, so no nonurgent protective child can be derived, and every governed S1 entry stays refused (sections 5
> and 8).

## 0. Status, source and reading rules

### 0.1 Status and effect

- **Adoption merge.** This document and its phase-map entry take effect together, and only when four things hold:
  this change has passed its own independent protected acceptance audit by the `ACTIVE_SOL_AUDITOR`
  (`docs/crypto_core/agent_workflow.md` sections 24.3 and 24.4) with the required exact-head CI; the human has
  separately authorized its standard merge by naming the pull request, its exact head and the merge command (section
  24.5); that merge is done; and post-merge verification proves that `main` holds both changed files byte for byte as
  at that head. Until then this document has no force: the companion and the HC-11 record bind as written, HD-04 stays
  `PENDING_HUMAN_DECISION` (companion sections 7, 11.2 and 12.1) and PE-1 stays pending (HC-11 record section 3.3).
- **Role.** This document holds the decision record (section 1), the two adopted methods (sections 2 and 3), the
  forward-only supersession of the passages that state them as pending (section 4), their effect (section 5) and the
  acceptance trace for a later construction (section 6). It adds no doctrine beyond the decision. Between this document
  and PRDV4, PRDV4 governs. Between this document and the companion or the HC-11 record, this document governs HD-04,
  PE-1 and the status of item 4.3 only; every other text of those records binds as written,
  PROTECTIVE_OBLIGATION_LEDGER_V2 (companion section 6), HC-11c (HC-11 record section 2) and the rest of HC-11f (HC-11
  record section 3) included. Between two safety rules the stricter one applies.
- **Tier.** III methodology: decisions A and B as decided, for construction only, under `LIMITED_S1_PAPER_V1`. IV
  implementation: not authorized.
- **Forward-only.** No other doctrine document is edited. PRDV4, the companion, the HC-11 record and every earlier
  adoption record stay byte-identical, and the phase map only gains its section 24. From the adoption merge the passages
  of sections 4.1 and 4.2 are superseded to the extent stated there; they stay in their documents as history, and
  nothing earlier is erased, re-dated or re-read.

### 0.2 Status blocks

Every heading below carries one status block:

- **ADOPTED** — binding from the adoption merge, as written.
- **APPROVED_METHODOLOGY** — approved for construction only. It binds a later, separately authorized implementation
  contract and is not implemented; until then the accepted behaviour stays as it is.
- **PENDING_HUMAN_DECISION** — non-normative. No value, method, state or permission may be read, defaulted,
  implemented or admitted from it.
- **REFERENCE** — supporting record, index, analysis or acceptance criteria. It adds no rule.

### 0.3 Reading rules

- Section 1.2 reproduces the decision word for word and line for line, blank lines included. Its only non-ASCII
  characters are the given `—`, `×`, `§` and `’`.
- The adopted methods bind in the decision's own words: the blocks `DECISION A — HD-04` and `DECISION B — PE-1` of
  section 1.2. Sections 2.2 and 3.2 map each term and requirement to the accepted doctrine it applies; a mapping adds no
  rule.
- "Companion" is `docs/crypto_core/s1_approved_doctrine_adoption_v1.md`, and "companion 6.4" is its section 6.4. "The
  HC-11 record" is `docs/crypto_core/s1_protective_nonurgent_method_doctrine_adoption_v1.md`, and "HC-11 record 3.2" is
  its section 3.2. Line references point into the blobs at the base of this change, `main`
  36e4884c7033614542758e1aff3414cc0f31b250 (section 9.1); a bare `:N` continues the file named before it.
- Missing, unproven or unknown evidence stays BLOCKED or HOLD. No status block, quotation, trace or verification row of
  this document is a permission.

## 1. Decision record

> **Status: REFERENCE** — the decision this document adopts.

### 1.1 Record

```text
DIRECT_HUMAN_DECISION_RECORD_V1
RECORD            S1_HD04_PE1_METHOD_DECISION_V1, revision r1.
DATE              2026-12-01. The executing session recorded the prompt that carries the decision at
                  2026-12-01T04:01:11.983Z (section 1.3). The decision approves by sending; no separate approval
                  instant is recorded.
DECIDED BY        The human who sent the implementation prompt to the executing Claude Code session (APPROVER in
                  section 1.2). No repository mechanism authenticates the approver.
SOURCE TYPE       Direct human approval in the executing session, not a controller relay.
SCOPE             The exact text of decisions A and B of section 1.2, "for prospective doctrine adoption only".
SUBJECT           Companion item 4.3 (HD-04: participation reading, ADV definition and window), PENDING_METHOD, and
                  PE-1 (the impact pause end instant, HC-11 record section 3.3), pending, both on main
                  36e4884c7033614542758e1aff3414cc0f31b250.
DECISION          A: LAYERED_PARTICIPATION_METHOD_V1 (HD-04). B: IMPACT_PAUSE_HALF_OPEN_INTERVAL_V1 (PE-1).
AUTHORIZES        Prospective doctrine adoption through a separate adoption change. This change is that candidate.
NOT AUTHORIZED    By the decision's words: a production source, policy artifact, approval-table entry or execution
                  authority (A7); a new liquidity-state producer (A5); a new risk threshold, spacing rule or scheduler
                  (B). By the action grant: ready-for-review, merge, review submission, thread resolution and branch
                  deletion.
SIGNATURE         None. The repository holds no signature, message identifier or permanent URL for this decision,
                  and this record claims none.
BINDING ACT       The human's separate exact-head standard-merge authorization of this change.
```

### 1.2 Decision text

The decision as given, word for word and line for line, from its `DIRECT_HUMAN_DECISION_RECORD_V1` line to its
`END_HUMAN_DECISION` line (203 lines). Its digest is SHA-256 over the lines joined by line feeds,
without a final line feed: `9f8cebc21db86190e902fb9151bb3b0bc8546243a2db49b102fda4cea9ffa810`.

```text
DIRECT_HUMAN_DECISION_RECORD_V1
DECISION_ID=S1_HD04_PE1_METHOD_DECISION_V1
REVISION=r1
SOURCE_TYPE=direct human approval in this executing session
APPROVER=the human sending this prompt

By sending this prompt, I explicitly approve the following exact methodology decisions for prospective doctrine adoption only.

DECISION A — HD-04

LAYERED_PARTICIPATION_METHOD_V1

A1. Scope and quantity

Apply this methodology only to the S1 INTRADAY nonurgent protective v2 path.

All participation arithmetic uses a common exact instrument-native quantity unit, with authenticated conversion from engine quantities where necessary.

Bind venue, instrument identity, instrument specification revision, quantity unit and source provenance.

Never substitute another instrument, aggregate currency volume, asset-class volume or an implicit notional conversion.

Missing or ambiguous conversion evidence gives CAP_UNPROVEN.

A2. Frozen ADV

N=30 consecutive completed UTC calendar days immediately preceding the UTC day containing the immutable schedule anchor t0.

For each day d:

V_d = sum of unique, verified executed trade quantities belonging to that exact venue and instrument and that UTC execution-time day.

ADV = sum(V_d) / 30.

All 30 daily intervals must have positive authenticated coverage and finality evidence available before t0.

A verified zero-volume day is valid.

An absent, incomplete, conflicting or unproven day is not a zero-volume day.

Do not skip an unavailable day or substitute an older day.

ADV must be strictly positive.

Freeze the accepted ADV and its evidence identity at t0.

Later publication, backfill or correction must not rewrite the frozen reading or earlier decisions.

If the required anchor-time reading cannot be established, the schedule’s ADV-dependent caps remain CAP_UNPROVEN. No retrospective anchor repair or alternate baseline.

The 30-day window is an explicit construction methodology choice, not a proven optimal or calibrated parameter.

A3. Real-time market volume

V_market(t) = cumulative unique verified market trade quantity with execution time in [t0,t), available at the relevant decision knowledge coordinate.

Require positive completeness evidence for the entire interval in the approved instrument and source scope.

Exclude future-visible records.

Deduplicate exact redeliveries and refuse conflicting identities.

An incomplete interval, unresolved source gap, ambiguous correction or missing finality evidence gives CAP_UNPROVEN.

Do not substitute observed-volume lower bounds for the required complete-volume reading.

Do not count simulated protective fills as external market volume.

A4. Applicable participation caps

P-A implements the KS-3 ADV-rate cap:

A_ADV(t) = r(t) × ADV × (t-t0)/86400 seconds.

P-B implements the separately applicable §1.14 and §7.8 real-time participation cap:

A_RT(t) = r(t) × V_market(t).

The large-order applicability test uses the immutable unsplit parent protective quantity ANCHOR_Q0, expressed in the same unit as ADV.

P-B applies when ANCHOR_Q0 > ADV/20.

Equality does not activate this strict threshold.

Never evaluate the threshold against an individual child or the shrinking remainder to evade applicability.

A_ADV applies whenever an open KS3_CLOSE obligation requires the KS-3 cap.

An SS3_CLOSE-only schedule does not acquire the KS-3 cap merely by using TWAP.

A joining KS-3 obligation makes its applicable cap bind from its verified knowledge coordinate without re-anchoring.

When both caps apply, both independently bind.

When applicability cannot be proven, refuse the nonurgent derivation.

When a cap is proven inapplicable, omit that cap; do not fabricate an infinite allowance, source reading or PASS.

P-C, a whole-closure lump sum of 2% ADV, is not selected.

Preserve the separate §1.15 capacity rule. This decision does not implement or redefine asset-class capacity ADV.

A5. Liquidity regime

r(t) = 1/50 for a proven applicable non-CRISIS liquidity state.

r(t) = 1/100 for CRISIS or an unknown liquidity regime.

Read the applicable PIT-visible state at the relevant evaluation coordinate.

A reduced allowance never reverses an earlier verified fill. It refuses additional nonurgent derivation when the remaining allowance is nonpositive.

No new liquidity-state producer is authorized.

A6. Consumption and shared allowance

F(t) is the sum of uniquely attributed verified v2 protective child fill quantities since the existing immutable shared allowance anchor.

All applicable obligations for the same venue and instrument within the supported S1 governed lineage share this consumption.

Use the existing one-position and one-child-in-flight boundary.

Do not create separate allowance budgets for KS-3 and SS-3.

A request, rejected child, unfilled child or cancelled remainder is not a completed fill.

Every partial fill contributes exactly its verified filled quantity.

Keep F(t) distinct from C(t):

* C(t) retains the accepted accounting of all attributed close-only fills, including v1 STOP and MAX_HOLD.
* F(t) represents protective child participation consumption.

For each applicable cap j:

R_j(t) = max(0, A_j(t)-F(t)).

The remaining participation allowance is the minimum of the applicable R_j readings.

If any applicable cap is unproven, derive no nonurgent child.

No second child is derived while another child or v1 attempt occupies the accepted in-flight slot.

No duplicate consumption, reset on a joining obligation, synthetic market-volume inflation or restart-based allowance replenishment.

Do not claim cross-lineage or multi-position support outside accepted S1 scope.

A7. Integration boundary

A nonurgent child remains bounded by every applicable:

* HC-11c cumulative demand.
* Verified remaining position.
* Remaining participation allowance.
* Existing authenticated book depth limit.
* Existing impact-pause rule.
* DEC-1 close-only authority.
* Position and history integrity.
* Existing one-in-flight and v1 precedence rules.

All arithmetic is exact rational until the already authorized quantity truncation.

Never round a child upward.

A zero or negative allowance permits no positive child.

A passed deadline never resets, relaxes or bypasses any cap.

Preserve existing retry, unfulfilled-obligation, verified-zero discharge and integrity-class semantics.

Preserve IR-5 exemptions and v1 STOP/MAX_HOLD precedence.

No production source, policy artifact, approval-table entry or execution authority is granted.

The fixed methodology parameter N=30 must later reside in the appropriate versioned digest-bound policy artifact under existing governance. This adoption creates no active policy artifact.

DECISION B — PE-1

IMPACT_PAUSE_HALF_OPEN_INTERVAL_V1

For a verified nonzero nonurgent v2 protective child fill at t_f whose exact impact is strictly greater than 1/100:

The impact pause applies over:

[t_f, t_f + 300 seconds).

At the fill coordinate, subsequent child derivation is blocked under the existing equal-instant precedence.

At exactly t_f + 300 seconds, this particular pause has expired.

Expiry does not authorize a child.

Every other applicable authority, cap, evidence requirement and precedence rule must independently pass.

Missing or unproven impact evidence is CAP_UNPROVEN and does not acquire a 300-second automatic expiry.

Preserve earlier decisions and all historical prefixes.

Preserve v1 STOP/MAX_HOLD and proven integrity-class exemptions.

No new risk threshold, spacing rule or scheduler.

END_HUMAN_DECISION
```

### 1.3 Source and authority

| Record | Class | Establishes | Does not establish |
|---|---|---|---|
| The decision of section 1.2 | Attributable direct human approval, observed in the executing session | That the human who sent the prompt approved the exact text of decisions A and B for prospective doctrine adoption only | A signature, an identity authenticated outside the session, implementation, a production source, a policy artifact, an approval-table entry or merge |
| HC-11 record sections 2 and 3 | Adopted doctrine (`S1_PROTECTIVE_NONURGENT_METHOD_DECISION_V1` r1) | The target path, the impact measure and the block that decisions A and B build on | — (unchanged, apart from PE-1) |
| The participation proposals of companion section 7 | Historical proposal text, `PENDING_HUMAN_DECISION` until this adoption | The candidates P-A, P-B and P-C and the reconciliation that decision A selects from | Any approval: HD-04 binds only in decision A's wording (section 4.5) |
| The external evidence packet (section 1.5) | Controller-verified external evidence, reproduced as received | Facts about one venue's trade publication that bear on proving completeness and finality | Any source qualification, provider, endpoint or API behaviour beyond the quoted facts |
| The `HUMAN_ACTION_GRANT` (quoted below) | Human action grant to the executing session | The docs-only scope: one isolated checkout from the exact base, the named branch, the two allowed files, one commit, one normal push and one draft pull request | Any methodology approval, ready-for-review, merge, review submission, thread resolution or branch deletion |

Session binding: the decision, the external evidence packet and the action grant are parts of the user record that
opens the executing Claude Code session's task (2026-12-01T04:01:11.983Z), raw JSONL line SHA-256
`74bdaae8d7cabbaf17c792621dcb8677a666b71663c2ca276422d46745d0b07f`.

The action grant, verbatim (19 lines, SHA-256 `9f9e52e13e9ffb7fc37cc91e073fb7f604fd3715e7ba206f28a3594b6f70f760`):

```text
HUMAN_ACTION_GRANT

By sending this prompt, I authorize this exact current executing session, after successful complete preflight, to:

* Attach the repository through supported host permissions.
* Create one isolated clean writer checkout from exact BASE.
* Create the named branch.
* Modify only ALLOWED_FILES.
* Create one scoped commit.
* Perform one normal push of that branch.
* Open one draft PR into main.

No further routine confirmation is required.

No ready-for-review, merge, review submission, thread resolution or branch deletion is authorized.

Writer ownership ends at publication handoff.

Controller performs terminal CI polling.
```

### 1.4 Clause mapping

| Block of section 1.2 | Applied in |
|---|---|
| Header fields and the approval statement | Sections 1.1 and 1.3 |
| `DECISION A — HD-04`, A1 Scope and quantity | Section 2.2 (A1); HP-01, HP-02 |
| A2 Frozen ADV | Sections 2.2 (A2) and 2.3; HP-03 to HP-06 |
| A3 Real-time market volume | Section 2.2 (A3); HP-07 to HP-09 |
| A4 Applicable participation caps | Section 2.2 (A4); HP-10 to HP-12 |
| A5 Liquidity regime | Sections 2.2 (A5) and 5; HP-13, HP-14 |
| A6 Consumption and shared allowance | Section 2.2 (A6); HP-15 to HP-17 |
| A7 Integration boundary | Sections 2.2 (A7), 2.3, 7 and 8; HP-18, HP-21 to HP-23, HP-26 |
| `DECISION B — PE-1` | Sections 3.1 and 3.2; HP-19, HP-20 |
| `END_HUMAN_DECISION` | Delimiter only |

### 1.5 External evidence

> **Status: REFERENCE** — controller-verified external evidence, reproduced as received. This record did not re-verify
> it (no external research runs in a repository task), and it qualifies no source.

The packet, verbatim (32 lines, SHA-256 `798413ecf2968d17ce699b6e663d9b6a11358ffb94b9486e27fd8cea564cc7c5`):

```text
EXTERNAL_EVIDENCE_PACKET

Research:
S1_HD04_PARTICIPATION_EXTERNAL_FEASIBILITY_V1.

Use the following independently controller-verified primary-source evidence:

Deribit release notes, 10 November 2026:
https://support.deribit.com/hc/en-us/articles/40275495462301-10-November-2026

Relevant facts:

* Qualifying delayed Block RFQ trades may be withheld from public trade feeds.
* Publication may occur up to eight hours after execution, subject to the release’s settlement cutoff and publication mechanics.
* Later published trades retain original execution timestamps and trade sequence values.
* A historical query may therefore return additional observations later.
* Chart volume excludes Block Trades and Block RFQ trades.
* Public 24-hour aggregate volume is not necessarily equivalent to an exact execution-time interval.

Consequences:

* Sequence continuity alone does not establish complete current public trade coverage.
* Pagination completion alone does not establish finality.
* Elapsed nominal publication delay alone does not establish archive completeness.
* Chart and aggregate ticker volumes cannot replace the required exact-instrument proof.
* Production source qualification remains UNPROVEN.

Do not add unsupported external API claims.

The controller’s research review did not independently verify every production OpenAPI or AsyncAPI claim. Those unverified details are not load-bearing authority for this source-neutral methodology.

No live connector, provider, endpoint implementation or source qualification is authorized.
```

Its bearing on decision A. Each consequence is the fail-closed result that decision A already states; none rests on a
fact beyond the packet.

| Fact in the packet | Clause | Consequence |
|---|---|---|
| Delayed Block RFQ trades may be withheld from public trade feeds and published up to eight hours after execution, subject to the release's cutoff and mechanics | A2 finality; A3 completeness | A feed observed at a coordinate can lack executed trades of a window day or of [t0, t). Continuity of the observed feed does not prove completeness or finality; without positive evidence the reading is `CAP_UNPROVEN` |
| Later published trades keep their execution timestamps and sequence values | A2 (V_d by execution-time day); A3 (execution time in [t0, t)) | A late trade belongs to its execution-time interval but counts only from its own knowledge coordinate. It never rewrites the frozen ADV or an earlier decision |
| A historical query may return additional observations later | A2 freeze; A3 | Completed pagination is not finality, and a later backfill rewrites nothing |
| Chart volume excludes Block Trades and Block RFQ trades | A1, A2, A3 (no substitution) | Chart volume is neither V_d nor V_market. Decision A sums the verified executed trades of the exact instrument and states no exclusion by trade type, so a source that omits a class of executed trades does not cover the interval |
| Public 24-hour aggregate volume is not necessarily an exact execution-time interval | A1 (no aggregate volume); A2 (UTC days); A3 ([t0, t)) | Aggregate ticker volume never replaces V_d or V_market |

The packet concerns one venue. This record does not establish that it is the S1 venue: the S1 instrument identity
stays `UNKNOWN` (companion 12.2). The unverified production OpenAPI and AsyncAPI details that the packet mentions are
not used. Source qualification stays `UNPROVEN` (section 7).

### 1.6 Forward-only provenance

The decision is recorded as given on 2026-12-01 and is not backdated. The companion's and the HC-11 record's statements
that HD-04 and PE-1 were pending stay true for their time, until this record's adoption merge. The ledger construction
recorded in phase map section 12 stays a construction that reads none of these methods, and phase map section 23 stays
the dated record of its own candidate.

## 2. HD-04 — layered participation method (item 4.3)

> **Status: APPROVED_METHODOLOGY** — for construction only, under `LIMITED_S1_PAPER_V1`, from the adoption merge. Not
> implemented: the accepted ledger defines no participation method and records `CAP_UNPROVEN` for every nonurgent
> obligation (`src/crypto_core/validation/governed_paper_protective_ledger.py:55-59`, `:445`, `:1253`), and it stays
> byte-identical until a separately authorized construction builds this method.

### 2.1 Text

The method is the block `DECISION A — HD-04` of section 1.2, from that line through the last paragraph of its A7, word
for word. It is not restated here. It resolves item 4.3 whole: the participation reading (P-A for the KS-3 cap, P-B for
the separately applicable §1.14 and §7.8 cap, P-C not selected), the ADV definition (the exact venue and instrument,
frozen at the schedule anchor) and its window (30 complete UTC days).

### 2.2 Reading notes

> **Status: REFERENCE** — cross-references only; section 2.1 and the cited sections govern.

| Clause and term | Accepted doctrine it applies | Note |
|---|---|---|
| A1: "the S1 INTRADAY nonurgent protective v2 path" | Companion 6.1 (the KS-3 orderly closure and the SS-3 per-horizon exits); the accepted horizon `INTRADAY` (`governed_paper_protective_ledger.py:124`) | The `KS3_CLOSE` and `SS3_CLOSE` obligations of an S1 schedule. Never the integrity class (IR-5) and never a v1 STOP or MAX_HOLD attempt (companion 6.1); MICRO and SWING are outside S1 |
| A1: one exact instrument-native quantity unit; authenticated conversion | Companion 6.2 (ANCHOR_Q0, C(t), Rem(t)) and 6.4 (the child); companion 12.2 (the S1 instrument identity is `UNKNOWN`) | ADV, every V_d, V_market, every A_j, F(t), ANCHOR_Q0 and the child share one unit. This record asserts no unit for the accepted engine; wherever a quantity is in another unit, the authenticated conversion is part of the reading |
| A1: the binding of venue, instrument identity, specification revision, unit and provenance | Companion 9.1 (market data only from authenticated, sequenced PIT ingress; external facts only from qualified sources) | A reading under another binding is not admissible. No source is qualified (section 7) |
| A1: no other instrument, aggregate currency volume, asset-class volume or implicit notional conversion | PRDV4 §1.15 (V_ADV of the asset class, a capacity input); companion 7.2, row §1.15 | Asset-class ADV stays the §1.15 capacity input only (A4, last paragraph) |
| A2: t0 | Companion 6.2 `anchor_opened` (ANCHOR_OPENED = τ0); HC-11 record 2.2 | The one immutable schedule anchor; never re-derived later |
| A2: 30 consecutive completed UTC calendar days before t0's UTC day | — | t0's own day is not completed at t0 and is not in the window. With t0 on 2026-12-01 the window is 2026-11-01 to 2026-11-30 (HP-03) |
| A2: V_d, unique verified executed trade quantities | Companion 9.1; 6.6 (exact arithmetic) | Each trade identity counts once; no class of executed trades is excluded (section 1.5) |
| A2: coverage and finality evidence available before t0; a verified zero day; an absent day | Companion 0.3 (missing or unknown evidence stays BLOCKED) | A verified zero day counts as V_d = 0. An absent, incomplete, conflicting or unproven day gives no ADV, and no other day replaces it |
| A2: ADV strictly positive | Companion 6.4 (`CAP_UNPROVEN`: an unproven cap sends nothing) | A zero ADV is no admissible reading, so the anchor-time reading is not established and the ADV-dependent caps stay `CAP_UNPROVEN` (HP-05) |
| A2: freeze at t0; no rewrite; no anchor repair or alternate baseline | Companion 6.2 (the anchor never moves); 6.6 (history is permanent); phase map section 12 (X1) | Later evidence never changes the frozen reading or a decision made on it |
| A3: V_market(t) over [t0, t) at the decision knowledge coordinate | Companion 6.6; HC-11 record 3.2, row "Late evidence" | The coordinate is that of the derivation the reading serves. A trade executed at t0 counts; one executed at t does not |
| A3: completeness; duplicates; conflicts; no lower bound; no simulated fill | Companion 9.1; 6.3 (fills come only from the paper fill model) | No paper fill, v1 or v2, is market volume. An observed lower bound never stands in for the complete reading |
| A4: P-A, A_ADV(t) = r(t) × ADV × (t − t0) / 86,400 s | PRDV4 §1.19 Position Closure Protocol item 2 ("2% ADV participation cap"); companion 7.4, P-A | r(t) = 1/50 is the 2%; 86,400 s is one day; t − t0 is an exact rational of integer-nanosecond instants |
| A4: P-B, A_RT(t) = r(t) × V_market(t), when ANCHOR_Q0 > ADV / 20 | PRDV4 §1.14 ("For orders > 5% ADV ... Maximum participation rate: 2% of real-time volume (hard cap)") and §7.8; companion 7.2, row §1.14 and §7.8; 7.4, P-B | ADV / 20 is the 5% threshold, strict. The tested quantity is ANCHOR_Q0 (companion 6.2), fixed with the anchor, never a child or Rem(t) |
| A4: when A_ADV applies | PRDV4 §1.19 item 2; §1.29 CRISIS (SS-3) rule (D13); companion 7.2, row §1.29 SS-3 | A_ADV binds while an open `KS3_CLOSE` obligation needs the KS-3 cap. The SS-3 INTRADAY 15-minute TWAP states no volume measure, so an `SS3_CLOSE`-only schedule has no A_ADV |
| A4: a joining KS-3 obligation | Companion 6.2 (`opened` τ_k), 6.6 step 3; HC-11 record 2.2, requirement 6 | A_ADV binds from τ_k on, accrued from t0 with the ADV frozen at t0. Nothing re-anchors and F(t) is not reset (HP-16) |
| A4: both caps bind; applicability unproven; a cap proven inapplicable | Companion 6.4 ("Every applicable proven cap binds, so the strictest one binds"; `CAP_UNPROVEN`); companion 7.2, row §1.14 and §7.8 ("proving an order is at most 5% ADV needs ADV, otherwise `CAP_UNPROVEN`") | Every schedule needs a frozen ADV, because the P-B test needs it. With both caps inapplicable no participation bound applies, recorded as proven inapplicable, and every other bound of A7 still applies (HP-10) |
| A4: P-C not selected; §1.15 kept | Companion 7.4, P-C ("recommended for rejection"); PRDV4 §1.15 | — |
| A5: r(t) | PRDV4 §1.17 Dimension 3 ("CRISIS → ... maximum participation rate halved") and §9.3; companion 7.2, row §1.17 and §9.3; T-PART-04 | The applicable state is the §1.17 liquidity regime {DEEP, NORMAL, THIN, CRISIS}. Accepted main produces none (`src/crypto_core/validation/governed_paper_regime_state.py:80-81`, `:85-87`, `:1393`); the §1.5 activation liquidity state it does produce (`:197`, `:1109-1125`) is a different classification. Until a separately authorized producer exists, a construction reads the regime as unknown, so r(t) = 1/100 |
| A5: a reduced allowance | Companion 6.6 (history is permanent) | R_j(t) = max(0, A_j(t) − F(t)) can fall to zero; no fill is reversed (HP-14) |
| A6: F(t) and the shared allowance anchor | Companion 6.2 (ANCHOR_OPENED; `children`), 6.3 (`CHILD_FILLED`), 6.4 ("No double counting"), 6.6 ("shared per (venue, instrument) across every open obligation"); 6.7 (one net position) | The anchor is the schedule anchor ANCHOR_OPENED = t0. With one net position per lineage, one schedule holds every open obligation on the venue and instrument. By its words F(t) also counts integrity-class child fills; once a proven KS-4 or SS-4 obligation is open it stays open until `DISCHARGED` and no nonurgent child is derived (IR-5), so this changes no derivation |
| A6: F(t) distinct from C(t) | Companion 6.2 `closed`; HC-11 record 2.2, row C(t) | C(t) keeps every attributed close-only fill (v1 STOP and MAX_HOLD and close-only decision exits included) and drives TARGET and DEMAND; F(t) counts only v2 child fills and drives the allowance |
| A6: R_j(t) and their minimum; an unproven cap | Companion 6.4 ("child = min(DEMAND(t), Rem(t), R(t), the depth cap)"; `CAP_UNPROVEN`) | R(t) of companion 6.4 is this minimum; the halving sits inside r(t) |
| A6: one position, one child in flight; no reset or replenishment | Companion 6.1, 6.2 (a joining trigger, a replay or a restart never moves the anchor), 6.4 | — |
| A7: the bounds of a nonurgent child | Companion 6.1 (DEC-1 authority), 6.4 (child demand and size, history inconsistency, v1 precedence); HC-11 record sections 2 and 3 | Unchanged list, with R(t) now defined. Each bound binds on its own |
| A7: "Existing authenticated book depth limit" | Companion 6.2 `caps` (the fill model's depth cap), 6.4, section 5 | The existing depth limits as accepted doctrine and the accepted engine apply them; the decision adds and removes none |
| A7: exact rational arithmetic until the authorized truncation; never round up | Companion 6.4 (truncation toward zero at the canonical decimal scale); 6.6; the engine's scale-18 grid (`src/crypto_core/validation/historical_execution_economics.py:1083`) | A_j, F(t) and R_j are exact; only the child quantity is truncated (HP-18) |
| A7: a passed deadline; retry, unfulfilled obligation, discharge, integrity class | Companion 6.3, 6.4 ("Retry"), 6.5; HC-11 record 2.2, requirement 8 | Unchanged |
| A7: N = 30 in a later policy artifact | Companion 0.1 standing rules (`docs/crypto_core/governance_decision_framework.md` section 8) | Section 2.3 |

### 2.3 Values

> **Status: REFERENCE.**

N = 30 is the one number this decision adds. It is decided as an explicit construction methodology choice, not a
calibrated or optimal parameter (A2). It must later reside in the appropriate versioned digest-bound policy artifact
under existing governance, and this adoption creates no policy artifact (A7). The other numbers are PRDV4's: 1/50 is
the 2% of §1.14 and §1.19 item 2, 1/100 its §1.17 and §9.3 halving, ADV / 20 the 5% of §1.14 and §7.8, and 86,400
seconds one day. None of them is a new risk threshold.

## 3. PE-1 — impact pause end instant

> **Status: APPROVED_METHODOLOGY** — for construction only, under `LIMITED_S1_PAPER_V1`, from the adoption merge. Not
> implemented: the accepted ledger produces no `PAUSED` event and no `IMPACT_PAUSE` reason
> (`governed_paper_protective_ledger.py:52-53`, `:65`), and it stays byte-identical until a separately authorized
> construction builds this method.

### 3.1 Text

The method is the block `DECISION B — PE-1` of section 1.2, from that line through its last line before
`END_HUMAN_DECISION`, word for word. It is not restated here. It resolves PE-1: the block of HC-11 record 3.2 covers
every injected instant t with t_f ≤ t < t_f + 300 s, and at t_f + 300 s exactly that block has expired. With PE-1
decided, HC-11f (item 4.5) is decided whole.

### 3.2 Reading notes

> **Status: REFERENCE** — cross-references only; section 3.1 and the cited sections govern.

| Term or requirement | Accepted doctrine it applies | Note |
|---|---|---|
| The fills it covers and their impact | HC-11 record 3.1 and 3.2 (m, decision_mid, fill VWAP, the strict threshold, "verified nonzero child fill") | The same fills and the same m; this decision fixes only the interval |
| "[t_f, t_f + 300 seconds)" | HC-11 record 3.2, row "subsequent ... after the fill"; companion 6.6 (injected instants) | Injected instants are integer nanoseconds. The block holds at t_f + 300 s − 1 ns and not at t_f + 300 s; 300 s is PRDV4 §1.19 item 3's 5 minutes |
| "At the fill coordinate ... the existing equal-instant precedence" | Companion 6.6, equal instants (step 1, the fill outcome, before step 4, the one derivation); the accepted `equal_instant_order` (`governed_paper_protective_ledger.py:540-547`) | As in HC-11 record 3.2: a derivation at t_f follows the fill and is blocked |
| "this particular pause has expired" | HC-11 record 3.2 (one child in flight; a child's fill has one instant) | Expiry is per qualifying fill. No child is derived inside a block and only one is ever in flight, so in S1 the blocks of two fills never overlap |
| "Expiry does not authorize a child"; every other condition passes independently | Companion 6.4; HC-11 record 3.2, requirement 9; decision A7 | At t_f + 300 s a child still needs DEMAND(t) > 0, a positive remaining allowance under every applicable cap, an admissible authenticated book, DEC-1 authority, a consistent history, an empty in-flight slot and no outstanding v1 obligation |
| Missing or unproven impact evidence | HC-11 record 3.2, requirements 2 and 3 | `CAP_UNPROVEN`, with no end inferred from the 300 seconds, as the HC-11 record already states |
| Earlier decisions and historical prefixes | Companion 6.6; phase map section 12 (X1); HC-11 record 3.2, requirements 5 and 6 | The resolution applies from the adoption merge and re-reads no earlier derivation, block or record |
| v1 STOP and MAX_HOLD; the proven integrity class | Companion 6.4, "v1 precedence"; IR-5 | Unchanged: never blocked, never measured |
| No new risk threshold, spacing rule or scheduler | HC-11 record 1.2, decision A requirements 11 and 12, and decision B | The 1/100 and the 300 seconds are that record's; every instant stays injected |

## 4. Forward-only supersession and unchanged doctrine

> **Status: ADOPTED** — binding from the adoption merge.

### 4.1 Superseded passages of the companion

From the adoption merge these passages of the companion (blob `d351b4fb`) are superseded to the extent stated, and to
that extent keep no force. The companion is not edited.

| Companion passage | Lines | Status before | From the adoption merge |
|---|---|---|---|
| Section 7, heading and status block | 750, 752 | The participation method pending; `PENDING_HUMAN_DECISION` | HD-04 decided (section 2). Section 7 stays in the companion as history with no force of its own (section 4.5) |
| Section 7.1 | 756, 758–762 | No formula is established doctrine; the daily-rate formula is one candidate; every applicable cap is `CAP_UNPROVEN` until a method is approved and its sources are qualified | A method is decided, and P-A is the selected KS-3 cap (decision A4). The condition continues through its sources: until they are qualified every applicable participation cap stays `CAP_UNPROVEN`, no nonurgent child is sent, v1 STOP and MAX_HOLD exits are unaffected and entries stay refused (section 5) |
| Section 7.2, status block | 766 | The reconciliation is `PENDING_HUMAN_DECISION` | REFERENCE, read with decision A. Its rows other than §1.19 items 2 and 3 agree with decision A (section 2.2) |
| Section 7.2, row "§1.19 item 2" | 774 | ADV reading pending; `CAP_UNPROVEN` until approved | P-A on the frozen 30-day ADV (decision A2 and A4); `CAP_UNPROVEN` while that reading cannot be established |
| Section 7.3 | 781, 783–794 | The content an approvable method must fix | Decision A is the approved method; where section 7.3 left a choice open, decision A governs (section 4.5) |
| Section 7.4 | 798, 800–806 | Three candidate readings; no reading adopted; HD-04 `PENDING_HUMAN_DECISION` | P-A selected for the KS-3 cap; P-B adopted as the separately applicable §1.14 and §7.8 cap, only above 5% ADV; P-C not selected (decision A4) |
| Section 9.3, status block and contract list | 889, 892 | `PARTICIPATION_METHOD_V1` pending | Only as far as they name the participation contract pending: HD-04 is decided as `LAYERED_PARTICIPATION_METHOD_V1`, and its schema id and digest belong to a construction. Nothing else in these lines changes |
| Section 10.6, status block | 1059 | Criteria of the pending method, applying only once it is approved | Acceptance criteria for a construction of decision A (section 6). An actual child stays BLOCKED by the unqualified sources and DEC-1 |
| Section 11.2, item 4.3 | 1145 | `PENDING_METHOD`; its sources `PENDING_EXTERNAL_PROOF` | Method decided by `S1_HD04_PE1_METHOD_DECISION_V1` r1; its sources stay `PENDING_EXTERNAL_PROOF` |
| Section 12.1, item 4.3 | 1205 | `PENDING_HUMAN_DECISION` | Decided (section 2); X-D1-D and X-M1-A stay external dependencies (companion 12.2) |

The superseded text, quoted from blob `d351b4fb` (line, then text):

```text
 750  ## 7. Participation method (PARTICIPATION_METHOD_V1, pending)

 752  > **Status: PENDING_HUMAN_DECISION** — non-normative reference: no force, no default (item 4.3, section 11).

 756  > **Status: PENDING_HUMAN_DECISION** — non-normative reference: no force, no default (item 4.3, section 11).

 758  PRDV4 states several participation caps without one shared denominator. No formula is established doctrine. The
 759  earlier daily-rate formula A(τ) = 0.02 · ADV · (τ − τ0) / 86,400 s is one candidate reading, not a verified rule.
 760  Until a human approves a complete method and its sources are qualified, every participation cap that applies is
 761  `CAP_UNPROVEN`: no KS-3 child is sent (D11), and v1 STOP and MAX_HOLD exits are unaffected. The open position then
 762  stays bounded by its v1 stop and maximum hold, and entries stay refused (NT-R01).

 766  > **Status: PENDING_HUMAN_DECISION** — non-normative reference: no force, no default (item 4.3, section 11).

 774  | §1.19 item 2 | TWAP over 30 minutes with 2% ADV participation cap | KS-3 closure | ADV, reading pending | `CAP_UNPROVEN` until approved |

 781  > **Status: PENDING_HUMAN_DECISION** — non-normative reference: no force, no default (item 4.3, section 11).

 783  An approvable method fixes, with a version and digest:

 785  - **Denominator.** `ADV_RATE` or `REAL_TIME_VOLUME`, with exact units (base quantity or USD notional).
 786  - **ADV.** Venue and exact instrument, or the asset class as §1.15 says, chosen and justified; trailing window of N
 787    complete UTC days; arithmetic mean of daily sums. Point in time: only days whose data was authenticated and
 788    received before τ0 count, and the value is frozen at τ0 for the obligation.
 789  - **Real-time volume.** An authenticated, sequenced trade feed (X-M1-A); the cumulative window [τ0, τ) or a rolling
 790    window of W seconds; a gap makes the cap `CAP_UNPROVEN`.
 791  - **Allowance.** A(τ), consumption F(τ) = every protective child fill on that venue and instrument since the earliest
 792    open obligation's τ0, and remaining R(τ) = A(τ) − F(τ). Concurrent obligations share one allowance.
 793  - **Constraints.** Liquidity-regime halving; the impact pause (HC-11f); the depth cap.
 794  - **Proof.** Each child carries the digests of its allowance inputs, so a replay recomputes the same allowance.

 798  > **Status: PENDING_HUMAN_DECISION** — non-normative reference: no force, no default (item 4.3, section 11).

 800  | Id | A(τ) | Assessment |
 801  |---|---|---|
 802  | P-A | 0.02 · ADV · (τ − τ0) / 86,400 s | Rate on ADV. Over 30 minutes it allows 1/2,400 of ADV. Needs ADV (X-D1-D) and its definition |
 803  | P-B | 0.02 · V_market[τ0, τ) | Closest to the §1.14 "real-time volume" wording. Needs a qualified trade feed (X-M1-A) |
 804  | P-C | 0.02 · ADV over the whole closure | Permits 24/25 (96%) of an average 30-minute volume, which is barely a cap; recommended for rejection |

 806  No reading is adopted. The choice is HD-04, `PENDING_HUMAN_DECISION`.

 889  > **Status: REFERENCE** — contract versioning; PAPER_INCUBATION_RECORD_V1 and PARTICIPATION_METHOD_V1 stay pending.

 892    `PROTECTIVE_OBLIGATION_LEDGER_V2`, `UNFULFILLED_PROTECTIVE_OBLIGATION_V1` and `PARTICIPATION_METHOD_V1` (pending).

1059  > **Status: REFERENCE** — acceptance criteria of the pending participation method (item 4.3); they apply only once it is approved.

1145  | 4.3 | HD-04: participation reading, ADV definition and window | Section 7 | PENDING_METHOD; its sources PENDING_EXTERNAL_PROOF |

1205  | 4.3, HD-04 | Participation reading, ADV definition and window | Section 7 |
```

### 4.2 Superseded passages of the HC-11 record

From the adoption merge these passages of the HC-11 record (blob `17e7e6eb`) are superseded to the extent stated, and to
that extent keep no force. The HC-11 record is not edited.

| HC-11 record passage | Lines | Status before | From the adoption merge |
|---|---|---|---|
| Opening summary, last sentence | 7–9 | HD-04 and DEC-1 unapproved, so no nonurgent child | HD-04 decided. No nonurgent child is derived still: no participation source is qualified and DEC-1 authority is absent (section 5) |
| Section 2.2, row "DEMAND(t) and the child", last sentence | 331 | "R(t) needs HD-04 (section 5)" | R(t) is the remaining participation allowance of decision A6 (section 2.2) |
| Section 3, status block | 345–348 | APPROVED_METHODOLOGY except PE-1 | APPROVED_METHODOLOGY whole: PE-1 decided (section 3) |
| Section 3.1, last sentence | 352–354 | The block "apart from the boundary instant of section 3.3" | The block is [t_f, t_f + 300 s) (decision B) |
| Section 3.2, row "subsequent ... after the fill", last clause | 369 | "the instant t_f + 300 s is section 3.3" | At t_f + 300 s this block has expired (section 3) |
| Section 3.3 | 376–393 | PE-1 `PENDING_HUMAN_DECISION`; no derivation at t_f + 300 s while it is pending | Resolved by decision B. At t_f + 300 s exactly this block no longer applies, and a child is derived there only when every other authority, cap, evidence requirement and precedence rule passes on its own. The fail-closed interim ends |
| Section 4.1, row "Section 0.4, item 2", last clause | 408 | "PE-1 pending" | PE-1 decided |
| Section 4.1, row "Section 7.2, row §1.19 item 3", last sentence | 415 | "Section 7 stays `PENDING_HUMAN_DECISION` for HD-04" | Section 7 decided (section 4.1) |
| Section 4.1, row "Section 10.5, status block", last clause | 416 | "T-PROT-05 and T-PROT-28 still need HD-04" | T-PROT-05 and T-PROT-28 are acceptance criteria for a construction of decision A; an actual child stays BLOCKED by the unqualified sources and DEC-1 |
| Section 4.1, rows "Section 11.2, items 4.4 and 4.5" and "Section 12.1, items 4.4 and 4.5" | 418–419 | "PE-1 pending" | Decided, PE-1 included (section 3) |
| Section 4.2, row "Companion 117" | 484 | "Still none, now through HD-04 and DEC-1" | Still none, now through the unqualified sources and DEC-1 |
| Section 4.2, row "Companion 793" | 487 | "Section 7 stays pending (HD-04)" | Section 7 decided; its section 7.3 text keeps no force (section 4.5) |
| Section 5, first two bullets | 536–542 | PE-1 pending; R(t) needs the unapproved HD-04 | PE-1 and HD-04 decided. Every applicable participation cap stays `CAP_UNPROVEN` while its sources are unqualified, and DEC-1 authority is absent (`AUTHORITY_UNPROVEN`), so the decided methods still establish no executable nonurgent protective path (section 5) |
| Section 6, status block, last sentence | 553–555 | BLOCKED needs "HD-04, DEC-1 or PE-1" | BLOCKED needs DEC-1 or a qualified participation source |
| Section 6, preamble, last clause | 561 | "stays BLOCKED by HD-04 and DEC-1 (PN-16)" | Stays BLOCKED by DEC-1 and the unqualified participation sources (HP-26) |
| PN-11 | 575 | The boundary instant BLOCKED while PE-1 is pending | At t_f + 300 s exactly this block has expired: METHOD (HP-19) |
| PN-16 | 580 | BLOCKED (HD-04, DEC-1) | BLOCKED (DEC-1, participation sources); the participation results are METHOD (HP-10 to HP-18) |
| Section 6, T-PROT rows 04, 05 and 28, 12 and 13 | 590–592 | T-PROT-04 read with PE-1; 05 and 28 need HD-04; 12 and 13 held by HD-04 and DEC-1 | T-PROT-04 read with HC-11 record section 3 and section 3 here; 05 and 28 are acceptance criteria of decision A (section 6); 12 and 13 held by the unqualified sources and DEC-1 |
| Section 7, rows "HC-11f", "PE-1" and "HD-04" | 602–603, 605 | HC-11f decided apart from PE-1; PE-1 pending; HD-04 pending | HC-11f decided whole; PE-1 decided (section 3); HD-04 decided (section 2), its sources pending external qualification |

The superseded text, quoted from blob `17e7e6eb` (line, then text):

```text
   7  > as Tier III construction methodology. It implements nothing and admits nothing. The participation method (HD-04) and
   8  > DEC-1 authority stay unapproved, so no nonurgent protective child can be derived, and every governed S1 entry stays
   9  > refused (sections 5 and 8).

 331  | DEMAND(t) and the child | Companion 6.4 "Child demand and size" | child = min(DEMAND(t), Rem(t), R(t), the depth cap), truncated toward zero at the canonical decimal scale, sent only when positive, with DEC-1 authority, at an admissible authenticated book instant and outside an impact pause. R(t) needs HD-04 (section 5) |

 345  > **Status: APPROVED_METHODOLOGY** — for construction only, under `LIMITED_S1_PAPER_V1`, from the adoption merge,
 346  > except the one point of section 3.3, which is `PENDING_HUMAN_DECISION`. Not implemented: the accepted ledger produces
 347  > no `PAUSED` event and no `IMPACT_PAUSE` reason (`governed_paper_protective_ledger.py:52-53`, `:65`), and it stays
 348  > byte-identical until a separately authorized construction builds this method.

 352  The method is the block `APPROVED_DECISION_B` of section 1.2, from its line `HC-11f` through its requirement 9, word
 353  for word. It is not restated here. It resolves item 4.5: the impact measure is m as decided, and the §1.19 pause is the
 354  300-second block of nonurgent v2 child derivation, apart from the boundary instant of section 3.3.

 369  | "subsequent ... after the fill" | Companion 6.6 equal-instant order (step 1, the fill outcome, before step 4, the one derivation); the engine runs the protective step in the fill's own continuation (`historical_execution_economics.py:2324-2327`) | The block starts at t_f: a derivation at t_f follows the fill and is subsequent to it. It covers every injected instant t with t_f ≤ t < t_f + 300 s; the instant t_f + 300 s is section 3.3 |

 376  ### 3.3 Pending: the pause end instant (PE-1)

 378  > **Status: PENDING_HUMAN_DECISION** — non-normative. No instant, value, method or permission may be read from it.

 380  Decision B blocks nonurgent v2 child derivation "for 300 seconds of injected time after the fill" and requires
 381  deterministic and replayable pause boundaries (its requirement 5). Its words do not say whether the injected instant
 382  exactly t_f + 300 s lies inside the block or after it, and both readings are deterministic. This document selects
 383  neither.

 385  - **PE-1.** Whether a nonurgent v2 child may be derived at the injected instant t_f + 300 s exactly.
 386  - **While pending.** That instant is not proven to lie outside the block, so no nonurgent v2 child is derived at it: a
 387    child is sent only outside an impact pause (companion 6.4), and an unproven condition stays BLOCKED (companion 0.3).
 388    This is the fail-closed handling of an unproven condition, not a selection of either reading. Every instant t with
 389    t_f ≤ t < t_f + 300 s is inside the block (section 3.2), and every instant after t_f + 300 s is outside it.
 390  - **Resolution.** Only a later human decision that states the boundary in exact text resolves PE-1, through its own
 391    adoption change.
 392  - **Reach.** PE-1 changes no current result: while HD-04 and DEC-1 stay unapproved, no nonurgent child is derived at
 393    any instant (section 5).

 408  | Section 0.4, item 2 "No impact measure" | 80–81 | The §1.19 pause stands with its measure undefined | The measure and the block are defined (section 3; PE-1 pending) |

 415  | Section 7.2, row "§1.19 item 3" | 775 | Impact measure pending | Decided (section 3). Section 7 stays `PENDING_HUMAN_DECISION` for HD-04 |
 416  | Section 10.5, status block | 1009–1013 | The TARGET(t), nonurgent DEMAND(t) and T-PROT-04 results do not apply | They are acceptance criteria for a construction of the decided methods (section 6). No nonurgent child is derived while HD-04 or DEC-1 is unapproved, and T-PROT-05 and T-PROT-28 still need HD-04 |

 418  | Section 11.2, items 4.4 and 4.5 | 1146–1147 | `PENDING_METHOD` | Decided by `S1_PROTECTIVE_NONURGENT_METHOD_DECISION_V1` r1; PE-1 pending |
 419  | Section 12.1, items 4.4 and 4.5 | 1206–1207 | `PENDING_HUMAN_DECISION` | Decided; PE-1 pending (section 3.3) |

 484  | Companion | 117 | Section 0.5: nonurgent v2 protective child "None", by section 0.4 | Still none, now through HD-04 and DEC-1 (section 0.4 item 3, last sentence) |

 487  | Companion | 793 | Section 7.3's constraint list naming the impact pause | Section 7 stays pending (HD-04) |

 536  - **Construction-ready as methodology:** TARGET(t) and DEMAND(t) (section 2); the impact measure and the block
 537    (section 3), with PE-1 pending.
 538  - **Still no nonurgent child.** R(t) needs HD-04 (the participation reading, the ADV denominator and its window, and
 539    qualified sources), which is unapproved, so every nonurgent child's participation cap is `CAP_UNPROVEN` (companion
 540    0.4 item 3 and 7.1; T-PROT-12, T-PROT-28). No DEC-1 close-only production authority is approved
 541    (`AUTHORITY_UNPROVEN`; T-PROT-13). The two decided methods therefore do not establish an executable nonurgent
 542    protective path.

 553  > **Status: REFERENCE** — acceptance criteria for a later, separately authorized construction; not tests of this
 554  > change. Class METHOD: the result follows from the decided methods and accepted doctrine and can be tested once they
 555  > are constructed. BLOCKED: the end-to-end result also needs an item that is still pending (HD-04, DEC-1 or PE-1).

 561  a valid book, authority and every cap, and so stays BLOCKED by HD-04 and DEC-1 (PN-16).

 575  | PN-11 | Five-minute block boundaries | A fill at t_f with m > 1/100: no nonurgent derivation at t_f after the fill, nor at any instant before t_f + 300 s; none at t_f + 300 s exactly while PE-1 is pending (section 3.3); at t_f + 300 s + 1 ns this block no longer applies | 04 | METHOD; the boundary instant BLOCKED (PE-1) |

 580  | PN-16 | Unproven participation or DEC-1 authority | `CAP_UNPROVEN` or `AUTHORITY_UNPROVEN`: no nonurgent child, whatever TARGET(t), DEMAND(t) or m | 05, 12, 13, 28 | BLOCKED (HD-04, DEC-1) |

 590  | 04, 18–24, 26, 29, 31 and 32 | Their TARGET(t), DEMAND(t) and block results are acceptance criteria for a construction of the decided methods; T-PROT-04 is read with section 3 and PE-1 |
 591  | 05 and 28 | They also need HD-04: BLOCKED until it is decided |
 592  | 12 and 13 | The pending HD-04 and the absent DEC-1 authority keep every nonurgent child unsent |

 602  | HC-11f (item 4.5) | Decided (section 3), apart from PE-1 |
 603  | PE-1 | Pending (section 3.3); its instant stays unproven outside the block until it is decided |

 605  | HD-04 (item 4.3) | Pending: the participation reading, the ADV denominator and its window; its sources need external qualification. Every nonurgent child stays `CAP_UNPROVEN` |
```

### 4.3 Passages not superseded

These passages mention the participation method, HD-04 or PE-1 without stating them pending in a way this decision
changes, or record their own time. None has force against sections 2 and 3, and none is edited.

| Document (blob) | Lines | What it states | After this adoption |
|---|---|---|---|
| Companion (`d351b4fb`) | 85–87 | Section 0.4 item 3: no nonurgent child "while the participation method (HD-04, section 7) or its sources are unapproved" and while DEC-1 authority is absent | Still binding: its condition now holds through the unqualified sources and the absent DEC-1 authority |
| Companion | 117 | Section 0.5: nonurgent v2 protective child "None" | Still none (section 5) |
| Companion | 158 | Section 0.7: the participation method is a separate contract, not implemented | Still not implemented |
| Companion | 599, 630 | Approved fields: the participation method id and digest, or `CAP_UNPROVEN`, in `caps` and in `MERGED` | Approved text; a construction may now bind decision A there |
| Companion | 658–661 | The approved child rule: R(t) is "the shared participation allowance of section 7 after the liquidity-regime halving" | Approved text; R(t) is decision A6's minimum of the applicable R_j, with the halving inside r(t) (A5) |
| Companion | 725 | Section 6.6: the allowance is shared per (venue, instrument) across every open obligation (section 7.3) | Approved text, applied by decision A6 |
| Companion | 770–773, 776–777 | The section 7.2 rows other than §1.19 items 2 and 3 | Consistent with decision A (section 2.2); REFERENCE with section 7.2 |
| Companion | 1021, 1051 | T-PROT-05 and T-PROT-28 | Acceptance criteria for a construction of decision A |
| Companion | 1063–1068 | T-PART-01 to T-PART-06 | Acceptance criteria for a construction of decision A, read with section 6 |
| Companion | 1224–1225 | Section 12.2: X-M1-A, X-D1-D (ADV) and the S1 instrument identity `UNKNOWN` | Unchanged: `UNKNOWN`; no source qualified |
| Companion | 1348 | Check V-08 of that change | Still true of the companion, which is not edited |
| HC-11 record (`17e7e6eb`) | 52–53 | Reading rule: an open point is recorded as pending, not selected | That record's own method; its one pending point, PE-1, is decided here |
| HC-11 record | 216 | The earlier decision's "EXPLICITLY NOT APPROVED" entry for HD-04 | The earlier decision's text, unchanged; this later decision approves HD-04 |
| HC-11 record | 296, 374 | The clause mapping to section 3.3; R(t) (HD-04) binding on its own beside the block | Unchanged; R(t) is now defined (section 2) |
| HC-11 record | 409–410 | Companion 0.4 item 3 continues while HD-04 or its sources are unapproved or DEC-1 is absent; the child-demand term still reads R(t) and DEC-1 authority | Still true: the condition holds through the sources and DEC-1 |
| HC-11 record | 490 | The phase map section 12 dated record | Unchanged |
| HC-11 record | 622–623 | Non-claims, among them a qualified source and a participation allowance | Still not claimed: no allowance is computed |
| HC-11 record | 665 | Check T-PNM-10 of that change | Still true of the HC-11 record, which is not edited |
| Phase map (`699940ec`) | 538–541 | Dated record (section 12, 2026-11-10): HD-04 unread; no nonurgent child | Still true of that construction |
| Phase map | 794–797 | Dated record (section 23, decision of 2026-11-30): PE-1 and HD-04 pending | True of its date; section 24 records this adoption |

Source references outside this docs-only change stay unchanged. They describe and digest-bind the accepted
construction (ledger rule `governed-paper-protective-obligation-ledger.v2` and the entry gate's protective-ledger rule
content): `src/crypto_core/validation/governed_paper_protective_ledger.py:55-59`, `:289`, `:445`, `:457`, `:526`,
`:548` and `:1253`; `src/crypto_core/validation/governed_paper_entry_safety.py:2599`; and
`tests/crypto_core/validation/test_governed_paper_protective_ledger.py:8`, `:1010`, `:1014-1015`, `:1297` and `:1472`.
A later, separately authorized construction decides any change to them, through new versions that leave every accepted
version byte-identical.

### 4.4 Unchanged doctrine

Each invariant of this adoption is existing doctrine:

| Invariant | Where it binds |
|---|---|
| Exact decision fidelity | Sections 1.2, 2.1 and 3.1: the methods bind in the decision's words |
| Forward-only supersession; immutable historical evidence | Section 0.1; companion 11.4; companion 6.6 |
| No risk-cap relaxation | Decision A adds the P-A and P-B caps and their refusals, halves the rate for CRISIS or an unknown regime and relaxes no cap at a deadline (A7); every PRDV4 cap stays |
| No unapproved admission | Companion 6.1 (entries refused while an obligation is open); section 5 |
| PIT-safe deterministic replay | A2 (evidence before t0, frozen), A3 (the decision knowledge coordinate), A5 (PIT-visible state), decision B (history); companion 6.6 |
| Exact arithmetic | A7; companion 6.4 and 6.6 |
| One engine | Companion 6.7; no engine is added |
| No production source or readiness claim | A7, last paragraphs; section 8 |
| Independent protected audit; no candidate self-adoption | Section 0.1; `docs/crypto_core/agent_workflow.md` sections 24.4 and 24.5 |

Also unchanged: PRDV4, its §1.12, §1.14, §1.15, §1.17, §1.19, §1.29, §7.2, §7.8 and §9.3 and D10, D11, D13 and D14
included; PROTECTIVE_OBLIGATION_LEDGER_V2 (companion section 6, IR-1..IR-6 included); CTR_SOURCE_QUALIFICATION_V1
(companion section 5); HC-11c (HC-11 record section 2) and HC-11f apart from PE-1 (HC-11 record section 3); the accepted
v1 STOP and MAX_HOLD lifecycle; and every earlier adoption record.

### 4.5 The quoted proposals of companion section 7

> **Status: REFERENCE** — historical text with no operative authority.

Companion sections 7.1 to 7.4 stay where they are as the historical proposals. They have no force of their own: HD-04
binds in the wording of decision A, and where the wordings differ the decision governs.

- Section 7.3 offered base quantity or USD notional; decision A uses one instrument-native quantity unit and forbids an
  implicit notional conversion (A1).
- Section 7.3 offered the venue and instrument or the asset class for ADV; decision A takes the exact venue and
  instrument, and asset-class ADV stays the §1.15 capacity input (A1, A4).
- Section 7.3 counted days authenticated and received before τ0; decision A also requires 30 consecutive days with
  positive coverage and finality evidence before t0, no skipped or substituted day and a positive ADV (A2).
- Section 7.3 offered the cumulative window [τ0, τ) or a rolling window of W seconds; decision A takes the cumulative
  window [t0, t) with completeness evidence (A3).
- Section 7.3 counted every protective child fill since the earliest open obligation's τ0, with R(τ) = A(τ) − F(τ);
  decision A counts verified v2 child fills since the shared allowance anchor, with R_j(t) = max(0, A_j(t) − F(t)) per
  applicable cap (A6).
- Section 7.3's proof bullet has no force of its own; the approved replay rule (companion 6.6) and decision A's
  bindings (A1, A2) govern what a replay must recompute.
- Section 7.4's P-B reads 0.02 · V_market[τ0, τ); decision A applies A_RT(t) = r(t) × V_market(t) only when
  ANCHOR_Q0 > ADV / 20 (A4).

## 5. Effect on the nonurgent protective path and on admission

> **Status: REFERENCE.**

- **Construction-ready as methodology:** HC-11c (HC-11 record section 2); HC-11f with its pause end decided (HC-11
  record section 3 and section 3 here); HD-04 (section 2).
- **Still no nonurgent child.**
  - No source of the exact instrument's trade history (X-D1-D) or of its real-time trades (X-M1-A) is qualified
    (companion 12.2), so no frozen ADV and no V_market reading can be established. Every schedule needs ADV for the P-B
    test and every KS-3 obligation needs it for A_ADV (A4), so every nonurgent child is refused (`CAP_UNPROVEN`;
    T-PROT-12).
  - The S1 instrument identity and any conversion evidence are `UNKNOWN` (companion 12.2), which A1 also resolves as
    `CAP_UNPROVEN`.
  - No DEC-1 close-only production authority is approved (`AUTHORITY_UNPROVEN`; T-PROT-13).
  - No §1.17 liquidity-regime producer exists on accepted main (section 2.2, row A5), so a construction would read the
    regime as unknown and apply r(t) = 1/100. This halves the allowance; it refuses nothing by itself.

  The decided methods therefore do not establish an executable nonurgent protective path.
- **Accepted behaviour unchanged.** The accepted ledger still records `CAP_UNPROVEN` for every nonurgent obligation,
  with the reason `nonurgent_demand_undefined_target_hc_11c_impact_hc_11f_participation_hd_04`
  (`governed_paper_protective_ledger.py:1253`). From the adoption merge that string is the label of the accepted
  construction, not a statement of doctrine status. The integrity-class flatten, v1 STOP and MAX_HOLD and the exposure
  halt are unchanged.
- **Admission.** Entries stay refused while any obligation is open (companion 6.1), and every governed S1 entry stays
  refused as before (phase map sections 12 to 23).

## 6. Acceptance trace for a future construction

> **Status: REFERENCE** — acceptance criteria for a later, separately authorized construction; not tests of this
> change and not completed product tests. Class METHOD: the result follows from the decided methods and accepted
> doctrine and can be tested once they are constructed. BLOCKED: the end-to-end result also needs DEC-1 authority or a
> qualified participation source. UNCHANGED: accepted behaviour that the methods must preserve.

Unless stated, as in companion section 10.5 and HC-11 record section 6: KS-3 opens at minute 0 on a position of 10
(ANCHOR_Q0 = 10, t0 = minute 0, deadline minute 30); quantities are in the instrument-native unit; the frozen ADV is
4,800, so ADV / 20 = 240 and P-B is proven inapplicable; a proven non-CRISIS liquidity state gives r = 1/50, so A_ADV at
minute m is m/15; books are authenticated, DEC-1 authority holds, the depth cap does not bind, and only the named
instants have child activity. These numbers are illustrations for acceptance tests, not values. A result that names an
allowance, a demand or a block is the methodology's result; an actual child still needs a qualified source, a valid
book, DEC-1 authority and every cap, and so stays BLOCKED (HP-26).

| Id | Case | Required result | Related | Class |
|---|---|---|---|---|
| HP-01 | Instrument-native quantity and exact conversion | ADV, every V_d, V_market, every A_j, F(t), ANCHOR_Q0 and the child are in one unit. A quantity in another unit is converted exactly, by authenticated conversion evidence bound to the instrument specification revision | — | METHOD |
| HP-02 | Wrong instrument, unit or specification revision | Trades of another instrument, an aggregate currency volume, an asset-class volume, an implicit notional conversion, or evidence bound to another specification revision is not admissible; missing or ambiguous conversion evidence gives `CAP_UNPROVEN` | T-PART-02 | METHOD |
| HP-03 | Thirty consecutive complete UTC days | With t0 on 2026-12-01 the window is 2026-11-01 to 2026-11-30, and t0's own day is excluded. ADV = (V_1 + … + V_30) / 30, frozen at t0 with its evidence identity | T-PART-02 | METHOD |
| HP-04 | Missing day versus verified zero day | A day with positive coverage and finality evidence of no trades gives V_d = 0 and counts. An absent, incomplete, conflicting or unproven day gives no ADV (`CAP_UNPROVEN`), is never read as zero, and is never skipped or replaced by 2026-10-31 | T-PART-02 | METHOD |
| HP-05 | Zero ADV | Thirty verified zero days give ADV = 0, which is no admissible reading: the ADV-dependent caps and the P-B test stay unproven, and no nonurgent child is derived | T-PART-02 | METHOD |
| HP-06 | Frozen ADV and delayed publication | A trade of a window day published after t0, or a later correction or backfill, changes neither the frozen ADV nor any earlier decision. A day whose finality is not proven before t0 leaves ADV unproven for the whole schedule, with no later anchor repair or alternate baseline | T-PART-02 | METHOD |
| HP-07 | Exact versus conflicting duplicates | An exact redelivery of a recorded trade counts once in V_d and V_market. Two records with one identity and different content are refused, and that reading is `CAP_UNPROVEN` | — | METHOD |
| HP-08 | Half-open window and knowledge cutoff | V_market(t) covers execution times from t0 inclusive to t exclusive: a trade at t0 counts, a trade at t does not. A record not visible at the decision's knowledge coordinate is excluded there and never changes that decision later | T-PART-06 | METHOD |
| HP-09 | Incomplete interval or unresolved finality | An unresolved gap, an ambiguous correction or missing finality evidence for [t0, t) gives `CAP_UNPROVEN`; an observed lower bound of the volume never replaces the complete reading | T-PROT-28 | METHOD |
| HP-10 | Applicability | KS-3 with ANCHOR_Q0 = 10: P-A only. SS-3 INTRADAY alone with ANCHOR_Q0 = 241: P-B only. KS-3 with ANCHOR_Q0 = 241: both bind. SS-3 INTRADAY alone with ANCHOR_Q0 = 10: neither, recorded as proven inapplicable, never as an infinite allowance or PASS, and every other bound still applies. ADV unproven: applicability unproven, no child | T-PART-05 | METHOD |
| HP-11 | ANCHOR_Q0 below, at and above 5% ADV | With ADV / 20 = 240: ANCHOR_Q0 = 239 and ANCHOR_Q0 = 240 leave P-B inapplicable (strict threshold); ANCHOR_Q0 = 241 makes it apply | T-PART-05 | METHOD |
| HP-12 | Child splitting and shrinking remainder | With ANCHOR_Q0 = 241, P-B binds every child of the schedule, however small, and still binds after Rem(t) falls below 240; no child or remainder is tested against ADV / 20 | T-PART-05 | METHOD |
| HP-13 | Normal, CRISIS and unknown rates | Proven non-CRISIS: A_ADV(15) = 1, and where P-B applies with V_market = 300, A_RT = 6. CRISIS or unknown: A_ADV(15) = 1/2 and A_RT = 3 | T-PART-04 | METHOD |
| HP-14 | Allowance below earlier consumption | A child of 1 decided at minute 15 fills 1 (F = 1). At minute 20 the regime is unknown: A_ADV = 2/3, R = 0, no child, and the fill stands. At minute 40, still unknown: A_ADV = 4/3 and R = 1/3 | T-PROT-05 | METHOD |
| HP-15 | Partial fill, cancelled remainder, duplicate attribution | A child of 4/5 at minute 12 fills 1/2, its remainder cancelled: F = 1/2 and C = 1/2. A request, a rejected or unfilled child and the cancelled remainder add nothing; a fill id attributed twice counts once | T-PROT-07 | METHOD |
| HP-16 | Shared allowance, joining obligation, immutable anchor | SS-3 INTRADAY opens at minute 0 with ANCHOR_Q0 = 241 (P-B applies), and a child fills 2 at minute 5 (F = 2). KS-3 becomes known at minute 10: A_ADV binds from minute 10, accrued from minute 0 (2/3), against the same F, so R_ADV = 0 and no child. The anchor, the frozen ADV and F are unchanged | T-PROT-08, T-PART-03 | METHOD |
| HP-17 | One child in flight | A child decided at minute 12 and filled at minute 13 blocks every derivation in between, whatever the allowance; a v1 attempt in flight blocks likewise | T-PROT-27 | UNCHANGED |
| HP-18 | Strictest applicable cap and exact truncation | Minute 12: child = min(DEMAND 4, Rem 10, R_ADV 4/5) = 4/5. Minute 10: min(10/3, 10, 2/3) = 2/3, sent as 0.666666666666666666 at the canonical scale 18 and never rounded up; a minimum below 10^-18 truncates to zero and sends nothing | T-PROT-05, T-PROT-28 | METHOD |
| HP-19 | Pause start, expiry − 1 ns, exact expiry, expiry + 1 ns | A fill at t_f with m > 1/100: no derivation at t_f after the fill, nor at t_f + 300 s − 1 ns. At t_f + 300 s and at t_f + 300 s + 1 ns this pause has expired, and a child follows only when every other bound passes | T-PROT-04 | METHOD |
| HP-20 | Missing impact evidence | No valid m: `CAP_UNPROVEN`, and no derivation at t_f + 300 s or later while it stays unproven | — | METHOD |
| HP-21 | v1 precedence and proven integrity class | v1 STOP and MAX_HOLD fills count in C(t), never in F(t), and no participation cap or pause applies to them; a proven KS-4 or SS-4 walk is exempt from participation and the pause (IR-5) | T-PROT-09, T-PROT-11, T-PROT-25 | UNCHANGED |
| HP-22 | Missed deadline | At minute 30 with Rem(t) > 0: `UNFULFILLED_PROTECTIVE_OBLIGATION_V1`; TARGET = ANCHOR_Q0 from then on; A_ADV keeps its formula and F(t) is not reset; no cap relaxes | T-PROT-06 | METHOD |
| HP-23 | Verified-zero discharge | `DISCHARGED` only on a verified zero position; never on R = 0, an expired pause, an elapsed deadline or a restart | T-PROT-14 | UNCHANGED |
| HP-24 | Exact arithmetic and deterministic replay | A_ADV(7) = 7/15 exactly. ADV, V_market, F(t), every R_j and every pause boundary are exact rationals over integer-nanosecond instants, and a replay from the same sealed inputs and injected instants reproduces them byte for byte | T-PROT-16, T-PART-06 | METHOD |
| HP-25 | Historical prefix and source binding | The frozen ADV binds the venue, instrument, specification revision, unit and source provenance at t0; evidence counts only from its own knowledge coordinate; no event, decision or ledger prefix before it is rewritten | T-PROT-31 | METHOD |
| HP-26 | No production qualification, implementation or admission effect | No source is qualified, no policy artifact holds N = 30, the accepted ledger and rule sets are unchanged, every entry stays refused, and no nonurgent child is derived end to end | T-PROT-12, T-PROT-13 | BLOCKED (sources, DEC-1) |

After this adoption the participation and pause rows of the companion divide as follows:

| Rows | After this adoption |
|---|---|
| T-PROT-04 | Acceptance criterion of HC-11 record section 3 with section 3 here (HP-19, HP-20) |
| T-PROT-05 and T-PROT-28 | Acceptance criteria of decision A (HP-14, HP-18, HP-09) |
| T-PROT-12 and T-PROT-13 | The unqualified sources and the absent DEC-1 authority keep every nonurgent child unsent (HP-26) |
| T-PART-01 to T-PART-06 | Acceptance criteria of decision A. T-PART-01's condition (no approved method) no longer arises from the adoption merge, and an unproven reading gives the same `CAP_UNPROVEN` (HP-02, HP-05, HP-09); T-PART-02 reads as HP-02 to HP-06, T-PART-03 as HP-16, T-PART-04 as HP-13, T-PART-05 as HP-10 to HP-12 and T-PART-06 as HP-24 |
| Every other T-PROT row | As the HC-11 record section 6 left it |

## 7. Pending decisions and gates after this adoption

> **Status: REFERENCE** — every entry not marked decided stays `PENDING_HUMAN_DECISION` or BLOCKED.

| Item | After this adoption |
|---|---|
| HD-04 (item 4.3) | Decided (section 2); binding only from the adoption merge |
| PE-1 | Decided (section 3); HC-11f (item 4.5) is decided whole |
| HC-11c (item 4.4) | Decided by the HC-11 record; unchanged |
| Construction of HD-04, HC-11c and HC-11f | Not authorized. It needs a separately authorized implementation contract with its own protected audit, whose successor versions leave every accepted rule set, schedule, seal and evidence byte-identical |
| Policy artifact for N = 30 | None created; a later versioned digest-bound policy artifact under existing governance (A7) |
| Participation sources | Pending external qualification: X-D1-D for ADV and X-M1-A for real-time trades (companion 12.2). Section 1.5 shows why feed continuity, pagination or an elapsed delay alone cannot prove them |
| S1 instrument identity and conversion evidence | `UNKNOWN` (companion 12.2) |
| §1.17 liquidity-regime producer | None exists, and none is authorized (A5) |
| DEC-1 | Pending: close-only authority and its window; no production authority |
| CTR qualification | Pending (X-M1-C; companion section 5) |
| HC-05d (item 4.6) | Pending: the scope of the KS-4 operator raise channel |
| HC-11a, HC-11b and HC-11e | Pending: trailing semantics, the SS-2 target and the protective exit order type. The KS-1, KS-2, SS-1 and SS-2 reductions stay BLOCKED (companion 6.7) |
| Remaining kill-switch and system-state actions | As the HC-11 record section 7 left them |
| C1–C9 | Pending |
| Risk-policy production approval, policy artifacts and approval-table entries | Not approved; none created |
| New numbers | N = 30 alone (section 2.3); no new risk threshold |
| REAL_PAPER_EXECUTION, shadow, live, readiness and Stage-4 | BLOCKED, not authorized |

## 8. Non-claims and admission effect

> **Status: REFERENCE.**

- **Admission effect: none.** This change edits no code, test, script, policy artifact, approval table, workflow or
  host adapter. Every governed S1 entry stays refused.
- **Not claimed:** an executable nonurgent protective path; a constructed allowance, ADV, volume reading or pause; that
  the 30-day window, the 2% rate, the halving or the 5% threshold is calibrated or optimal; a qualified source, a
  provider, an endpoint or any API behaviour; the S1 venue or instrument; DEC-1 authority; production authority,
  readiness, Stage-4 eligibility or credit, profitability or edge.
- **No authority** for implementation, production policy or approval-table entries, source qualification, a
  liquidity-state producer, real paper (`REAL_PAPER_EXECUTION`), shadow, live, private API access, credentials, orders,
  fills, positions, PnL or capital, a scheduler or autonomous loop, readiness or connector transitions, ready-for-review
  or merge.

## 9. Adoption verification matrix

> **Status: REFERENCE.**

### 9.1 Content binding

The base of this change is `main` 36e4884c7033614542758e1aff3414cc0f31b250 (tree
525b403b8b45203ae5981c765b007c1732586109).

| File | Base blob | At the head of this change |
|---|---|---|
| `docs/PRDV4_MULTI_MARKET_CRYPTO.md` | `455cdc1c988ad2d4af2767f0233c4e9cc6406316` | Unchanged |
| `docs/crypto_core/s1_approved_doctrine_adoption_v1.md` | `d351b4fb0f92e03ab96e11f71708b733f9c3cb16` | Unchanged |
| `docs/crypto_core/s1_protective_nonurgent_method_doctrine_adoption_v1.md` | `17e7e6eb4aba8a501aa7e84d5582bcb065da2ec0` | Unchanged |
| `src/crypto_core/validation/governed_paper_protective_ledger.py` | `c80fd61e5eda8211e4ebb7acd9d6e695cc8b3c18` | Unchanged |
| `src/crypto_core/validation/governed_paper_entry_safety.py` | `107f7376fb7b80d1deca5bd46622b05ff72a2fa7` | Unchanged |
| `src/crypto_core/validation/governed_paper_regime_state.py` | `81ca9f74580c70d7cf0ff5000cb1e999857072a8` | Unchanged |
| `src/crypto_core/validation/historical_execution_economics.py` | `00dcb2d72af8a0e17f86d2279303cc2c9b7df60a` | Unchanged |
| `tests/crypto_core/validation/test_governed_paper_protective_ledger.py` | `202c3cdc8b6c0843461a59bd5602aca072e756d0` | Unchanged |
| `docs/crypto_core/paper_trading_phase_map.md` | `699940ecfd9f2df1af9fd1da28fe40bae8fdc92a` | `a6c630817f29a5839de2d8a110c21d592ce528c7`: the base bytes, then section 24 |

### 9.2 Checks

| Id | Check | Required result |
|---|---|---|
| T-HDP-01 | Section 1.2 | The decision line for line: SHA-256 `9f8cebc21db86190e902fb9151bb3b0bc8546243a2db49b102fda4cea9ffa810` |
| T-HDP-02 | Action grant | Verbatim: SHA-256 `9f9e52e13e9ffb7fc37cc91e073fb7f604fd3715e7ba206f28a3594b6f70f760` |
| T-HDP-03 | External evidence | Verbatim: SHA-256 `798413ecf2968d17ce699b6e663d9b6a11358ffb94b9486e27fd8cea564cc7c5` |
| T-HDP-04 | Section 1.4 | Every block of section 1.2 is mapped |
| T-HDP-05 | Sections 4.1 and 4.2 quotations | Byte-identical to the cited lines of blobs `d351b4fb` and `17e7e6eb` |
| T-HDP-06 | Citations | Every cited file line exists at the base and says what is cited |
| T-HDP-07 | PRDV4, the companion, the HC-11 record, code and tests | Base blobs, unchanged |
| T-HDP-08 | Phase map | The base blob's bytes are an exact prefix of the head's; only section 24 is added |
| T-HDP-09 | Changed paths | Exactly this document and the phase map |
| T-HDP-10 | Values | No new number beyond N = 30; no default, policy artifact or approval-table entry |
| T-HDP-11 | Pending set | PE-1 and HD-04 decided; every item of section 7 marked pending stays pending; no passage qualifies a source |
| T-HDP-12 | Format | `git diff --check` reports nothing, and every relative link resolves |
| T-HDP-13 | Exact-head CI and audit | Required CI succeeds on the head; the protected independent audit by the `ACTIVE_SOL_AUDITOR` runs on that head, and a self-audit never satisfies it |
| T-HDP-14 | Merge and post-merge | Only after the human's exact-head standard-merge authorization; then `main` holds both files with their blobs at that head |
