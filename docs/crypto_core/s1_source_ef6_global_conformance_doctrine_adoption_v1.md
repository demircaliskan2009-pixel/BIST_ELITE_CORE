# S1 source to EF-6 segment-global conformance doctrine adoption V1

## 1. Decision and effect

Contract `S1_AUTHENTICATED_SOURCE_TO_EF6_PROVENANCE_SEGMENT_GLOBAL_V1` defines how a later construction proves that an
EF-6 out-of-sample result came from authenticated source captures, and that no capture of the same evidence chain holds
a record that would have changed it. Scope: `LIMITED_S1_PAPER_V1`, class `S1_INTRADAY`, `FAMILY_B`, offline, one
instrument, runs without position management.

The central rule is one sentence. **A segment is accepted as a whole or not at all: its run is repeated once over
everything the chain's captures know, and every record it selected and every result it booked, from its first instant to
its last, must be the same.** What happened to one order is a note. It never decides the segment.

This record and its phase-map entry are prospective. They take effect only after the protected independent audit, the
required exact-head CI, the human's exact-head merge authorization, the merge and the post-merge check of the accepted
bytes. Until then accepted main governs. The record builds nothing, qualifies no source, admits no strategy and changes
no earlier result, digest or decision. It sets no trading rule, threshold or market model.

Where this record and a higher authority differ, the higher one prevails: first [PRDV4], then the accepted adoption
records led by the [Companion], then this record. Accepted code keeps its behavior.

## 2. Authority and provenance

| Field | Value |
|---|---|
| Base | `main` `15e1c41ce908ca3019909e69b5f5adbace64fe4e`, tree `f40913738b083bc9e8c443646bac0e41335faec8` |
| Method question | `Sentinel_9831b29cacdc8191ba5f909d75f96555`, 2027-01-01T11:44:45.503696Z, quoted below |
| Method approval | The owner's "Onaylıyorum" ("I approve"), `Sentinel_8355f7dda15c81918f575a0aa885a9a0`, 2027-01-01T12:06:57.317348Z |
| New architecture | Agreed by the owner at `Sentinel_594dad44ba00819191a5a6688ea7b7f9`, after the earlier candidate was rejected |
| This candidate | The owner's "Tamam o zaman onay veriyorum gerekeni yap" ("All right, then I approve, do what is needed"), `Sentinel_06da3c73b18c8191b883d2825d69e0e8`, 2027-01-02T00:48:48+03:00, in answer to `Sentinel_f8e7229e70b48191878d1dbdc6397480` |
| Relay | All of these reached the author through the controller's dispatch files. No repository mechanism authenticates them, and this record claims no signature |
| Earlier candidate | PR #478, head `a4989ec587b536843f1fca2108950050f9f84a36`, closed unmerged. Its audits' findings are used here as evidence. None of its text is |

The method question, verbatim:

> C1–C7’den sonraki en değerli mimari boşluğu bulduk: gerçek piyasa verisinin kaynağından başlayıp EF-6 backtest/OOS
> sonucuna kadar doğrulanabilir bağlantısı henüz yok. Ücretsiz veri önceliğini koruyarak bu bağlantıyı tek ürün PR’ında
> kurmayı öneriyorum. Kararımız: sadece offline, kaynak-bağımsız doğrulama; mevcut L2/50, zaman, funding, maliyet ve risk
> kuralları aynen kalacak. Eski sonuçlar değişmeyecek, sentetik testler gerçek veri kanıtı sayılmayacak, kaynak
> yeterliliği ve gerçek paper ayrı bekleyecek. Bu bir rutin yetki sorusu değil, yeni mimari sözleşmenin yöntem kararı. Bu
> sınırı kabul ediyor musun?

It approves: offline, source-neutral verification only; the existing L2/50, time, funding, cost and risk rules
unchanged; old results unchanged; synthetic tests never counted as real-data evidence; source qualification and real
paper separate. It approves no new quantitative method, and this record uses none.

## 3. What accepted main does not prove

1. **The link to the source.** EF-6 binds the dataset digest of every segment, but neither the ingress digest nor the
   capture. Two captures can give one dataset digest and two ingress digests, so the dataset digest does not name its
   capture.
