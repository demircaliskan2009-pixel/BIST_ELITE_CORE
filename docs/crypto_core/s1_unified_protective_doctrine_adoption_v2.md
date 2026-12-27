# S1 Unified Protective Doctrine Adoption V2

> One protective doctrine for open `S1_INTRADAY` / Family B positions on the governed paper path of
> `LIMITED_S1_PAPER_V1`, contract `S1_UNIFIED_PROTECTIVE_DOCTRINE_ADOPTION_V2`. It adopts three human-approved decisions
> together: how the protective stop tightens and trails (DEC-9 and HC-11a), how KS-2 and SS-2 reduce a position
> (HC-11b), and how a protective exit is simulated (HC-11e). Amendment A1, contract
> `S1_UNIFIED_PROTECTIVE_MB1_MB2_DOCTRINE_ADOPTION_V1`, adds a fourth decision: which depth limits bind a proven
> integrity-class exit (MB-1) and which quantities the INTRADAY splitting test compares (MB-2). Amendment A2, contract
> `S1_PROTECTIVE_EX9_EX10_DOCTRINE_ADOPTION_V1`, adds a fifth: which exits the strict request bound and its CTR reading
> gate (EX-9), and which reason a deadline missed behind the splitting gate records (EX-10). With it a scoped exception
> for the request of a STOP or MAX_HOLD enters PRDV4 §1.12 Mechanism 2. This document is Tier III methodology for a
> later construction. It builds nothing, approves no authority or source, and admits no entry.

## 0. Status, authority and reading

> **Status: ADOPTED** — binding from the adoption merge.

### 0.1 When this document takes effect

This document and section 25 of the phase map take effect together, once all of the following have happened:

1. the `ACTIVE_SOL_AUDITOR` has accepted the exact head in an independent protected audit
   (`docs/crypto_core/agent_workflow.md` sections 24.3 and 24.4);
2. the required CI, CodeQL included, has succeeded on that head;
3. the human has separately authorized the standard merge by naming the pull request, the exact head and the merge
   command (section 24.5 there);
4. the merge is done, and a check after it shows that `main` holds both files exactly as at that head.

That merge, so verified, is "the adoption merge" below. Before it this document has no force: HC-11a, HC-11b, HC-11e and
the DEC-9 reading stay pending, and every accepted text binds as written. The human's approval of the methods is not an
approval of this document.

### 0.2 Which text governs

- **Evidence.** The three decision records of section 1 are what the human approved. They are identified by digest and
  stay outside the repository; this document neither quotes nor reproduces them. Amendment A1 rests on the short
  decision of section 1.1, which is quoted there. Amendment A2 rests on the decision of section 1.2 and on the human's
  later clarification of it. Both replies are quoted there, and what each of them answers is identified by digest.
- **Adopted form.** The numbered rules of sections 3 to 10 are the doctrine. They were written independently for this
  document, and a construction implements them.
- **Discrepancy.** The records remain the standard these rules are checked against, together with the decision of
  section 1.1 for a passage marked (A1), that of section 1.2 with its clarification for one marked (A2), and both for
  one marked (A1, A2). Where a rule and its record differ in meaning, this document is defective: the affected behaviour
  stays blocked until a separate doctrine change corrects it. A discrepancy never permits a third reading.
- **Other doctrine.** PRDV4 governs this document. Among the accepted adoption records this document governs only what
  sections 11, 11.1 and 11.2 list; everything else in them binds as written. Between two safety rules the stricter one
  applies. (A1, A2) That choice is between rules that both bind a case. It does not put the strict request bound or its
  CTR reading back on a request that EX-9 keeps out of them, and it relaxes nothing else. For a proven integrity-class
  attempt that rests on how A1 reads PRDV4's own flatten rules. For a STOP or MAX_HOLD attempt it rests on PRDV4 itself:
  A2 adds a scoped exception to §1.12 Mechanism 2 there. Without it PRDV4's limit on every order would govern and would
  refuse or cut that request, whatever this document said. If this document and the exception ever differ, PRDV4
  governs, and the affected behaviour stays blocked until a separate doctrine change settles it.
- **Earlier records.** The HC-11 and HD-04 records bind their own decisions in those decisions' exact words. That stays
  so. It is their format, not a requirement on this document.

### 0.3 Kinds of text

| Text | Sections | Force |
|---|---|---|
| Rules `ST`, `RD`, `FC`, `PI`, `EX`, `OB`, `CO`, `VV` | 3 to 10 | Doctrine from the adoption merge; not implemented |
| Effects on accepted text; open dependencies `OD` and limits `NA` | 11 and 12 | Binding statements of status |
| Derived consequences and worked cases `WC` | 13 | Explanation only. They follow from the rules and add none; if one disagrees with a rule, the rule governs |
| Trace, provenance and checks | 14 and 15 | Reference |

A **construction obligation** is something the rules require a later construction to prove. It is not decided here, and
no default may be read from it. Missing, unknown or unproven evidence never counts as a pass.

In sections 2 to 14, a rule, row, case or paragraph that amendment A1 changed or added carries the mark (A1), and one
that amendment A2 changed or added carries (A2); (A1, A2) marks one that both changed. A section headed by an amendment
carries its mark as a whole. Section 0.4 lists every passage A1 changed and section 0.5 every passage A2 changed, those
of sections 0, 1 and 15 included. Everything else keeps its meaning.

"Companion" is `s1_approved_doctrine_adoption_v1.md`, "the HC-11 record" is
`s1_protective_nonurgent_method_doctrine_adoption_v1.md`, and "the HD-04 record" is
`s1_hd04_pe1_method_doctrine_adoption_v1.md`, all in `docs/crypto_core`. Line numbers point into the base blobs of
section 15.2, in passages marked (A1) into those of section 15.4, and in passages marked (A2) into those of section
15.5.

### 0.4 Amendment A1

> **Status: ADOPTED** — binding from the A1 adoption merge.

Amendment A1, contract `S1_UNIFIED_PROTECTIVE_MB1_MB2_DOCTRINE_ADOPTION_V1`, adopts the human decision
`S1_UNIFIED_PROTECTIVE_MB1_MB2_METHODOLOGY_DECISION_V1` (section 1.1) by changing this document in place. It answers two
questions that section 7 had left open and that a construction cannot answer for itself:

- **MB-1.** Which depth limits bind the exit of a proven `KS4_FLATTEN` or `SS4_FLATTEN`. EX-6 asked the integrity class
  for the whole remaining position, while EX-9 freed it from no depth limit; whenever Rem(t) is at least 2% of the
  depth within 5 bps, the strict request bound of EX-8 and that request cannot both hold. A1 settles the question for
  these two classes and for no other (EX-6, EX-9).
- **MB-2.** Which quantities the INTRADAY splitting test of PRDV4 §1.27 compares. EX-10 named the duty "above 1% of ADV"
  without saying of which quantity or which ADV. A1 fixes both to the immutable parent quantity and the frozen ADV of
  each reference, keeps every splitting block, for nonurgent children and the proven integrity class alike, and states
  what follows for the participation caps (EX-10).

**When A1 takes effect.** A1 and section 26 of the phase map take effect together, once the four conditions of section
0.1 hold for the exact head of the A1 change: the `ACTIVE_SOL_AUDITOR` accepts it in an independent protected audit;
the required CI, CodeQL included, succeeds on it; the human separately authorizes its standard merge by naming the pull
request, the head and the command; and a check after the merge shows `main` holding both files exactly as at that head.
That merge, so verified, is "the A1 adoption merge". Until then this document binds as it stood at the base of section
15.4, and its EX-9 and EX-10 keep the affected construction stopped as they say.

**What A1 changes.** Only the passages marked (A1):

| Where | Change | Part |
|---|---|---|
| Header; 0.2, 0.3, 0.4; 1.1; rows of section 2 | Reading rules, evidence and terms of A1 | — |
| EX-6, integrity row and paragraph; EX-9 | A proven integrity-class attempt asks for the whole Rem(t). The strict request bound and its CTR reading never gate that request; the fill model's depth cap bounds what it fills | MB-1 |
| EX-8; PI-8 | The reach of the strict bound and of the exemptions follows EX-9; no other class leaves the bound | MB-1 |
| EX-10; PI-2, splitting row; PI-3; PI-5 | The splitting gate on the parent quantity and frozen ADV of each reference, strict and fixed for the life of the reference; wherever P-B applies the gate applies too | MB-2 |
| EX-6, integrity row and admission paragraph; EX-9, integrity bullet; FC-8; PI-3; PI-8; row of section 2 | The splitting gate binds the execution admission of a proven integrity-class attempt as it binds a nonurgent child; it never cuts the request, which stays the whole Rem(t) | MB-2 |
| VV-1, VV-3, VV-6 | Version, rebuild and acceptance of the amended rules | MB-1, MB-2 |
| 11.1; OD-3, OD-4, OD-5; NA-4 | Effect on accepted text; open dependencies | MB-1, MB-2 |
| 13.3, integrity sentence and last two paragraphs; 13.7 with WC-36 to WC-55; WC-10, WC-17, WC-20, WC-24 | Worked consequences | MB-1, MB-2 |
| Rows of 14.2 and 14.3 marked (A1); 14.4; 15.4 | Trace, dispositions and provenance | — |

**What it supersedes,** inside this document only:

1. EX-9's statement that the exit decision frees the integrity class from none of "authority, an authentic book, the
   spread limit, depth", as far as "depth" covers the strict request bound of EX-8 and its CTR reading, and its stop
   before construction as far as it concerns the integrity class, whose depth question A1 settles. Authority, an
   authentic book, the spread limit and the fill model's depth cap still bind the integrity class.
2. The integrity row of EX-6, as far as its words "limited by the independently authenticated book, the fill model and
   every constraint that IR-5 does not exempt" could be read as limiting the request rather than the fill. Apart from
   what item 1 supersedes, every constraint that IR-5 does not exempt still binds the integrity class, the splitting
   gate of EX-10 among them, as a bound on the realized fill or on the execution admission and never as a cut of the
   request.
3. EX-10's threshold "above 1% of ADV" without operands, and WC-24's "an order between 1% and 5% of ADV".
4. The last paragraph of 13.3, as far as it implies that a reduction above ADV / 20 gets a child after t_anchor.

Every other rule, case and row keeps its meaning, and section 14.4 disposes all 103 requirements. The superseded text
stays readable in the base blob and was true of its time.

**What A1 leaves alone.** It decides nothing for v1 STOP and MAX_HOLD or for `KS2_REDUCE`, `SS2_REDUCE`, `KS3_CLOSE` and
`SS3_CLOSE`; it widens no exemption beyond EX-9 and grants none from splitting; it defines no splitting schedule, child
count, delay or reason code; it qualifies no source and adds no number that PRDV4 does not state. By its own words the
decision creates no construction or GitHub authority.

**What stays open.** OD-1 to OD-12 of section 12.1, with OD-3, OD-4 and OD-5 as A1 restates them. No proven
integrity-class attempt exists without DEC-1 authority (OD-2) and a construction (OD-8). No nonurgent child exists while
OD-2 or OD-3 is open. Where a reference's splitting gate is unproven (OD-3), or applies with OD-5 open, no nonurgent
child is derived and no proven integrity-class attempt is admitted to the fill model from that reference's start.
Every positive figure that only a blocked path could reach is conditional arithmetic.

### 0.5 Amendment A2

> **Status: ADOPTED** — binding from the A2 adoption merge.

Amendment A2, contract `S1_PROTECTIVE_EX9_EX10_DOCTRINE_ADOPTION_V1`, adopts the human decision
`S1_PROTECTIVE_EX9_EX10_METHOD_DECISION_V1`, revision r1, with the human's later clarification (section 1.2). It changes
this document in place and adds one scoped exception to PRDV4. It answers two questions that A1 left with the
construction and that a construction cannot answer for itself:

- **Class scope (EX-9).** Which exits the strict request bound and its CTR reading gate. A1 answered for the proven
  integrity class alone, and for the other six classes EX-9 stopped work before construction. A2 puts both limits on
  every `KS2_REDUCE`, `SS2_REDUCE`, `KS3_CLOSE` and `SS3_CLOSE` child, at decision and again at execution, and keeps
  them off STOP and MAX_HOLD. PRDV4 sets these limits for every order, so the second half needs an exception in PRDV4
  itself, and A2 adds it there. The proven integrity class stays as A1 has it.
- **Splitting gate (EX-10).** Which reason a missed deadline records when the splitting gate stood in the way. A1 asked
  the construction to find an existing reason that is true, and to stop if there is none. A2 names
  `ENGINE_UNREPRESENTABLE` for a gate that is proven to apply while no compliant splitting construction is proven, and
  `CAP_UNPROVEN` for a gate that is itself unproven. Every accepted reason keeps its place in the accepted order, and
  the gate hides no other cause: a cap that is proven to bind stays on the record beside it. A KS-4 or SS-4 that is open
  hides none either, because its exemption from the caps is its own.

On the splitting gate the human also decided that nothing is simulated where splitting is required and not supported.
A1's gate kept a nonurgent child from being derived, but it did not reach a child that was sent before the gate's
reference started. A2 therefore has the gate bind the execution of such a child too.

**When A2 takes effect.** A2, its exception in PRDV4 and section 27 of the phase map take effect together, once the four
conditions of section 0.1 hold for the exact head of the A2 change: the `ACTIVE_SOL_AUDITOR` accepts it in an
independent protected audit; the required CI, CodeQL included, succeeds on it; the human separately authorizes its
standard merge by naming the pull request, the head and the command; and a check after the merge shows `main` holding
all three files exactly as at that head. That merge, so verified, is "the A2 adoption merge". Until then this document
and PRDV4 bind as they stood at the base of section 15.5: EX-9 and EX-10 keep the affected construction stopped as they
say there, and PRDV4 has no such exception.

**What A2 changes.** In this document only the passages marked (A2) or (A1, A2); in PRDV4 three added passages:

| Where | Change | Part |
|---|---|---|
| PRDV4 §1.12 Mechanism 2, with a pointer to it in §1.2 A.4 and one in §12.2 item 5 | The scoped exception for the request of a STOP or MAX_HOLD. Text is added and none is removed | EX-9 |
| Header; 0.2, 0.3, 0.5; 1.2; rows "v1 obligations" and "Conditional arithmetic" of section 2 | Reading rules, evidence, the one STOP class, and what is not conditional | — |
| EX-6, first two rows; EX-8; EX-9; EX-12; PI-8 | Which classes limits (a) and (b) of EX-9 gate, and at which instants | EX-9 |
| EX-10, first row of its table, unproven and blocked gate and the child in flight; FC-3; EX-9, one class per attempt; EX-12; EX-17 | The gate of a reference that starts while a nonurgent child is in flight binds that child's execution | EX-10 |
| EX-10, last sentence on v1, Consequence, Record and what follows it; PI-5, last bullet; OB-2, last bullet; EX-9, one class per attempt; EX-17 | The reason of a miss behind the splitting gate, its place among the others, and the causes that stay beside it, also while a KS-4 or SS-4 is open | EX-10 |
| VV-1, VV-3, VV-6 | Version, rebuild and acceptance of the amended rules | EX-9, EX-10 |
| 11.2; OD-3, OD-4, OD-5; NA-4 | Effect on accepted text; open dependencies | EX-9, EX-10 |
| 13.3, last paragraph; 13.6, last two points; 13.8 with WC-56 to WC-95; WC-20, WC-21, WC-41, WC-45, WC-47 | Points left to the construction; worked consequences | EX-9, EX-10 |
| Rows of 14.1 to 14.3 marked (A2) or (A1, A2); 14.5; 15.5 | Trace, dispositions and provenance | — |

**What it supersedes,** inside this document only:

1. The bullet "Every other class" of EX-9, the entries "As before A1" in its table and the applicability question in
   OD-4: for the six classes they name, whether limits (a) and (b) bind is no longer open, and the stop before
   construction no longer rests on it. Which component proves a reading to which consumer is still left to the
   construction.
2. The statement in EX-10 that naming the reason is a construction obligation, as far as the splitting gate supplies it.
3. The limit of EX-10's gate, for a nonurgent child, to its derivation. A child in flight when a reference starts is
   bound at its execution too, and WC-21 and WC-41 now say so.
4. The last point of PI-5 and the last paragraph of 13.3, as far as "conditional arithmetic" could be read there to deny
   that a proven cap binds a missed deadline.
5. In WC-20 the words "where the bound applies at execution", and in WC-45 and WC-47 the results that left the class
   open.
6. In section 11.1 the words "for every class but one" of the first row, and "Text unchanged" of the last row as far as
   it covers PRDV4 §1.12 Mechanism 2. Section 11.2 restates both.

What sections 0.4, 1.1, 11.1 and 14.4 say A1 itself does or leaves alone stays true of A1. Every other rule, case and
row keeps its meaning, and section 14.5 disposes all 103 requirements. The superseded text stays readable in the base
blob and was true of its time.

**What A2 leaves alone.** It changes no accepted v1 rule, ledger, reason, order, record or digest, and gives no sealed
record a new meaning. PRDV4 loses no text, and outside the scoped exception every limit in it binds as before, §7.2 for
entries included. Its invariants stay as written, and INV-002 and INV-006 get no further exception. A2 defines no
splitting method, and it does not decide whether the splitting duty reaches STOP or MAX_HOLD. It extends no exemption to
an unproven trigger and adds no reason code, waiting time or number. It qualifies no depth, CTR, ADV or volume source.

**What stays open.** OD-1 to OD-12 of section 12.1, with OD-3, OD-4 and OD-5 as A2 restates them. As long as no CTR
source is qualified, no child of the four nonurgent kinds passes limit (a), so KS-2, SS-2, KS-3 and SS-3 exits cannot
execute, whatever else is resolved. Every positive figure that only a blocked path could reach is conditional
arithmetic.

## 1. Requirement evidence

> **Status: REFERENCE** — identity and limits of the evidence.

| Short name | Decision, revision r1 | Decides | Clauses | Requirements | Bytes | SHA-256 |
|---|---|---|---|---|---|---|
| T | `S1_TRAILING_STOP_METHOD_DECISION_V1` | DEC-9, HC-11a | A–K (11) | T-01 to T-28 (28) | 12,069 | `3d6066bb19b64d156f66af32326b2f6aa676e836fd1819e0ec8ce6321cbe972d` |
| R | `S1_PROTECTIVE_REDUCTION_METHOD_DECISION_V1` | HC-11b | A–N (14) | R-01 to R-35 (35) | 17,742 | `89c999c2d55792c45e9ac5d13f89d35a7bca8fc392ed02bbfeb1899669f01e39` |
| E | `S1_PROTECTIVE_EXIT_METHOD_DECISION_V1` | HC-11e | A–S (19) | E-01 to E-40 (40) | 18,589 | `3de2fa1ace4a3525336a39b799096211035188cdff4517f2d6223f2495992788` |

A digest covers the record text from its first marker line to its last marker line, both included, as UTF-8 with LF line
ends and no final newline.

What this evidence does not prove:

- The digests authenticate the texts handed to this construction, not the bytes of the original platform messages.
- For T, the original message and its exact time are unknown. For R, the approval was given separately and the
  controller bound it to revision r1. For E, the message ids and time were supplied by the controller. None of the three
  was checked against the platform.
- Which model, if any, drafted a record's wording is not known and is not claimed.

The methods adopted here, by identifier:

| Method id | Rules |
|---|---|
| `PRDV4_1_9_TIGHTEN_GEOMETRIC_0_8_PER_COMPLETE_8H_FROM_FIRST_OPEN_FILL_V1` | ST-1 to ST-3 |
| `MONOTONIC_STRICTEST_BOUND_TRAILING_STOP_V1` | ST-4 to ST-15 |
| `IMMUTABLE_ANCHOR_PROTECTIVE_REDUCTION_V1` | Sections 4 to 6 and 8 |
| `DETERMINISTIC_CLOSE_ONLY_TAKER_EXIT_V1` | Section 7 |

### 1.1 Amendment A1 decision

> **Status: REFERENCE** — identity and limits of the evidence for amendment A1.

| Field | Value |
|---|---|
| Decision | `S1_UNIFIED_PROTECTIVE_MB1_MB2_METHODOLOGY_DECISION_V1`; no revision label is given |
| Decides | MB-1 and MB-2 (section 0.4) |
| Actor | The human project owner |
| Source | A direct human message in the controller conversation, relayed by the controller with the instructions for this construction |
| Scope | Methodology only. In its own words it creates no separate construction or GitHub authority |
| Bytes, SHA-256 | 352, `f73137ea7ef2d63bfca4a2e3e39e2e3834d9c6739d562ed3967ac6e3288e61f9`, over the one line below as UTF-8 with no final newline |

The decision as relayed, on one line:

```text
S1_UNIFIED_PROTECTIVE_MB1_MB2_METHODOLOGY_DECISION_V1: MB-1 için Reading B seçiyorum. MB-2 için immutable Q0/Q_full ve ilgili frozen HD-04 ADV yöntemini, belirtilen splitting blokları ve HP-16 koşullu aritmetik kanıtının korunmasıyla onaylıyorum. Bu karar yalnız metodoloji kapsamındadır; ayrı construction ve GitHub yetkisi oluşturmaz.
```

An informal English rendering, which is not the record: "For MB-1 I choose Reading B. For MB-2 I approve the method of
immutable Q0/Q_full and the related frozen HD-04 ADV, keeping the stated splitting blocks and HP-16 as conditional
arithmetic proof. This decision is limited to methodology; it creates no separate construction or GitHub authority."

The requirements A1 implements, as the controller stated what the two choices mean:

- **MB-1, Reading B.** For a proven `KS4_FLATTEN` or `SS4_FLATTEN` only, the whole remaining close-only demand is
  requested; the strict request-depth bound and the CTR gate on the request do not apply to it; the authenticated book,
  the depth caps on the realized fill and every other constraint not exempted still apply; requested and realized
  quantities stay distinct; authority, threat independence and fail-closed evidence stay required; exposure never
  grows, no fill is invented and nothing is discharged early; and nothing extends to STOP, MAX_HOLD, KS-2, SS-2, KS-3
  or SS-3.
- **MB-2.** Q0 and Q_full, with the frozen, qualified HD-04 ADV that belongs to each, are the operands of the strict
  test above 1% of ADV, beside the separate strict test above 5%; both are exact, and equality meets neither; no child
  size, shrinking remainder, partial target or repeated scheduling avoids the test; where splitting is required and no
  compliant construction is proven, derivation stays blocked; existing integrity-class exemptions stay as authorized;
  and HP-16, with the shared consumption it shows, stays conditional arithmetic.

What this evidence does not prove:

- The digest authenticates the text handed to this construction, not the platform message. The message id and time are
  unknown, and nothing was checked against the platform.
- "Reading B" and "the method" name options that the controller put to the human. Their wording is not in the
  repository and was not given to this construction, which worked from the controller's statement above. Where a rule
  marked (A1) differs in meaning from what the human chose, section 0.2 applies.
- A separate human approval authorized this candidate's construction and publication. It is operational authority for
  this change, not doctrine, and it approves no rule.

| Decision part | Rules |
|---|---|
| MB-1 | EX-6, EX-8, EX-9, PI-8 |
| MB-2 | EX-10, PI-2, PI-3, PI-5, and the passages of EX-6, EX-9, FC-8 and PI-8 that apply the splitting gate to the proven integrity class |

### 1.2 Amendment A2 decision

> **Status: REFERENCE** — identity and limits of the evidence for amendment A2.

| Field | Value |
|---|---|
| Decision | `S1_PROTECTIVE_EX9_EX10_METHOD_DECISION_V1`, revision r1 |
| Decides | The class scope of EX-9 and the recorded reason of EX-10 (section 0.5) |
| Actor | The human project owner |
| Approval | A direct reply in the controller conversation, 2026-12-26 21:04 TRT: "İkisini de onaylıyorum." |
| Reply, bytes and SHA-256 | Message `Sentinel_92ba00e3be588191b005e9cae486e3a4`; 25, `740dae39f187a84c2025ccce9da80b6564bcc1984e8edb88d307097ce81e48e0`, over the words quoted above as UTF-8 with no final newline |
| Question answered | Message `Sentinel_c9569c7441348191a92f20f0eadf94be`, which put both parts of the proposal to the human |
| Proposal, bytes and SHA-256 | Message `Sentinel_585a6a10fa608191ba7789c40ab6ad5f`, 2026-12-26 21:04 TRT; 526, `631a6000c914a1e265709373f6ec1a5f54cf8c6b00ab10d41db6cd458154bd50`, over its two numbered lines as relayed, as UTF-8 with one LF between them, without the enclosing quotation marks and with no final newline |
| Clarification | A direct reply in the controller conversation, 2026-12-27 08:47 TRT: "Onaylıyorum, dar muafiyeti ekle" |
| Clarification, bytes and SHA-256 | Message `Sentinel_ebb816c67594819196bc1882a96ac6ac`; 32, `0b7a37c518c67510cae1a59172f5b2a07a5f4a7979c9bb6f1d1497a95d068233`, over the words quoted above as UTF-8 with no final newline |
| Question of the clarification, bytes and SHA-256 | Message `Sentinel_406a62fc1a8c8191a03d45eecd0401d8`; 329, `bcc90ff9c7ec1542f9a27511688d3a9b98dc158c4b6e53ade58ec32026f8a597`, over its one line as relayed, as UTF-8 without the enclosing quotation marks and with no final newline |
| Scope | Methodology only, with the matching narrow exception in PRDV4 |

Informal English renderings of the two replies, which are not the record: "I approve both of them." and "I approve, add
the narrow exemption."