2. **What the other captures know.** Each segment is computed from its own dataset. EF-6 never asks whether another
   capture of the same chain holds a record that this segment should have read. Pre-paper requires the union of all
   segment datasets, but it runs its own frame over it and never repeats a segment.
3. **The whole segment.** A record that one order ignores can be the record a later order reads, and two different
   records can give equal numbers. A check that stops at one order, or that compares only numbers, misses both.

## 4. Terms

| Term | Meaning |
|---|---|
| Segment | One in-sample or out-of-sample side of one EF-6 window of one registered variant |
| Chain | One EF-6 evidence, all its segments, and for every segment dataset the ingress evidence with the capture inputs it was built from |
| Own run | The accepted decision run and economics result of a segment over its own dataset |
| Combined knowledge | Every record of every segment dataset of the chain, built once as a dataset by the accepted public builder |
| Combined run | The own run repeated with the combined knowledge and nothing else changed |
| Selection | The identity of a record that a run reads at one instant for one purpose |
| Local note | A description of one order or event in both runs. It carries no verdict |

## 5. What a segment reads

This is the complete list of reads of a v1 economics segment at the base. The comparison of SG-5 covers every row.

| Reader | Record it selects | Where v1 records the selection |
|---|---|---|
| Evaluation instant | A funding settlement first known in `[start, end)` | `trigger_record_digests` of the decision |
| Signal history | The latest N settlements visible at that instant, also when there are fewer than N | `input_record_digests` of the decision |
| Order, book | The first book that was observed after the decision and is received no earlier than the latency and no later than the allowed delay, before the next evaluation and before the end | `book_record_digest` and `execution_time_ns` of the fill |
| Order, risk check | The latest mark visible at the execution instant. It is read only after the book was accepted, and only if the order enlarges the position | For a fill, the valuation of the same instant. For a refusal, **nowhere** |
| Funding cashflow | The settlement that falls due, and the latest mark visible then | `funding_record_digest` and `mark_record_digest` |
| Valuation | While a position is open, the latest mark visible at each cashflow, each fill, each UTC day boundary and the end, the end instant **included** | `mark_record_digest` of the valuation |
| Trades, terminal state | No further record: they follow from the rows above | The trade ledger and the terminal state |
| Metrics | No further record: valuations at the start, at day boundaries and at the end, and the closed trades | The metrics result |
| EF-6 | No further record: the metrics, and the closed in-sample trades of the trade ledger | The EF-6 evidence |

Two boundaries matter. Decisions and fills happen in `[start, end)`, while the last valuation also knows what arrives
exactly at the end. And one selection is missing from v1: when the risk check refuses an order
(`risk_limit_exceeded`), the mark it read is recorded nowhere. It is the only such gap, because every other refusal of a
v1 result happens before a mark is read.

## 6. Requirements

**SG-1 — Capture link.** For every segment dataset the chain holds the ingress evidence and its inputs.
`verify_authenticated_pit_ingress` must reproduce the evidence from those inputs, and its dataset digest must equal the
one EF-6 binds. A digest without its inputs, or a capture that does not reproduce, leaves the chain unlinked.

**SG-2 — Same bindings.** The EF-6 evidence verifies as intact. The chain re-proves, for every segment, the source
manifest, data registry, instrument, executable binding, parameter assignment and its approval, economics policy and its
approval, metric policy, window index, side and bounds, and they must be the ones EF-6 carries. Every registered variant
is included, the unsuccessful ones too. The accepted geometry stays: at least 365 days in-sample, 90 days out-of-sample,
a 90-day stride and three windows, which is at least 635 days plus warmup.

**SG-3 — Combined knowledge.** All records of all segment datasets of the chain are joined. Records that share a series,
an instrument and a sequence id must be identical in every byte, the receipt time included. The accepted builder then
builds the joined dataset under the chain's own manifest and registry. A conflict or a refusal by the builder makes every
segment of the chain `NOT_CONFORMANT`. No record is preferred, corrected or dropped.

**SG-4 — Combined run.** The accepted public builders run again over the combined knowledge, with the segment's own
bounds, parameters, policy and approvals. Every record stays invisible until its own receipt time, so the combined run
sees nothing early. The combined run only checks. It never replaces, corrects or enters the own result, the metrics or
EF-6. If either run does not reach `READY` and `PASS`, the segment is `NOT_CONFORMANT`.