Dot, the operational controller, wrote the proposal and the later question; the human approved both. Their wording is
therefore identified here but neither quoted nor used, and the requirements below are this document's own statement of
the approved meaning:

- **EX-9.** A STOP, whatever raised it, and a MAX_HOLD go on asking for all that is left of the position. The strict 2%
  limit and its CTR check bind the exits of KS-2, SS-2, KS-3 and SS-3. A proven KS-4 or SS-4 keeps the exemption it has.
  In all eight classes depth still limits what is actually filled.
- **EX-10.** Where splitting above 1% of ADV is due and unsupported, no execution is simulated, the obligation stays
  open, and the successor's record gives `ENGINE_UNREPRESENTABLE` as the reason. Where data is missing the reason is
  `CAP_UNPROVEN`, and the two are not mixed.
- **PRDV4 (the clarification).** What EX-9 says of STOP and MAX_HOLD also becomes a narrow exception in PRDV4, for a
  successor in paper simulation only. The book must still be verified, authority must still hold, every other risk rule
  still binds, and a proven KS-4 or SS-4 stays a case of its own.

In eight points the text of A2 says more than the two replies and what they answer. The first seven follow from accepted
text or from the approval itself, and the controller's instructions for this construction and its repairs also ask for
them. The eighth is this construction's own conclusion:

- limits (a) and (b) hold at decision and again at execution (companion 552 and 1004; EX-12);
- an attempt keeps the class of the obligation it serves until its outcome (EX-4, EX-17);
- the accepted order decides between several true reasons, so a reason that is new to a class may take only what would
  otherwise fall to the last one (companion 6.3 as the accepted ledger orders it; EX-10 as A1 left it);
- a gate does not explain a deadline that passed before its reference started, because a reason must be true of its miss
  (EX-10 as A1 left it);
- the gate hides no other cause: a cap that is proven to bind a missed deadline stays true of it, although no child is
  derived behind the gate (companion 663–664; 13.3). An open KS-4 or SS-4 hides none either: IR-5 exempts its own walk,
  while class and caps belong to each obligation (companion 595, 599 and 703);
- a record shows the gate results beside its reason, because one name then has two causes (VV-3 as A1 left it);
- a nonurgent child that is in flight when a reference starts meets the gate of that reference at its execution, because
  the approval lets no execution be simulated where splitting is due and unsupported;
- the exception in PRDV4 names all three items of §1.12 Mechanism 2, with §12.2 item 5 beside them. Left out, the item
  on an order larger than the depth at 5 bps and the cap of §12.2 would still cut the request that the human approved as
  a whole. It also says that an unknown CTR is no missing input of that request, because the request uses none;
  otherwise the rule that missing data means HOLD (INV-002, INV-006) could still be read to refuse it. Splitting by ADV
  stays undecided for these requests, as A1 left it (EX-10).

What this evidence does not prove:

- The digests authenticate the texts relayed to this construction, not the platform messages. The message ids and the
  times come from the controller, and nothing was checked against the platform. The first reply was relayed twice: as
  quoted above, and once without its full stop (24 bytes,
  `2f7490c8292780375c7681843a812df3939a7be9f8a85ebdee1d3b426b7a075d`). Which of the two matches the message byte for
  byte is not known; the meaning is the same.
- The human approved two methods and a narrow exception, not the text of this document or of PRDV4. Where a rule marked
  (A2) or the exception differs in meaning from what was approved, section 0.2 applies.
- Separate human decisions authorized this candidate's construction, its two repairs and its draft publication. They are
  operational authority for this change, not doctrine, and they approve no rule. Dot held the controller role by the
  human's operational assignment; this document claims no canonical activation of that role.

| Decision part | Rules |
|---|---|
| Class scope | EX-6, EX-8, EX-9, EX-12, PI-8 |
| Exception in PRDV4 | PRDV4 §1.12 Mechanism 2, §1.2 A.4 and §12.2 item 5; section 0.2, EX-6, EX-8, EX-9, PI-8 |
| No execution behind the gate | EX-10, EX-9, EX-12, EX-17, FC-3 |
| Recorded reason | EX-10, OB-2, PI-5 |

## 2. Terms

> **Status: ADOPTED** — binding from the adoption merge.

The decision records and the accepted doctrine use "t0" for two different instants. This document keeps them apart.

| Term | Meaning | Name elsewhere |
|---|---|---|
| B, t_open | Price and instant of the opening fill of the excursion | t0 in record T |
| ATR0 | The accepted DEC-7 ATR_4h reading bound to that opening | — |
| t_anchor, Q0 | Opening instant of the position schedule, and the verified absolute position there after every fill that precedes it | `ANCHOR_OPENED`, `ANCHOR_Q0` (companion 6.2); t0 in record R, HC-11c and HD-04 |
| t_full, C_full, Q_full | When full closure joins a schedule that a reduction opened: the opening instant of the first full-closure obligation, C there, and Q0 − C_full | tf, Cf, Qf in record R |
| t_ss2 | First proven SS-2 opening instant on the schedule | ts in record R |
| C(t), Rem(t), F(t) | Closed quantity (RD-6), verified remaining position (RD-7), participation consumption (PI-4) | Companion 6.2; HD-04 A6 |
| Excursion | The life of one position, from its opening fill to verified zero | — |
| Proven KS-n or SS-n | An independently proven lower bound of at least that level. It is not a proof of the exact state | Phase map section 12 |
| Reduction obligations | `KS2_REDUCE`, `SS2_REDUCE` | New here |
| Full-closure obligations | `KS3_CLOSE`, `SS3_CLOSE`, `KS4_FLATTEN`, `SS4_FLATTEN` | Companion 6.2 |
| Nonurgent | `KS2_REDUCE`, `SS2_REDUCE`, `KS3_CLOSE` and `SS3_CLOSE` | Companion 6.4 |
| Integrity class | `KS4_FLATTEN` and `SS4_FLATTEN`, proven under IR-2 | Companion 6.5 |
| v1 obligations (A2) | The accepted STOP and MAX_HOLD lifecycle. STOP is one class, whichever component of ST-8 raised it, the trailing one included | Companion 6.1 |
| Full closure already required | A triggered v1 obligation is outstanding, a full-closure obligation is open, or both. Each asks for the whole remaining position. A v1 obligation is still not a full-closure obligation and never joins the schedule | Record R; companion 6.1, 6.4 |
| P-A, P-B | The HD-04 caps on ADV over time and on real-time market volume | HD-04 A4 |
| Requested and realized quantity (A1) | What an attempt asks the fill model for, and what the fill model reports as filled. Only a realized fill changes C(t) and Rem(t) | — |
| Execution admission (A1) | The admission of an attempt's request to the fill model. It needs every gate that binds the attempt, the splitting gate included. Demand and request are not admission, and admission is not a fill: a refused admission leaves the demand and the obligation as they were and yields no fill, fee, cancellation or change of position | — |
| Strict request bound (A1) | The EX-8 limit on a requested quantity: strictly below 2% of independently proven depth within 5 bps of mid, scaled by α_CTR | PRDV4 §1.12 M2, §7.2; companion section 5 |
| Fill-model depth cap (A1) | The accepted fill model's limit on a realized fill: at most its fixed fraction of the visible side depth of the book it fills on | `visible_depth_linear_v1` in the accepted engine |
| Reference (A1) | The shared reference (t_anchor, Q0, ADV) or the full-closure reference (t_full, Q_full, ADV_full) of PI-2 | HD-04 A2, A4 |
| Parent quantity (A1) | The quantity of a reference: Q0 or Q_full. It is fixed when the reference opens and is never a child, request, fill, target or remainder | `ANCHOR_Q0` in HD-04 A4 |
| Frozen ADV (A1) | The ADV of a reference: one qualified, strictly positive reading under HD-04 A2, frozen when the reference opens | HD-04 A2 |
| Splitting gate (A1) | The EX-10 test of PRDV4 §1.27 on a reference: parent quantity > frozen ADV / 100 | PRDV4 §1.27 INTRADAY "> 1% ADV" |
| Conditional arithmetic (A1, A2) | A figure a rule computes only on the assumption that every other gate passes. It proves the arithmetic, not that execution may happen. A comparison of proven operands with fills that really happened assumes nothing of the kind and is not conditional (EX-10) | HD-04 section 6 |

Instants are integer nanoseconds; "8 h" and "300 s" are exact counts of them. Every quantity, width, price, share and
cap is an exact rational until a rule here truncates it. Rendering or storing a value never changes a comparison.

## 3. Protective stop

> **Status: APPROVED_METHODOLOGY** — record T; binding for a later construction from the adoption merge, not
> implemented.

### 3.1 Widths

**ST-1 — Opening inputs are fixed.** B, t_open and ATR0 are set once per excursion. Another fill, a partial close, a
change of risk state, a new day or a restart neither changes them nor restarts the time schedule.

**ST-2 — Initial width.** The stop starts at the nearer of two distances, as CL2-10 already requires:

    d_A = (3/2) · ATR0          ATR distance
    d_I = (3/200) · B           INTRADAY initial-stop distance, 1.5%
    W0  = min(d_A, d_I)         normal trailing width

**ST-3 — Time decay (DEC-9).** Only the ATR distance shrinks with time, by one fifth at each of two milestones:

    k(t) = min(2, floor((t − t_open) / 8 h))        t ≥ t_open
    d_D(t) = d_A · (4/5)^k(t)

The milestones are exactly t_open + 8 h and t_open + 16 h. There is no third one. d_I never shrinks.

**ST-4 — Favourable reference.** H(t) starts at B. For a LONG position it is the highest of B and every eligible mark so
far; for a SHORT position it is the lowest.

**ST-5 — Eligible marks.** A mark may move H only if it is authenticated and positive, is of the exact instrument, meets
the accepted freshness and visibility rules at the evaluation, and was observed within this excursion. A mark observed
before the opening never moves H, however late it becomes visible. H uses observed marks only: no price is interpolated
between them, read out of an OHLC bar or taken from an unauthenticated source. A mark that becomes visible late counts
from the next eligible evaluation and changes no earlier stop, decision or outcome.

**ST-6 — Risk-state factors.** A proven risk state narrows the trailing width:

| Proven lower bound | Factor on W0 |
|---|---|
| KS-1 or higher | m_KS = 3/4 |
| SS-1, but not SS-2 | m_SS = 17/20 |
| SS-2 or higher | m_SS = 1/2 |
| Not proven | 1, for the arithmetic only. It is no evidence of KS-0, SS-0 or health |

Each factor multiplies W0, never the other factor and never a width that is already tightened. Seeing the same state
again changes nothing. KS-2, KS-3, KS-4, SS-3 and SS-4 keep the factors in the table and get none of their own; the
closure, cancellation and halt duties of those levels bind separately.

**ST-7 — Width in force.** The tightest applicable width binds:

    W(t) = min(d_I, d_D(t), W0 · m_KS, W0 · m_SS)

### 3.2 Stop level and trigger

**ST-8 — Effective stop.** S_prev is the last valid effective stop of the same excursion. It starts at B − W0 for LONG
and at B + W0 for SHORT.

    LONG    S(t) = max(S_prev, B − d_I, B − d_D(t), H(t) − W(t))
    SHORT   S(t) = min(S_prev, B + d_I, B + d_D(t), H(t) + W(t))

The fixed initial stop and the ATR stop remain separately computed and recorded. Trailing adds to them and replaces
neither.

**ST-9 — One-way movement.** A LONG stop never falls and a SHORT stop never rises. An adverse price, a lower risk-state
bound, a missing later reading, a change in volatility, a smaller position, a new day or a restart cannot loosen it.
Repeating one input at one coordinate yields the same stop.

**ST-10 — Gaps in evidence.** A mark that is missing, stale, invalid, conflicting or unauthenticated neither moves H nor
proves that the stop was reached. An unknown risk state adds no tightening and removes none. A proven lower bound still
applies its factor when the exact state is unknown. A milestone or a newly proven state may tighten the stop from the
last valid H; that asserts no current mark, executable price or fill.

**ST-11 — State that cannot be rebuilt.** If the stop, an opening input or the identity of the excursion cannot be
reconstructed from sealed evidence, the successor's evidence fails closed. A caller's statement never seeds a
replacement.

**ST-12 — Trigger.** One evaluation works in this order: the admissible facts visible now, then H and the components,
then S, then the test. With a valid current mark, a LONG position triggers at mark ≤ S and a SHORT position at mark ≥ S.
Equality triggers. The trigger raises the accepted STOP obligation. It is not a fill, and neither a later price recovery
nor a lower risk-state bound withdraws it.

**ST-13 — v1 obligations stand.** MAX_HOLD falls due at t_open + 24 h whatever the stop does. The accepted identity,
order, retry and terminal rules of STOP and MAX_HOLD are unchanged.

**ST-14 — Boundary.** These rules yield stop levels and trigger conditions, nothing else. They add no order type and no
second engine; an exit follows section 7 and never assumes the stop price. They never delay, replace or discharge a
mandatory closure.

**ST-15 — End.** Only an independently verified zero position ends the excursion. A later opening fill starts a new
excursion with its own inputs, after fresh entry admission.

## 4. Partial reduction

> **Status: APPROVED_METHODOLOGY** — record R; binding for a later construction from the adoption merge, not
> implemented.

**RD-1 — Scope.** These rules reduce the one S1 INTRADAY position on KS-2 and SS-2. MICRO, SWING and several positions
at once are outside them. The SS-1 cut of 30% concerns allocation: by itself it closes no part of an open position,
although SS-1 does tighten the stop (ST-6).

**RD-2 — Opening and anchor.** A proven KS-2 opens `KS2_REDUCE` and a proven SS-2 opens `SS2_REDUCE` only while full
closure is not already required (section 2); otherwise FC-2 applies and nothing opens. The first reduction obligation
of an excursion thus opens while no v1 obligation is outstanding and no full-closure obligation is open. It opens the
position schedule and fixes t_anchor and Q0, with Q0 > 0. The schedule binds its own identity, the excursion, the
instrument, the trigger proof and the position proof. No later trigger, fill, recovery, replay or restart changes
t_anchor or Q0.

**RD-3 — KS-2 target.** The cumulative target is Q0 / 2, so at most half of Q0 should remain. It applies in full from
the proven opening instant and has no completion deadline. It creates immediate demand, not an immediate execution:
position, authority, participation, impact and depth still bound every child.

**RD-4 — SS-2 target.** The cumulative target rises in a straight line to Q0 / 2 over 30 minutes of injected time:

    D_ss2 = t_ss2 + 1800 s
    TARGET_ss2(t) = (Q0 / 2) · min(1, max(0, (t − t_ss2) / 1800 s))

From D_ss2 on, the whole Q0 / 2 stays demanded, within every cap. The human chose the half and the 30 minutes as new
methodology. PRDV4 does not state them, and they are not claimed to be calibrated or optimal.

**RD-5 — Repeats.** Another trigger of a kind that the schedule already holds adds no obligation, target or deadline.

**RD-6 — Closed quantity.** C(t) adds up every verified close-only fill on the excursion since t_anchor, each exactly
once, v1 fills included. A request, a quantity in flight, a rejected child and a cancelled remainder add nothing.

**RD-7 — Position identity.** Rem(t) = Q0 − C(t) must equal the independently verified absolute position. If fills
contradict each other, are missing or are counted twice, the state is `POSITION_UNPROVEN` and no child is derived. A new
anchor never repairs an inconsistent history.

**RD-8 — Reduction demand.** The obligations share one demand, set by the larger target and never by the sum:

    TARGET_R(t) = max of the cumulative targets of the recorded reduction obligations
    DEMAND_R(t) = max(0, TARGET_R(t) − C(t))

An obligation that does not apply adds no target. Reduction alone never asks for more than Q0 / 2 in total; v1 and
full-closure obligations may ask for more.

## 5. Reduction and full closure on one schedule

> **Status: APPROVED_METHODOLOGY** — record R; binding for a later construction from the adoption merge, not
> implemented.

**FC-1 — One schedule.** However many obligations are open, a position has a single protective schedule, run by the one
engine, with at most one close-only attempt in flight.

**FC-2 — Full closure first.** A KS-2 or SS-2 proven while full closure is already required (section 2) opens no
reduction obligation. This holds alike under an outstanding v1 STOP, an outstanding v1 MAX_HOLD and an open full-closure
obligation. The trigger is recorded as covered, with its kind, its proof, the coordinate at which that proof became
causally available and each obligation that already required full closure there. A covered trigger fixes no t_anchor,
Q0 or t_ss2 and adds no target, demand or deadline, so it can never miss one. It keeps its proof for the verifier, and
its level keeps every effect that needs no reduction obligation, such as the stop factor of ST-6. Once required, full
closure stays required until verified zero ends the excursion, because a v1 obligation is re-attempted until the
position is closed and a full-closure obligation stays open until `DISCHARGED` (companion 6.4 and 6.7); a covered
trigger therefore never opens a reduction later. At one coordinate v1 and full-closure triggers are processed before
reduction triggers (CO-4), so a reduction trigger proven together with a stronger one is covered by it. A schedule that
full closure opened keeps the accepted anchor and HC-11c unchanged. While only a v1 obligation is outstanding there is
no schedule: the covered record then belongs to the successor (VV-1) and changes no v1 byte, record or digest (VV-2).
How the successor holds it is a construction obligation.

**FC-3 — Full closure second.** When the first full-closure obligation joins a schedule that a reduction opened, the
reduction obligation stays on record and the schedule binds t_full, C_full and Q_full once. Q_full must match the
position the verifier derives at t_full. The schedule, its anchor and its participation budget stay the same; it has
only gained a second starting point. Nothing that joins later moves it. (A2) From t_full on, the splitting gate of this
reference binds the schedule, a nonurgent child that is still in flight included (EX-10).

**FC-4 — Deadlines.** `KS3_CLOSE` is due 30 minutes after its own opening instant and INTRADAY `SS3_CLOSE` 15 minutes
after its own. D_full(t) is the earlier of the deadlines among these obligations that are open, and it never moves later
while they are open. D_ss2 is the deadline of a half target. It never enters D_full.

**FC-5 — Full-closure target on a schedule that a reduction opened.** It closes the rest of the position, starting from
what was already closed:

    TARGET_F(t) = C_full + Q_full · min(1, max(0, (t − t_full) / (D_full(t) − t_full)))    if D_full(t) > t_full
    TARGET_F(t) = Q0                                                                        if D_full(t) ≤ t_full

**FC-6 — Combined nonurgent demand.** Over the targets that apply:

    TARGET(t) = max(TARGET_R(t), TARGET_F(t))
    DEMAND(t) = max(0, TARGET(t) − C(t))

**FC-7 — No step back.** A joining obligation never lowers an established target, cancels an earlier obligation or
postpones a mandatory full-closure deadline.

**FC-8 — v1 and integrity class.** v1 STOP and MAX_HOLD keep their accepted precedence and stay off the schedule. A v1
obligation that follows a reduction leaves that reduction on record with its anchor, target and any deadline, binds no
full-closure reference (only a full-closure obligation binds FC-3) and is never subject to v2 caps. While it is
outstanding its attempts occupy the one in-flight place and no v2 child is derived; its fills count in C(t), not in
F(t). A proven `KS4_FLATTEN` or `SS4_FLATTEN` demands Rem(t) and keeps IR-1 to IR-6 with their exemptions. (A1) Its
attempts still need execution admission, the splitting gate of EX-10 included.

## 6. Participation and impact

> **Status: APPROVED_METHODOLOGY** — record R, read with the HD-04 and HC-11 records; binding for a later construction
> from the adoption merge, not implemented. No source is qualified by it.

**PI-1 — Extension.** HD-04, HC-11f and PE-1 now also cover `KS2_REDUCE` and `SS2_REDUCE`. Their evidence rules come
with them unchanged: the exact instrument, one quantity unit, authenticated conversion, qualified sources, the frozen
30-day ADV and complete point-in-time market volume.

**PI-2 — References.** Every schedule has the shared reference. When full closure joins a schedule that a reduction
opened, the full-closure reference applies as well:

| | Shared reference | Full-closure reference |
|---|---|---|
| Starts at | t_anchor | t_full |
| Parent quantity | Q0 | Q_full |
| ADV | Read by HD-04 A2 for t_anchor and frozen there | Read separately by the same method for t_full and frozen there (ADV_full) |
| Market volume | Complete over [t_anchor, t) | Complete over [t_full, t) |
| Splitting gate applies if (A1) | Q0 > ADV / 100 | Q_full > ADV_full / 100 |
| P-B applies if | Q0 > ADV / 20 | Q_full > ADV_full / 20 |
| P-B cap | r(t) · V_market over that interval | r(t) · V_market over that interval |
| P-A applies if | A `KS3_CLOSE` obligation that requires it is open | The same |
| P-A cap | r(t) · ADV · (t − t_anchor) / 86,400 s | r(t) · ADV_full · (t − t_full) / 86,400 s |

**PI-3 — Applicability.** The 1/20 test is strict, so equality leaves P-B out. It uses the parent quantity of its
reference and never a child, a partial target or what is left. KS-2 or SS-2 alone never brings in P-A. (A1) The 1/100
splitting test of EX-10 uses the same operands under the same rules; it is a separate test and answers nothing for P-B,
nor P-B for it. It also binds the proven integrity class, which P-B never binds (IR-5).

**PI-4 — One consumption.** F(t) adds up every uniquely attributed, verified v2 child fill since t_anchor, whatever
obligation it served, integrity-class children included. v1 fills count in C(t) but not in F(t).

**PI-5 — Remaining allowance.** For each applicable cap j, R_j(t) = max(0, A_j(t) − F(t)), and the smallest R_j binds.

- The caps of both references bind together against the same F(t). Reductions filled before full closure joined still
  count. Nothing resets F(t), credits it back or gives an obligation its own budget.
- Two references that coincide are one cap, not two budgets.
- If a cap that applies, or a test of whether it applies, is unproven, no nonurgent child is derived.
- A cap proven not to apply is left out. No reading is invented in its place.
- (A1, A2) A positive smallest R_j(t) permits nothing by itself. Every other gate must also pass, the splitting gate of
  EX-10 included; while that gate blocks, R_j(t) is conditional arithmetic as a permission, and no child is derived from
  it. What a proven cap leaves at a missed deadline, measured against the fills that happened, is a fact whether the
  gate blocks or not. EX-10 says when it is a cause of the miss.

**PI-6 — Rate.** r(t) is 1/50 for a proven applicable liquidity state other than CRISIS, and 1/100 for CRISIS or an
unknown state.

**PI-7 — Impact.** For each verified nonzero nonurgent child fill, m = |fill VWAP − decision mid| / decision mid. The
mid must be positive, exact and authenticated for the child's decision, and the VWAP independently rebuilt. m > 1/100
blocks further nonurgent children over [t_fill, t_fill + 300 s); m = 1/100 does not. If the required evidence is
missing, derivation stays blocked, and no expiry is inferred.

**PI-8 — Other caps and exemptions.** Every other applicable hard cap keeps binding on its own. The accepted exemptions
of v1 exits and of the proven integrity class (IR-5) stay exactly as they are. They reach neither an unproven integrity
trigger nor an ordinary nonurgent exit. (A1) The one addition is EX-9: the request of a proven integrity-class attempt
is not cut by the strict request bound or its CTR reading. It reaches the class IR-5 reaches and nothing further, and
the fill-model depth cap still binds the fill. Neither IR-5 nor EX-9 exempts any class from the splitting gate of EX-10.
(A2) That the same two limits do not gate a STOP or MAX_HOLD request (EX-9) extends neither IR-5 nor A1's exemption.
Those attempts keep the request that accepted v1 semantics give them, and the scoped exception of PRDV4 §1.12 Mechanism
2 is what allows it.

## 7. Protective exit

> **Status: APPROVED_METHODOLOGY** — record E; binding for a later construction from the adoption merge, not
> implemented.

### 7.1 What an exit is

**EX-1 — Method.** Every newly built S1 protective exit is a simulated close-only taker instruction. The one accepted
economics engine runs it through the taker fill model it already has. This covers eight classes: STOP, MAX_HOLD,
`KS2_REDUCE`, `SS2_REDUCE`, `KS3_CLOSE`, `SS3_CLOSE` and, when proven, `KS4_FLATTEN` and `SS4_FLATTEN`. There is no
second engine and no order routing.

**EX-2 — Simulation only.** This is how the offline path reads PRDV4's market exits. It says nothing about what a venue
supports: no native order type, time in force, reduce-only flag, cancel acknowledgment or matching guarantee. Each needs
its own production qualification. Falling back to a maker or resting limit order is not authorized.

**EX-3 — Direction.** A LONG position closes by SELL and a SHORT position by BUY. An instruction makes the absolute
position smaller or zero. It never opens, enlarges, reverses or crosses zero.

**EX-4 — Content.** An instruction says which obligation it serves and in which excursion, the side and quantity it asks
for, the verified position it starts from, the coordinate it was decided at, and the authority that covers it.

**EX-5 — Four separate facts.** The obligation, the attempt, the verified outcome and the exposure that remains are
recorded separately, append-only and individually attributable. An obligation is not a request, a request is not an
execution, and an execution is not a discharge. An attempt that is blocked, rejected, cancelled, partly filled or still
pending leaves its obligation in place.

### 7.2 Quantity

**EX-6 — Requested quantity.**