**SG-5 — One comparison of the whole segment.** The own run and the combined run must be equal, in order and in number,
in all of:

- the decision trace, with its triggers and inputs;
- the seven ledgers: intents, fills, position transitions, fee cashflows, funding cashflows, valuations and trades;
- the terminal state;
- the mark read by every order that the risk check refused, recovered from each run's own dataset by the accepted public
  reader `historical_execution_visible_observations` at the recorded execution instant.

Identities count, not only values: another record with an equal price is a difference. Only two things are left out,
because they describe the run and not the market:

- identifiers derived from the run digest. They are the fields the engine itself removes when it compares two replays,
  plus the two such digests of the terminal state. A trade keeps the count of each of its digest lists;
- the wording of an order that met no book. `no_eligible_book_observation`, `execution_window_closed` and
  `execution_delay_expired` count as one outcome. In all three no book was read and nothing was booked. Which one is
  written can depend on a book outside the order's window, even one after the end, and neither the metrics, EF-6 nor
  pre-paper reads it. The change of wording is a local note.

**SG-6 — Known funding.** Funding settles on a fixed grid, so a missing settlement can be seen. On the combined
knowledge: a settlement falls due strictly before the start, the last one held leaves none missing before the end, and
no evaluation of the combined run has fewer than N settlements. If one of these fails, no capture of the chain can show
what was missing, and the segment is `UNPROVEN`. If another capture does hold the settlement, SG-5 decides whether it
mattered. Receipt exactly at the start is allowed.

**SG-7 — Segment verdict.** Exactly one, and only for the whole segment:

| Verdict | When |
|---|---|
| `NOT_CONFORMANT` | SG-3, SG-4 or SG-5 fails anywhere in the segment. It prevails over the next one |
| `UNPROVEN` | Only SG-6 fails |
| `CONFORMANT` | SG-3 to SG-6 all hold |

**SG-8 — Local notes.** A later construction may describe each order in both runs: outcome, reason, book, risk mark, and
whether they agree. An order that met no book is described as "no book is held", never as proof that none existed. A note
has no verdict field, and no verdict may be computed from notes. An agreeing note beside a `NOT_CONFORMANT` segment is
normal and excuses nothing.

**SG-9 — Chain verdict.** The chain is linked only if SG-1 and SG-2 hold and every segment of every window and every
registered variant is `CONFORMANT`. One other segment blocks it, and no window, variant or side can be left out to avoid
that. The chain evidence repeats EF-6's own status and verdict. It never improves them.

**SG-10 — A statement about these captures.** The evidence names its captures and claims nothing about others. A new
capture or window makes new evidence. Earlier evidence keeps its bytes and stays true of its own captures.

**SG-11 — Source gates stay closed.** Seven facts stay with source qualification: a real source, its rights, native
continuity, instrument metadata, historical coverage, funding finality and the external qualification itself. While any
is open, a linked chain still needs external facts and never advances. Marks and books have no grid, so SG-6 cannot see
one that every capture lacks. That remains native continuity and coverage.

**SG-12 — Versions.** The chain evidence is a new, separate artifact. Ingress, dataset, run, economics, metrics, EF-5,
EF-6, pre-paper and EF-7 keep their versions, bytes and meaning. A later EF-7 v3 may carry the chain evidence and is
chosen explicitly. EF-7 v2 stays valid for what it says and is never read as if it held a linked chain.

**SG-13 — Runs without position management only.** The chain accepts economics schema `v1`. The position-managed schemas
`v2` and `v3` read bars that the accepted ingress does not carry, and EF-6 does not bind a management policy. A chain
with such a segment is refused as unsupported.

**SG-14 — No second engine.** The construction uses the accepted public builders, verifiers and readers. It copies no
selection rule of the engine. If a selection cannot be recovered that way, the construction stops and reports it.

## 7. Later consumers