| Class | Request |
|---|---|
| STOP, MAX_HOLD (A2) | The whole remaining position, with the accepted v1 semantics and precedence; no historical attempt, fill or digest is reread. Neither the strict request bound nor its CTR reading cuts or refuses it (EX-9, under the scoped exception of PRDV4 §1.12 Mechanism 2) |
| Nonurgent v2 child (A2) | The smallest of DEMAND(t), Rem(t), every applicable R_j(t) and every applicable authenticated order-size or depth bound. The strict request bound with its CTR reading is always one of these (EX-9) |
| Proven integrity class (A1) | The whole Rem(t), on the grid of EX-7, at every attempt EX-16 admits. Neither the strict request bound nor its CTR reading cuts it (EX-9). Whether it executes at all is its execution admission, which needs the splitting gate of EX-10 with every other gate. What fills is bounded by the authenticated book (IR-4), the spread limit, the fill model's depth cap and every other constraint EX-9 keeps |

(A1) **Requested and realized quantity of the integrity class.** When the authenticated side depth is thin against
Rem(t), the fill model fills at most its depth cap of that side and records the rest of the request as cancelled (EX-14,
EX-15). The outcome is then PARTIALLY_FILLED; the request was not wrong. Only the verified fill enters C(t) and F(t)
(PI-4). The obligation stays open with the new Rem(t), and the next attempt EX-16 admits asks again for the whole of it.
No request is cut down to what a book can take or asks for more than Rem(t), no fill is recorded beyond what the model
reports, and only a verified zero discharges the obligation (OB-3).

(A1) **Admission of the integrity class.** A request is not its admission. Where the splitting gate of EX-10 applies to
a reference of the schedule and no compliant splitting construction is proven, or where whether it applies is
unproven, no attempt of the obligation is admitted to the fill model from that reference's start. The demand and the
request stay the whole Rem(t); nothing is filled, charged, cancelled in the model or discharged; Rem(t) and the
obligation stay as they were; and a deadline that passes is recorded as missed, as OB-2 says. Neither the size of the
request nor the fill model's depth cap on a fill that would follow answers the gate.

**EX-7 — Grid.** A request is truncated toward zero on the accepted quantity grid and never rounded up. A strict bound
must still hold strictly after truncation. If the result is not positive or cannot be represented, there is no child. A
remainder below the grid stays on record as unsatisfied (OB-7).

**EX-8 — Strict size bound.** The accepted size limit of PRDV4 §7.2, below 2% of the visible depth within 5 bps of mid,
is strict: where it applies, the requested quantity, not just the filled one, must lie below it, with the authenticated
CTR adjustment of companion section 5 wherever that applies. Equality fails. An applicable depth or CTR reading that is
unproven refuses the derivation, and top-of-book quantity never stands in for depth within 5 bps. The fill model's own
depth cap is a different limit and does not prove this one. (A1) "Where it applies" is settled by EX-9: the bound never
applies to the request of a proven integrity-class attempt, and A1 takes no other class out of it. (A2) For the other
classes EX-9 settles it as well: the bound applies to every nonurgent child and to no STOP or MAX_HOLD attempt, whose
request PRDV4 §1.12 Mechanism 2 excepts.

**EX-9 — Where each depth limit applies (A1, A2).** Four depth limits bear on a protective exit. They differ in what
they limit, and the class of the obligation that an attempt serves (EX-4) decides which of them bind it:

| Limit | Limits | STOP, MAX_HOLD (A2) | Nonurgent: `KS2_REDUCE`, `SS2_REDUCE`, `KS3_CLOSE`, `SS3_CLOSE` (A2) | Proven integrity class: `KS4_FLATTEN`, `SS4_FLATTEN` |
|---|---|---|---|---|
| (a) Strict request bound (EX-8) | The requested quantity | Does not apply | Binds at decision and again at execution | Does not apply |
| (b) CTR reading of (a) (companion section 5) | The same, through α_CTR | Does not apply, so a missing or failing CTR reading does not refuse the request | Binds with (a), at both instants; a missing or failing reading refuses | Does not apply, so a missing or failing CTR reading does not refuse the request |
| (c) Fill-model depth cap (EX-13) | The realized fill, on the book it executes against | Binds | Binds | Binds |
| (d) Schedule v5 depth cap (`historical_execution_economics.py:211–217`) | An exposure-increasing fill | Never reaches a close-only fill | Never reaches a close-only fill | Never reaches a close-only fill |

- **The integrity class.** A1 reads PRDV4 as the human decided (section 1.1): for a proven `KS4_FLATTEN` or
  `SS4_FLATTEN` the immediate flatten of §1.19 KS-4 and §1.29 SS-4, where urgency overrides impact, governs how much is
  requested, so the request is the whole Rem(t) of EX-6, and the size limit of §1.12 Mechanism 2 and §7.2 does not cut
  it. A1 changed no text of PRDV4. (A2) The exception that A2 adds there neither grounds nor widens this class. Nothing
  else is lifted: DEC-1 authority (EX-18), the IR-2, IR-3 and IR-4 evidence (EX-19), the independently authenticated
  book, the spread limit and positive visible depth of the fill model, limit (c), the grid, close-only direction (EX-3),
  one attempt in flight (EX-16), the splitting gate of EX-10 on execution admission, the timing of EX-11 and the fill
  arithmetic of EX-13 all bind as before. Limit (c) bounds a fill that admission has allowed; it neither tests nor
  answers the splitting gate. A threatened or unproven book still gives no fill, and an unproven position still gives
  `POSITION_UNPROVEN`.
- **What proves the exemption.** The exemption belongs to the proven obligation, not to its name: it holds only while
  IR-2 proves the KS-4 or SS-4 trigger. A trigger that is reported, suspected or unproven brings no exemption and leaves
  the attempt where its proven class puts it. The exemption reaches neither a nonurgent child nor a v1 STOP or MAX_HOLD
  attempt. (A2) The latter stands outside (a) and (b) on its own ground, given next, and needs no integrity proof.
- **STOP and MAX_HOLD (A2).** The accepted v1 attempt is the whole remaining position (companion 676). The accepted
  engine sends it whole to the fill model, and limit (d), its test on a requested quantity, never reaches it
  (`historical_execution_economics.py:159–164` and 211–217). As the human decided (section 1.2), a successor keeps that
  request and adds neither (a) nor (b), for a STOP that the trailing component raised as for any other. PRDV4 limits
  every order by depth before it is sent (§1.12 Mechanism 2, §12.2 item 5) and passes none while CTR is unknown (§1.2
  A.4). Alone, that text would refuse this request before any fill, and no cap on a fill could answer it. What lets the
  request through is therefore the scoped exception that A2 adds to PRDV4 in those places, not a reading of this
  document. Under it the request uses no CTR reading, so an unknown CTR is no missing input either, and INV-002 and
  INV-006 stay whole. The exception covers this request alone, and an entry stays under §7.2 as written.
- **What still binds a STOP or MAX_HOLD (A2).** Nothing else is lifted: the authenticated book, the spread limit and
  positive visible depth of the fill model, limit (c), the grid, close-only direction (EX-3), the timing of EX-11, DEC-1
  authority for a governed attempt (EX-18) and one attempt in flight with the v1 retry (EX-16) bind as before. On a thin
  book the attempt therefore fills in part, the model cancels the rest of that request, and the obligation stays open
  for the next attempt. Successor rules never reach back to v1 artifacts.
- **Nonurgent kinds (A2).** Limits (a) and (b) gate every child, whichever of the four kinds it serves, and each time on
  evidence of that instant: independently proven depth within 5 bps of mid and a CTR reading from a qualified source,
  evaluated as companion 554–560 says. At decision they are read for the decision book and its instant and bound the
  size of the child (EX-6, EX-7). At execution the request, as it was sent, is tested again for the execution book and
  its instant. Only PASS admits, and a request equal to its bound is no PASS. FAIL refuses, and so does BLOCKED, which
  is also what a missing, incomplete or unqualified reading gives. A PASS at decision is no evidence for execution. A
  request refused at execution gets its typed refusal and is not resized (EX-12); nothing is filled or charged, and the
  demand and the obligation remain. From which coordinate a new child may follow is left to the construction within
  EX-16, and neither a busy loop nor an invented instant or waiting time may answer it.
- **One class per attempt (A2).** An attempt keeps the class of the obligation it serves until its outcome is known. An
  open KS-3 puts neither limit on a STOP attempt. A STOP or a proven KS-4 that arrives while a nonurgent child is in
  flight does not free that child, which meets (a) and (b) at its own execution; it governs the attempt that comes next
  (EX-17). Nor does it free the missed deadline of the obligation which that child serves (EX-10). If the arrival starts
  a reference, the child also meets the splitting gate of that reference there (EX-10).
- **Left to the construction (A2).** Which component proves depth within 5 bps and CTR, to which consumer and at which
  coordinate (CO-6, OD-4). If that cannot be done without changing an accepted v1 or integrity-class rule, work stops
  before construction.

**EX-10 — INTRADAY splitting (A1, A2).** PRDV4 §1.27 requires splitting above 1% of ADV, and §1.25 attaches its
parent-child mechanics. §1.14 and §7.8 set participation duties above 5% of ADV, which HD-04 answers. These are two
tests on the same operands:

| Test | Applies if | At equality | Binds | Answered by |
|---|---|---|---|---|
| Splitting gate | parent quantity > frozen ADV / 100 | Does not apply | (A2) The derivation and the execution admission of a nonurgent v2 child, and the execution admission of a proven integrity-class attempt | No method: no split grid, child count, child size, jitter, inter-child delay, iceberg or schedule is authorized |
| P-B | parent quantity > frozen ADV / 20 | Does not apply | Nonurgent v2 children only; IR-5 exempts the integrity class | HD-04 A4 and PI-2 |

- **Operands.** Each reference of PI-2 is tested once, on its own pair: Q0 with the ADV frozen at t_anchor, and Q_full
  with ADV_full frozen at t_full, both in the one native quantity unit of HD-04, in which ADV is expressed, and compared
  as exact rationals with no rounding. No other quantity enters the test: not a child, a request, a fill, a partial
  target, DEMAND(t), C(t), Rem(t), the remainder of a child, or a quantity re-read at a later instant. The references
  are those that PI-2 and FC-3 open, on a schedule that a proven integrity-class obligation opened or joined as on any
  other. For the gate a reference's ADV is read by the method of HD-04 A2 and frozen when the reference opens; reading
  it brings no participation cap to a class that IR-5 exempts.
- **Fixed for the reference.** The answer is decided when the reference opens and lasts as long as the reference. No
  later child, fill, shrinking remainder, met target, retry or new derivation tests it again, and no reference is opened
  or re-anchored to obtain a different answer.
- **Unproven.** If the parent quantity, its unit or the frozen ADV of a reference is unproven, whether the gate applies
  is unproven: from that reference's start no nonurgent child is derived and no proven integrity-class attempt is
  admitted to the fill model. (A2) Nor is a nonurgent child that was sent before that start. An ADV reading that is
  missing, not strictly positive, not qualified under HD-04 A2 or not frozen at the reference's own start is unproven,
  and no later reading repairs it.
- **Blocked.** Where the gate applies and no complete compliant splitting construction is proven (the split, the child
  count and sizes, the inter-child mechanics of §1.25 and the authority for them), no nonurgent child is derived on the
  schedule from that reference's start, and no attempt of a proven integrity-class obligation on it is admitted to the
  fill model. (A2) Nor is a nonurgent child that was sent before that start. A gate that applies to the shared reference
  blocks the whole schedule from t_anchor, because PI-2 adds the full-closure reference to the shared one and never
  replaces it; a full-closure reference whose gate does not apply lifts nothing. The gate changes neither F(t) nor any
  cap, and consumption stays one and shared (PI-4, PI-5). The construction preflight reports the missing method or
  authority to the controller.
- **A child in flight when a reference starts (A2).** A full-closure reference can start while a nonurgent child sent
  before it is still in flight (FC-3). Such a child serves `KS2_REDUCE` or `SS2_REDUCE`; one that serves full closure is
  sent only after its references have started. From that start the new gate binds the child's execution admission as
  well. At the coordinate where it would execute, the child is admitted only if the gate of every reference that has
  started by then is proven not to apply, or is answered by a proven compliant construction that covers the child.
  Otherwise it gets a typed refusal there: nothing is filled or charged, the request is neither cut nor replaced by one
  that would pass, and the demand and the obligation stay.
- **What that start leaves alone (A2).** Until the coordinate where it would execute, the child stays pending in the one
  in-flight place: the start of a reference by itself rejects and cancels nothing. A fill that precedes the start in
  proven causal order stands and counts in C(t) and F(t). At one timestamp the proven order decides (CO-4, CO-6), and an
  order that cannot be proven admits nothing (CO-5).
- **What the child is asked (A2).** Only the answer of each reference, fixed at its start on its parent quantity and
  frozen ADV, never the size of the child, Rem(t) or a later reading. This is the 1/100 test alone: whether P-A or P-B
  applies, and what it leaves, is asked where a child is derived, as before.
- **Integrity class.** The gate binds execution, not demand. A proven integrity-class obligation keeps the request of
  EX-6 and EX-9: the whole Rem(t), never cut by the strict request bound or its CTR reading, and never cut to a child
  size or to what a book can take in order to pass the gate. The gate decides whether that request is admitted to the
  fill model. IR-5 exempts the class from pacing, participation and the impact pause and names no exemption from
  splitting; none follows from the urgency of §1.19 KS-4 and §1.29 SS-4, from the participation exemption, from the
  size of the request or of Rem(t), or from the fill model's depth cap on what a fill would realize. Companion 7.2, row
  §1.29 SS-4, is non-normative and grants none. How a compliant construction would execute the whole demand in
  compliant children is part of OD-5 and is not chosen here. v1 STOP and MAX_HOLD keep their accepted semantics as
  separately authorized, and A1 decides nothing about splitting for them. (A2) Neither does A2: that EX-9 keeps limits
  (a) and (b) off their request is no answer to the splitting duty.
- **Consequence.** Because a qualified ADV is strictly positive (HD-04 A2), ADV / 100 < ADV / 20, so every parent
  quantity that brings in P-B also brings in the gate. Until a compliant construction is proven, P-B therefore never
  binds a child that may be derived: an allowance under P-B is necessary, never sufficient, and a figure computed from
  it is conditional arithmetic, not a positive execution. A parent quantity in (ADV / 100, ADV / 20] meets the gate
  without P-B and is blocked all the same, for a nonurgent child and an integrity-class attempt alike. At or below ADV /
  100 neither test applies, and the other rules decide. (A2) This says what may be sent, not what caused a miss: a cap
  that binds a missed deadline is a cause of it behind the gate as well.
- **Record (A1, A2).** A deadline missed while the gate blocks, a full-closure deadline and the immediate deadline of
  the integrity class included, is recorded as OB-2 says, each against its own target, and the obligation stays open.
  The reason is one of companion 6.3, true of the case and proven; none is added. Which one the gate supplies, and which
  other causes stay beside it, is stated below. If no reason is proven true, the construction stops and reports it.

(A2) **Reason of a miss behind the gate.** Three things are kept apart: whether a test or a cap applies, whether it is
proven to be a cause of the miss, and which cause the record names. For every reference that started at or before the
deadline, a successor takes from the gate:

| Gate of that reference | Reason it supplies |
|---|---|
| Proven to apply, and no compliant splitting construction is proven | `ENGINE_UNREPRESENTABLE` |
| Unproven, because the parent quantity, its unit or the frozen ADV is unproven | `CAP_UNPROVEN` |
| Proven not to apply, or answered by a proven compliant splitting construction | None |

- **Order.** Of several true reasons the accepted order picks one (`governed_paper_protective_ledger.py:550–558`):
  `POSITION_UNPROVEN`, `V1_PRECEDENCE`, `CAP_UNPROVEN` for a nonurgent obligation, `INTEGRITY_UNPROVEN`,
  `AUTHORITY_UNPROVEN`, `BOOK_UNAVAILABLE`, `ENGINE_UNREPRESENTABLE`. None of these moves. The accepted build never
  gives an integrity-class obligation `CAP_UNPROVEN`; in a successor that reason stands, for this class, directly before
  `ENGINE_UNREPRESENTABLE`, so it can only take a case that would otherwise fall to that last one. When the gate of one
  reference is proven to apply and that of the other is unproven, `CAP_UNPROVEN` therefore goes first.
- **What `CAP_UNPROVEN` covers.** For a nonurgent obligation, the unproven gate and, as before, every applicable cap
  that is unproven (companion 664). Limit (a) of EX-9 is such a cap when depth or CTR is unproven, and it counts whether
  or not the gate blocks too. For the integrity class, the unproven gate alone: the word brings that class no
  participation cap (IR-5) and neither limit (a) nor limit (b).
- **What `ENGINE_UNREPRESENTABLE` covers.** In the accepted build it says that no fill at the deadline instant can be
  represented, and there it keeps exactly that meaning. In a successor it also says that an exit needs splitting and no
  compliant construction for it is proven. The successor states this under its own version (VV-1). Because one name then
  has two causes, each record binds the gate result of every such reference: its operands, the outcome of the test, and
  whether a compliant construction was proven.
- **Every proven cause stays.** A cause is true of a miss when its own facts are proven to hold at the deadline,
  whatever else stood in the way. The gate takes no other cause away, and no other cause takes away the gate's. The
  successor's record keeps each of them with its evidence and names one as the reason.
- **When a cap binds.** At a missed deadline of a nonurgent obligation, every cap that EX-6 sets on a nonurgent child, a
  participation cap of PI-2 or a size bound such as limit (a) of EX-9, is asked three things: whether it is proven to
  apply there, whether all its operands are proven, and whether the most it allows there is less than what was still
  owed. The most is R_j(t) over the verified fills up to the deadline, or for a size bound the largest request that
  passes it. What was still owed is Q0 / 2 − C(D_ss2) for D_ss2 and Rem(t) for a full-closure deadline. If all three
  hold, the cap binds and `CAP_BINDING` is true of the miss. The test compares proven figures with fills that happened.
  It assumes no child and no fill, so it is not conditional arithmetic, and it holds whether or not the gate blocks.
- **When it does not.** A cap that is proven not to apply, or that allows enough, is no cause. An unproven operand gives
  `CAP_UNPROVEN` and is never read as zero; an allowance proven to be zero does bind. The 1/20 test decides whether P-B
  applies and answers nothing for the gate.
- **While a KS-4 or SS-4 is open.** The class of the obligation whose deadline was missed decides which causes are asked
  about, not whether a KS-4 or SS-4 is open beside it. A proven KS-4 or SS-4 is exempt for itself: for the whole Rem(t)
  it demands, for its attempts, and for its own missed deadline, of which no participation cap, impact pause, limit (a)
  or limit (b) is ever a cause (IR-5, EX-9). It hands this exemption to no other obligation. A nonurgent one that is
  open beside it keeps its class and its caps (companion 595 and 599), just as a child sent for it does (EX-9). Its own
  missed deadline is therefore tested for the same causes as on a schedule without a KS-4 or SS-4, `CAP_UNPROVEN`,
  `CAP_BINDING` and `IMPACT_PAUSE` included, over all the fills that happened (RD-6, PI-4). A cap that binds that miss
  still limits no attempt for the KS-4 or SS-4.
- **What the open KS-4 or SS-4 does not settle.** Beside it no further nonurgent child is derived (HD-04 record 462).
  Like the block of the gate, that says what may be sent, not what a cap left at the deadline. Nor is the open
  obligation evidence for a cap: the three questions decide, and they are asked as of the deadline. Its join by itself
  adds no cause; a reference that it starts can, through its gate and caps, from that start on and like any other (FC-3,
  PI-2). A join after the deadline changes nothing about the miss, even if it comes before the miss is tested. Where the
  order between the start of a reference and the deadline cannot be proven, none is picked (CO-5): that reference gives
  the miss no cause, and every cause that does not depend on it stays.
- **Which cause is named.** The order above chooses among its seven reasons and strikes no other cause from the record.
  `CAP_BINDING` and `IMPACT_PAUSE`, which the accepted build never records, have no place in it yet. Where they enter is
  left to the construction, as HC-11 record 371 already leaves the second, and they move none of the seven. One thing is
  settled: where no gate supplies `ENGINE_UNREPRESENTABLE`, that reason is only what is left when nothing else is
  proven, so a cap that binds is named before it (companion 664; 13.3). Whether a cap that binds or a gate that is
  proven to apply is named first stays open.
- **What a reason does not do.** It explains a miss and changes nothing: it admits no attempt, makes no fill, fee or
  cancellation, discharges no obligation and lowers no demand. A deadline that is met has no reason, whatever the gate
  or a cap says.

### 7.3 Time, books and fills

**EX-11 — Timing.** A trigger creates demand at the coordinate where its proof became known, never a fill. An attempt
can execute no earlier than its own instant plus the admitted latency. Under the accepted standing-attempt model the
book must be observed after the attempt instant and become visible no earlier than that earliest execution instant,
inside the evaluation window. A trigger price, a stop price, an old book or an invented later one never fills an
attempt. No monitoring cadence or timing parameter is added.

**EX-12 — Two books.** A nonurgent child binds the book it was decided on, with that book's positive authenticated mid.
The book it executes on is qualified separately and may be a different one. All accepted constraints apply: on venue,
instrument and source, on the book and its spread and depth, and on latency. Passing at decision time proves nothing
about execution time; where doctrine asks for a constraint at both, it is proven at both. A sent request is never
resized, resealed or reinterpreted to hide a failure at execution; the failure gets its typed refusal or fill-model
outcome. (A2) The strict request bound and its CTR reading are asked for at both (EX-9). The splitting gate is asked for
at execution too, because a reference can start after the child was sent, and its gate then binds the child there
(EX-10).

**EX-13 — Fill model.** The accepted exact taker arithmetic is used as it is: a positive, uncrossed book; the spread
limit; the visible quantity of the side that is hit and the depth cap on it; grid quantization; the slippage floor;
impact from spread and participation; the taker fee; and the transition check. Its price is not the stop price and is
not evidence of a venue fill. It is rebuilt independently from the authenticated book and the admitted policy. No fee,
latency, spread, slippage or impact value is newly calibrated.

**EX-14 — Outcomes.**

| Outcome | Meaning |
|---|---|
| FILLED | The verified fill equals the request |
| PARTIALLY_FILLED | A positive part is filled; the model records the rest of the request as cancelled |
| REJECTED | No admitted fill, hence no fee and no change of position |
| UNFILLED | Nothing executed under the evaluation's evidence |
| PENDING | The evaluation ended with the attempt unresolved. It proves no rejection, cancellation or fill |

Only verified, attributed fills enter C(t) and, for v2 children, F(t). A cancelled remainder protects nothing. The
resulting position is rebuilt independently.

**EX-15 — Remainder of a partial fill.** In this simulation one attempt gets one eligible book, and whatever it leaves
unfilled is cancelled at once, while the obligation lives on. The human approved this as a limited reading for the
simulator. It is no claim of native IOC support and does not implement the timeout and cancel/replace rules of PRDV4
§7.7, which a later venue contract must reconcile. It adds no resting-order or partial-order timer, and no cancel
acknowledgment is invented to free the in-flight slot.

### 7.4 Attempts and authority

**EX-16 — One attempt, accepted retries.** At most one close-only attempt per position is in flight. v1 keeps its own
retry rule. For v2, the accepted 30-second wait applies after a missing admissible book or a proven exchange outage. It
is not a minimum gap between children. After a partial fill, new demand or new authority, the accepted rules for that
case decide. After an authority refusal, an attempt resumes only at a coordinate where protective authority is
independently established. An earlier request is by itself no reason to retry. A pending attempt stays pending until an
outcome with a proven cause resolves it. No busy loop, scheduler or invented instant is introduced.

**EX-17 — A stronger obligation arrives in flight.** It starts no second attempt. The attempt in flight keeps its
identity, its real outcome and its fills, and is not presumed cancelled where no accepted cancellation exists. Once it
resolves, the strongest remaining obligation acts at the next supported coordinate, in the order of CO-4. At an
integrity halt the duties to refuse exposure, cancel orders and disable engines all stand; one that cannot be
represented or proven is recorded as such and fails closed. An offline record never proves that a venue cancelled
anything. No later trigger resets an anchor, F(t) or a missed deadline. (A2) An arrival that starts a reference brings
its splitting gate to the execution admission of a nonurgent child in flight (EX-10). A refusal there is the child's
real outcome; the arrival itself neither cancels nor replaces the child. The obligation that the child serves keeps its
class as well, and no arrival takes a cause out of its missed deadline (EX-10).

**EX-18 — Authority.** Every newly built governed protective attempt, and every fill of one, needs DEC-1 authority
independently verified for its instant, under the accepted half-open windows and forward-effective revocation. An entry
ceiling, a cycle permission or an entry refusal is no substitute, and entry admission stays a separate question.
Authority that is missing, expired, revoked or contradictory refuses the action and leaves the obligation open.

**EX-19 — Integrity evidence.** An integrity-class action also needs the IR-2, IR-3 and IR-4 evidence. A threatened or
unproven book yields no fill.

## 8. Life of an obligation

> **Status: APPROVED_METHODOLOGY** — records R and E; binding for a later construction from the adoption merge, not
> implemented.

**OB-1 — Satisfied.** A reduction obligation becomes `REDUCTION_SATISFIED` once real attributed fills have reached its
final target of Q0 / 2 and the verifier has proven it. A sent order, an elapsed deadline or a quantity in flight proves
nothing.

**OB-2 — Each deadline against its own target.** A deadline is met or missed by the target of the obligation that owns
it, never by another obligation's target.

- A full-closure deadline (FC-4, and the immediate deadline of the integrity class) keeps the accepted test and record
  of companion 6.3: passed with Rem(t) > 0, it is missed, and the record states the remaining exposure.