| Consumer | What it reads | Effect of this record |
|---|---|---|
| Metrics, EF-6 | The own runs | None. Conformance is judged beside them |
| Pre-paper | Its frame dataset must hold exactly the union of the segment datasets, which is the combined knowledge of SG-3. Its frame runs, stress and closed-trade returns use that union | None. A linked chain shows that the segments and the frame do not differ because of their data. Their bounds still differ, as accepted |
| EF-7 v2 | EF-6 and pre-paper, by digest and re-proof | None |
| EF-7 v3, later | The same, plus the chain evidence | Refuses a chain that is absent, not linked, for another EF-6, or not reproduced from its inputs |
| `edge_kill_quarantine_decision`, `governed_paper_execution_authority`, `governed_paper_incubation_authority`, `governed_paper_own_history_source`, `paper_portfolio_allocation_decision` | EF-7 v2 only | They refuse v3, as they refuse every unknown version. Each needs its own later, separately authorized change before it may read v3 |

## 8. The six earlier findings

Each finding was made against the rejected candidate and stays recorded there. The table says which requirement now
covers it and which original counterexample the later construction must reproduce. Nothing here declares a finding closed.
That is for the independent audit.

| Finding | What went wrong | Requirement | Decisive original counterexample |
|---|---|---|---|
| E2 R1 | A mark received exactly at the end was excluded, although the last valuation reads it | SG-5, valuations | Terminal equity 10001.51 becomes 9986.51. One nanosecond later nothing changes |
| E2 R2 | A full warmup received exactly at the start was refused | SG-6 | Three settlements received exactly at the start are enough: case W-20, beside the missing history of W-18 |
| E2 R3 | An evaluation that another capture proves was missed | SG-3, SG-5, decisions | 211 shared records and one older settlement: 5 evaluations become 6. At the instant of an own evaluation the count stays and only the inputs differ |
| E4 P2-1 | The mark that a refused order had read was not compared | SG-5, refused marks | Mark 99 becomes 115, and the refusal is the same |
| E4 P2-2 | An order that had filled was to be reported as having no book | SG-5, SG-7, SG-8 | The fill moves from 62,501 ns to 60,501 ns when an earlier book is known. Received after the end, that book changes nothing |
| E6 P2 | A book too late for one order made the segment acceptable, although the next order fills on it | SG-5, SG-7, SG-9 | Case W-1 below |

The shared cause was that a verdict on a case was taken for a verdict on the segment. SG-7 has no verdict below the
segment, and SG-8 forbids building one.

## 9. Acceptance cases

The later construction must reproduce every row. The verdicts are for the whole segment. Rows marked E were observed
at the base with a scratch form of SG-3 to SG-7 on synthetic captures. For each, a separate observer recorded which
records the accepted engine itself selected, and the verdict agreed with it: the selections differed exactly when the
segment was `NOT_CONFORMANT`. Where SG-3 or SG-4 refuses there is no second run to observe.

**Three windows, six captures, 635 days, through the accepted EF-6 builder and verifier (E).** In every row EF-6 is
`READY`, `PASS` and intact, and the order of day 368 is refused by the risk check on the same book and mark.

| Case | What the first out-of-sample capture lacks | Order of day 370: own run, combined run | Segments | Chain |
|---|---|---|---|---|
| W-1 | A book of day 370 that two other captures hold | Unfilled; filled at day 370 + 501 ns | That segment `NOT_CONFORMANT`, five `CONFORMANT` | Not linked. Final equity is 121.365374207920792083 against 121.155374207920792083, and five of the six compared metrics of the window differ |
| W-2 | The same book, which the two others received only after the allowed delay | Unfilled; unfilled | Six `CONFORMANT` | Segment conditions hold |
| W-3 | Nothing | Filled; filled | Six `CONFORMANT`, with 29 to 122 orders each | Segment conditions hold |

**Several orders in one segment (E).** W-4 to W-8 were run with a first order that meets no book, one that fills, one
that its book refuses and one that the risk check refuses, and hold for all four unless they say otherwise. From W-9 on,
each row names its own orders.

| Case | The extra record of another capture | Read by | Segment |
|---|---|---|---|
| W-4 | A book before the first order's latency, one nanosecond past its delay, or at or after the end | Nothing | `CONFORMANT` |
| W-5 | A book exactly at the first order's latency | The first order | `NOT_CONFORMANT` |
| W-6 | A book after the first order's own book and inside its delay | The first order if it had met none; otherwise nothing | `NOT_CONFORMANT`; otherwise `CONFORMANT` |
| W-7 | A book exactly at the next evaluation | Nothing; only the wording of an unfilled order changes | `CONFORMANT` |
| W-8 | A book inside the window of the next evaluation, from the latency to the last allowed instant. The first order is the same in both runs | The order of that evaluation; nothing if it places none, as after a first order that fills | `NOT_CONFORMANT`; `CONFORMANT` |
| W-9 | The same after a first order that its book refuses, with an equal book of another identity | The later order | `NOT_CONFORMANT` |
| W-10 | A mark at a refused order's execution instant, with another or an equal price | That risk check | `NOT_CONFORMANT` |
| W-11 | A mark received one nanosecond after that instant and replaced before the next reading | Nothing | `CONFORMANT` |
| W-12 | A mark visible when an order is refused by its book, and replaced before any reading | Nothing | `CONFORMANT` |
| W-13 | The mark of W-12, with a later order that fills before it is replaced. The first order is the same in both runs | The later order's risk check and valuation | `NOT_CONFORMANT` |
| W-14 | A mark, also one of equal price, that only a cashflow and the valuations after it read, one of them at a day boundary | That cashflow and those valuations | `NOT_CONFORMANT` |
| W-15 | A mark received exactly at the end: with an open position; one nanosecond later | The last valuation; nothing | `NOT_CONFORMANT`; `CONFORMANT` |

With a closed position at the end, the mark of W-15 is read by nothing, and the segment is `CONFORMANT`.

**Funding and captures (E).**

| Case | Situation | Segment |
|---|---|---|
| W-16 | Another capture holds an older settlement first known inside `[start, end)`, also at the instant of an own evaluation, at the start or one nanosecond before the end | `NOT_CONFORMANT` |
| W-17 | The same settlement first known one nanosecond before the start and older than the N read, or exactly at the end | `CONFORMANT` |
| W-18 | No capture holds the settlement before the start, the last one before the end, or the N-th of an evaluation | `UNPROVEN` |
| W-19 | Another capture holds it: an evaluation reads it; none does | `NOT_CONFORMANT`; `CONFORMANT` |
| W-20 | The full warmup is received exactly at the start | `CONFORMANT` |
| W-21 | One record with two values or two receipt times, native numbers that run against time, or a gap the builder refuses | `NOT_CONFORMANT` |
| W-22 | The own run is not computed, for example because a fill has no mark | `NOT_CONFORMANT` |
| W-23 | The same records captured again, or an agreeing overlap that reaches past the end | `CONFORMANT` |

**To be shown by the construction.** These need code that does not exist.

| Case | Situation | Result |
|---|---|---|
| W-24 | An ingress digest without its inputs, or the inputs of another capture with the same dataset digest | Chain not linked |
| W-25 | A registered variant, a window or a side is missing from the chain, or a binding of SG-2 differs | Chain not linked |
| W-26 | A position-managed segment | Refused as unsupported |
| W-27 | W-1 and W-3 through the chain evidence, then EF-7 v3 | W-1 refused. W-3 linked, and still waiting for external facts |
| W-28 | An EF-7 v3 given to each of the five v2 readers | Refused by each |
| W-29 | Every earlier artifact and digest, before and after | Byte-identical |

Coverage: SG-1 by W-24; SG-2 by W-25; SG-3 by W-21 and W-23; SG-4 by W-2 and W-22; SG-5 by W-1 and W-3 to W-17; SG-6 by
W-18 to W-20; SG-7 by every row; SG-8 by W-7, W-8 and W-13; SG-9 by W-1 and W-25; SG-10 by W-29; SG-11 by W-27; SG-12 by
W-28 and W-29; SG-13 by W-26; SG-14 by OB-2 and OB-3.

## 10. What the construction owes

| Id | Obligation |
|---|---|
| OB-1 | One module for the chain evidence, with a public builder, parser and a verifier that rebuilds every field from the capture inputs |
| OB-2 | One public projection of a segment for SG-5. It uses the engine's own list of run-derived fields, which is private today. Making it public may change no output. The projection fails on a v1 field that it does not classify |
| OB-3 | The cases of section 9, with an observer of the engine's real selections that is independent of the comparison |
| OB-4 | The opt-in EF-7 v3, with the five v2 readers unchanged |
| OB-5 | A full test run under the accepted validation ladder, a protected audit and its own human merge authorization |