- D_ss2 belongs to the half target and is never judged by the remaining exposure. C(D_ss2) is the closed quantity of
  RD-6 over the fills whose own coordinate is at or before D_ss2:

      met      when the verifier proves C(D_ss2) ≥ Q0 / 2
      missed   otherwise; the unsatisfied quantity is Q0 / 2 − C(D_ss2)

  A met D_ss2 records no miss, however much exposure remains. A miss is recorded for good with the obligation id, the
  exact D_ss2, the unsatisfied quantity, the proven reason, and the fills that make up C(D_ss2) with their coordinates.
- The test runs under the accepted convention, at the first injected instant at or after D_ss2 (companion 6.6). A fill
  later than D_ss2 stays out of C(D_ss2), even when it is attributed at that instant. It may still bring the reduction
  to `REDUCTION_SATISFIED` (OB-1), but the miss stays and the satisfaction is never on time.
- Neither test answers for the other. Meeting D_ss2 meets no full-closure deadline, and a full-closure miss is recorded
  whatever D_ss2 showed. No miss is withdrawn or rewritten. After D_ss2 the target stays Q0 / 2 (RD-4) and the remaining
  demand continues under the same caps. `KS2_REDUCE` has no deadline to test.
- (A2) EX-10 says which causes are true of a missed deadline of either kind where the splitting gate stood in the way or
  a cap binds, which of them the record names, and that it keeps the others. A KS-4 or SS-4 that is open beside the
  obligation which owns the deadline takes none of them away.

**OB-3 — Satisfied is not discharged.** `DISCHARGED` needs an independently verified zero position. While exposure
remains, the schedule stays attached to the excursion. When only satisfied reductions are left, no further reduction
child is derived, and their targets and fills stay available to a stronger obligation. Meeting a partial target, on
time or late, satisfies no full-closure obligation and meets none of its deadlines.

**OB-4 — No new exposure.** Once a reduction has opened a schedule, no fill may increase exposure in that excursion
until verified zero ends it. The human chose this restriction as conservative; it is not claimed to be required by PRDV4
or to be best for performance. A new excursion needs fresh admission.

**OB-5 — No inferred recovery.** A smaller lower bound does not prove recovery. Recovery erases no target, missed
deadline or fill, restores no exposure and loosens no stop. Who may declare recovery is not decided here.

**OB-6 — Stop and reduction do not interfere.** A partial reduction leaves B, t_open, ATR0, H, the established stop and
the DEC-9 milestones as they are. A stop calculation never delays, weakens or discharges another protective obligation.

**OB-7 — Below the grid.** An unsatisfied quantity too small for the grid stays on record. It neither satisfies nor
discharges anything.

## 9. Causal order

> **Status: APPROVED_METHODOLOGY** — records T, R and E; binding for a later construction from the adoption merge, not
> implemented.

**CO-1 — Accepted orders stay.** The engine's phases (funding, protective, decision, fill, valuation) and the protective
precedence of companion 6.6 are unchanged; CO-4 only inserts the two reduction triggers.

**CO-2 — Knowledge.** A trigger counts from the coordinate where its proof became causally available. Only independently
established bounds and trigger proofs count. A digest or a state asserted by a caller has no authority.

**CO-3 — Decision-phase readings.** The PROTECTIVE phase of a nanosecond runs before its DECISION phase, so a risk-state
reading made in the latter cannot act on the former. It acts only from a later coordinate that the construction supports
and proves.

**CO-4 — One protective transition.** Within one eligible transition:

1. attribute the fill outcomes that precede it;
2. apply v1 STOP and MAX_HOLD;
3. process new full-closure triggers in the accepted order `KS4_FLATTEN`, `SS4_FLATTEN`, `KS3_CLOSE`, `SS3_CLOSE`;
4. process new reduction triggers, `KS2_REDUCE` before `SS2_REDUCE`; each opens its obligation, or is recorded as
   covered where full closure is already required after steps 2 and 3 (FC-2);
5. derive at most one child;
6. refuse entries and exposure increases wherever a refusal applies.

Within a kind the order follows the trigger proof digest (companion 6.6).

**CO-5 — No invented order.** A dependency cycle or an ambiguous order fails closed; no order is picked to break it. An
epsilon timestamp, an invented observation, an unauthorized polling cadence or an autonomous loop is no substitute for a
proof.

**CO-6 — Construction obligation.** The construction must define the exact coordinate from which a reading acts, show
which component produces and which consumes it, and make both independently reconstructible.

## 10. Versioning and verification

> **Status: APPROVED_METHODOLOGY** — records T, R and E; binding for a later construction from the adoption merge, not
> implemented.

**VV-1 — Successor contract.** New behaviour is built only under a separately authorized contract with explicit new
versions. This document picks no version number. The numeric values adopted here must then sit in one digest-bound
policy artifact (companion 12.3); none is created here. (A1) Among them are the two ratios 1/100 and 1/20 with their
strict comparison, the operands of EX-10 per reference, the class scope of EX-9, which classes limits (a) and (b) reach,
and the reach of the EX-10 gate: nonurgent derivation and integrity-class admission. These belong to the same artifact
and digest. A1 changes no accepted policy, schedule or rule-set version and none of their digests, so a build that
applies A1 needs new versions and digests of its own (VV-2). (A2) The same holds for A2. The successor's rule content
states which classes limits (a) and (b) gate and at which instants, that the EX-10 gate also reaches the execution
admission of a nonurgent child, what each reason it can record means, when a cap binds a missed deadline, that the class
of the obligation which owns the deadline decides which caps are asked about, and the complete order of the reasons,
with the places of `CAP_UNPROVEN` for the integrity class and of `CAP_BINDING` and `IMPACT_PAUSE`.

**VV-2 — History keeps its bytes.** Every accepted policy, schedule, rule set, outcome, evidence and seal identity stays
byte-identical, and nothing sealed is reread under a new meaning.

**VV-3 — Independent reconstruction.** Using only authenticated inputs that were visible in time, the verifier rebuilds:

- for the stop: the opening inputs, H, milestones, factors, every effective stop, trigger coordinates and the end of the
  excursion;
- for the schedule: excursion and schedule identity, the anchor and full-closure reference, trigger proofs (covered ones
  included, FC-2), partial and full targets, C(t), F(t), the verified position, satisfaction, each deadline tested
  against its own target (OB-2), missed deadlines and discharge;
- for an exit: the instruction, authority, requested quantity, execution coordinate, both books, fill arithmetic,
  outcome, attribution, remaining position and obligation state, with the participation and impact evidence;
- (A1) for the splitting gate: each reference's parent quantity, its unit, its frozen ADV with the reading's identity,
  and the exact result of the 1/100 and 1/20 tests;
- (A1) for an integrity-class attempt: the IR-2 proof that brings the exemption, the requested quantity against Rem(t),
  the splitting-gate result of each reference its admission depends on, the admission or its refusal, and the realized
  fill against the fill model's depth cap, kept as separate values;
- (A2) for a nonurgent child: the obligation it serves and its class; at decision and again at execution, the book, the
  depth within 5 bps, the CTR reading and its source's qualification, the exact bound and the result of the test; and at
  execution every reference that had started by then, its proven order against the fill and its gate result. If several
  of these tests fail, the result of each is kept;
- (A2) for a missed deadline: the obligation that owns it and its class, and every KS-4 or SS-4 that was open there,
  with the coordinate where it opened; every cause that is true of the miss, each with its evidence, and for a cap its
  operands, the fills counted against it, the most it allowed and what was still owed; the one named as the reason; and
  the gate result of each reference that EX-10 asks for.

**VV-4 — What proves nothing.** An executor output that agrees with itself, or a digest that recomputes, is not enough.

**VV-5 — Replay.** Arithmetic is exact, replay is deterministic, an earlier prefix never changes, lineage is
append-only, and continuity holds across days and restarts.

**VV-6 — Acceptance.** The construction must meet all 103 requirements of section 14, including a complete synthetic
path from engine to verifier: for the stop (T-26), for a reduction followed by full closure (R-31), and for every
supported positive and negative exit path (E-38). (A1, A2) They are read as amended in sections 14.4 and 14.5. A
supported positive path is one that every mandatory gate allows. A nonurgent or proven integrity-class path whose
parent quantity exceeds ADV / 100, which includes every path where P-B applies, becomes a positive path only once a
compliant splitting construction exists; until then its acceptance evidence is the refusal together with the
conditional arithmetic. The paths of WC-36 to WC-55 belong to the acceptance set. (A2) So do those of WC-56 to WC-95. A
nonurgent path is positive only where limits (a) and (b) of EX-9 pass as well, at decision and at execution. The
readings of a synthetic path are synthetic and qualify no source.

## 11. Effect on accepted text

> **Status: ADOPTED** — binding from the adoption merge, forward only.

No other file changes. Each passage below keeps its bytes and stays true of its own time; from the adoption merge it is
read as stated here.

| Passage | What it states at the base | From the adoption merge |
|---|---|---|
| Companion 140, 1154, 1212 | HC-11a, HC-11b and HC-11e are pending with other HC choices | These three are decided here. Every other item named there that is still pending stays pending |
| Companion 573–574, 593 | The ledger covers KS-3, SS-3, KS-4 and SS-4 | A successor schedule also holds `KS2_REDUCE` and `SS2_REDUCE`, and notes the reduction triggers that full closure covers (FC-2) |
| Companion 597 | Deadline per kind | `SS2_REDUCE` adds D_ss2 for its own target, tested against that target (OB-2); `KS2_REDUCE` has no numeric deadline |
| Companion 607, 644–647 | D_eff is the earliest deadline among the open nonurgent obligations | Unchanged for full closure. D_ss2 never enters it (FC-4) |
| Companion 83–84, 632–635, 678, 1022, 1048; HC-11 record 371, 409, 573, 581; HD-04 record 839 | A deadline passed with Rem(t) > 0 is recorded unfulfilled with the remaining exposure, with `V1_PRECEDENCE` while a v1 obligation is outstanding; under HC-11c the target is ANCHOR_Q0 after it | Unchanged for every full-closure deadline. None of it reaches D_ss2, which OB-2 tests against the half target: its miss records the unsatisfied part of Q0 / 2, never the remaining exposure, and the target stays Q0 / 2 after it. A D_ss2 missed while a v1 obligation is outstanding takes `V1_PRECEDENCE`, as any v2 deadline passed then does |
| Companion 575–576, 676–681 | v1 STOP and MAX_HOLD keep precedence, stay outside v2 caps and take the whole position | Unchanged. A KS-2 or SS-2 proven while a v1 obligation is outstanding is covered and opens nothing (FC-2); a reduction opened before it stays on record (FC-8) |
| Companion 715–723 | The order of equal instants | Unchanged, with the two reduction triggers inserted after `SS3_CLOSE` (CO-4) |
| Companion 745–748 | KS-1, KS-2, SS-1 and SS-2 actions stay blocked until HC-11a and HC-11b are approved and the engine can represent them; the order type is HC-11e | The first condition is met; the second is not, so the actions stay blocked. The order type is section 7 |
| HC-11 record 131–147 (HC-11c) | One target from the schedule anchor to the earliest nonurgent deadline | Unchanged when full closure opens the schedule. When a reduction opened it, sections 4 and 5 set the targets |
| HC-11 record 219, 488, 608; HD-04 record 872 | HC-11a, HC-11b and HC-11e are not approved or are pending | Decided here. The risk-state actions stay blocked, as above |
| HC-11 record section 3 (HC-11f); HD-04 record 114, 178–190 and section 3 | Impact, participation and the pause for the nonurgent v2 path | Extended to the two reductions and, when full closure joins one, to the second reference (section 6) |
| Phase map 357–358 | FB-STOP-TIGHTENING is blocked because no human has approved the DEC-9 reading | The method is approved as doctrine. The check stays blocked: no successor build or policy approval exists |
| Phase map 796, 813 | HC-11a, HC-11b and HC-11e remain pending | True of their dates. Section 25 records this change |
| PRDV4 §1.9 (694) | Tighten by 20% every 8 hours, aligned with funding settlement | Text unchanged. ST-3 is the approved reading: periods count from the opening fill |
| PRDV4 §1.19, §1.27, §1.29, §7.2, §7.7, §7.8, §8.3 | Risk-state actions, splitting, depth, timeouts, stop logic | Text unchanged and still governing |

Source and test text that calls these methods pending describes the accepted build and keeps its bytes. Examples are
`src/crypto_core/validation/historical_position_management_policy.py:31`, `governed_paper_protective_authority.py:16`,
`governed_paper_entry_safety.py:63` and `governed_paper_protective_ledger.py:526` in the same directory. In that build a
human approval of a policy that applies DEC-9 still does not advance. Only a successor version can change that.

### 11.1 Effect of amendment A1

> **Status: ADOPTED** — binding from the A1 adoption merge, forward only.

Line numbers here point into the base of section 15.4. No other file changes, each passage keeps its bytes and stays
true of its own time, and from the A1 adoption merge it is read as stated:

| Passage | What it states at the base | From the A1 adoption merge |
|---|---|---|
| Companion 538–540 and 554–560 (section 5) | The depth cap is strictly below 2% of visible depth within 5 bps, scaled by α_CTR, with FAIL, PASS and BLOCKED | Unchanged for every class but one: the evaluation never gates the request of a proven integrity-class attempt (EX-9). Where it applies it applies as written, and it still qualifies no source |
| Companion 599 (section 6.2), 673–675 (section 6.4), 703 (IR-5) | The caps include the fill model's depth cap; the integrity class asks for Rem(t), bounded by the authenticated book and the fill model | Unchanged. EX-6 and EX-9 read "bounded by the fill model" as a bound on the realized fill, not on the request. IR-5 names pacing, participation and the impact pause; splitting is none of them, so the EX-10 gate binds the execution admission of an integrity-class attempt |
| Companion 116 and 118 (section 0.5) | The CTR depth cap is BLOCKED; no integrity-class v2 child exists | Both stay true. The CTR status no longer reaches the integrity request, which stays absent for want of DEC-1 authority and an engine, and, while a reference's splitting gate is unproven or applies, for want of its evidence (OD-3) or a compliant splitting construction (OD-5) |
| Companion 770 and 777 (section 7.2) | A non-normative reading of the depth cap and of the integrity exemption | Still non-normative and pending; EX-9 decides the depth question for the integrity class. The "Exempt (urgency)" reading of row 777 grants no exemption from the EX-10 gate |
| HD-04 record 178–184 (A4) | P-B on the immutable unsplit parent ANCHOR_Q0 against ADV / 20, strict, never on a child or remainder | Unchanged. EX-10 adds the 1/100 splitting gate on the same operands |
| HD-04 record 455 and 458 (section 2.2) | P-B applies above ADV / 20; both caps bind; unproven applicability refuses | Unchanged. Where P-B binds, the splitting gate must also pass (EX-10, PI-5) |
| HD-04 record 467 (section 2.2) | The existing depth limits apply as accepted | Unchanged: A1 changes no depth limit of the nonurgent path (EX-9) |
| HD-04 record 781–792 (section 5) | The decided methods establish no executable nonurgent path | Still true; the splitting gate is one more reason wherever it applies |
| HD-04 record 808–814 and 827–833 (section 6) | Worked cases against ADV = 4,800, most with ANCHOR_Q0 = 10, some with 239, 240 or 241 | 239, 240 and 241 each exceed ADV / 100 = 48, so the parts of HP-10 to HP-13 and HP-16 that use them are conditional arithmetic: correct as computed, and no child is derived from them while the splitting gate blocks. The parts with ANCHOR_Q0 = 10, which does not exceed 48, are not affected |
| HC-11 record 374 and 579 (PN-15) | Each cap binds on its own; the integrity class asks for Rem(t), bounded by the book, the fill model and DEC-1 | Unchanged. PN-15's exemption covers pacing, the participation cap and the impact block, not splitting. The splitting gate is one more condition of that kind, on the nonurgent path and on the execution admission of an integrity-class attempt |
| `governed_paper_protective_ledger.py:549` | The accepted integrity child is close-only for the whole remaining position, bounded by IR-5, DEC-1, an independent book and the fill model | Unchanged: it describes the accepted build, which keeps its bytes (VV-2), and agrees with EX-6 and EX-9. A successor that builds the class adds the EX-10 gate to its execution admission |
| `historical_execution_economics.py:50` and 211–217 | The fill model's depth cap; the schedule v5 depth cap reaches no close-only fill | Unchanged. These are limits (c) and (d) of EX-9 |
| Phase map 836 (section 25) | Section 25 records the adoption of this document | True of its date. Section 26 records A1 |
| PRDV4 §1.12 Mechanism 2 (763–767), §1.19 KS-4 (1120), §1.25 (1573–1580), §1.27 (1708–1712), §1.29 SS-4 (1857), §7.2 (2114–2119), §7.8 (2153–2159) | Depth sizing, the integrity flatten, splitting, the splitting threshold, the execution schedule | Text unchanged and still governing, read as EX-9 and EX-10 say |

### 11.2 Effect of amendment A2

> **Status: ADOPTED** — binding from the A2 adoption merge, forward only.

Line numbers here point into the base of section 15.5. Of the files named below A2 changes only PRDV4, where it adds
text in three places and removes none. Every other passage keeps its bytes and stays true of its own time, and from the
A2 adoption merge it is read as stated. Where a row of section 11.1 names the same passage, the row here governs:

| Passage | What it states at the base | From the A2 adoption merge |
|---|---|---|
| Companion 116 (section 0.5) | The CTR depth cap is BLOCKED, and FAIL at or above 2% of the unadjusted depth, because no source is qualified | Still true. Among protective exits it reaches the four nonurgent kinds and no other class, so none of their children passes until a source is qualified (OD-4) |
| Companion 538–540, 552 and 554–560 (section 5); 1004 (T-CTR-09) | The strict 2% limit scaled by α_CTR, with FAIL, PASS and BLOCKED; one reading at the decision instant and another at the fill instant; a failing reading at the fill refuses the fill | Applies as written to every nonurgent child, at both instants, and never gates a STOP, MAX_HOLD or proven integrity-class request (EX-9). It still qualifies no source |
| Companion 575–576 (section 6.1) and 676–681 (section 6.4) | v1 STOP and MAX_HOLD stay byte-identical, keep precedence and are never subject to v2 caps; a v1 attempt is the whole open position | Unchanged. EX-9 puts no strict bound and no CTR reading on that request |
| Companion 595 and 599 (section 6.2), 673–675 (section 6.4), 703 (IR-5) and 710–712 (section 6.6) | Class and caps are fields of each obligation. While a proven KS-4 or SS-4 is open the schedule demands Rem(t), and that walk is exempt from pacing, participation and the impact pause. Each original record stays when another obligation joins | Unchanged, and read as section 11.1 says. The exemption is that obligation's own. A nonurgent obligation open beside it keeps its class and its caps, and its own missed deadline is asked about them (EX-10) |
| Companion 632–635 (section 6.3) | A missed deadline records its remaining exposure and one of nine reasons | The nine stay, and none is added. EX-10 says which of them the splitting gate supplies in a successor, and that its record keeps every other proven cause beside the one it names; OB-2 governs D_ss2 |
| Companion 663–664 (section 6.4) | A binding cap is recorded `CAP_BINDING`; an unproven cap sends nothing (`CAP_UNPROVEN`) | Unchanged. For a nonurgent child the strict bound with its CTR reading is such a cap. While the splitting gate blocks, no child is sent for a cap to cut; a cap that is proven to allow less than was still owed at a missed deadline binds all the same, and `CAP_BINDING` is true of the miss (EX-10) |
| Companion 666–668 (section 6.4), 1049 and 1050 (T-PROT-26, T-PROT-27); HC-11 record 571 and 572 (PN-07, PN-08) | A child in flight when an obligation joins counts nothing until its fill is attributed; at an equal instant the fill comes first; the join records the child and changes no earlier event | Unchanged. A join that starts a reference also brings its splitting gate to that child's execution admission (EX-10). A fill that came first stands, and the join itself rejects and cancels nothing |
| Companion 770 (section 7.2) | A non-normative reading of the depth cap for every order | Still non-normative; EX-9 decides for all eight classes |
| Companion 881–884 (section 9.2) | The fixed refusal codes, those for CTR and depth and the nine reasons among them | No code is added, neither for a missed deadline nor for a child that limit (a), limit (b) or the splitting gate refuses at its execution |
| Companion 195–196 (section 1) and 926 (section 10.1) | The change that added the CTR rule to PRDV4 §1.2 A.4 tightened it, and apart from its deviations R1 to R5 that change relaxed no protective limit | True of that change, whose passages keep their text. The exception of A2 does relax the hard cap of §1.12 Mechanism 2, for the one request it names and by the human's decision (section 1.2) |
| HC-11 record 330 (section 2.2) and 370 (section 3.2); HD-04 record 462 (section 2.2) | Once a proven KS-4 or SS-4 is open, TARGET does not pace the walk, no nonurgent child is derived and an impact block has nothing left to stop | Unchanged. That says what may still be sent. What caused the miss of a nonurgent obligation is asked by that obligation's own class (EX-10) |
| HC-11 record 371 (section 3.2) | The accepted order decides between several reasons; where `IMPACT_PAUSE` enters it is a construction mapping | Unchanged. EX-10 fixes only the places it names |
| HD-04 record 467 (section 2.2) | The existing depth limits apply as accepted | Unchanged: for the nonurgent path they are limits (a), (b) and (c) of EX-9 |
| `governed_paper_protective_ledger.py:47–53`, 550–558 and 1073–1074 | The accepted meaning and order of the reasons, with `CAP_UNPROVEN` for nonurgent obligations only and `ENGINE_UNREPRESENTABLE` last. A nonurgent obligation gets `CAP_UNPROVEN` by its own class, whether or not a KS-4 or SS-4 is open beside it | Unchanged for the accepted build and for every record it sealed (VV-2). A successor states its own meanings and order under new versions (VV-1) |
| `historical_execution_economics.py:159–164` and 211–217 | A v1 attempt is the whole open position under the unchanged fill model; the schedule v5 depth cap reaches no protective close-only fill | Unchanged, and in agreement with EX-9 |
| Phase map 840–863 (section 26) | Section 26 records A1 | True of its date. Section 27 records A2 |
| PRDV4 §0.3 and §3, INV-002 and INV-006 (41, 45, 1946 and 1950), and §8.6 (2211) | Missing or invalid data, a data gap and an unknown state give HOLD; the cold-start exception of §0.3 is the only one | Text unchanged and still governing, with no further exception. The request of a STOP or MAX_HOLD uses no CTR reading, as the exception of §1.12 Mechanism 2 says, so an unknown CTR leaves nothing missing there. A reading that an exit does use must still be proven |
| PRDV4 §1.2 A.4 (244–249), §1.12 Mechanism 2 (763–767) | The size limit on an order, its CTR scaling, the split or reduction of an order larger than the depth at 5 bps, and that no order passes while CTR is unknown | A2 adds the scoped exception for the request of a STOP or MAX_HOLD to Mechanism 2, and a pointer to it after the CTR rule. For every other order the text binds as written, read as EX-9 says for each class |
| PRDV4 §7.2 (2114–2119) | The size limit and its CTR adjustment for an entry | Text unchanged and still governing. No entry is excepted |
| PRDV4 §12.2 item 5 (2358) | No infinite depth: order size is capped at 2% of visible depth | A2 adds under it that the excepted request is not capped this way, while the depth of its book still bounds what it fills |

## 12. Open dependencies and limits

> **Status: ADOPTED** — binding from the adoption merge. Nothing in this section is resolved by this document.

### 12.1 Open dependencies

| Id | Open | Effect until resolved |
|---|---|---|
| OD-1 | HC-05d: the operator channel for raising KS-4 | IR-2 proof only through the independent verifier |
| OD-2 | Production DEC-1 authority and its window | No governed protective attempt (`AUTHORITY_UNPROVEN`) |
| OD-3 (A1, A2) | Qualified ADV and market-volume sources (X-D1-D, X-M1-A), S1 instrument identity, unit and conversion evidence, a liquidity-state producer | Participation is `CAP_UNPROVEN`, so there is no nonurgent child; liquidity reads as unknown, r = 1/100. Every splitting gate is unproven, so no proven integrity-class attempt is admitted to the fill model either, nor would a nonurgent child be that was in flight when the reference started (EX-10). A miss behind such a gate records `CAP_UNPROVEN` for either class, unless an earlier reason is true |
| OD-4 (A1, A2) | Independently proven depth within 5 bps and a qualified CTR source (X-M1-C), and which component proves each reading to which consumer. Which classes need them is settled by EX-9 | No child of `KS2_REDUCE`, `SS2_REDUCE`, `KS3_CLOSE` or `SS3_CLOSE` is derived or, once sent, admitted at execution. A STOP or MAX_HOLD request does not need them, by the scoped exception of PRDV4 §1.12 Mechanism 2. Nor does the request of a proven integrity-class attempt; that attempt stays absent for want of DEC-1 authority (OD-2) and a construction (OD-8), and its admission needs the splitting gate (OD-3, OD-5) |
| OD-5 (A1, A2) | A compliant INTRADAY splitting construction for a reference whose parent quantity exceeds its frozen ADV / 100 (EX-10), with the inter-child mechanics of §1.25 and the authority for them, for nonurgent children and for the whole demand of the proven integrity class | From the reference's start no nonurgent child is derived on that schedule, none that was in flight then is admitted at its execution, and no proven integrity-class attempt is admitted to the fill model (EX-10); the integrity demand stays the whole Rem(t) and the obligation open. This includes every schedule where P-B applies, so P-B figures stay conditional arithmetic as permissions. A miss behind such a gate records `ENGINE_UNREPRESENTABLE`, unless an earlier reason is true, and a cap that is proven to bind stays beside it |
| OD-6 | Venue-native order types, cancellation, timeouts and late fills | Nothing is claimed; a venue contract must settle them |
| OD-7 | The successor's causal coordinate, producer and consumer order, and independent verifier | No evidence of the new behaviour is admissible (CO-6) |
| OD-8 | Construction of the stop, reduction schedule and exit in successor versions | None of sections 3 to 10 runs |
| OD-9 | Own-history construction and its residual decisions (phase map sections 21 and 22) | Entry prerequisites stay unproven |
| OD-10 | Cancelling all orders and disabling engines at KS-4 and SS-4 | Recorded as not represented; fails closed (EX-17) |
| OD-11 | C1–C9, production policy artifacts and approval-table entries | None exists for this doctrine |
| OD-12 | `REAL_PAPER_EXECUTION` and Stage-4 | Blocked |

### 12.2 Limits

**NA-1** — No construction is authorized. It needs its own contract and audit.

**NA-2** — No production approval is given: no policy artifact, approval-table entry, qualified source or production
authority.

**NA-3** — No operation is authorized: no real paper execution; no credentials or private API; no real order, fill,
position, PnL or capital change; no scheduler or autonomous loop; no shadow, live or readiness step.

**NA-4** — The Agent OS is unchanged, at most one pull request stays open, and no merge is authorized. Adoption follows
section 0.1, (A1) adoption of A1 follows section 0.4, and (A2) adoption of A2 follows section 0.5.

**NA-5** — The decision records freeze pull request #461 as it stood when they were given. It was closed without merge
on 2026-12-03 at head `dd6f5d55a16a37441564d89307008c5f002114b1`, so that clause is history. Nothing here reopens,
repairs, audits or merges it.

**NA-6** — Entries are unaffected. NT-R01, SCALE-1 and every other refusal stand, and every governed S1 entry stays
refused.

**NA-7** — Nothing here is claimed to be optimal, calibrated or profitable, or to show an edge, readiness or any venue's
behaviour.

## 13. Derived consequences and worked cases

> **Status: REFERENCE** — explanation that follows from the rules and adds none. All numbers are illustrations.

### 13.1 Stop

B = 100 and ATR0 = 4/5 give d_A = 6/5, d_I = 3/2 and W0 = 6/5.

| Event | W | LONG stop | SHORT mirror |
|---|---|---|---|
| Opening | 6/5 | 98.8 | 101.2 |
| + 1 h: mark 101 (SHORT: 99) | 6/5 | 99.8 | 100.2 |
| + 8 h: first milestone | 24/25 | 100.04 | 99.96 |
| + 9 h: KS-1 proven | 9/10 | 100.1 | 99.9 |
| + 10 h: mark 100.8 (99.2); KS-1 no longer proven | 24/25 | 100.1 | 99.9 |
| + 16 h: second milestone | 96/125 | 100.232 | 99.768 |
| + 17 h: SS-2 proven, no valid mark | 3/5 | 100.4, no trigger | 99.6, no trigger |
| Next valid mark, 100.4 (99.6) | 3/5 | Triggers at equality | Triggers at equality |

- W(t) is never wider than d_I or d_D(t), and H(t) is never on the adverse side of B. The trailing term therefore always
  reaches at least as far as the two fixed stops in ST-8. They are still recorded separately.
- When d_A ≤ d_I, the 3/4 factor stops mattering at the second milestone, because 16/25 < 3/4, and the 17/20 factor at
  the first, because 4/5 < 17/20. The 1/2 factor is tighter than either milestone.
- When d_A > d_I, time decay binds only once d_D(t) falls below d_I. With B = 100 it never does if d_A ≥ 75/32.

### 13.2 Targets

Q0 = 10. SS-2 opens the schedule at minute 0 and 2 units are closed by minute 12, when KS-3 joins (due at minute 42), so
C_full = 2 and Q_full = 8. INTRADAY SS-3 joins at minute 20 (due at minute 35). No further fill occurs.

| Minute | TARGET_R | TARGET_F | DEMAND |
|---|---|---|---|
| 12 | 2 | 2 | 0 |
| 20, after the join | 10/3 | 110/23 | 64/23 |
| 27 | 9/2 | 166/23 | 120/23 |
| 35 | 5 | 10 | 8 |

- FC-5 gives the same increments as a separate closure of Q_full from t_full. If full closure opens the schedule, then
  t_full = t_anchor, C_full = 0 and Q_full = Q0, and it is exactly HC-11c.
- D_ss2 must stay out of D_full. Feeding it into HC-11c would demand all 10 units at minute 30 of an SS-2 reduction
  whose approved target is 5.
- Nor is D_ss2 judged by what is left (OB-2). At minute 30 only 2 of the 5 are closed, so the SS-2 miss records 3 as
  unsatisfied. At minute 35 the SS-3 deadline, a full-closure one, passes with 8 left, and its miss records the
  remaining exposure 8. Had 5 units been closed by minute 30, there would be no SS-2 miss, although 5 would remain.

### 13.3 Full closure after a reduction can run out of allowance

This is a consequence of the approved rules, not a contradiction and not a gap to be filled by a new rule.

F(t) keeps the fills of the earlier reduction, while the P-A cap of the full-closure reference starts from zero at
t_full. With a constant rate r and no new child fill, that cap leaves nothing until

    t − t_full > 86,400 s · F(t_full) / (r · ADV_full)

and it leaves nothing up to and including D_full exactly when F(t_full) ≥ r · ADV_full · (D_full − t_full) / 86,400 s.

| When KS-3 itself sets t_full (30 minutes) | r = 1/50 | r = 1/100 |
|---|---|---|
| No allowance through the deadline if F(t_full) is at least | ADV_full / 2,400 | ADV_full / 4,800 |
| The same, when v2 children filled exactly Q0 / 2 | Q0 ≥ ADV_full / 1,200 | Q0 ≥ ADV_full / 2,400 |

Example: ADV = ADV_full = 4,800 and r = 1/50. By minute 20, when KS-3 joins, v2 reduction children have closed 5 of 10
units. P-B does not apply at either reference (10 < 240 and 5 < 240). At the deadline, minute 50, the full-closure P-A
cap is 2 and the shared one 10/3, both below F = 5, so no child has been possible. The first positive allowance comes
just after 75 minutes from t_full, or after 150 minutes at r = 1/100.

Boundary: with Q0 = 4 and F = 2 the allowance is still zero at the deadline. With Q0 = 39/10 and F = 39/20 it becomes
positive after 1,755 s and reaches 1/20 at the deadline.

What then follows from the rules:

- The deadline is recorded as missed, with the binding cap as the proven reason. The obligation stays open and closing
  continues under the same caps. Nothing resets F(t) or relaxes a cap or a deadline.
- v1 STOP and MAX_HOLD and the proven integrity class are not subject to these caps. v1 still acts. (A1) A proven
  integrity-class attempt still needs its execution admission, the splitting gate of EX-10 included; in the example no
  parent quantity exceeds 48, so the gate does not stop it.
- Under this P-A cap alone and at a constant r, v2 children can have closed at most max(F(t_full), A_full(t)) units by
  t, where A_full(t) is that cap. That is never less than the same cap would allow a closure that began at t_full with
  no reduction before it. In the example the position is down to 5 at minute 50, where a first-time KS-3 closure of 10
  from minute 20 would still hold at least 8.
- If SS-3 set t_full and KS-3 joins later, the cap has already accrued since t_full, so the table does not apply; the
  general condition does. A closure with SS-3 alone has no P-A cap.

P-B has its own start-up effect: it is zero at its reference instant, because no market volume has accrued. A KS-2
reduction with Q0 > ADV / 20 therefore has full demand but no child at t_anchor itself. (A1) Such a Q0 also exceeds
ADV / 100, so under EX-10 the reduction has no child at any instant until a compliant splitting construction is proven;
the start-up effect is conditional arithmetic.

(A1) Every figure of this subsection assumes that the splitting gate passes. In the example Q0 = 10 and Q_full = 5 do
not exceed ADV / 100 = 48, so it stands as written. Where a parent quantity exceeds its frozen ADV / 100, no nonurgent
child is derived and no integrity-class attempt is admitted while the gate blocks, and the figures are conditional
arithmetic. (A2) They are so as permissions. That a proven cap allows less than was still owed at the missed deadline of
a nonurgent obligation is a fact behind the gate and beside an open KS-4 or SS-4 as well, and a cause of that miss
(EX-10; WC-81, WC-87).

### 13.4 Grid

- A child bounded strictly by 3 and otherwise larger is sent as 2.999999999999999999 at scale 18. An allowance of 2/3 is
  sent as 0.666666666666666666.
- If Q0 is an odd number of grid units, Q0 / 2 lies between two grid values. Reduction children alone then end half a
  unit short: the reduction stays unsatisfied, SS-2 records a missed deadline, and the remainder stays on record. This
  follows from never rounding up.

### 13.5 Boundary and negative cases

| Id | Case | Result | Requirements |
|---|---|---|---|
| WC-01 | t_open + 8 h − 1 ns, 8 h, 8 h + 1 ns, 16 h − 1 ns, 16 h, 16 h + 1 ns | k = 0, 1, 1, 1, 2, 2 | T-02 |
| WC-02 | 24 h pass and the stop is never reached | MAX_HOLD is due | T-03 |
| WC-03 | KS-1 and SS-1 both proven before 8 h, with d_A ≤ d_I | W = 3/4 · W0, not 51/80 · W0 | T-08 |
| WC-04 | SS-2 is first proven in the DECISION phase of nanosecond n; the mark at n lies beyond the tighter stop | No trigger from it in the PROTECTIVE phase of n | T-15, R-26, E-33 |
| WC-05 | The price gaps through the stop | Trigger; the fill takes the model price of a later eligible book | T-17, E-05 |
| WC-06 | A favourable mark becomes visible after a later evaluation has run | H moves from the next eligible evaluation; the past stands | T-14 |
| WC-07 | KS-2 and SS-2 both open, 30 minutes on | Target Q0 / 2, not Q0 | R-08 |
| WC-08 | KS-3 and KS-2 first proven at one coordinate | `KS3_CLOSE` opens; KS-2 is recorded as covered | R-11, R-26 |
| WC-09 | SS-1 alone | Tighter stop, no reduction child | R-03, T-07 |
| WC-10 (A1) | Q0 = ADV / 20, and Q0 one grid unit above it | P-B does not apply; P-B applies and keeps applying as the position shrinks. Both exceed ADV / 100, so the splitting gate applies to both: no nonurgent child is derived, and the P-B answers are conditional arithmetic | R-14, E-34 |
| WC-11 | ADV proven at t_anchor but not at t_full | No nonurgent child | R-15 |
| WC-12 | m = 1/100; m = 101/10,000 | No pause; pause | R-16, E-26 |
| WC-13 | 300 s − 1 ns after the fill, and exactly 300 s after it | Blocked; this pause has expired, every other bound still applies | R-16, E-27 |
| WC-14 | No authenticated decision mid for a filled child | Blocked without an end | E-28 |
| WC-15 | The last SS-2 fill lands 1 ns after D_ss2 | Satisfied, and the recorded miss stays | R-19, R-20, E-32 |
| WC-16 | v1 STOP triggers while a reduction is open | The reduction stays on record with its anchor and target, and no full-closure reference is bound. The v1 attempt takes the whole position; its fill counts in C(t), not in F(t) | R-21, E-22 |
| WC-17 (A1) | A proven KS-4 child that every gate admits, the splitting gate of EX-10 included, fills 3 | C(t) and F(t) both rise by 3 | R-13, R-22, E-25 |
| WC-18 | A request of 4 fills 3 | The remaining 1 is cancelled in the model, the obligation stays open, and no 30-second wait applies | E-15, E-19 |
| WC-19 | No admissible book | Next attempt at the first admissible instant at least 30 s later, not at 30 s − 1 ns | E-18 |
| WC-20 (A1, A2) | Depth at execution falls so that the sent request of a nonurgent child no longer meets the strict bound | Typed refusal; the request is not resized (WC-59). A STOP, MAX_HOLD or proven integrity-class request is not refused this way; the fill model's depth cap bounds its fill (WC-44, WC-56) | E-07, E-10 |
| WC-21 (A2) | KS-3 is proven while a KS-2 child of 2 is in flight | The child keeps running; C_full does not count it; no second child. KS-3 starts the full-closure reference, so at its execution the child also needs proof that the splitting gate of that reference does not apply (WC-74 to WC-76) | R-07, E-20, E-21 |
| WC-22 | An attempt at the exact end of its DEC-1 window | Refused; the obligation stays open | E-23 |
| WC-23 | The executor reports KS-4 about itself | No integrity trigger, no exemption | E-24 |
| WC-24 (A1) | A parent quantity in (ADV / 100, ADV / 20] of its reference's frozen ADV, such as Q0 = 100 with ADV = 4,800 | P-B does not apply, but the splitting gate does: no nonurgent child until a compliant construction is proven | E-34 |
| WC-25 | Q0 − C(t) differs from the verified position | `POSITION_UNPROVEN`; no child and no new anchor | R-25 |
| WC-26 | The proven SS bound drops after a satisfied reduction | Stop, targets and records stay; exposure may not grow | T-10, R-23 |
| WC-27 | A ledger altered and rehashed | Rejected by independent reconstruction | T-22, R-29, E-35 |
| WC-28 | An attempt is unresolved when the evaluation ends | It stays pending into the next prefix | E-17 |
| WC-29 | KS-2 or SS-2 is proven while a v1 STOP or a v1 MAX_HOLD obligation is outstanding: all four pairs | Covered: no reduction obligation, schedule, t_anchor, Q0, t_ss2, target or deadline. The successor records the trigger's kind, proof and coordinate and names the covering v1 obligation, whose own records stay byte for byte; the ST-6 factor still applies | R-21, E-22 |
| WC-30 | A v1 STOP trigger and the first SS-2 proof share one coordinate | Step 2 of CO-4 applies v1 first, so SS-2 is covered; no D_ss2 exists and no SS-2 miss can follow | R-21, R-26, E-33 |
| WC-31 | Q0 = 10 on an SS-2 schedule; 3 units are verified closed at minute 10 and 2 at minute 29 | D_ss2 is met with C(D_ss2) = 5 and the reduction is satisfied. No miss is recorded although 5 remain, and nothing is discharged | R-18, R-19, E-30 |
| WC-32 | As WC-31, with the second fill exactly at D_ss2 | On time: no miss | R-19, R-20 |
| WC-33 | As WC-31, with only the first fill by D_ss2 | A miss recording 2 unsatisfied, its reason and the fill at minute 10. A demand of 2 continues under the same caps, and the target stays 5 | R-19, E-32 |
| WC-34 | SS-2 opens the schedule at minute 0 and INTRADAY SS-3 joins at minute 15, so both deadlines fall at minute 30; 6 of the 10 units are closed by then | D_ss2 is met and records nothing. The SS-3 deadline is missed and records the remaining exposure 4 | R-10, R-19 |
| WC-35 | The SS-2 half target is reached at minute 20, KS-3 joins at minute 25, and the position is verified zero at minute 50 | `DISCHARGED`; the history holds no miss of either kind | R-18, E-30 |

### 13.6 Points left to the construction

The records do not settle these, and this document does not choose:

- **A mark observed at exactly t_open.** Whether it belongs to the excursion depends on its causal order relative to the
  opening fill (CO-6).
- **Two accepted orders at one nanosecond.** The engine evaluates v1 protection before that instant's fills, while the
  ledger applies fill outcomes first. Each is accepted in its own layer. The construction must prove how a successor
  consumes both without one rewriting the other.
- **After a refusal at execution (A2).** From which coordinate a new nonurgent child may follow one that limit (a) or
  (b) refused at execution (EX-9). The accepted 30 seconds belong to a missing book and to a proven outage (EX-16), not
  to this case. After a refusal by the splitting gate no new child follows while the gate blocks (EX-10).
- **Two reasons without a place (A2).** Where `CAP_BINDING` and `IMPACT_PAUSE` enter the successor's order, within what
  EX-10 fixes, and so which cause is named when a cap binds behind a gate that is proven to apply (WC-81, WC-87).

### 13.7 Amendment A1

With the HD-04 illustration ADV = 4,800, ADV / 100 = 48 and ADV / 20 = 240. One grid unit is 10^-18 (scale 18).

| Parent quantity Q | Splitting gate | P-B | Nonurgent child | Proven integrity-class attempt |
|---|---|---|---|---|
| 0 < Q ≤ 48 | Does not apply | Does not apply | Decided by the other rules | Requests the whole Rem(t); its admission is decided by the other rules |
| 48 < Q ≤ 240 | Applies | Does not apply | None until a compliant splitting construction is proven | Not admitted to the fill model until then; the whole Rem(t) stays demanded |
| Q > 240 | Applies | Applies | None until then; P-B figures are conditional arithmetic | Not admitted until then; P-B never binds it (IR-5) |

The middle row is not empty and the last row never meets a passing gate. For a qualified ADV > 0, Q > ADV / 20 gives
Q > ADV / 20 > ADV / 100. A reading that is zero, negative or unproven is not a qualified ADV (HD-04 A2): neither test
is then proven, no nonurgent child is derived and no integrity-class attempt is admitted.

| Id | Case | Result | Requirements |
|---|---|---|---|
| WC-36 | Q0 = 48, and Q0 = 48 + 10^-18 | The gate does not apply; it applies. P-B applies to neither | R-14, E-34 |
| WC-37 | Q0 = 10, the HD-04 default | Neither test applies, and the other rules decide; today OD-2 and OD-3 still refuse the child | R-14, E-25, E-34 |
| WC-38 | Q0 = 241, r = 1/50, V_market = 300 over [t_anchor, t) | Both apply. A_RT = 6, as in HD-04 HP-13, is conditional arithmetic: no child is derived from it | R-14, E-25, E-34 |
| WC-39 | KS-2 with Q0 = 90: the target Q0 / 2 = 45, and a proposed child of 1, are both below 48 | The gate applies, because it tests Q0 = 90; neither the target nor the child is tested | R-14, E-34 |
| WC-40 | Q0 = 100; Rem(t) later falls to 30, and a later ADV reading would give 12,000 | The gate still applies. It was decided at t_anchor on Q0 and the frozen ADV, never on Rem(t) or a later reading, and no new reference may be opened to test it again | R-14, E-34 |
| WC-41 (A2) | SS-2 opens with Q0 = 40 (gate out). KS-3 joins after C_full = 2, so Q_full = 38, and ADV_full = 3,600 is frozen at t_full | 38 > 36: the gate of the full-closure reference applies, so from t_full no nonurgent child is derived, and none that is still in flight is admitted at its execution (WC-74). Children that filled before t_full were decided by the other rules, and their fills keep counting in F(t) | R-12, R-13, E-34 |
| WC-42 | Q0 = 100 with ADV = 4,800 (gate in). KS-3 joins with Q_full = 100 and ADV_full = 12,000 | 100 ≤ 120: the full-closure gate does not apply, but the shared reference's gate still blocks the schedule | R-12, E-34 |
| WC-43 | The frozen ADV, or the unit of Q0, is unproven at t_anchor | Whether the gate applies is unproven: no nonurgent child (`CAP_UNPROVEN` for the P-B test as well) | R-15, E-34 |
| WC-44 | Proven KS-4 on a schedule it opened with Q0 = Rem(t) = 10 and frozen ADV = 4,800, so the splitting gate does not apply, and DEC-1 authority holds; independently proven depth within 5 bps is 100, so 2% is 2; no CTR source is qualified; the fill model's depth cap admits 4 on the authenticated execution book | The request is 10, refused neither by the strict bound nor for want of CTR, and it is admitted. The fill is 4 (PARTIALLY_FILLED), 6 are cancelled in the model, Rem(t) = 6, the obligation stays open, and the next attempt EX-16 admits asks for 6 | E-01, E-10, E-11, E-12, E-15 |
| WC-45 (A2) | The book of WC-44, for a `KS3_CLOSE` child instead | No exemption: limits (a) and (b) of EX-9 bind this class. A request of 2 fails at equality, and one below 2 is BLOCKED for want of a qualified CTR reading (companion section 5), so no child is derived (OD-4) | E-10, E-11, R-17 |
| WC-46 | Proven KS-4, but the only book comes from the threatened component | `INTEGRITY_UNPROVEN`: no fill, and never a stale book. Lifting the request bound relaxes no book requirement | E-08, E-24 |
| WC-47 (A2) | A v1 STOP or MAX_HOLD attempt on the book of WC-44 | Accepted v1 semantics and precedence apply. The request is the whole remaining position, and neither the strict bound nor the missing CTR reading refuses it (WC-56) | E-22 |
| WC-48 | Proven INTRADAY KS-4 opens the schedule of a LONG position with Q0 = Rem(t) = 100 and frozen ADV = 4,800; DEC-1 authority holds, and the fill model's depth cap would admit 40 on an independently authenticated book | 100 > 48: the gate applies; 100 ≤ 240: P-B does not, and it never binds this class. No compliant splitting construction is proven, so the SELL request of 100 is not admitted to the fill model: no fill, fee or cancellation in the model, Rem(t) = 100, the demand stays 100 and the obligation open, and its immediate deadline is recorded as missed with 100 remaining. The cap of 40 would bound only an admitted fill and cures nothing | E-01, E-12, E-34, R-22 |
| WC-49 | WC-48 for a proven SS-4 on a SHORT position, and both cases with Q0 = Rem(t) = 10 instead | With 100, the same refusal for the BUY request. With 10 ≤ 48 the gate does not apply: the request is the whole 10 on the closing side, admitted subject to every other gate, and its fill is bounded as in WC-44 | E-01, E-34, R-22 |
| WC-50 | Proven KS-4 or SS-4 with Q0 = 48, and with Q0 = 48 + 10^-18 | At 48 the gate does not apply, and the whole Rem(t) is admitted subject to every other gate. One grid unit above, it applies and nothing is admitted | E-34, R-22 |
| WC-51 | Proven KS-4 with Q0 = 240, and with Q0 = 240 + 10^-18 | Both exceed 48, so neither is admitted. P-B does not apply at 240 and applies above it to a nonurgent child; for the integrity class it answers nothing either way (IR-5) | E-25, E-34, R-22 |
| WC-52 | SS-2 opens a schedule with Q0 = 40 (gate out), and KS-4 is proven after C_full = 2, so Q_full = 38: (i) with ADV_full = 3,600; (ii) with ADV_full = 4,800. (iii) Q0 = 100 with ADV = 4,800 (gate in), and KS-4 joins with Q_full = 100 and ADV_full = 12,000 | (i) 38 > 36: from t_full no integrity-class attempt is admitted, and the earlier reduction fills keep counting. (ii) 38 ≤ 48 and 40 ≤ 48: the attempt for the whole Rem(t) = 38 is admitted subject to every other gate. (iii) 100 ≤ 120, but the shared reference's gate still blocks: nothing is admitted | R-12, E-34, R-22 |
| WC-53 | Proven KS-4 opens a schedule, but at t_anchor the ADV reading lacks a day, is zero or is not qualified, or the unit of Q0 is unproven | Whether the gate applies is unproven: nothing is admitted, the whole Rem(t) stays demanded and the obligation open. No later reading repairs it | R-15, E-34 |
| WC-54 | Proven KS-4 with Q0 = 100 and ADV = 4,800; later Rem(t) = 30 after verified fills of a v1 attempt, the fill model's depth cap would admit 20, and a request cut to 10 would lie below 48 | The gate was decided on Q0 at t_anchor and still applies. The request stays the whole 30 and is not cut to pass it; neither Rem(t), the cap nor a smaller request tests it; nothing is admitted | E-34, R-22 |
| WC-55 | On the position of WC-48 a KS-4 is reported by the executor, or is otherwise not proven under IR-2 | No integrity-class obligation: no EX-9 request rule and no IR-5 exemption. An attempt is where its proven class puts it, and the gate of its reference binds it there too | E-24 |

### 13.8 Amendment A2

Limit (a) of EX-9 with D = 100, the depth within 5 bps, on the grid of 10^-18:

| Qualified CTR | α_CTR | Bound 0.02 · α_CTR · D | Largest request that passes |
|---|---|---|---|
| 5 or less | 1 | 2 | 1.999999999999999999 |
| 7.5 | 2/3 | 4/3 | 1.333333333333333333 |
| 10 | 1/2 | 1 | 0.999999999999999999 |
| None | Unknown | Unproven | None: FAIL from 2 on, BLOCKED below it |

In the cases below, whatever a case does not mention is proven and in order: the position, DEC-1 authority, the books
and their independence, depth, CTR, the liquidity state and the market volume. Depth is then large enough that limit (a)
cuts nothing, r is 1/50, no v1 obligation is outstanding and no pause runs. No compliant splitting construction exists.
An ADV_full that differs from ADV belongs to a t_full on a later UTC day, with another 30-day window (HD-04 A2). Today
OD-2, OD-3 and OD-4 are open as well.

A reason in a result is the first true one of the seven in the order of EX-10. Where a cap is proven to bind the miss as
well, the result says so: `CAP_BINDING` is then true beside that reason, and which of the two the record names is open
(13.6). A KS-4 or SS-4 is proven unless the case says otherwise, and each missed deadline has a record of its own. From
WC-87 on, SS-4 in the place of KS-4 gives the same result.