## 11. Limits and open gates

- Two separate live recordings of one stream have different receipt times. SG-3 refuses them together, as pre-paper's
  union already does. A rule that reconciles receipt times would be a new method and is not given here.
- `CONFORMANT` says that the chain's captures agree about a segment. It does not say that a source is real, complete or
  permitted, or that a result is good.
- The numbers in section 9 are synthetic and measure no performance.
- Open and untouched: the seven source gates of SG-11, and the items the controller's assignment lists as pending:
  `G-BAR`, `G-STRESS`, `FCD-12` and `OG-7`. Accepted main defines only `FCD-12`, the re-validation of a gated strategy.
  This record reads `G-BAR` as the missing bars and `G-STRESS` as the missing stress method of position-managed runs, and
  gives `OG-7` no meaning. Position-managed chains (`G-PM`) and the later readers of section 7 are separate
  constructions.
- Preserved as accepted: own-history items C-1 to C-7, all 103 protective requirements, the governed paper constants
  C1–C9, and every risk, funding, cost and time rule. Real, shadow and live paper stay blocked.

## 12. Base sources

Git blob ids at the base. Paths are under `src/crypto_core/validation/` unless they start with `docs/`.

| Source | Blob | Used for |
|---|---|---|
| `authenticated_pit_ingress.py` | `afa09007e090b0db3fa86c9341c956d75050e324` | SG-1, SG-11 |
| `historical_pit_dataset.py` | `22c363b46b0279427a0d4537ee3e3a8c6e92ec56` | SG-3 |
| `edge_source_packet_evidence.py` | `4e9f12bd6e2b9d029d9fc68a27dbe3627f779e14` | SG-2, manifest |
| `strategy_executable_binding.py` | `b88293000658385bdd12b5fea9c241039479e609` | SG-2 |
| `strategy_executable_profiles.py` | `40f50bc8bf9737f76cbb7c571bf0fecbf12c91c9` | Section 5, signal history |
| `historical_decision_run.py` | `a75a9ea48ec8a8a2a9bb454d5edb1883083d13f2` | Section 5, decisions |
| `historical_execution_economics.py` | `08ade98e518b46a5f26e3e8883f724a9176414bd` | Section 5, SG-4, SG-5, SG-13 |
| `historical_execution_economics_policy.py` | `fc0cf81be685401d84fe2d1a094777cc48069121` | SG-2 |
| `historical_walk_forward_metrics.py` | `25e938b78949ca632cdcf1cfb9aa6568d473eaff` | Section 5, metrics |
| `edge_walk_forward_oos_evidence.py` | `54f4d50b8adb4a1fac908153c6dda69351f80b48` | SG-2, SG-9 |
| `edge_pre_paper_validation_evidence.py` | `a46ab2c44287e4293f4753af67155f97df222296` | Section 7 |
| `edge_paper_admission_decision.py` | `c12893bcbbf840084943768b46293110976495fc` | SG-12 |
| `edge_kill_quarantine_decision.py` | `ed3d1a763d7a4dd4eabb3b52f399a3fb09973fbf` | Section 7 |
| `governed_paper_execution_authority.py` | `c9cccabd0b84f2021836bca14204cb90cf378f9d` | Section 7 |
| `governed_paper_incubation_authority.py` | `b31a851ebe99f23b5af44df31c3c08da476f8ae3` | Section 7 |
| `governed_paper_own_history_source.py` | `671b147991e48944dc528baef5b68dc65584df0a` | Section 7 |
| `paper_portfolio_allocation_decision.py` | `b250fe22523b942780884d0a9422da622c79e0c1` | Section 7 |
| `docs/PRDV4_MULTI_MARKET_CRYPTO.md` | `61dc77af8752c32bd1f46afa777a40dfd99b52d0` | Authority |
| `docs/crypto_core/s1_approved_doctrine_adoption_v1.md` | `d351b4fb0f92e03ab96e11f71708b733f9c3cb16` | Authority, sections 12.2 and 12.3 |

[PRDV4]: ../PRDV4_MULTI_MARKET_CRYPTO.md
[Companion]: s1_approved_doctrine_adoption_v1.md