| Id | Case | Result | Requirements |
|---|---|---|---|
| WC-56 | A STOP on a LONG position with 10 left, on the book of WC-44: depth within 5 bps 100, no qualified CTR source, fill model's depth cap 4 | The request is SELL 10, although 2% of depth is 2 and CTR is unknown: PRDV4 §1.12 Mechanism 2 excepts this request, and EX-9 gates it by neither limit. The fill is 4 (PARTIALLY_FILLED), 6 are cancelled in the model, and the obligation stays open; the next v1 attempt asks for 6. It makes no difference which component of ST-8 raised the STOP | E-01, E-10, E-11, E-12, E-22, T-26 |
| WC-57 | The mirror of WC-56: a STOP on a SHORT position; and a MAX_HOLD on either side | The request is BUY 10 for the SHORT, with the same fill, cancellation and remainder. MAX_HOLD asks for the whole remaining position in the same way | E-01, E-10, E-11, E-22 |
| WC-58 | A `KS3_CLOSE` child is decided on depth 100; every other bound of EX-6 is above 2; the qualified CTR is 5, 7.5 or 10 | The child is 1.999999999999999999, 1.333333333333333333 or 0.999999999999999999. A request equal to its bound of 2, 4/3 or 1 never passes. Children of the other three nonurgent kinds are bounded in the same way | E-10, E-11, R-17 |
| WC-59 | A `KS2_REDUCE` child of 1.9 passes at decision (depth 100, CTR 5). At execution depth is 90 and CTR is still 5 | The bound is now 1.8, so the request is refused: no fill, no fee, no smaller request, and the demand stays. That the fill model's depth cap would admit more does not help. A request of 1.8 would fail there as well, at equality | E-07, E-10, R-17 |
| WC-60 | The child of WC-59 meets depth 100 at execution, but the CTR reading there does not cover its whole 60-second window | BLOCKED, so it is refused. The PASS at decision does not carry over | E-07, E-11, R-17 |
| WC-61 | A `KS3_CLOSE` child is in flight when a STOP triggers, or when KS-4 is proven, and its execution book fails limit (a) | The child is refused as in WC-59, because it serves KS-3. The next attempt serves the STOP or KS-4 and asks for the whole Rem(t), outside limits (a) and (b); for KS-4 it still needs its execution admission | E-10, E-21 |
| WC-62 | The executor reports a KS-4 that nothing proves under IR-2, while `KS3_CLOSE` is open, on the book of WC-44 | No integrity-class obligation and no exemption. A child can only serve KS-3, so limits (a) and (b) bind it, and none is derived, as in WC-45 | E-10, E-11, E-24 |
| WC-63 | KS-3 opens a schedule with frozen ADV = 4,800, and its deadline passes: (i) Q0 = 48 + 10^-18, and nothing fills; (ii) Q0 = 48, and only v2 children fill; (iii) Q0 = 48, but the ADV is unproven. (iv) SS-2 opens it instead with Q0 = 100, nothing fills, and D_ss2 passes | (i) The gate applies and no child was derived: the miss records Q0 remaining and `ENGINE_UNREPRESENTABLE`. The P-A cap allows 2 in all, far less, so it binds as well. (ii) The gate does not apply and supplies no reason. The children can have filled at most the 2 that P-A allows, so at least 46 are left, and that cap is the reason: `CAP_BINDING`. (iii) `CAP_UNPROVEN`. (iv) The miss records 50 unsatisfied, which is Q0 / 2, and `ENGINE_UNREPRESENTABLE`; no participation cap applies. The obligation stays open each time | E-32, E-34, R-15, R-19 |
| WC-64 | (i) of WC-63, but no CTR source is qualified | `CAP_UNPROVEN`: limit (a) is unproven for every nonurgent request, and that reason goes before `ENGINE_UNREPRESENTABLE`. The record still shows that the gate applies and that the P-A cap binds | E-11, E-34 |
| WC-65 | A proven KS-4 at its immediate deadline: (i) as in WC-48, Q0 = 100; (ii) as in WC-44, Q0 = 10; (iii) as in WC-53, the ADV unproven | (i) `ENGINE_UNREPRESENTABLE`, because the gate applies and nothing was admitted. (ii) `ENGINE_UNREPRESENTABLE` in its accepted sense: the attempt is admitted, but no fill at the deadline instant can be represented. (iii) `CAP_UNPROVEN`. The gate results in the records tell (i) from (ii) | E-32, E-34, R-15, R-22 |
| WC-66 | (i) and (iii) of WC-65, and in turn: the position does not verify; a v1 STOP is outstanding; the only book is threatened; no DEC-1 window covers the instant | `POSITION_UNPROVEN`, `V1_PRECEDENCE`, `INTEGRITY_UNPROVEN` and `AUTHORITY_UNPROVEN`, for (i) and (iii) alike, as the accepted order has it. The gate result is bound beside each | E-32, E-34, R-22 |
| WC-67 | KS-3 opens a schedule with Q0 = 240, or 240 + 10^-18, and frozen ADV = 4,800; nothing fills, the market volume is unproven, and the deadline passes | The gate applies to both, and the P-A cap, which allows 2, binds both. At 240 P-B does not apply and needs no volume: `ENGINE_UNREPRESENTABLE`. Above it P-B applies and is unproven: `CAP_UNPROVEN` goes before that reason, and the gate and the P-A cap stay on the record. With the volume proven the reason is `ENGINE_UNREPRESENTABLE` there too, and P-B binds as well if it allows less than the whole position | E-25, E-34 |
| WC-68 | SS-2 opens a schedule and KS-3 joins it. The gate of one reference is proven to apply, that of the other is unproven | Every deadline missed at or after t_full records `CAP_UNPROVEN`, whichever of the two is the unproven one, and binds both results. A cap that is proven to bind stays beside them | E-34, R-15 |
| WC-69 | KS-2 and SS-2 open a schedule at minute 0 with Q0 = 40 and ADV = 4,800; children fill 20 by minute 10; KS-3 joins at minute 20, and ADV_full is unproven | D_ss2 is met at minute 30, so it records no miss and no reason, although a gate is unproven by then and the shared P-A cap, 2 against F = 20, leaves nothing. The KS-3 deadline at minute 50 is missed with 20 remaining: `CAP_UNPROVEN`. The shared P-A cap, 10/3 against F = 20, binds as well | E-32, R-19 |
| WC-70 | SS-2 opens a schedule at minute 0 with Q0 = 40 and ADV = 4,800, and children fill 5 by minute 29. The next injected instant is minute 31, where KS-3 joins with Q_full = 35 and ADV_full = 3,400 | 35 > 34, so the full-closure gate applies, but only from minute 31. The SS-2 miss at minute 30, with 15 unsatisfied, is tested at minute 31 and takes no reason from that gate, nor from the P-A caps that KS-3 brings with it; the other rules name one. The KS-3 miss at minute 61 does: 35 remaining, `ENGINE_UNREPRESENTABLE`. The P-A caps, 17/12 and 61/15 against F = 5, bind it as well | E-32, E-34, R-19 |
| WC-71 | KS-3 opens a schedule with Q0 = 100 and ADV = 4,800. A close-only decision exit then leaves 30, a later ADV reading would give 12,000, and the deadline passes | The gate was decided at t_anchor and still applies: the miss records 30 remaining and `ENGINE_UNREPRESENTABLE`, as it would on the schedule of WC-42, where the full-closure gate does not apply but the shared one does. The P-A cap allows 2 of the 30 and binds as well. If another such exit then closes the 30, verified zero discharges the obligation, and the miss stays with its reason and its causes | E-32, E-34 |
| WC-72 | The STOP of WC-56, still without a qualified CTR source: (i) on a deep book, where the fill model's depth cap is 12; (ii) on a book that is crossed, breaks the spread limit or shows nothing on the side to be hit; (iii) on the book of WC-56, while no DEC-1 window covers the attempt | (i) The request of 10 fills whole, the position is verified zero and the obligation is discharged. (ii) No fill and no fee: the exception lifts no condition on the book. The obligation stays open, and the accepted v1 retry applies. (iii) Refused, and the obligation stays open | E-08, E-09, E-10, E-11, E-12, E-16, E-22, E-23 |
| WC-73 | The request of 10 on the book of WC-56, but for (i) a nonurgent child, at its decision or, had it been sent, at its execution; (ii) an entry; (iii) a KS-4 that is reported and not proven | (i) FAIL, because 10 is not below 2. A request of 2 fails at equality, and one below 2 is BLOCKED while CTR is unknown. (ii) Refused as before under PRDV4 §1.2 A.4 and §7.2: the exception reaches no entry. (iii) No integrity-class obligation exists, so neither A1's exemption nor the exception for a STOP can be used | E-10, E-11, E-24, R-17 |
| WC-74 | SS-2 opens a schedule at minute 0 with Q0 = 40 and ADV = 4,800. At minute 5 a child of 0.01 is sent, all that limit (a) allows on its decision book. KS-3 joins at minute 6 with Q_full = 40 and ADV_full = 3,600. The first eligible book comes at minute 7, and the child passes limits (a) and (b) on it. LONG or SHORT | 40 ≤ 48, so the child was sent validly. 40 > 36, so from minute 6 the gate of the full-closure reference applies, and at minute 7 the child is refused: no fill, no fee, C(t) = F(t) = 0, and the demand and both obligations stay. It does not help that the child is small, that 40 ≤ 180 leaves P-B out, or that the P-A caps would allow 1/20 and 7/15. No other child follows | E-07, E-16, E-21, E-34, R-12 |
| WC-75 | As WC-74, but ADV_full is not qualified at minute 6, or the unit of Q_full is unproven | Whether the gate applies is unproven, so the child is refused at minute 7 all the same. A reading that becomes qualified at minute 8 repairs nothing. The SS-2 deadline is missed at minute 30 with 20 unsatisfied and the KS-3 deadline at minute 36 with 40 remaining, both with `CAP_UNPROVEN`. The shared P-A cap, which allows 2 and then 12/5, binds both as well | E-21, E-34, R-15 |
| WC-76 | As WC-74, but ADV_full is 4,000, or 4,800 | 40 ≤ 40 and 40 ≤ 48: the gate does not apply, at equality either. The child is admitted at minute 7 subject to every other gate; if it fills whole, C(t) = F(t) = 0.01 | E-21, E-34, R-12 |
| WC-77 | As WC-74, but the child's eligible book and fill come (i) before minute 6; (ii) at the timestamp of the join, proven to precede it; (iii) at that timestamp, proven to follow it; (iv) at that timestamp, in an order that cannot be proven | (i) and (ii) The fill of 0.01 stands, so C_full = F(t_full) = 0.01 and Q_full = 39.99. 39.99 > 36, so no later child is derived. (iii) Refused, as in WC-74. (iv) Nothing is admitted (CO-5) | E-33, E-34, R-13, R-26 |
| WC-78 | The child of WC-74 is in flight when, instead of KS-3, there comes (i) SS-3, a proven KS-4 or a proven SS-4; (ii) a v1 STOP. (iii) As WC-74, and KS-4 is proven too before minute 7 | (i) Each starts the full-closure reference and brings the same gate, so the child is refused at minute 7. The next attempt for KS-4 or SS-4 asks for the whole Rem(t) and needs its own execution admission, which this gate refuses as well. (ii) A STOP starts no reference (FC-8), so no new gate binds the child. It still meets limits (a) and (b) at its execution, and the STOP attempt follows its outcome. (iii) KS-4 starts none; the reference of KS-3 and its gate stay | E-21, E-22, E-34, R-22 |
| WC-79 | As WC-74, but KS-2 opened the schedule with SS-2, and children had filled some units before this one was sent: (i) 3, so Q_full = 37; (ii) 4, so Q_full = 36 | (i) 37 > 36: the child is refused. When a close-only decision exit later leaves 32, the gate still applies, because it was decided on Q_full. (ii) 36 ≤ 36: the gate does not apply, and the child is admitted subject to every other gate | E-34, R-14 |
| WC-80 | The evaluation of WC-74 ends after the join and before any eligible book | The child is PENDING in the one in-flight place. The join is recorded with the child in flight and neither rejects nor cancels it. In the next prefix the gate binds it at its first eligible book, as in WC-74 | E-17, E-34 |
| WC-81 | SS-2 opens a schedule at minute 0 with Q0 = 40 and ADV = 4,800. Children fill 2 by minute 20, when KS-3 joins with Q_full = 38 and ADV_full = 3,600. Nothing more fills | 38 > 36, so from minute 20 the gate blocks. SS-2 misses at minute 30 with 18 unsatisfied; the P-A caps allow 1/2 and 2 against F = 2, leave nothing and bind. KS-3 misses at minute 50 with 38 remaining; the caps allow 3/2 and 10/3, leave 0 and 4/3 and bind again. Both misses have `ENGINE_UNREPRESENTABLE` from the gate, and `CAP_BINDING` is just as true of them. The record keeps both causes, each with its evidence | E-25, E-32, E-34, R-13, R-19 |
| WC-82 | (i) WC-81 with INTRADAY SS-3 in the place of KS-3; (ii) the miss of WC-63 (iv); (iii) KS-3 opens a schedule with Q0 = 100 and ADV = 4,800, and close-only decision exits leave 1 at the deadline | The gate is the only cause, `ENGINE_UNREPRESENTABLE`, and `CAP_BINDING` is not true. In (i) and (ii) no participation cap applies: without KS-3 there is no P-A, and 40 ≤ 240, 38 ≤ 180 and 100 ≤ 240 leave P-B out. In (iii) the P-A cap allows 2, enough for the 1 that is left | E-25, E-32, E-34 |
| WC-83 | The example of 13.3, where no gate applies | At minute 50 the P-A caps allow 2 and 10/3 against F = 5, with 5 remaining: `CAP_BINDING` is the reason. No gate supplies `ENGINE_UNREPRESENTABLE` here, so that reason would only be what is left when nothing else is proven | E-25, E-32, R-13 |
| WC-84 | WC-81, but ADV_full is unproven | The gate and the P-A cap of the full-closure reference are unproven: `CAP_UNPROVEN`. The shared P-A cap is proven and leaves exactly nothing at minute 30, 2 against F = 2. That is a cap that binds, not an unproven one, and it stays on the record. The unproven cap is not read as zero, nor the proven zero as unproven | E-25, E-34, R-15 |
| WC-85 | SS-2 alone opens a schedule with ADV = 4,800, and nothing fills by D_ss2: (i) Q0 = 240, and the market volume is unproven; (ii) Q0 = 240 + 10^-18, and the volume since t_anchor is unproven, 300, 6,000 or 6,001 | (i) P-B does not apply at equality and needs no volume: the gate is the only cause, `ENGINE_UNREPRESENTABLE`. (ii) P-B applies. With the volume unproven: `CAP_UNPROVEN`. 300 allows 6, and 6,000 allows 120, half a grid unit less than the 120 + 10^-18 / 2 still owed: `ENGINE_UNREPRESENTABLE`, and P-B binds as well. 6,001 allows 120.02, which is enough: the gate alone | E-25, E-34, R-14, R-15 |
| WC-86 | (i) of WC-82, and in turn at the deadlines: the position does not verify; a v1 STOP is outstanding; no qualified CTR reading exists; no DEC-1 window covers the instant; the last child before the join was rejected for want of an admissible book | `POSITION_UNPROVEN`, `V1_PRECEDENCE`, `CAP_UNPROVEN`, `AUTHORITY_UNPROVEN` and `BOOK_UNAVAILABLE`, each before the `ENGINE_UNREPRESENTABLE` of the gate, which stays on the record beside it. If verified zero follows, it discharges the obligations, and each miss keeps its reason and its causes | E-32, E-34 |
| WC-87 | SS-2 opens a schedule at minute 0 with Q0 = 40 and ADV = 4,800, and nothing fills. A child of 0.01 is sent validly at minute 28. KS-4 joins at minute 29 with Q_full = 40 and ADV_full = 3,600. The first eligible book comes 1 ns before minute 30, with depth 0.4 and CTR 5, and both readings still hold at minute 30. LONG or SHORT | The child serves SS-2 and keeps its limits. It fails two tests, each proven on its own: 0.01 is not below 0.008, and 40 > 36, so the gate that KS-4 started applies. It is refused: no fill, no fee, no smaller request, C(t) = F(t) = 0. SS-2 misses at minute 30 with 20 unsatisfied, and two causes are true of that miss: `ENGINE_UNREPRESENTABLE` from the gate, and `CAP_BINDING`, because limit (a) allows 0.007999999999999999 at most. The open KS-4 takes neither away and adds no cap: there is no P-A without KS-3, and 40 ≤ 180 leaves P-B out. KS-4 misses its own deadline at minute 29 with 40 remaining; the gate is a cause of that miss, and none of these caps is | E-07, E-10, E-16, E-21, E-25, E-32, E-34, R-19, R-22 |
| WC-88 | WC-87 goes on after minute 30, with ADV_full (i) 3,600 as there, or (ii) 4,000. The next attempt serves KS-4. Its book shows depth 400 and no qualified CTR reading, and the fill model's depth cap on it is 16 | The attempt asks for the whole 40. Neither 2% of depth, which is 8, nor the unknown CTR cuts or refuses it (EX-9), and no participation cap binds it (IR-5). (i) The gate refuses its admission, so nothing fills. (ii) 40 ≤ 40, so no gate applies: the attempt is admitted subject to every other gate and fills 16; the other 24 are cancelled in the model and stay demanded. Here limit (a) alone had refused the child, and it alone binds the SS-2 miss: `CAP_BINDING` is the reason. The later fill counts in C(t) and F(t) and changes nothing in that record | E-10, E-11, E-12, E-32, E-34, R-19, R-22 |
| WC-89 | KS-3 opens a schedule at minute 0 with Q0 = 48 and ADV = 4,800, and v2 children fill 1 by minute 27. A child of 0.01 that serves KS-3 is in flight when KS-4 joins at minute 29. Its first eligible book comes before minute 30, with depth 0.4 and CTR 5, and both readings still hold at minute 30 | KS-3 had already started full closure, so the join starts no reference, and 48 ≤ 48 leaves the gate out. The child still serves KS-3, and limit (a) alone refuses it. KS-3 misses at minute 30 with 47 remaining. The P-A cap allows 2 and leaves 1 after F = 1; limit (a) allows less than that. Both bind, and `CAP_BINDING` is the reason. The miss of KS-4 at minute 29, also with 47 remaining, has `ENGINE_UNREPRESENTABLE` in its accepted sense and no cap. The next attempt asks for the whole 47, and neither cap binds it | E-10, E-21, E-25, E-32, R-13, R-22 |
| WC-90 | (i) WC-81, with KS-4 proven too, at minute 25. (ii) SS-3 opens a schedule at minute 0 with Q0 = 48 and ADV = 4,800, and SS-4 joins at minute 14, when no child is in flight. Nothing fills, and at minute 15 the CTR is 5 and depth is 0.4, or 4,000. (iii) WC-87 with KS-2 in the place of SS-2. (iv) KS-4 opens a schedule at minute 0 with Q0 = 48 and ADV = 4,800, KS-3 joins at minute 5, and nothing fills | (i) KS-4 starts no reference, and the gate refuses its attempts as well. The misses of SS-2 and KS-3 keep both causes, as in WC-81. (ii) The gate does not apply, and without KS-3 there is no P-A. On depth 0.4 limit (a) binds the SS-3 miss, with 48 remaining, and `CAP_BINDING` is the reason. That no child was in flight does not matter, just as in WC-63 (i). On depth 4,000 it allows 79.999999999999999999, which is enough: no cap is a cause, although SS-4 is open, and `ENGINE_UNREPRESENTABLE` is what is left. (iii) The child fails the same two tests. KS-2 has no deadline, so the one miss recorded is that of KS-4, with the gate as its cause. (iv) The order does not matter either. KS-3 misses at minute 35 with 48 remaining, and the P-A cap that it brings allows 7/3: `CAP_BINDING` is the reason, although KS-4 was there first and no child for KS-3 was ever derived. The miss of KS-4 at minute 0 has no cap | E-21, E-25, E-32, E-34, R-19, R-22 |
| WC-91 | As WC-87, but the eligible book of the child comes at minute 29, and the child passes limits (a) and (b) on it. At minute 30 depth is 0.4 and the CTR 5. KS-4 joins (i) at minute 29 too, proven to follow the fill, proven to precede it, or in an order that cannot be proven; (ii) at minute 30; (iii) at minute 31, the next injected instant; (iv) at a coordinate that cannot be proven to lie before or after minute 30 | (i) After the fill: the 0.01 stands, and 39.99 > 36. Before it: the gate refuses the child. Without a proven order nothing is admitted (CO-5). Each time the gate had started by minute 30, so SS-2 misses with 19.99 or 20 unsatisfied, and both causes are true. In (ii) to (iv) the child has filled, and 19.99 is unsatisfied. (ii) At one instant triggers are handled before deadlines (`governed_paper_protective_ledger.py:540–547`), so here too the gate had started: both causes. (iii) The gate started after the deadline and does not explain the miss. Limit (a) binds it and is the reason, `CAP_BINDING`; that KS-4 is open when the deadline is tested exempts nothing. (iv) The gate is not proven to be a cause of the miss. Limit (a) is one in either order, so the reason is `CAP_BINDING` | E-32, E-33, E-34, R-13, R-19, R-26 |
| WC-92 | WC-87, but the book of the child and the readings at minute 30 show (i) depth 2,000 and CTR 5; (ii) depth 1,000, or 1,000 + 5 · 10^-17, and CTR 5; (iii) depth 1 and no qualified CTR reading; (iv) a proven depth of 0 | (i) The child passes limits (a) and (b), and the gate alone refuses it. Limit (a) allows 39.999999999999999999, enough for the 20 still owed: it is no cause, although KS-4 is open, and `ENGINE_UNREPRESENTABLE` stands alone. (ii) It allows 19.999999999999999999, one grid unit too little, and binds; or exactly 20, which is enough. (iii) The child is BLOCKED. At the deadline limit (a) is unproven, which is not zero: `CAP_UNPROVEN` goes first, and the gate's cause stays beside it. (iv) Limit (a) is proven to allow 0: the child fails it too, and it binds | E-10, E-11, E-32, E-34, R-19 |
| WC-93 | WC-92 (i), where limit (a) is no cause, with (i) ADV_full = 800, or 700, and a market volume of 100 since minute 29; (ii) ADV_full = 700, and that volume unproven; (iii) ADV_full unproven. (iv) KS-3 opens a schedule at minute 0 with Q0 = 48 and ADV = 4,800, KS-4 joins at minute 10, one attempt for it fills 20 at minute 12, and nothing else fills by minute 30 | (i) The gate applies to both. At 800 P-B does not, because 40 ≤ 40, and the gate stays the only cause. At 700 it does, because 40 > 35: the reference that KS-4 started brings it to SS-2, as any other would, and it allows 2 of the 20. SS-2 has both causes, KS-4 the gate's alone (IR-5). (ii) An unproven volume is not a volume of zero: `CAP_UNPROVEN` for SS-2, with the gate's cause beside it. (iii) The gate and P-B of that reference are unproven: `CAP_UNPROVEN` for SS-2, and for KS-4 from the gate alone. (iv) 48 ≤ 48, so no gate applies. The P-A cap, 4/5 at minute 12, did not limit that fill (IR-5), but the fill counts in F(t) (PI-4), so at minute 30 the cap of 2 leaves nothing. KS-3 misses with 28 remaining, and `CAP_BINDING` is the reason | E-25, E-32, E-34, R-13, R-14, R-15, R-19, R-22 |
| WC-94 | (i) WC-87, but a close-only decision exit has closed 20 by minute 28, so no child is in flight and KS-4 joins with Q_full = 20. (ii) WC-88 (ii), until later attempts for KS-4 close the position | (i) D_ss2 is met: no miss and no reason, whatever limit (a) would allow and although KS-4 is open. 20 ≤ 36, so the gate does not stop the attempt for KS-4, which asks for the whole 20; the miss of KS-4 at minute 29 is recorded all the same. (ii) The half target is reached after minute 30 and never counts as on time (OB-2). Verified zero discharges both obligations, and both misses stay as recorded: SS-2 with 20 unsatisfied and `CAP_BINDING`, KS-4 with 40 remaining and no cap | E-32, E-34, R-19, R-22 |
| WC-95 | WC-87, and in turn: (i) a v1 STOP is outstanding at minute 30; (ii) no DEC-1 window covers minute 30; (iii) the only book there comes from the component that KS-4 proves to be threatened; (iv) the child filled at minute 29, just before KS-4 joined, with m = 1/50 | (i) and (ii) `V1_PRECEDENCE` and `AUTHORITY_UNPROVEN` go before the `ENGINE_UNREPRESENTABLE` of the gate, as the accepted order has it. That cause stays on the record, and so does the cap that binds. (iii) A threatened component proves no depth independently, so limit (a) is unproven for SS-2: its miss records `CAP_UNPROVEN`, and the gate's cause stays. KS-4 gets no fill from that book either (WC-46). (iv) The impact pause runs until minute 34 (PI-7). `IMPACT_PAUSE` is true of the SS-2 miss as well, with 19.99 unsatisfied, and the pause stops no attempt for KS-4 (IR-5) | E-11, E-32, E-34, R-19, R-22 |

## 14. Trace

> **Status: REFERENCE** — every clause and requirement of section 1, mapped once. The cited rules hold the doctrine; a
> row only points to it.

- **Where** names the rules that carry the meaning. An OD entry in **Boundary** is a dependency that must be resolved
  before the behaviour can be built or run; other entries state what is refused or left out.
- **Doc** is the documentary status from the adoption merge: `RULE`, stated as a rule; `TEST`, adopted as an acceptance
  requirement for the construction; `LIMIT`, a limit on authority or scope.
- **Exec** is the executable status: `NONE`, not built; `BASE`, the accepted build already does this for the exits it
  represents (v1 STOP and MAX_HOLD, and the integrity flatten under test-only tables) and that must be preserved, while
  the successor is not built; `N/A`, nothing to execute. No row reports a product test of the new doctrine.

### 14.1 Record T — `S1_TRAILING_STOP_METHOD_DECISION_V1` r1

| Id | Where | Meaning preserved | Boundary | Doc | Exec |
|---|---|---|---|---|---|
| T.A | ST-1, ST-2, ST-3, ST-13 | DEC-9: ATR part times 4/5 at 8 h and 16 h from fixed opening inputs; initial part fixed; nearer stop binds; 24 h hold separate | OD-8; the accepted engine runs this reading only under a synthetic test approval | RULE | NONE |
| T.B | ST-2, ST-4, ST-5 | Trailing from B and eligible marks of the excursion at normal width W0 | Pre-opening, late, inferred or unauthenticated prices are excluded or act only forward | RULE | NONE |
| T.C | ST-6, ST-7 | 3/4, 17/20 and 1/2, never compounded; no factor of their own for higher levels | An unproven state adds nothing and proves no health | RULE | NONE |
| T.D | ST-6, ST-7, ST-8; section 2 | Exact width and stop formulas for both sides; components kept separate | Exact rationals; display never decides | RULE | NONE |
| T.E | ST-9, ST-15, OB-5 | One-way stop across days and restarts; only verified zero ends it | Recovery authority is not decided | RULE | NONE |
| T.F | ST-10, ST-11, NA-6 | Missing evidence never loosens, triggers or proves recovery; lost state fails closed | Entry and source constraints stand | RULE | NONE |
| T.G | ST-12, ST-13, CO-1, CO-3, CO-5, CO-6 | Evaluation order, equality trigger, no effect backwards within a nanosecond | OD-7 | RULE | NONE |
| T.H | ST-14, FC-1, EX-1, EX-3 | Levels and triggers only; accepted execution, close-only, one engine | HC-11b and HC-11e are decided by records R and E; OD-1, OD-2 and OD-3 stay open | RULE | NONE |
| T.I | VV-1, VV-2, VV-3, VV-4, VV-5 | New versions, old bytes, independent rebuild | OD-7, OD-8 | RULE | NONE |
| T.J | VV-6; rows T-01 to T-28 | The 28 requirements bind the construction | OD-8 | RULE | N/A |
| T.K | 0.1, NA-1, NA-2, NA-3, NA-4, NA-5 | Doctrine only; gates before adoption and before building | The freeze of #461 is history | LIMIT | N/A |
| T-01 | ST-2, ST-8 | Initial and ATR stops stay exact and compatible | OD-8 | TEST | BASE |
| T-02 | ST-3; WC-01 | Both milestones exact to the nanosecond | OD-8 | TEST | NONE |
| T-03 | ST-13; WC-02 | The 24 h hold is independent of the stop | OD-8 | TEST | BASE |
| T-04 | ST-4, ST-8; 13.1 | LONG and SHORT mirror each other | OD-8 | TEST | NONE |
| T-05 | ST-9 | An adverse move never loosens the stop | OD-8 | TEST | NONE |
| T-06 | ST-6 | KS-1 gives exactly 3/4 of W0 | OD-7, OD-8 | TEST | NONE |
| T-07 | ST-6; WC-09 | SS-1 gives exactly 17/20 and SS-2 exactly 1/2 | OD-7, OD-8 | TEST | NONE |
| T-08 | ST-6, ST-7; WC-03 | Factors together: the tightest, not the product | OD-8 | TEST | NONE |
| T-09 | ST-6, ST-9 | The same state seen again changes nothing | OD-8 | TEST | NONE |
| T-10 | ST-9, OB-5; WC-26 | Recovery never loosens the stop | OD-8 | TEST | NONE |
| T-11 | ST-6, ST-10 | Unknown is not healthy | NT-R01 and SCALE-1 stand | TEST | NONE |
| T-12 | ST-6, ST-10 | A proven lower bound always applies | OD-7, OD-8 | TEST | NONE |
| T-13 | ST-5, ST-10 | Each kind of bad mark neither moves H nor triggers | Fails closed | TEST | NONE |
| T-14 | ST-5; WC-06 | Late visibility never rewrites protection | OD-7 | TEST | NONE |
| T-15 | CO-1, CO-3; WC-04 | Phase order and causality at one nanosecond | OD-7 | TEST | NONE |
| T-16 | ST-12; 13.1 | Equality triggers on both sides | OD-8 | TEST | BASE |
| T-17 | ST-14, EX-11, EX-13; WC-05 | A gap never fills at the stop price | OD-8 | TEST | BASE |
| T-18 | ST-1, OB-6 | A partial close leaves the opening inputs alone | OD-8 | TEST | NONE |
| T-19 | ST-15, OB-3 | Discharge at verified zero; re-entry is a new excursion | Fresh admission | TEST | BASE |
| T-20 | ST-9, VV-5 | Continuity across days and restarts | OD-7, OD-8 | TEST | NONE |
| T-21 | VV-3 | Engine and independent verifier agree | OD-7 | TEST | NONE |
| T-22 | VV-4; WC-27 | Altered and rehashed evidence is rejected | OD-7 | TEST | NONE |
| T-23 | VV-5; section 2 | Exact arithmetic and deterministic replay | OD-8 | TEST | NONE |
| T-24 | VV-2 | Accepted bytes unchanged | Any change to them is refused | TEST | BASE |
| T-25 | NA-2, NA-6 | No effect on production admission or readiness | OD-11, OD-12 | TEST | N/A |
| T-26 (A2) | VV-6; WC-56 | A complete synthetic path from engine to verifier, a STOP on a thin book included | Only under an authorized construction; OD-8 | TEST | NONE |
| T-27 | ST-14, OB-6 | Established closures are not disturbed | OD-8 | TEST | NONE |
| T-28 | OB-5, NA-2 | No recovery or source qualification by the back door | OD-3 | TEST | N/A |

### 14.2 Record R — `S1_PROTECTIVE_REDUCTION_METHOD_DECISION_V1` r1

| Id | Where | Meaning preserved | Boundary | Doc | Exec |
|---|---|---|---|---|---|
| R.A | RD-1, FC-8 | KS-2 and SS-2 reductions of the one S1 position; SS-1 closes nothing; stronger duties kept | MICRO, SWING and several positions are outside | RULE | NONE |
| R.B | RD-2, RD-5, FC-2, ST-15 | Anchor fixed by the first reduction, after preceding fills, with bound proofs | Q0 > 0; never re-anchored; a covered trigger fixes no anchor | RULE | NONE |
| R.C | RD-2, RD-3, FC-2 | KS-2 opens only while full closure is not already required; then Q0 / 2 at once, with no numeric deadline | Demand is not execution | RULE | NONE |
| R.D | RD-2, RD-4, FC-2, OB-2, NA-7 | SS-2 opens on the same condition; a straight line to Q0 / 2 over 1,800 s, whose deadline is judged by that target; new human choices | Not from PRDV4, not claimed optimal | RULE | NONE |
| R.E | RD-6, RD-7, RD-8 | Fills count once; position identity; the larger target, not the sum; at most Q0 / 2 | `POSITION_UNPROVEN` | RULE | NONE |
| R.F | FC-1, FC-2, FC-3, FC-4, FC-5, FC-6, FC-7, FC-8, CO-4; section 2 | One schedule; triggers covered while v1 or full closure already requires the whole position; fixed full-closure reference; deadlines; combined target | Full closure first keeps HC-11c; v1 stays off the schedule; integrity demand stays Rem(t) | RULE | NONE |
| R.G (A1) | PI-1, PI-2, PI-3, PI-4, PI-5, PI-6, PI-7, PI-8, EX-10; 13.3 | Participation and impact extended; two references, one consumption; exact thresholds, the splitting gate among them | OD-3, OD-5; unproven caps refuse | RULE | NONE |
| R.H (A2) | EX-3, EX-6, EX-7, EX-8, EX-9, EX-16, EX-18 | Child as the smallest bound, strict depth at decision and at execution, truncation, close-only, accepted retry | HC-11e is decided by record E; OD-2, OD-4 | RULE | NONE |
| R.I | OB-1, OB-2, OB-3, OB-7 | Satisfied versus discharged; each deadline judged by its own target; permanent miss | Verified fills only; none later than D_ss2 counts towards it | RULE | NONE |
| R.J | OB-4, OB-5, OB-6, ST-13 | No inferred recovery; no exposure increase until zero; stop inputs untouched | Conservative human choice, not a PRDV4 claim | RULE | NONE |
| R.K | CO-1, CO-2, CO-3, CO-4, CO-5, CO-6 | Six-step order and causal knowledge | OD-7 | RULE | NONE |
| R.L | VV-1, VV-2, VV-3, VV-4, VV-5 | New versions and an independent rebuild of every listed item | OD-7, OD-8 | RULE | NONE |
| R.M | VV-6; rows R-01 to R-35 | The 35 requirements bind the construction | OD-8 | RULE | N/A |
| R.N | 0.1, NA-1, NA-2, NA-3, NA-4, NA-5 | HC-11b decided for S1 only; no other authority | OD-1, OD-2, OD-3; the freeze of #461 is history | LIMIT | N/A |
| R-01 | RD-3 | The KS-2 target is exactly Q0 / 2 and does not move | OD-8 | TEST | NONE |
| R-02 | RD-4; 13.2 | Exact SS-2 path and 1,800 s horizon | OD-8 | TEST | NONE |
| R-03 | RD-1; WC-09 | SS-1 derives no reduction child | OD-8 | TEST | NONE |
| R-04 | EX-3 | Both sides close symmetrically | OD-8 | TEST | NONE |
| R-05 | RD-5 | Repeated or duplicate triggers change nothing | OD-8 | TEST | NONE |
| R-06 | RD-6 | A partial fill counts exactly once | `POSITION_UNPROVEN` on a duplicate | TEST | NONE |
| R-07 | RD-6; WC-21 | Requests and quantities in flight are not fills | OD-8 | TEST | NONE |
| R-08 | RD-8; WC-07 | Maximum, not sum | OD-8 | TEST | NONE |
| R-09 | FC-3, FC-7 | Joining full closure resets nothing | OD-8 | TEST | NONE |
| R-10 | FC-4, FC-7, OB-2; WC-34 | Full-closure deadlines keep binding and keep their own test | OD-8 | TEST | NONE |
| R-11 | FC-2, FC-5; 13.2; WC-08 | With no earlier reduction the result is HC-11c exactly | OD-8 | TEST | NONE |
| R-12 (A1, A2) | PI-4, PI-5, EX-10; WC-41, WC-42, WC-52, WC-74, WC-76 | Two references never make two budgets, and the gate of each holds from its own start | OD-3 | TEST | NONE |
| R-13 (A1, A2) | PI-4, PI-5, EX-10; 13.3; WC-17, WC-41, WC-77, WC-81, WC-83, WC-89, WC-91, WC-93 | Earlier consumption keeps counting, also in what a cap leaves at a missed deadline | OD-3 | TEST | NONE |
| R-14 (A1, A2) | PI-3, EX-10; WC-10, WC-36 to WC-40, WC-79, WC-85, WC-93 | Strict 1/20 test on the parent; splitting does not avoid it | OD-3, OD-5 | TEST | NONE |
| R-15 (A1, A2) | PI-1, PI-5, EX-10; WC-11, WC-43, WC-53, WC-63, WC-65, WC-68, WC-75, WC-84, WC-85, WC-93 | Any missing participation evidence refuses the child, a missing gate operand also one that is in flight, and a miss it explains records `CAP_UNPROVEN` | OD-3 | TEST | NONE |
| R-16 | PI-6, PI-7; WC-12, WC-13 | Halved rate; exact pause bounds | OD-3 | TEST | NONE |
| R-17 (A2) | EX-7, EX-8, EX-9, EX-16, EX-18; WC-45, WC-58 to WC-60, WC-73 | Accepted authority, depth, retry and single attempt; the strict depth and CTR limits at decision and at execution | OD-2, OD-4 | TEST | NONE |
| R-18 | OB-1, OB-2, OB-3; WC-31, WC-35 | Exact satisfaction without discharge | OD-8 | TEST | NONE |
| R-19 (A2) | OB-2, EX-10; WC-15, WC-31, WC-32, WC-33, WC-34, WC-63, WC-69, WC-70, WC-81, WC-87, WC-88, WC-90 to WC-95 | A missed SS-2 deadline, judged by its half target, stays on record with a reason that is true of it and every other proven cause, beside an open KS-4 or SS-4 too | OD-8 | TEST | NONE |
| R-20 | OB-2; WC-15, WC-32 | A late fill is never on time | OD-8 | TEST | NONE |
| R-21 | FC-2, FC-8, CO-4; WC-16, WC-29, WC-30 | v1 goes first; a reduction proven under it is covered | OD-8 | TEST | BASE |
| R-22 (A1, A2) | FC-8, PI-8, EX-9, EX-10, EX-19; WC-17, WC-44, WC-48 to WC-52, WC-54, WC-65, WC-66, WC-78, WC-87 to WC-90, WC-93 to WC-95 | The proven integrity class goes first and keeps IR-5 for itself | OD-1, OD-2, OD-5 | TEST | BASE |
| R-23 | OB-4, OB-5; WC-26 | Recovery erases nothing and restores nothing | OD-8 | TEST | NONE |
| R-24 | ST-1, OB-6 | Partial fills leave opening and trailing inputs alone | OD-8 | TEST | NONE |
| R-25 | RD-7; WC-25 | Missing or contradictory history fails closed | `POSITION_UNPROVEN` | TEST | NONE |
| R-26 (A2) | CO-2, CO-3, CO-4, EX-10; WC-04, WC-08, WC-30, WC-77, WC-91 | Causal order; no trigger acts backwards | OD-7 | TEST | NONE |
| R-27 | VV-5 | Restart, day boundary and prefix stay stable | OD-7, OD-8 | TEST | NONE |
| R-28 | VV-3 | Engine and independent verifier agree | OD-7 | TEST | NONE |
| R-29 | RD-6, VV-4; WC-27 | Forged, duplicated or rehashed evidence is rejected | OD-7 | TEST | NONE |
| R-30 | VV-2, VV-5 | Exact arithmetic; old bytes unchanged | OD-8 | TEST | NONE |
| R-31 (A1, A2) | VV-6 | A complete synthetic reduction, then full closure, through the verifier | Only under an authorized construction; OD-8; positive only where every gate passes, OD-5, limits (a) and (b) of EX-9 included, OD-4 | TEST | NONE |
| R-32 | NA-2, NA-3, NA-6 | No production authority, admission or readiness | OD-2, OD-11, OD-12 | TEST | N/A |
| R-33 | EX-3, OB-4 | No zero crossing and no added exposure | OD-8 | TEST | NONE |
| R-34 | EX-7, OB-7; 13.4 | A remainder below the grid is never silently dropped | OD-8 | TEST | NONE |
| R-35 | FC-7, PI-5, PI-8 | Earlier participation and impact limits on full closure are not weakened | OD-3 | TEST | NONE |

### 14.3 Record E — `S1_PROTECTIVE_EXIT_METHOD_DECISION_V1` r1

| Id | Where | Meaning preserved | Boundary | Doc | Exec |
|---|---|---|---|---|---|
| E.A | EX-1, EX-2 | One taker method for eight classes on the one engine | Offline only; OD-6 | RULE | NONE |
| E.B | EX-2, EX-3, EX-4 | Contents and direction of an instruction; close-only | No native capability, no maker fallback; OD-6 | RULE | NONE |
| E.C | EX-5 | Obligation, attempt, outcome and exposure kept apart | An attempt never erases its obligation | RULE | NONE |
| E.D | EX-6, EX-7, OB-7 | Request per class; truncation; strictness kept | v1 history is not reread; OD-3, OD-4 | RULE | NONE |
| E.E | EX-11, EX-14 | Demand at the trigger, execution after latency on an eligible book; pending at the end | No trigger-price, stale or future fill | RULE | NONE |
| E.F (A2) | EX-12, EX-10 | Decision book and execution book qualified separately; at execution the splitting gate of every reference that has started by then is asked too | A failed admission is never hidden | RULE | NONE |
| E.G (A1, A2) | EX-8, EX-9 | Strict size bound on the request, apart from the fill cap: on every nonurgent child, at decision and at execution | Never on the request of a STOP or MAX_HOLD, which PRDV4 §1.12 Mechanism 2 excepts, or of a proven integrity-class attempt; stop before construction if the readings cannot be produced and consumed without changing an accepted rule; OD-4 | RULE | NONE |
| E.H | EX-13, NA-7 | Accepted fill arithmetic, unchanged and rebuilt independently | No calibration, no venue claim | RULE | NONE |
| E.I | EX-5, EX-14, OB-3 | Five outcomes; only verified fills count | Pending proves nothing | RULE | NONE |
| E.J | EX-15 | One book per attempt; the simulated remainder is cancelled at once | PRDV4 §7.7 is not implemented; OD-6 | RULE | NONE |
| E.K | EX-16 | One attempt; 30 s after a missing book or proven outage, not a general gap | No scheduler, no universal spacing | RULE | NONE |
| E.L (A2) | EX-17, CO-4, EX-10 | Stronger arrivals wait for the real outcome of the attempt in flight; the gate of a reference they start can make that outcome a refusal, and they take no cause out of a missed deadline | OD-10; unrepresentable cancellation fails closed | RULE | NONE |
| E.M (A1) | PI-1, PI-2, PI-3, PI-4, PI-5, PI-6, PI-7, PI-8 | Adopted participation and impact rules, with record R's extension | OD-3; IR-5 is not widened, the EX-9 request rule reaches only the class IR-5 reaches, and no class is exempt from the EX-10 gate | RULE | NONE |
| E.N (A1, A2) | EX-6, EX-10, EX-12, EX-17, PI-2, PI-3 | The 1% splitting rule is separate from the 5% rule: the 1/100 gate on the parent quantity and frozen ADV of each reference, implied wherever the 1/20 test applies, binding nonurgent derivation, nonurgent execution and integrity-class admission alike | Blocked until constructible, and a miss behind it records the reason EX-10 names, with every other proven cause beside it; OD-3, OD-5 | RULE | NONE |
| E.O | EX-18, EX-19 | DEC-1 for every attempt and fill; integrity evidence on top | OD-2; no production authority | RULE | NONE |
| E.P | ST-14, ST-15, OB-3, OB-4, OB-5, OB-6 | Stop, reduction and exit fit together without weakening each other | OD-8 | RULE | NONE |
| E.Q | VV-1, VV-2, VV-3, VV-4, VV-5 | New versions and an independent rebuild of the whole exit | OD-7, OD-8 | RULE | NONE |
| E.R | VV-6; rows E-01 to E-40 | The 40 requirements bind the construction | OD-8 | RULE | N/A |
| E.S | 0.1, 12.1, NA-1, NA-2, NA-3, NA-4, NA-5 | Only the offline exit reading is decided | OD-1, OD-2, OD-3, OD-5, OD-6; the freeze of #461 is history | LIMIT | N/A |
| E-01 (A1, A2) | EX-1, EX-6, EX-9, EX-10; WC-44, WC-48, WC-49, WC-56, WC-57 | Each of the eight classes exits as its rule says | OD-8 | TEST | NONE |
| E-02 | EX-3 | LONG sells and SHORT buys | OD-8 | TEST | BASE |
| E-03 | EX-3, EX-4, RD-7 | Verified position; zero is never crossed | `POSITION_UNPROVEN` | TEST | NONE |
| E-04 | EX-3, OB-4 | No increase and no reversal | OD-8 | TEST | NONE |
| E-05 | RD-3, EX-11; WC-05 | A demand due at once still fills only through an eligible book | OD-8 | TEST | NONE |
| E-06 | EX-11 | Exact latency and book eligibility bounds | OD-7, OD-8 | TEST | BASE |
| E-07 (A2) | EX-9, EX-10, EX-12; WC-20, WC-59, WC-60, WC-74, WC-87 | Both books bound by identity, each with its own depth and CTR test for a nonurgent child, and the splitting gate asked again at execution | OD-4, OD-8 | TEST | NONE |
| E-08 (A2) | EX-9, EX-12, EX-13, EX-19; WC-46, WC-72 | A missing, invalid, crossed or unauthenticated book is refused, for a STOP or MAX_HOLD too | OD-3 | TEST | BASE |
| E-09 (A2) | EX-9, EX-13; WC-72 | The accepted spread limit holds at its bound, for a STOP or MAX_HOLD too | OD-8 | TEST | BASE |
| E-10 (A1, A2) | EX-7, EX-8, EX-9; 13.4; WC-20, WC-44, WC-45, WC-56 to WC-59, WC-61, WC-62, WC-72, WC-73, WC-87 to WC-89, WC-92 | Every nonurgent request stays strictly inside the size bound, at decision and at execution; equality fails. The bound does not apply to the request of a STOP, MAX_HOLD or proven integrity-class attempt | OD-4 | TEST | NONE |
| E-11 (A1, A2) | EX-8, EX-9; WC-44, WC-45, WC-56 to WC-58, WC-60, WC-62, WC-64, WC-72, WC-73, WC-88, WC-92, WC-95 | CTR evidence for every nonurgent request, at decision and at execution; no substitute for depth. It does not apply to the request of a STOP, MAX_HOLD or proven integrity-class attempt | OD-4 | TEST | NONE |
| E-12 (A1, A2) | EX-8, EX-9, EX-13; WC-44, WC-48, WC-56, WC-72, WC-88 | The fill model's depth cap is enforced on its own, on every class's fill | OD-8 | TEST | BASE |
| E-13 | EX-13 | Slippage, price and fee are rebuilt exactly | OD-8 | TEST | BASE |
| E-14 | EX-14, RD-6 | A full fill is attributed correctly | OD-8 | TEST | NONE |
| E-15 (A1) | EX-6, EX-14, EX-15; WC-18, WC-44 | A partial fill and its cancelled remainder are recorded | OD-6 for any venue meaning | TEST | BASE |
| E-16 (A2) | EX-10, EX-14; WC-72, WC-74, WC-87 | Rejected and unfilled attempts create no fill | OD-8 | TEST | BASE |
| E-17 (A2) | EX-10, EX-14, EX-16; WC-28, WC-80 | A pending attempt carries over unchanged, across the start of a reference too | OD-8 | TEST | BASE |
| E-18 | EX-16; WC-19 | Exact 30-second bounds where the wait applies | OD-8 | TEST | BASE |
| E-19 | EX-16; WC-18 | The wait is never a universal spacing | OD-8 | TEST | NONE |
| E-20 | FC-1, EX-16; WC-21 | Never two attempts in flight | OD-8 | TEST | BASE |
| E-21 (A2) | EX-9, EX-10, EX-17; WC-21, WC-61, WC-74 to WC-76, WC-78, WC-87, WC-89, WC-90 | A stronger trigger during an attempt is handled without loss; the attempt keeps the limits of its own class and meets the gate of a reference that the trigger starts, and the obligation it serves keeps the causes of its own miss | OD-7, OD-10 | TEST | NONE |
| E-22 (A2) | EX-6, EX-9, EX-16, FC-8; WC-16, WC-29, WC-47, WC-56, WC-57, WC-72, WC-78 | v1 precedence, its whole-position request and its historical retry are unchanged | OD-8 | TEST | BASE |
| E-23 (A2) | EX-18; WC-22, WC-72 | DEC-1 validity, expiry and revocation bind | OD-2 | TEST | BASE |
| E-24 (A1, A2) | PI-8, EX-9, EX-19; WC-23, WC-46, WC-55, WC-62, WC-73 | IR-5 applies only with integrity proof | OD-1, OD-2 | TEST | BASE |
| E-25 (A1, A2) | PI-3, PI-4, PI-5, EX-10; WC-17, WC-37, WC-38, WC-51, WC-67, WC-81 to WC-85, WC-87, WC-89, WC-90, WC-93 | Shared consumption and exact applicability; a proven cap that binds a missed deadline is a cause of it, behind the splitting gate and beside an open KS-4 or SS-4 too | OD-3 | TEST | NONE |
| E-26 | PI-7; WC-12 | Below, at and above 1% impact | OD-3 | TEST | NONE |
| E-27 | PI-7; WC-13 | The pause ends exactly at 300 s | OD-8 | TEST | NONE |
| E-28 | PI-7; WC-14 | Missing impact evidence keeps blocking | No inferred expiry | TEST | NONE |
| E-29 | EX-7, OB-7; 13.4 | Exact truncation and a visible remainder | OD-8 | TEST | NONE |
| E-30 | OB-1, OB-3; WC-31, WC-35 | Satisfied is not discharged | OD-8 | TEST | NONE |
| E-31 | ST-1, RD-2, FC-3, OB-6 | Stop and reduction anchors never move | OD-8 | TEST | NONE |
| E-32 (A2) | OB-2, EX-10; WC-15, WC-33, WC-63, WC-65, WC-66, WC-69 to WC-71, WC-81 to WC-83, WC-86 to WC-95 | A missed deadline is permanent, with a reason that is true of it and every other proven cause | OD-8 | TEST | NONE |
| E-33 (A2) | CO-1, CO-3, CO-4, EX-10; WC-04, WC-30, WC-77, WC-91 | Causal precedence at one instant | OD-7 | TEST | NONE |
| E-34 (A1, A2) | EX-6, EX-10, EX-12, EX-17, PI-2; WC-10, WC-24, WC-36 to WC-43, WC-48 to WC-54, WC-63 to WC-68, WC-70, WC-71, WC-74 to WC-82, WC-84 to WC-88, WC-90 to WC-95 | Further splitting duties stay enforced: the strict 1/100 gate on the parent quantity and frozen ADV of each reference, fixed for the reference and never avoided, on nonurgent derivation, nonurgent execution and integrity-class admission alike; a miss behind the gate records the reason EX-10 names, with every other proven cause beside it | OD-3, OD-5 | TEST | NONE |
| E-35 | VV-3, VV-4; WC-27 | The independent verifier rejects altered evidence | OD-7 | TEST | NONE |
| E-36 | VV-5 | Deterministic replay and stable prefixes over several days | OD-7, OD-8 | TEST | NONE |
| E-37 | VV-2 | Accepted bytes unchanged | Any change to them is refused | TEST | BASE |
| E-38 (A1, A2) | VV-6; WC-36 to WC-95 | Complete supported synthetic paths, positive and negative | Only under an authorized construction; OD-8; positive only where every gate passes, OD-5, limits (a) and (b) of EX-9 included for a nonurgent child, OD-4 | TEST | NONE |
| E-39 | EX-2, EX-15, EX-17 | No invented venue capability or acknowledgment | OD-6 | TEST | N/A |
| E-40 | NA-2, NA-3, NA-6 | No production admission, authority or readiness | OD-2, OD-11, OD-12 | TEST | N/A |

### 14.4 The 103 requirements under amendment A1

Every requirement keeps its meaning except as stated here. `AMENDED_MB1` and `AMENDED_MB2` change what the construction
must show, by EX-9 or EX-10. `CLARIFIED` keeps the requirement and adds a case or reading that the construction must
also show. `UNCHANGED` is untouched by A1.

| Id | Disposition | What the construction must show from the A1 adoption merge | Witnesses |
|---|---|---|---|
| E-10 | AMENDED_MB1 | Every request of a class that the strict bound reaches stays strictly inside it, and equality fails. The request of a proven integrity-class attempt is the whole Rem(t) and is not refused or cut by the bound | WC-44 against WC-45 and WC-20 |
| E-11 | AMENDED_MB1 | CTR evidence wherever the CTR reading applies, never as a substitute for depth. A missing or failing reading never refuses a proven integrity-class request | WC-44 against WC-45 |
| E-34 | AMENDED_MB2 | The splitting gate of EX-10: the parent quantity and frozen ADV of each reference, strict at ADV / 100, decided once per reference, never re-tested or avoided; an unproven operand, or an applicable gate with no compliant construction, derives no nonurgent child and admits no attempt of a proven integrity-class obligation to the fill model from the reference's start, while that obligation's demand stays the whole Rem(t) and it stays open | WC-10, WC-24, WC-36 to WC-43, WC-48 to WC-54 |
| R-12 | CLARIFIED | The gate makes no budget. With two references each gate holds from its own start against the one F(t), for the integrity class as for nonurgent children | WC-41, WC-42, WC-52 |
| R-13 | CLARIFIED | Fills made before a full-closure gate blocked keep counting | WC-41 |
| R-14 | CLARIFIED | The 1/20 test as before, and beside it the 1/100 test on the same operands. A P-B answer for a parent above ADV / 100 is conditional arithmetic | WC-10, WC-36 to WC-40 |
| R-15 | CLARIFIED | A missing ADV or unit also leaves the gate unproven, which refuses the nonurgent child and the admission of an integrity-class attempt | WC-43, WC-53 |
| R-22 | CLARIFIED | The proven integrity class keeps IR-5 and, under IR-2 proof, the EX-9 request rule, and nothing more: the splitting gate of EX-10 binds its execution admission | WC-17, WC-44, WC-48 to WC-52, WC-54 |
| R-31 | CLARIFIED | A positive synthetic path needs every gate to pass: parent quantities at or below their frozen ADV / 100, or a compliant splitting construction | VV-6 |
| E-01 | CLARIFIED | The proven integrity class exits as the amended EX-6, EX-9 and EX-10 say | WC-44, WC-48, WC-49 |
| E-12 | CLARIFIED | The fill model's depth cap binds every class's fill, the integrity class's included, and never answers the splitting gate | WC-44, WC-48 |
| E-15 | CLARIFIED | After an integrity-class partial fill the obligation stays open, and the next admitted attempt asks for the whole new Rem(t) | WC-44 |
| E-24 | CLARIFIED | The EX-9 request rule, like IR-5, needs IR-2 proof and relaxes no book requirement | WC-23, WC-46, WC-55 |
| E-25 | CLARIFIED | Exact applicability includes the 1/100 gate | WC-37, WC-38, WC-51 |
| E-38 | CLARIFIED | The supported paths include WC-36 to WC-55; a path is positive only where every gate passes | VV-6 |

`UNCHANGED`, 88 requirements:

- record T: T-01 to T-28;
- record R: R-01 to R-11, R-16 to R-21, R-23 to R-30, R-32 to R-35;
- record E: E-02 to E-09, E-13, E-14, E-16 to E-23, E-26 to E-33, E-35 to E-37, E-39, E-40.

Totals: 3 amended, 12 clarified and 88 unchanged, which is 103, each exactly once.

### 14.5 The 103 requirements under amendment A2

Every requirement keeps the meaning it has after A1, except as stated here. `AMENDED_EX9` and `AMENDED_EX10` change what
the construction must show, by EX-9 or EX-10. `CLARIFIED` keeps the requirement and adds a case or reading that the
construction must also show. `UNCHANGED` is untouched by A2.

| Id | Disposition | What the construction must show from the A2 adoption merge | Witnesses |
|---|---|---|---|
| E-10 | AMENDED_EX9 | Every nonurgent request lies strictly inside the bound at decision and again at execution, and a request that fails at execution is refused, not resized. A STOP or MAX_HOLD request is the whole remaining position, under the scoped exception of PRDV4 §1.12 Mechanism 2, and a proven integrity-class request the whole Rem(t); the bound neither cuts nor refuses either | WC-58, WC-59, WC-61, WC-62, WC-73, WC-87, WC-89 and WC-92 against WC-56, WC-57, WC-72, WC-88 and WC-44 |
| E-11 | AMENDED_EX9 | A qualified CTR reading for every nonurgent request at both instants; without one the request does not pass. A missing or failing reading refuses no STOP, MAX_HOLD or proven integrity-class request | WC-58, WC-60, WC-62, WC-64, WC-73, WC-92 and WC-95 against WC-56, WC-57, WC-72, WC-88 and WC-44 |
| E-34 | AMENDED_EX10 | The gate as A1 has it, which now also binds the execution admission of a nonurgent child that is in flight when a reference starts. A miss behind it has `ENGINE_UNREPRESENTABLE` as a cause where it is proven to apply and no compliant construction is proven, and `CAP_UNPROVEN` where it is unproven, in the order of EX-10, with the gate result of each reference and every other proven cause bound to the record | WC-63 to WC-68, WC-70, WC-71, WC-74 to WC-82, WC-84 to WC-88, WC-90 to WC-95 |
| T-26 | CLARIFIED | The supported STOP paths include one on a book too thin for the whole request | WC-56 |
| R-12 | CLARIFIED | The gate of a second reference holds from that reference's own start, for a child in flight as well, and makes no budget | WC-74, WC-76 |
| R-13 | CLARIFIED | A fill that precedes the start of a reference stands and keeps counting, behind that reference's gate and in what a cap leaves at a missed deadline | WC-77, WC-81, WC-83, WC-89, WC-91, WC-93 |
| R-14 | CLARIFIED | Both tests stay on the parent quantity, strict at equality, when a child is in flight and when a cap is judged at a deadline | WC-79, WC-85, WC-93 |
| R-15 | CLARIFIED | A miss that missing ADV, volume, unit or conversion evidence explains records `CAP_UNPROVEN`, for the integrity class where the gate is what is unproven. A gate that such evidence leaves unproven also refuses a child in flight, and an unproven allowance is never read as zero | WC-63, WC-65, WC-68, WC-75, WC-84, WC-85, WC-93 |
| R-17 | CLARIFIED | The accepted depth behaviour of a reduction child includes the strict bound and its CTR reading, at decision and at execution, whatever a STOP may ask for on the same book | WC-45, WC-58 to WC-60, WC-73 |
| R-19 | CLARIFIED | The reason of an SS-2 miss was true by D_ss2: a gate or cap that starts later does not explain it, one that stood by then does, and a deadline that is met takes no reason. A KS-4 or SS-4 that is open takes no cause out of that miss | WC-63, WC-69, WC-70, WC-81, WC-87, WC-88, WC-90 to WC-95 |
| R-22 | CLARIFIED | A miss of the proven integrity class can record `CAP_UNPROVEN`, for an unproven gate only and after every accepted reason but the last. It brings the class no participation cap. A trigger of the class that starts a reference brings that reference's gate to a nonurgent child in flight. The exemption of the class covers its own demand, attempts and misses, and nothing of a nonurgent obligation open beside it | WC-65, WC-66, WC-78, WC-87 to WC-90, WC-93 to WC-95 |
| R-26 | CLARIFIED | A reference binds from its own start: it withdraws no fill that precedes it, and where the order of the two cannot be proven nothing is admitted | WC-77, WC-91 |
| R-31 | CLARIFIED | A positive synthetic path also passes limits (a) and (b) at decision and at execution, on synthetic readings that qualify no source | VV-6 |
| E-01 | CLARIFIED | Each class exits under the depth limits that EX-9 gives it | WC-56, WC-57 |
| E-07 | CLARIFIED | The depth and CTR tests of a nonurgent child are bound to the decision book and, separately, to the execution book. At execution the gate of every reference that has started by then is asked as well | WC-59, WC-60, WC-74, WC-87 |
| E-08 | CLARIFIED | The exception for a STOP or MAX_HOLD request lifts no condition on the book | WC-72 |
| E-09 | CLARIFIED | The spread limit binds an attempt whose request the exception covers | WC-72 |
| E-12 | CLARIFIED | For STOP and MAX_HOLD, whose requests limits (a) and (b) do not reach, the fill model's depth cap still bounds the fill, as it does for the proven integrity class | WC-56, WC-72, WC-88 |
| E-16 | CLARIFIED | A child that a gate refuses at its execution creates no fill and no fee, like any refused attempt | WC-72, WC-74, WC-87 |
| E-17 | CLARIFIED | The start of a reference neither rejects nor cancels a pending child; its gate is asked when the child would execute | WC-80 |
| E-21 | CLARIFIED | A child in flight keeps the limits of its own class when a stronger obligation arrives; only the next attempt changes class. If the arrival starts a reference, the child also needs that reference's gate to pass at its execution. The missed deadline of the obligation it serves keeps its own causes | WC-61, WC-74 to WC-76, WC-78, WC-87, WC-89, WC-90 |
| E-22 | CLARIFIED | The accepted whole-position request and retry of v1 hold on a thin book and without a CTR reading. A v1 trigger starts no reference and brings no gate | WC-47, WC-56, WC-57, WC-72, WC-78 |
| E-23 | CLARIFIED | DEC-1 binds an attempt whose request the exception covers | WC-72 |
| E-24 | CLARIFIED | An unproven integrity trigger leaves a nonurgent attempt under limits (a) and (b). It can use neither A1's exemption nor the exception for a STOP | WC-62, WC-73 |
| E-25 | CLARIFIED | The applicability of P-A and P-B decides which of them can be a cause at all. A proven one that allows less than was still owed at a missed deadline is a cause, behind the gate and beside an open KS-4 or SS-4 too; missing evidence gives `CAP_UNPROVEN` instead; and an allowance behind the gate still permits no child | WC-67, WC-81 to WC-85, WC-87, WC-89, WC-90, WC-93 |
| E-32 | CLARIFIED | The permanent record names one true reason as EX-10 orders them, keeps every other proven cause beside it, and keeps all of them after a later discharge | WC-63, WC-65, WC-66, WC-69 to WC-71, WC-81 to WC-83, WC-86 to WC-95 |
| E-33 | CLARIFIED | At one timestamp the proven order of a fill and the start of a reference decides whether the gate binds the child | WC-77, WC-91 |
| E-38 | CLARIFIED | The supported paths include WC-56 to WC-95 | VV-6 |

`UNCHANGED`, 75 requirements:

- record T: T-01 to T-25, T-27, T-28;
- record R: R-01 to R-11, R-16, R-18, R-20, R-21, R-23 to R-25, R-27 to R-30, R-32 to R-35;
- record E: E-02 to E-06, E-13 to E-15, E-18 to E-20, E-26 to E-31, E-35 to E-37, E-39, E-40.

Totals: 3 amended, 25 clarified and 75 unchanged, which is 103, each exactly once.

## 15. Provenance and checks

> **Status: REFERENCE.**

### 15.1 How this document was made

- **Author.** The text of this document and of phase map section 25 was written by Claude Code writer sessions running
  `claude-opus-5-5`, with no subagent: the construction session, and one repair session after the first independent
  audit. That model is the only material author of this candidate's text. The human decided the methods.
- **Sources.** Both sessions worked from the three records of section 1 and from accepted text at the base. The repair
  took the audit's two findings as requirements and wrote its own correction: the coverage condition of section 2,
  RD-2, FC-2, FC-8 and CO-4, and the deadline tests of OB-2, with their effects in sections 10, 11, 13 and 14. An
  earlier adoption candidate, pull request #468, was closed without merge; its text was not opened for this work.
- **What is shared with the records.** Method identifiers, state and obligation names, requirement ids, formulas and
  constants. These are the approved content, and changing them would change it. The prose is new.
- **Self-review.** The author's own checks are not an independent audit.

### 15.2 Base

Base of this change: `main` f11c5ebb160fe9705cadcf3bb86a628213f9aa44 (tree efd6cf8013f53a6d54e749ed618615318291a911).

| File | Base blob | At the head of this change |
|---|---|---|
| `docs/PRDV4_MULTI_MARKET_CRYPTO.md` | `455cdc1c988ad2d4af2767f0233c4e9cc6406316` | Unchanged |
| `docs/crypto_core/s1_approved_doctrine_adoption_v1.md` | `d351b4fb0f92e03ab96e11f71708b733f9c3cb16` | Unchanged |
| `docs/crypto_core/s1_protective_nonurgent_method_doctrine_adoption_v1.md` | `17e7e6eb4aba8a501aa7e84d5582bcb065da2ec0` | Unchanged |
| `docs/crypto_core/s1_hd04_pe1_method_doctrine_adoption_v1.md` | `b7ea2363b76f27ef20e8d3a7269eb26be94d6ef2` | Unchanged |
| `src/crypto_core/validation/historical_execution_economics.py` | `00dcb2d72af8a0e17f86d2279303cc2c9b7df60a` | Unchanged |
| `src/crypto_core/validation/historical_position_management_policy.py` | `ef97546833d75ee589dbb90858795316c24393ad` | Unchanged |
| `src/crypto_core/validation/governed_paper_protective_ledger.py` | `c80fd61e5eda8211e4ebb7acd9d6e695cc8b3c18` | Unchanged |
| `src/crypto_core/validation/governed_paper_protective_authority.py` | `ac7ce24f6437bda03c6a0925f01eec37168653dc` | Unchanged |
| `src/crypto_core/validation/governed_paper_entry_safety.py` | `107f7376fb7b80d1deca5bd46622b05ff72a2fa7` | Unchanged |
| `docs/crypto_core/paper_trading_phase_map.md` | `a6c630817f29a5839de2d8a110c21d592ce528c7` | The base bytes, then section 25 |

### 15.3 Checks

| Id | Check | Required result |
|---|---|---|
| V-01 | Record digests and counts | Section 1 matches: 44 clauses and 103 requirements |
| V-02 | Trace | Each of the 147 ids has exactly one row; every cited rule, case, dependency and limit exists |
| V-03 | Formulas and numbers | Every value of section 13 is reproduced by exact rational arithmetic |
| V-04 | Citations | Every cited line exists at the base and says what is cited |
| V-05 | Direct reuse | No shared prose with the records beyond what 15.1 names. This check supports the claim of independent wording; it does not prove it |
| V-06 | Changed paths | This document and the phase map only |
| V-07 | Phase map | The base bytes are an exact prefix of the new file |
| V-08 | Format | `git diff --check` is clean and relative links resolve |
| V-09 | Exact-head CI and independent audit | As section 0.1 requires; no self-review replaces them |

### 15.4 Amendment A1: authorship, base and checks

- **Author.** The text of A1 and of phase map section 26 was written by Claude Code writer sessions running
  `claude-opus-5-5`, with no subagent: the construction session, and one repair session after the first independent
  audit. That model is the only material author of A1's text. The human decided the methods (section 1.1).
- **Sources.** Both sessions worked from the decision of section 1.1, the controller's statement of what it requires and
  accepted text at the base. These are requirement evidence; none of their prose was copied as doctrine. No other
  candidate text of A1 exists: one earlier dispatch of the construction, and one of the repair, stopped before writing
  anything. The repair took the audit's one finding as a requirement, together with the controller's reading that the
  decision grants no exemption from splitting, and wrote its own correction: the splitting gate of EX-10 binds the
  execution admission of a proven integrity-class attempt, never its request, with the effects listed in section 0.4.
  No other auditor report, advisory output or rejected candidate was used.
- **Self-review.** The author's own checks are not an independent audit.

Base of A1: `main` ca8be9d5d31086cbbdd18d96468426556cbb725a (tree 6326345cadd809f227618b69ae90a6a87a829e02).

| File | Base blob | At the head of A1 |
|---|---|---|
| `docs/crypto_core/s1_unified_protective_doctrine_adoption_v2.md` | `6f45e1ed8f50e21795dd008a86713ed662e79a83` | Amended in place, as section 0.4 lists |
| `docs/crypto_core/paper_trading_phase_map.md` | `34770b0949fc6f77ec46e7b72d1df34fbbe8798e` | The base bytes, then section 26 |
| `docs/PRDV4_MULTI_MARKET_CRYPTO.md` | `455cdc1c988ad2d4af2767f0233c4e9cc6406316` | Unchanged |
| `docs/crypto_core/s1_approved_doctrine_adoption_v1.md` | `d351b4fb0f92e03ab96e11f71708b733f9c3cb16` | Unchanged |
| `docs/crypto_core/s1_protective_nonurgent_method_doctrine_adoption_v1.md` | `17e7e6eb4aba8a501aa7e84d5582bcb065da2ec0` | Unchanged |
| `docs/crypto_core/s1_hd04_pe1_method_doctrine_adoption_v1.md` | `b7ea2363b76f27ef20e8d3a7269eb26be94d6ef2` | Unchanged |
| `src/crypto_core/validation/historical_execution_economics.py` | `00dcb2d72af8a0e17f86d2279303cc2c9b7df60a` | Unchanged |
| `src/crypto_core/validation/governed_paper_protective_ledger.py` | `c80fd61e5eda8211e4ebb7acd9d6e695cc8b3c18` | Unchanged |

The companion, HC-11, HD-04 and PRDV4 blobs, and those of the source files, are the ones of section 15.2, so line
numbers into them read the same at both bases.

| Id | Check | Required result |
|---|---|---|
| V-A1-01 | Decision text | The digest of section 1.1 recomputes from its one line |
| V-A1-02 | Dispositions | Section 14.4 places each of the 103 requirements exactly once |
| V-A1-03 | Thresholds | The values of EX-10, 13.7 and WC-36 to WC-55 recompute by exact rational arithmetic, equality included |
| V-A1-04 | Decision scenarios | Integrity and other classes, positive, equality and adjacent negative cases give the results of 13.7 |
| V-A1-05 | No competing reading | No superseded sentence of section 0.4 is still stated as binding elsewhere in this document |
| V-A1-10 | Splitting reach | No passage of this document or of phase map section 26 exempts any class from the EX-10 gate or lets an integrity-class attempt reach the fill model while a gate of its schedule applies without a compliant construction or is unproven |
| V-A1-06 | Citations | Every line that section 11.1 cites exists at the base and says what is cited |
| V-A1-07 | Changed paths and phase map | This document and the phase map only; the base bytes of the phase map are an exact prefix of the new file |
| V-A1-08 | Format | `git diff --check` is clean, tables keep their columns and relative links resolve |
| V-A1-09 | Exact-head CI and independent audit | As section 0.4 requires; no self-review replaces them |

### 15.5 Amendment A2: authorship, base and checks

- **Author.** The text of A2, of its exception in PRDV4 and of phase map section 27 was written by Claude Code writer
  sessions running `claude-opus-5-6`, with no subagent: the construction session, and two repair sessions, one after
  each of the first two independent audits. That model is the only material author of A2's text. The human decided the
  methods (section 1.2).
- **Sources.** All three sessions worked from the decision of section 1.2, the controller's task and validation demands,
  the records of section 1, and accepted text and source at the base. The first repair took the first audit's three
  findings, as the controller relayed them, and the human's clarification as requirements and wrote its own correction:
  the exception in PRDV4, the gate on a child in flight, and the causes that stay beside the gate. The second repair
  took the one blocking finding of the second audit and its remark on phase map section 27, both read in that audit's
  report, and wrote its own correction too: the exemption of a KS-4 or SS-4 is its own and leaves the miss of another
  obligation its causes (EX-10). Section 0.5 lists the effects of both. These are requirement evidence; none of their
  prose was copied as doctrine. Identifiers, state and reason names, formulas and constants are shared with them on
  purpose, and so are the figures of the audits' own examples, which WC-56, WC-74, WC-81 and WC-87 use. No rejected
  candidate and no other auditor text was used.
- **Self-review.** The author's own checks are not an independent audit.

Base of A2: `main` 64605d95ba636cd12b216b4c8242b2d1d63d1fe0 (tree a9ba54e225bf3d447eab6ce2ca7959fd7e339d1c).

| File | Base blob | At the head of A2 |
|---|---|---|
| `docs/crypto_core/s1_unified_protective_doctrine_adoption_v2.md` | `124f45a70b57cf5fcae9d67a8ffd1af108b9055f` | Amended in place, as section 0.5 lists |
| `docs/crypto_core/paper_trading_phase_map.md` | `bb7ef0b91b60b9cbb4c7683564ed4a939eeef2c0` | The base bytes, then section 27 |
| `docs/PRDV4_MULTI_MARKET_CRYPTO.md` | `455cdc1c988ad2d4af2767f0233c4e9cc6406316` | Every base line, in order, with three added passages as section 0.5 lists |
| `docs/crypto_core/s1_approved_doctrine_adoption_v1.md` | `d351b4fb0f92e03ab96e11f71708b733f9c3cb16` | Unchanged |
| `docs/crypto_core/s1_protective_nonurgent_method_doctrine_adoption_v1.md` | `17e7e6eb4aba8a501aa7e84d5582bcb065da2ec0` | Unchanged |
| `docs/crypto_core/s1_hd04_pe1_method_doctrine_adoption_v1.md` | `b7ea2363b76f27ef20e8d3a7269eb26be94d6ef2` | Unchanged |
| `src/crypto_core/validation/historical_execution_economics.py` | `00dcb2d72af8a0e17f86d2279303cc2c9b7df60a` | Unchanged |
| `src/crypto_core/validation/governed_paper_protective_ledger.py` | `c80fd61e5eda8211e4ebb7acd9d6e695cc8b3c18` | Unchanged |

The base blobs of PRDV4 and of the five unchanged files are the ones of sections 15.2 and 15.4, so line numbers into
them read the same at all three bases. At the head of A2 the lines of PRDV4 after line 249 stand lower, by the lines
added above them.

| Id | Check | Required result |
|---|---|---|
| V-A2-01 | Decision evidence | The digests of section 1.2 recompute: those of the two replies from the words quoted there, those of the proposal and of the later question from the relayed texts |
| V-A2-02 | Dispositions | Section 14.5 places each of the 103 requirements exactly once, and its amended and clarified ids are exactly those that WC-56 to WC-95 and VV-6 bear on |
| V-A2-03 | Values | The bounds, remainders, allowances and thresholds of 13.8 recompute by exact rational arithmetic, equality included |
| V-A2-04 | Class scope | Every passage gives each of the eight classes the same answer for limits (a) to (d) as the table of EX-9, and the text of PRDV4 gives a STOP or MAX_HOLD request the same answer |
| V-A2-05 | Order of reasons | The seven accepted reasons keep their order; `CAP_UNPROVEN` for the integrity class takes only cases that would otherwise record the last one |
| V-A2-06 | No competing reading | No passage that section 0.5 supersedes is still stated as binding elsewhere in this document or in phase map section 27 |
| V-A2-07 | Citations | Every line that A2 cites exists at the base and says what is cited |
| V-A2-08 | Direct reuse | No shared prose with the proposal, the controller's tasks or the second audit's report beyond what the sources above name. This check supports the claim of independent wording; it does not prove it |
| V-A2-09 | Changed paths, phase map and PRDV4 | This document, the phase map and PRDV4 only; the base bytes of the phase map are an exact prefix of the new file; PRDV4 keeps every base line in order |
| V-A2-10 | Format | `git diff --check` is clean, tables keep their columns and relative links resolve |
| V-A2-11 | Exact-head CI and independent audit | As section 0.5 requires; no self-review replaces them |
| V-A2-12 | Child in flight | No passage lets a nonurgent child execute while the gate of a reference that has started applies without a compliant construction or is unproven, and none withdraws an earlier fill or invents a cancellation |
| V-A2-13 | Concurrent causes | No passage denies a proven cause because another one is true or because a KS-4 or SS-4 is open, none lets a participation cap, limit (a) or limit (b) bind an attempt or a miss of the integrity class, and none calls a cap binding on an assumed child or an unproven operand |
