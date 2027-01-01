# S1 source-to-EF-6 provenance doctrine adoption V1

## 1. Decision and effect

Contract `S1_AUTHENTICATED_SOURCE_TO_EF6_PROVENANCE_DOCTRINE_V1` records a human-approved method for the offline S1 path
of `LIMITED_S1_PAPER_V1`. The method says how an EF-6 walk-forward result is traced back, by recomputation, to the
captured market observations it was computed from. It is source-neutral and offline. It adds no number, metric,
threshold, engine or order method.

This is doctrine only. Nothing is built, no source is qualified and nothing is admitted. The executable part is one
later construction with its own audit (section 12).

This record and its phase-map entry take effect only prospectively: after the protected independent audit, the required
exact-head CI, the human's separate exact-head merge authorization, the merge, and the post-merge verification of the
accepted bytes. Until then the accepted main governs. Nothing here is retroactive.

Authority order, highest first. Between two safety rules the stricter applies.

| Rank | Authority | Role here |
|---|---|---|
| 1 | [PRDV4] (§0.3, §1.13, §1.20, §12) | Invariants, walk-forward criteria and simulation rules. Unchanged by this record; no PRDV4 text needs an amendment |
| 2 | Accepted records: the [Companion], the [own-history record], the [own-history residual record], the [protective record], the [Edge Factory design] | Trust boundaries, H2 population, knowledge time, protective rules, EF gates. Unchanged |
| 3 | This record | The provenance method, inside ranks 1 and 2. It relaxes none of them |
| 4 | Accepted code and the [phase map] | Describe executable behavior. Unchanged by this record |

## 2. Provenance of the decision

| Field | Value |
|---|---|
| Base | `main` `15e1c41ce908ca3019909e69b5f5adbace64fe4e`, tree `f40913738b083bc9e8c443646bac0e41335faec8` |
| Actor | The human project owner |
| Approval | A direct reply in the controller conversation, 2027-01-01T12:06:57.317348Z: "Onaylıyorum" (in English: "I approve") |
| Reply, bytes and SHA-256 | Message `Sentinel_8355f7dda15c81918f575a0aa885a9a0`; 12, `24894c956a5a7ca76d1c28eea3520951914865b366c37d92ec07046da12a0404`, over the word quoted above as UTF-8 with no final newline |
| Question, bytes and SHA-256 | Message `Sentinel_9831b29cacdc8191ba5f909d75f96555`, 2027-01-01T11:44:45.503696Z; 664, `88331148d8fefa4ee02f25b289a5fd7329b6300be186b7e91fe5c13ff4212bd0`, over its one line as relayed, as UTF-8 without the enclosing quotation marks and with no final newline |
| Between the two | The owner asked for an assessment, `Sentinel_da8fba03d7bc8191b2b2e43951e6b18f`, 11:48Z; the controller answered in `Sentinel_2fa1d101eef48191a0bf69c6e42d113d`, which narrowed the scope to the missing link |
| Relayed in | The controller's assignment of this stage: 13,289 bytes, SHA-256 `68d1a7aa39b1e6a5f0aae849cc8c1e5b56b48244f9bbf391462c9b3da5342c20` |
| Earlier owner constraints, restated by the approval | Free data first: message `8c64f736-3bab-4dda-a434-710e5c504cc3`, 2026-10-18T20:26:35.325Z. Only authentic data for real paper: message `92c4a6c6-a2b8-4e58-a580-2e8ace2c2b64`, 20:32:41.860Z the same day |
| Scope | Methodology only |
| Operational authority | The owner's standing product grant, `Sentinel_4bc5233f460c8191aa9787ea4c908e9f`, 2026-12-26 22:03 TRT. It covers this draft and the later construction, and no merge |

Dot, the operational controller, wrote the question and the answer in between. They are identified here but neither
quoted nor used, and the meaning below is this document's own statement of what the owner approved:

- the link from captured market data to the EF-6 result is verified offline and without naming a provider;
- the accepted rules for the depth-50 book, time, funding, cost and risk stay exactly as they are;
- earlier results are not changed;
- a synthetic test is never evidence about real data;
- whether a source is good enough, and real paper, wait for their own decisions. Free real data stays the first choice,
  and nothing here buys or fetches data.

Seven points say more than the approval and are this document's own conclusions. Each follows from an accepted rule, and
each takes the stricter side:

| Point | Follows from |
|---|---|
| Two captures may not disagree about one observation (SL-3) | The unique logical record of `historical_pit_dataset.py`, which the pre-paper frame dataset already applies to the union of all segments |
| A segment may not lack what the chain's captures, taken together, show that it would have read (SL-3) | The pre-paper frame dataset is exactly these records together, and its runs read them. P-2: here the positive evidence exists |
| A hole in the funding grid refuses the link (SL-4) | P-1 and P-2 of the [own-history residual record]; INV-002 |
| An order that found no book is named and stays open (SL-5) | P-2: an absence needs positive evidence |
| A position-managed result is refused (SL-6) | Section 9: three accepted facts leave such a chain without proof |
| The evidence states the earliest instant at which it can have been known (SL-10) | P-2: later knowledge acts forward only |
| EF-7 gets a successor version that needs the evidence (SL-12) | A binding is recomputed where it is consumed ([Companion] §9.1) |

What this section does not prove: the digests authenticate the texts relayed to this construction, not the platform
messages, and nothing was checked against the platform. The owner approved a method and its limits, not the wording of
this document. Where a rule here differs in meaning from what was approved, the approval prevails and the rule returns
to the owner. The approval of the method and the standing authority to prepare, commit and publish this draft are
separate acts; neither is a merge authorization.

## 3. What is accepted today, and the missing link

[Companion] §9.1 already trusts only authenticated, sequenced point-in-time ingress as market data. The pieces that
could prove it exist. They are not connected.

| Step | Accepted module | What it proves today |
|---|---|---|
| Capture → dataset | `authenticated_pit_ingress.py` | Rebuilds a dataset from the exact native observations, their order, identity and receipts, bound to the EF-3 series and registry. Always `NEEDS_EXTERNAL_FACTS` or `FAIL`; it never advances |
| Dataset | `historical_pit_dataset.py` | Internal consistency of records that any caller supplies. Says itself that archive truth is not proven |
| Dataset → decisions | `historical_decision_run.py` | One decision at each instant at which a final funding rate became known in `[start, end)`, re-executed by the verifier |
| Decisions → economics | `historical_execution_economics.py` | Fills, costs, funding and equity, re-executed by the verifier |
| Economics → EF-6 | `historical_walk_forward_metrics.py`, `edge_walk_forward_oos_evidence.py` | Window geometry, all registered variants, one policy, the PRDV4 criteria |
| EF-6 → EF-7 | `edge_pre_paper_validation_evidence.py`, `edge_paper_admission_decision.py` | The frame dataset equals the union of the segment datasets; EF-7 re-proves both |

No module consumes the ingress evidence as proof. Every reader of a dataset calls only
`verify_historical_pit_dataset`. The table below was observed at the base with synthetic fixtures.

| Observed | Consequence |
|---|---|
| EF-6 passes over datasets whose records were written by hand. Its payload holds no ingress or capture digest | A result with no source behind it looks exactly like one with a source |
| A hand-made dataset and an ingress dataset with the same content have the same digest | What matters is that a capture reproduces the content, not who assembled it first |
| Two captures that name different source objects give the same dataset digest and different ingress digests | EF-6 cannot tell which capture was used. The evidence has to name it |
| Without the first settlement inside a segment the run has 7 decisions instead of 8. Without the last one, while flat, it also has 7. The economics still pass | A hole at an edge silently shrinks the population. The engine checks funding coverage only while a position is open |
| When the captured books stop, later orders end as `no_eligible_book_observation` and the economics still pass | "No fill" can mean "not captured" |
| Settlements that arrive together exactly at the start are read by one evaluation at the start, with the full lookback. The run and the economics pass | What counts is what an evaluation sees at its instant, not what was visible before the start |
| Two captures agree on every record they share. One also holds an older settlement that was published late, inside the segment. Each passes alone, the second with one evaluation more | Captures can agree while one of them lacks something |
| The risk check refuses an order. The mark it read stands nowhere in the result. Over two datasets that give it different marks the order is refused both times, and every recorded figure is the same. EF-6 passes over such a segment | Equal results do not show equal inputs |
| Observations received after the end change every digest but no action, fill, cashflow or valuation. The label of an unfilled order can change | Such an extension is a new identity, not a new result |
| A mark received exactly at the end, with a position open, changes the last valuation and with it the last daily return and the Sharpe ratio. Received one nanosecond later it changes none of them | The end is outside the evaluations but inside the last valuation |
| A later contradictory observation rejects the whole extended capture | A dispute found later cannot be merged away |

## 4. Terms

| Term | Meaning |
|---|---|
| Chain | One EF-6 result with everything it embeds: the EF-5 to EF-2 back-chain and, for each registered variant, its metrics, economics results, decision runs, datasets and executable binding |
| Segment | One in-sample or out-of-sample evaluation `[start, end)` of one variant in one window |
| Capture | The exact inputs of one ingress: the declaration and every observation in receipt order |
| Settlement | A final funding record of the series the run uses. Its liability instant is its event time plus the policy's funding interval. It is visible from the later of its availability and its finality |
| Funding grid | The instants spaced by that interval on which the settlements lie |
| Evaluation | One H2 decision, whatever it decides: LONG, SHORT, HOLD, EXIT or NO_ACTION. Settlements that become visible at one instant are one evaluation |
| Order | One intent of the engine to change the position, with its outcome |
| Evidence | The new artifact of section 6 |

**The bounds of a segment.** The accepted run and engine do not treat all bounds alike. Every rule below uses them as
they are:

| What | Belongs to the segment | Decided by |
|---|---|---|
| Evaluation | From the start, included, to the end, excluded | The instant at which a settlement became visible |
| Fill | From the end of the policy's latency to the end of its allowed delay, both included, before the next evaluation and before the end; never at either | The instant at which the first eligible book became visible. The book's own event is later than the evaluation |
| Risk check | At the fill instant of an order that would open or increase a position and was not already refused on its book | The latest mark visible at that instant, the instant included |
| Funding cashflow | Due from the start, included, to the end, excluded, with a position open | The liability instant, however late the rate was published |
| Valuation | At the start, at each UTC day boundary inside, after each fill and cashflow, and at the end | The latest mark visible at that instant, the instant included. While the position is flat no valuation reads a mark |

A mark received exactly at the end therefore still counts for the last valuation, which is also the last daily value the
metrics read. A settlement or a book that became visible at that instant gives no evaluation and no fill. Where an
out-of-sample segment starts at the same instant, such a settlement is an evaluation there.

"C-1 to C-7" are the own-history items of the [own-history construction]. They are not the governed-paper constants
C1–C9 of the [governance framework]. This record changes neither, and it changes none of the 103 requirements of the
[protective record].

## 5. The method

**SL-1 — Rebuilt from its capture.** For each distinct dataset digest in the chain there is exactly one supplied pair
of ingress evidence and capture. The public ingress verifier proves the evidence against the capture, the evidence is
READY, and the public builder rebuilds a dataset with exactly that digest. A dataset without a pair, a dataset with two
pairs and a pair that no segment uses each refuse the link. One recording may serve several datasets, each through its
own ingress. Native identity, native order, epoch and receipt are what the capture states, and event time, availability
and finality are what the accepted ingress derives from them. Nothing is filled in.

**SL-2 — The same authorities.** The manifest, registry, correlation and instrument of a capture are those of the chain.
The dataset digest covers them, with the declared source reference and rights, and the accepted run, metrics and EF-6
verifiers compare the first four with the chain. The ingress compares the source reference and rights of every stream
with its EF-3 series. A foreign capture therefore rebuilds another digest and fails SL-1. The construction reads these
values from the re-proven objects and adds no second comparison that could never fail. The dataset digest does not cover
the capture, source, source-object and native-epoch identities. The evidence names the first three, and the ingress
digest in it commits to all four.

**SL-3 — One observation, one record, one history.** Over all datasets of the chain, one logical record (series,
instrument, sequence id) has one content, receipt time included. Captures that disagree refuse the link. None is
preferred and none is merged with another. Two recordings of one market are two knowledge histories, so segments that
overlap or meet need one of them.

Agreement on shared records does not show that a segment had everything. One capture may hold a record that another
lacks, and both may satisfy every other rule. So each segment is also compared with what the chain knows as a whole. The
records of all its datasets, each once, form one dataset under the accepted builder. Over it, the accepted run and
engine compute the segment again, on its own bounds and with its own parameters, policy and approvals. At every reading,
the segment and this computation must have read the same records, and the same must have come of it. Four parts are
compared:

| Part | Records read | What came of them |
|---|---|---|
| `evaluation` | The settlements that became visible at the instant, and those whose rates were read | The instant and the decision |
| `order` | The book the order met, or that it met none. If its risk check refused it, also the mark which that check read | The order, and what was filled at which price, or that it was refused |
| `cashflow` | The settlement and the mark | The position and the amount |
| `valuation` | The mark, or that none was read | The instant and the equity, the end included |

Records are compared by identity, never by value, count or effect. Two marks with one price are two observations. A
settlement that became visible at the same instant as another adds no evaluation and is still found. An order that is
refused over both datasets may have been refused on two different marks: an equal result never excuses a different
input. Identifiers that only name the run, and the label of an order that met no book, are not compared. If the segment
is not computed over all records, all four parts differ.

The record that was selected at a reading stands in the run or the economics result of the segment, with one exception:
the mark on which the risk check refused an order (`risk_limit_exceeded`). The accepted public reader
`historical_execution_latest_visible_mark` gives it for each of the two datasets, at the execution instant that the
refused order records. No other order needs this. Where the risk check let an order fill, the valuation after the fill
reads the same mark at the same instant. An order that met no book, was refused on its book, or only reduces or closes
the position had no risk check, and for it no mark is compared.

A part that differs means that the chain itself holds something the segment would have read, and the link is refused. A
record that the segment lacks and would not have read changes no part and is allowed. Examples are a settlement older
than the lookback that became visible before the start, anything that became visible after the end, a mark that a newer
one replaced before the next reading, and a book that came after the one an order met. A segment whose dataset already
holds every record of the chain needs no second computation. If the accepted builder rejects the records taken together,
the captures do not describe one history, and the link is refused as well.

This comparison replaces no result of a segment and makes no new capture. It finds only what some capture of the chain
holds. What all of them lack stays open in OG-5.

**SL-4 — Every evaluation is there.** Each segment of each variant holds its complete H2 population. Four conditions,
all on the accepted funding grid:

| Condition | Rule | Otherwise |
|---|---|---|
| Interior | The settlements are contiguous. Accepted ingress and dataset rule | The ingress rejects the capture |
| Head | The settlement due last before the segment starts is in the dataset, whenever it was received | `head` |
| History | No evaluation of the segment has the profile reason `invalidation_insufficient_final_history` | `history` |
| Tail | The settlement due last before the segment ends is in the dataset, whenever it was received | `tail` |

A settlement is due at its liability instant. Together the conditions cover the grid from the last instant before the
start to the last instant before the end. A settlement due exactly at the start is therefore required, and one due
exactly at the end is not.

Whether a settlement is an evaluation of the segment depends on when it became visible, not on when it was due. Exactly
at the start it is one. Exactly at the end or later it is not. The head settlement is required because only its receipt
tells whether it was such an evaluation. Nothing has to be visible before the start.

The required warmup is exactly the accepted one: the variant's registered `final_funding_lookback_count` final rates
must be visible at its first evaluation, those that became visible at that very instant included. No other warmup exists
for the offline run.

A settlement that is in the dataset but became visible only at or after the end is known to be late, not missing. A
segment can therefore have few evaluations or none and still be complete, but only because its grid is. A settlement
that is absent is missing. Whether a source skipped it cannot be decided here, so the link is refused. A settlement
older than the dataset may also have been published late, inside the segment. SL-3 finds it when another capture of the
chain holds it. Otherwise it belongs to OG-5.

**SL-5 — An absent book decides nothing.** An order with outcome `UNFILLED` found no eligible book in its window
(`no_eligible_book_observation`, `execution_delay_expired` or `execution_window_closed`). Its evaluation stays in the
population and its result stays as the engine booked it. If another capture of the chain holds an eligible book, SL-3
refuses the link. Otherwise the evidence names the order and keeps the coverage question open for it. It never says that
the market had no book.

Only such an order is named. An order that met a book, whether it was filled or refused, is a complete evaluation, and
so are a HOLD, an EXIT and a NO_ACTION. For an order that met a book, a book of another capture matters only if the
order would have met it first. Then SL-3 refuses the link, also where the outcome would be equal. Any other additional
book leaves the order, its costs and the position as they are and does not make it an order without a book.

**SL-6 — The one accepted engine.** Every segment is a computed result of schema `historical-execution-economics.v1`.
The causal order is the accepted one: a decision reads only what was visible at its instant, and an order fills only on
a later book, after the policy's latency. No profit or loss is adjusted outside the engine. A result of schema v2 or v3
is refused (section 9).

**SL-7 — The complete registered frame.** The EF-6 result is re-proven, READY and of one instrument. Every variant that
EF-5 registered is evaluated exactly once, with its registered parameters, all on one frame and under one executable
binding and one economics policy. The accepted geometry holds: 365 days in sample, 90 days out of sample, a stride of 90
days, no embargo, UTC-day boundaries. The link is refused when EF-6 or the metrics report a missing variant, a different
frame or policy, or a violation of duration, order, stride, assignment or source consistency. The PRDV4 criteria, at
least three out-of-sample windows included, stay EF-6's own judgment; its verdict is carried, not repeated. A variant
that loses, or whose own figures alone are undefined, is linked like any other.

**SL-8 — The evidence grants nothing.** READY means that the whole link was recomputed. The verdict is the strictest of
EF-6's verdict, the open gates of section 7 and the orders of SL-5. In V1 the gates are constants, so the evidence never
passes and never advances. There is no field, flag or input by which a caller could close a gate or call a capture real
or synthetic.

**SL-9 — Recomputed where it is consumed.** The evidence carries digests and derived facts, never the captures. Its
verifier takes the evidence, the EF-6 result and the pairs of SL-1, rebuilds everything through the builder's own
assembly path, and compares. It is total: it never raises. Without the context the evidence is not intact. A digest
alone proves nothing to any consumer. Inside one verification an object may be proven once per recomputed digest.

**SL-10 — Not known before.** The evidence states `not_known_before_ns`: the later of the last out-of-sample end and the
last receipt of any linked capture. The evidence commits to those observations and to evaluations up to that end, so it
cannot have existed earlier. This is a lower bound only. When it was really known stays unproven (R-3 of the
[own-history residual record]).

**SL-11 — Later observations act forward only.** Added observations make a new capture, dataset, EF-6 result and
evidence. The old evidence stays true of its own capture and is not intact against the longer one.

- For a segment that already satisfies SL-4, observations received after its end change no action, fill, cashflow or
  valuation. Only the label of an unfilled order may change.
- A mark received exactly at its end can change the last valuation, and with it the last daily return and the EF-6
  figures. It changes no evaluation, fill, cashflow or earlier valuation. The changed figures belong to the new dataset;
  the old ones stay what the old capture gives.
- An observation received before its end may change any part of it.
- If the longer capture contains a contradiction it is rejected and supports no evidence. Cutting the contradiction out
  and calling the rest complete is not allowed. The method cannot see that a capture was cut; that is part of the gates
  OG-1 and OG-5.
- A new digest is not a new observation. Recapturing, extending or resealing the same period gives no fresh
  revalidation: the rules of P-3 and RD-7 in the [own-history residual record] keep deciding that.
- Settlements are booked as the accepted engine books them, at their liability instant. A rate that was published after
  a decision is never an input of that decision.

**SL-12 — EF-7 consumes it.** A new, opt-in version `edge-paper-admission-decision.v3` keeps every condition of v2 and
also binds the evidence. The evidence must be intact, READY and over the same EF-6 result that the decision embeds;
otherwise the decision is rejected. Its verdict is never better than that of the evidence. Its rule set is new, and its
governance approval also commits to the digest of the evidence. Its verifier needs the captures as context, and without
them a v3 decision is not intact. The pre-paper evidence v1 stays as it is: its frame dataset holds exactly the records
of the segment datasets, so each of its records is one that SL-1 rebuilt, and SL-3 has compared every segment with the
same records. Its frame runs read all records of the chain themselves, so nothing that the chain holds is missing in
them. They start at an instant of their own and carry a position across segments. Their figures may differ from those of
a segment, and that is no refusal.

**SL-13 — Old evidence keeps its meaning.** Every accepted artifact, digest and fixture stays byte-identical, and every
accepted verifier gives the same result on it. It proves what it proved before. An EF-7 v2 decision, or anything built
on one, says nothing about a source. It is neither converted to v3 nor accepted where v3 is required, and it does not
count toward the source gate M1.

**SL-14 — No source decision.** The evidence holds no qualification, approval or revocation of a source. None of the
approvals that the chain already binds has an effective time or a revocation, and this record adds none. A later
qualification is a human decision of its own ([Companion] §12.3). Only P-2 is fixed for it already: later knowledge acts
forward only. So a qualification and its revocation are added and never edited, they act from when they are known, and
they rewrite no earlier decision.

## 6. The evidence

Schema `edge-source-provenance-evidence.v1`, module `edge_source_provenance_evidence.py`, over one EF-6 result. These
names are fixed here so that refusals can be tested. A construction may add construction errors for malformed input.

**Contents.**

| Part | Fields |
|---|---|
| Chain | Evidence and correlation ids; root intake, manifest, registry, EF-5, variant-ledger, EF-6, evaluation-frame, executable-binding, profile-semantics, metric-policy and economics-policy digests; instrument; market type; EF-6 verdict |
| Captures, one per dataset, ordered by dataset digest | Dataset, ingress and capture digests; ingress schema; capture, source and source-object ids; source reference; source-object digest; open reasons of the ingress; last receipt |
| Segments, ordered by variant, window, in-sample before out-of-sample | Variant, assignment digest, bounds; dataset, run, decision-trace and economics digests; evaluations by action; orders by outcome; digests of the orders of SL-5; first and last settlement |
| Result | `not_known_before_ns`, status, verdict, reasons, rule-set digest, the structural non-claims, self-digest |

The order in which a caller supplies the pairs changes nothing.

**Assembly.** EF-6 authority → frame (SL-7) → engine version (SL-6) → captures (SL-1) → agreement of the records (SL-3)
→ populations (SL-4) → segments against all records (SL-3) → orders (SL-5) → verdict (SL-8). Every refusal that can
still be decided is reported. The comparison with all records needs every capture proven, no conflict and a computed
segment of the linked engine version; where one of these fails, its own refusal stands. Any refusal gives `REJECTED`
with `NOT_EVALUATED`.

| Refusal | When |
|---|---|
| `walk_forward_not_authentic`, `walk_forward_rejected` | EF-6 fails its public verifier or its anchor, or is not READY |
| `registered_frame_incomplete:<accepted code>` | SL-7 |
| `segment_not_computed:<segment>` | A segment's economics were not computed. The pre-paper evidence already refuses such a frame run |
| `position_managed_source_unlinked:<segment>` | SL-6 |
| `capture_missing_for_dataset:<dataset>`, `capture_ambiguous_for_dataset:<dataset>`, `capture_of_no_segment:<ingress>` | SL-1 |
| `capture_not_authentic:<ingress>`, `capture_rejected:<ingress>` | The ingress evidence fails its public verifier, or the capture itself was rejected |
| `observation_conflict_between_captures:<series>:<sequence>` | SL-3 |
| `captures_not_one_history:<accepted code>` | SL-3: the accepted dataset builder rejects the records of all captures taken together |
| `segment_misses_known_observation:<segment>:<evaluation, order, cashflow or valuation>` | SL-3: over the records of all captures, that part of the segment read other records or came out differently; one reason for each part |
| `segment_population_unproven:<segment>:<head, history or tail>` | SL-4 |

| Verdict reason | Class |
|---|---|
| The six external gates of section 7 | `NEEDS_EXTERNAL_FACTS` |
| `execution_outcome_without_book:<segment>` | `NEEDS_EXTERNAL_FACTS` |
| `source_qualification_absent` | `NEEDS_GOVERNANCE_APPROVAL` |
| `walk_forward_not_advanced:<verdict>` | The class of that verdict |

`FAIL` dominates, then external facts, then governance, as everywhere in the EF chain. A capture with restricted rights
never gets this far: its dataset does not advance, so no run is executed over it.

## 7. The open gates

The gates are independent. Each has its own reason, and closing one closes no other. V1 has no way to close any.

| Gate | Reason in the evidence | What stays unproven | Accepted register |
|---|---|---|---|
| OG-1 Real source | `real_source_observation_unproven` | That the observations and their receipt times came from the named object, and the object from the named source. The ingress reads typed observations; the object digest is a declared value, and no raw file is parsed | M1, X-M1-A |
| OG-2 Rights | `source_rights_unverified` | That the declared rights are true | M1 |
| OG-3 Native continuity | `native_continuity_profile_unqualified` | That a provider really numbers its updates as the declared profile says | M1, X-M1-A |
| OG-4 Instrument | `instrument_metadata_unverified` | Contract type, multiplier, tick, funding interval and the S1 instrument itself | D1, X-D1, S1 instrument identity |
| OG-5 Coverage | `historical_coverage_unknown` | That the captures missed nothing: no book, no mark, and no older settlement that was published late. SL-3 finds only what another capture of the chain holds | M1, E-1 |
| OG-6 Funding finality | `funding_finality_source_unproven` | That a rate called final was final | M1, D1 |
| OG-7 Qualification | `source_qualification_absent` | A human-approved record that qualifies one exact source | [Companion] §12.3 |

OG-2, OG-3, OG-5 and OG-6 are the four reasons the ingress already carries. OG-1, OG-4 and OG-7 name what it leaves to
others. Acquiring or qualifying a source, paid or free, needs its own owner decision.

**The one positive result.** A complete synthetic chain gives READY evidence with exactly the seven gate reasons and no
other. EF-7 v3 over it is READY with `NEEDS_EXTERNAL_FACTS`, admits no variant and seals no kill criteria. That proves
that the link can be recomputed. It proves nothing about a market, a source or an edge.

## 8. Versions, consumers and refusals

| Artifact | Schema at the base | Under this method |
|---|---|---|
| EF-3 manifest | `edge-source-packet-evidence.v2` | Unchanged |
| Ingress evidence | `authenticated-pit-ingress.v1`, `.v2` | Unchanged; both are accepted captures |
| Dataset | `historical-pit-dataset.v1` | Unchanged. It gets no capture field, because that would change every later digest |
| Executable binding | `strategy-executable-binding.v1` | Unchanged |
| Decision run | `historical-decision-run.v1` | Unchanged |
| Economics policy | `historical-execution-economics-policy.v1` | Unchanged |
| Economics result | `historical-execution-economics.v1` | Unchanged; the only linked version |
| Economics result, position-managed | `historical-execution-economics.v2`, `.v3` | Unchanged; refused by the evidence |
| Metric policy and metrics | `historical-walk-forward-metric-policy.v1`, `historical-walk-forward-metrics.v1` | Unchanged |
| EF-5 | `edge-leakage-bias-evidence.v1`, `.v2` | Unchanged |
| EF-6 | `edge-walk-forward-oos-evidence.v1` | Unchanged; consumed by digest with the object as context |
| Provenance evidence | none | New: `edge-source-provenance-evidence.v1` |
| Pre-paper evidence | `edge-pre-paper-validation-evidence.v1` | Unchanged |
| EF-7 | `edge-paper-admission-decision.v2`; v1 is refused | v2 unchanged and current for what it proves. New, opt-in: `edge-paper-admission-decision.v3`. v1 stays refused |

A v2 decision keeps its one-argument verifier. A v3 decision without its captures is not intact. Captures supplied with
a v2 decision are refused, not ignored, because v2 does not use them.

| Reader of EF-7 | How it reads today | v3 after the construction |
|---|---|---|
| EF-8, `edge_kill_quarantine_decision.py` | Public verifier, no context | Refused as not intact |
| RG-7, `paper_portfolio_allocation_decision.py` | Public verifier, no context | Refused as not intact |
| Paper genesis, `governed_paper_execution_authority.py` | Public verifier, then exactly schema v2 | Refused by both |
| Incubation, `governed_paper_incubation_authority.py` | The decision of an existing genesis; exactly schema v2, READY and passing | No genesis holds one; its own pin refuses it as well |
| Own-history release, `governed_paper_own_history_source.py` | Public verifier, no context | Refused as not authentic |

These refusals are the intended boundary. None of the five is changed by the first construction, because no v3 decision
can pass. Each needs its own later version, with the captures as context, before it may use one. That work belongs after
a source decision. Until then every governed-paper artifact rests on v2 and remains what it is today: synthetic
construction. `REAL_PAPER_EXECUTION` stays blocked, and this record gives no reader a way around that.

Two populations stay apart. The evidence speaks of offline evaluations and of EF-6's daily-return metrics. It is no own
paper history: nothing in it counts as an excursion, an order, a return or a signal of C-1 to C-7.

## 9. Position-managed results

The governed paper engine manages a position: maximum hold, stops and protective orders. EF-6 may hold such results, but
at the base three facts leave them without proof.

| Fact | Where |
|---|---|
| They read a second market input, an OHLC bar archive. No ingress captures bars, registry 1.0 has no bar series, and the archive itself claims neither source, nor coverage, nor publication times | `historical_ohlc_bar_archive.py`, `authenticated_pit_ingress.py`, `data/requirements.py` |
| Neither the metrics, EF-6, the pre-paper evidence nor EF-7 reads the position-management policy digest, the archive digest or `synthetic_position_management_approval_used`. Managed and unmanaged segments, or different policies, could be mixed, and a test-only approval would not show | `historical_walk_forward_metrics.py`, `edge_walk_forward_oos_evidence.py` |
| The full-frame runs of the pre-paper evidence are built without position management, and the stress method refuses a managed result | `edge_pre_paper_validation_evidence.py`, `historical_execution_economics.py` |

Nothing at the base refuses such a chain. EF-7 v2 could therefore pass on pre-paper figures that belong to unmanaged
runs. No managed chain has a sound way to EF-7 today, with or without a source. Refusing it in SL-6 takes away nothing
that could be proven, and it closes the second fact for every linked chain. Existing managed results keep their bytes.

Three things are missing before a managed chain can be linked. None is decided here:

| Id | Missing | Class |
|---|---|---|
| G-BAR | How bars are proven: as a captured series, which needs a registry entry, or as an exact construction from captured trades, which needs rules for completeness, empty intervals and the instant a bar is known. PRDV4 §4.3 names both and fixes neither | PENDING_HUMAN_DECISION |
| G-STRESS | A Stage 3 stress method for managed results | PENDING_HUMAN_DECISION |
| G-PM | One management policy, one archive and the test-only flag, bound through successor versions of the metrics, EF-6 and the pre-paper evidence | MISSING_CONSTRUCTION, after G-BAR and G-STRESS |

Whether the gated, managed strategy of governed paper must be validated as such is FCD-12. It stays pending
([Companion] §12.1). Evidence over an unmanaged chain is no answer to it.

## 10. Counterexamples and positive controls

Each row is one test family. The control differs from the case only in the named point.

| Id | Case | Required result | Positive control | Rule |
|---|---|---|---|---|
| CX-01 | An accepted EF-6 result, true in itself, passes; no capture is supplied | `capture_missing_for_dataset` for each dataset | The same chain with its captures: READY | SL-1 |
| CX-02 | A valid capture of another history, source, manifest, instrument or registry | It rebuilds another digest: `capture_missing_for_dataset` and `capture_of_no_segment`. Where the declaration contradicts its own manifest the ingress rejects it | The chain's own capture | SL-1, SL-2 |
| CX-03 | Two captures with one dataset digest and different source objects, both supplied | `capture_ambiguous_for_dataset` | Either one alone: READY, and the two evidences have different digests | SL-1, SL-2 |
| CX-04 | A field of the ingress evidence, the EF-6 result or the new evidence is changed and its digest resealed | Not intact; the evidence is refused | The untouched object | SL-9 |
| CX-05 | Receipts out of order in the capture | `capture_rejected` | The same observations in receipt order | SL-1 |
| CX-06 | One native id with two contents inside one capture | `capture_rejected` | An identical redelivery: counted as a replay, same dataset | SL-1 |
| CX-07 | Two captures that overlap and disagree, in value or only in receipt time | `observation_conflict_between_captures` | An overlap with identical records, or two captures that only meet and share the one settlement both need: READY | SL-3 |
| CX-08 | A capture that lacks a stream or a span the dataset holds | As CX-02: it rebuilds another digest, or none | The complete capture | SL-1 |
| CX-09 | The settlement due last before the start is not in the dataset, alone or with the first ones inside; the economics pass | `segment_population_unproven`, `head`; also `history` where the first evaluation then sees too few rates | It is in the dataset and the lookback is complete: READY, whether it was received one nanosecond before the start, exactly at it or one nanosecond after. In the last two cases it is an evaluation of the segment | SL-4 |
| CX-10 | The settlement due last before the end is missing while the position is flat; the economics pass | `segment_population_unproven`, `tail` | It was received one nanosecond before the end: READY, and an evaluation. Exactly at the end or later: READY, and not an evaluation of this segment | SL-4 |
| CX-11 | The first evaluation sees one rate fewer than the lookback, although the head condition holds | `segment_population_unproven`, `history` | The missing rate becomes visible at the same instant, the start included: one evaluation reads the full lookback, READY | SL-4 |
| CX-12 | A settlement is missing in the middle | No chain exists: the ingress rejects the capture and the dataset builder rejects the records | The contiguous grid | SL-4 |
| CX-13 | No book arrives in the window of an order, and no capture of the chain holds one | READY; the order is named and `execution_outcome_without_book` is added | A book arrives: the reason is absent. HOLD, EXIT and NO_ACTION are counted in both | SL-5 |
| CX-14 | A rate is published after an evaluation | It is no input of that evaluation and appears from its receipt on | The rate published before: it is an input | SL-11 |
| CX-15 | Observations received after the end of every segment are added | New digests, the same actions, fills, cashflows and valuations; the old evidence stays intact with its own capture, not with the longer one; `not_known_before_ns` rises | A repeated build of the same inputs is byte-identical | SL-10, SL-11 |
| CX-16 | The added observations contradict an earlier one | The longer capture is rejected and no evidence exists over it; the old evidence does not change | The added observation repeats the earlier one | SL-11 |
| CX-17 | One segment uses another executable binding, an unregistered variant, other parameters or changed profile semantics | EF-6 rejects, so `walk_forward_rejected` | The registered ones | SL-7 |
| CX-18 | A valid segment stands in another window, or in-sample and out-of-sample are exchanged | `registered_frame_incomplete` with the accepted geometry code | The right place | SL-7 |
| CX-19 | A segment keeps its bounds but runs on the dataset of another window | `segment_population_unproven` for the part that dataset does not cover; `segment_not_computed` where its marks are missing too; `segment_misses_known_observation` where the segment is computed and another dataset holds that part | Its own dataset, or a longer one that covers the segment: READY | SL-3, SL-4, SL-6 |
| CX-20 | A registered variant is left out | `registered_frame_incomplete:registered_variant_not_evaluated` | All variants, a losing one included: READY | SL-7 |
| CX-21 | One segment is computed under another fee or cost policy | `registered_frame_incomplete` with the accepted policy code | One policy | SL-7 |
| CX-22 | One segment, or all, is position-managed | `position_managed_source_unlinked` | The same chain unmanaged | SL-6 |
| CX-23 | A v2 decision is offered as v3; a v3 decision without captures; captures with a v2 decision | Each refused | v3 with its captures; v2 alone, with unchanged bytes | SL-9, SL-12, SL-13 |
| CX-24 | A v3 decision is given to each of the five readers of section 8 at its public entry | Each refuses it | The v2 decision in the same place works as before | SL-12, SL-13 |
| CX-25 | A payload that carries a qualification, a revocation or a "real" flag | Refused as malformed; the non-claims stay False | The payload without it | SL-8, SL-14 |
| CX-26 | A complete synthetic chain | READY with exactly the seven gate reasons. EF-7 v3 is READY, `NEEDS_EXTERNAL_FACTS`, and admits none | The same inputs in EF-7 v2: PASS, as before | SL-8, SL-12 |
| CX-27 | EF-6 is READY but failed, or rests on test-only facts or approvals | READY with `walk_forward_not_advanced` in the class of that verdict | CX-26 | SL-8 |
| CX-28 | A mark received exactly at the end of a segment with an open position is added | A new last valuation, last daily return and EF-6 figures; the same evaluations, orders, fills, cashflows and earlier valuations. The old evidence stays intact with its own capture only | The mark is received one nanosecond after the end, or the position is flat: every figure is the same. A book, or a settlement due at the end, received exactly at the end: no fill and no evaluation | SL-11 |
| CX-29 | Two captures agree on all shared records. One alone holds an older settlement that became visible inside the segment computed on the other, or exactly at its start | `segment_misses_known_observation`, `evaluation`; also `order` where the added evaluation closes the window of an order or moves it | It became visible before the start, exactly at the end or later, or the segment holds it too: READY | SL-3 |
| CX-30 | As CX-29, but the settlement became visible at the same instant as one the segment holds | `segment_misses_known_observation`, `evaluation`, although the number of evaluations is the same | The segment holds both: one evaluation names both, READY | SL-3 |
| CX-31 | An order met no book in its own capture, while another capture of the chain holds an eligible one | `segment_misses_known_observation`, `order`; the order is not left open under SL-5 | The other book is not eligible: it came before the end of the latency, its own event is not later than the evaluation, or it came after the allowed delay, or at or after the next evaluation or the end. READY; the order still met no book, only its label may change, and it is named as in CX-13 | SL-3, SL-5 |
| CX-32 | Another capture alone holds the mark that the valuation after a fill, a cashflow, a day boundary or the last valuation would have read, one received exactly at the end included | `segment_misses_known_observation`, `valuation`; also `cashflow` for a cashflow, and `order` where the risk check would have refused the filled order | Nothing would have read the mark, because it arrived after the end or a newer one replaced it before the next reading: READY | SL-3 |
| CX-33 | Captures agree on every shared record, but their records together are no valid dataset, as when a later capture numbers the native book from a lower id again | `captures_not_one_history` | One numbering throughout: READY | SL-3 |
| CX-34 | An order was filled on a book of its own capture, while another capture of the chain holds an eligible book that the order would have met first | `segment_misses_known_observation`, `order`, also where price and quantity would be the same | The other book is not eligible, for each reason of CX-31, or it is eligible but comes after the order's own book. READY; fill, fees, position and every later figure are the same, and the order is not named: it adds no `execution_outcome_without_book` | SL-3, SL-5 |
| CX-35 | As CX-34, but the order was refused when it met its book, on that book or by the risk check | `segment_misses_known_observation`, `order`, also where the other book would refuse it for the same reason | As in CX-34: READY, the same refusal, and the order is not named | SL-3, SL-5 |
| CX-36 | The risk check refuses an order, and another capture alone holds the mark that this check would have read, one received exactly at the fill instant included | `segment_misses_known_observation`, `order`: where the order would then fill, and equally where it is refused again and every recorded figure, or even the price of the mark, is the same | No reading selects the mark: it was received after the fill instant, a newer one had replaced it by then, or the order met no book or was refused on its book, before any risk check. READY | SL-3 |

CX-02 has one test for each of its five foreign identities, and CX-17 one for each of its four. CX-09 to CX-11, CX-28 to
CX-32 and CX-34 to CX-36 have one test for each instant, each reading and each reason they name, control included.
CX-31, CX-34 and CX-35 share their extra books and not their expected result: what an ineligible book leaves behind is
an order without a book in the first, a fill in the second and a refusal in the third. CX-29 to CX-32 and CX-34 to CX-36
name the part in which the missing observation acts first. Every later part that changes with it is reported as well. No
further products of cases are needed: the families act on different inputs, and each refusal is reported on its own.

## 11. Requirement, witness and consumer

| Rule | Witness | Produced in | Consumed by |
|---|---|---|---|
| SL-1 | CX-01 to CX-03, CX-05, CX-06, CX-08 | Evidence module | EF-7 v3 |
| SL-2 | CX-02, CX-03 | Accepted verifiers; the evidence names the rest | EF-7 v3 |
| SL-3 | CX-07, CX-19, CX-29 to CX-36 | Evidence module, through the accepted dataset, run and economics builders and the accepted mark reader | EF-7 v3; the pre-paper frame dataset already needs it |
| SL-4 | CX-09 to CX-12, CX-19 | Evidence module; interior by the ingress | EF-7 v3 |
| SL-5 | CX-13, CX-31, CX-34, CX-35 | Evidence module | The verdict of the evidence and of EF-7 v3 |
| SL-6 | CX-19, CX-22 | Evidence module | EF-7 v3 |
| SL-7 | CX-17, CX-18, CX-20, CX-21 | EF-6 and metrics; the evidence refuses on their codes | EF-7 v3 |
| SL-8 | CX-25 to CX-27 | Evidence module | EF-7 v3 |
| SL-9 | CX-04, CX-23 | Evidence verifier | EF-7 v3 verifier |
| SL-10 | CX-15 | Evidence module | Stated only. A later EF-8 or release version may not accept an earlier instant |
| SL-11 | CX-14 to CX-16, CX-28 | Accepted engine and ingress; the evidence binds the capture | EF-7 v3 |
| SL-12 | CX-23, CX-24, CX-26 | EF-7 module | The five readers of section 8, each of which refuses |
| SL-13 | CX-23, CX-24 | Pinned digests of the accepted artifacts | Every accepted reader |
| SL-14 | CX-25 | No field exists | None |

## 12. Closure of the later construction

One construction closes the method. It runs under the owner's standing product authority, with its own protected audit,
exact-head CI and human merge authorization.

| Id | Work | Done when |
|---|---|---|
| IC-1 | The evidence module: builder, serializer, strict parser, digest, total verifier, one assembly path. It computes the comparison of SL-3 with the accepted public builders and the accepted public mark reader and copies no rule of the run or the engine | CX-01 to CX-22, CX-25 and CX-27 to CX-36 pass against the public functions |
| IC-2 | EF-7 v3 as an opt-in version in its module; v2 and the refusal of v1 untouched | CX-23 and CX-26 pass |
| IC-3 | The boundary of the five readers, without changing them | CX-24 passes for each |
| IC-4 | Regression pins for the ingress, dataset, run, economics, metrics, EF-6, pre-paper and EF-7 v2 artifacts | Digests equal those of the base |
| IC-5 | A synthetic world that starts from native observations and passes EF-6 and every pre-paper gate: at least three windows, the warmup, and the complete star grid of registered variants that the sensitivity gate needs | CX-26 passes from observations to EF-7 v3, through the accepted builders only |
| IC-6 | A construction record with the map of section 11 to real test names, and the graph of the [Edge Factory design] §1a | Every rule and every CX row has a named test |

Files: the evidence module, `edge_paper_admission_decision.py`, new test files, the two documents of IC-6 and the phase
map. Any other source file means that the boundary of this record was missed, and the construction stops and reports it.

Conditions on its tests:

- each new test file builds its own world, imports no other test module and shares no mutable state, so that any shard
  order gives the same result;
- an `assert` holds one pure expression; what has an effect runs before it;
- the full product validation ladder applies, and no check is suppressed, weakened or skipped;
- before publication the writer predicts, by the grouping rule of `agent_workflow.md` section 24.5, whether the new test
  files withhold an existing N7 profile, and reports the answer. This record claims no N7 qualification.

## 13. Classified inventory

| Item | Class |
|---|---|
| SL-1 to SL-14, the evidence and the gates of section 7 as a method | RESOLVED_METHODOLOGY |
| IC-1 to IC-6 | MISSING_CONSTRUCTION |
| G-BAR, G-STRESS; FCD-12 | PENDING_HUMAN_DECISION |
| G-PM; a later version of each of the five EF-7 readers | MISSING_CONSTRUCTION, after the decisions they wait for |
| OG-1 to OG-6; M1, D1, E-1, X-H1 | BLOCKED_EXTERNAL |
| OG-7 | PENDING_HUMAN_DECISION, after an external source is found |
| R-3, when a revalidation was known; E-2, provenance of the executed signal | UNPROVEN_PROVENANCE. SL-10 gives a lower bound and closes neither |

Outside this method, each for its own reason:

| Context | Why it is not covered |
|---|---|
| Raw provider files | Parsing them is provider-specific. It belongs to the qualification of a source |
| The archives of governed-paper day seals, and own-history coverage | They lie after EF-7. Own history has its own accepted source record (`governed_paper_own_history_source.py`). A link for the day-seal archives would be a separate method |
| Chains of more than one instrument | EF-6 fails them itself |
| Regime evidence | EF-6 does not consume it |
| Trade and index streams of a capture | The ingress checks them and they stay in the dataset. The v1 engine does not read them, so nothing more is claimed for them |
| The size of a real capture | Nobody has measured whether these in-memory artifacts can hold more than a year of real depth-50 updates. The method does not depend on the answer; a source qualification will |

## 14. Admission effect and non-claims

- **Admission effect: none.** This change edits no code, test, policy, approval table, schedule, seal or setup file.
  Every governed S1 entry stays refused as before.
- **Not claimed:** a qualified or real source, verified rights, complete coverage, funding finality, a real backtest, an
  edge, profitability, readiness, construction readiness or Stage-4 credit.
- **No authority** for implementation by itself, source acquisition or qualification, procurement, approval-table
  entries, real paper, shadow, live, orders, positions, capital, a scheduler, a connector, ready-for-review or merge.
- The accepted own-history items C-1 to C-7, the 103 protective requirements, C1–C9, DEC-1, R-1 to R-3, E-1 to E-3 and
  G-1 keep their text and their state.

## 15. Verification of this adoption

| Check | Requirement |
|---|---|
| Scope | The change adds this record and section 30 of the phase map. The base phase map is an exact byte prefix of the new one. No other byte changes |
| Decision | The reply is quoted, the question is identified by id, length and digest, and every point that goes beyond them is listed in section 2 |
| Facts | Each statement about accepted behavior holds for the blobs below |
| Completeness | Each SL rule has a witness in section 10 and a row in section 11. Each CX row names an SL rule and is assigned in section 12. Each reading of the accepted run and v1 engine belongs to a part of SL-3 |
| Format | `git diff --check` is clean and every relative link resolves |

Files read for this record, at the base:

| File | Blob |
|---|---|
| `docs/PRDV4_MULTI_MARKET_CRYPTO.md` | `61dc77af8752c32bd1f46afa777a40dfd99b52d0` |
| `docs/crypto_core/paper_trading_phase_map.md` | `2c57fd1f94ed8203686d65c7a57b395173339cd8` |
| `docs/crypto_core/s1_approved_doctrine_adoption_v1.md` | `d351b4fb0f92e03ab96e11f71708b733f9c3cb16` |
| `docs/crypto_core/s1_own_history_measurement_doctrine_adoption_v1.md` | `b1ce3ad835640259c0699aeb18afb3635fce2750` |
| `docs/crypto_core/s1_own_history_residual_doctrine_adoption_v1.md` | `0d3e140f041d1f39da018e533a0319b04929f17d` |
| `docs/crypto_core/s1_own_history_construction_v1.md` | `0eb308ebe49e32b62380918dbad83ea89ea70e6e` |
| `docs/crypto_core/s1_unified_protective_doctrine_adoption_v2.md` | `7165e3f0e79c642be7c6f4b165a9a4f3f702291c` |
| `docs/crypto_core/edge_factory_design.md` | `3a5697a14fc2726b2e0545f7691932c60c62a314` |
| `docs/crypto_core/governance_decision_framework.md` | `80505c26904c9d6f591051eba6187479da4699db` |
| `src/crypto_core/data/requirements.py` | `99053556b2b304117ef94305305a7b82ff27d1f4` |
| `src/crypto_core/validation/authenticated_pit_ingress.py` | `afa09007e090b0db3fa86c9341c956d75050e324` |
| `src/crypto_core/validation/historical_pit_dataset.py` | `22c363b46b0279427a0d4537ee3e3a8c6e92ec56` |
| `src/crypto_core/validation/edge_source_packet_evidence.py` | `4e9f12bd6e2b9d029d9fc68a27dbe3627f779e14` |
| `src/crypto_core/validation/strategy_executable_binding.py` | `b88293000658385bdd12b5fea9c241039479e609` |
| `src/crypto_core/validation/strategy_executable_profiles.py` | `40f50bc8bf9737f76cbb7c571bf0fecbf12c91c9` |
| `src/crypto_core/validation/historical_decision_run.py` | `a75a9ea48ec8a8a2a9bb454d5edb1883083d13f2` |
| `src/crypto_core/validation/historical_execution_economics_policy.py` | `fc0cf81be685401d84fe2d1a094777cc48069121` |
| `src/crypto_core/validation/historical_execution_economics.py` | `08ade98e518b46a5f26e3e8883f724a9176414bd` |
| `src/crypto_core/validation/historical_ohlc_bar_archive.py` | `ff9de86f8dff76697826b3f47e02be513935e8af` |
| `src/crypto_core/validation/historical_walk_forward_metric_policy.py` | `e2be56188fe6e797438a24251ca6212d695afd73` |
| `src/crypto_core/validation/historical_walk_forward_metrics.py` | `25e938b78949ca632cdcf1cfb9aa6568d473eaff` |
| `src/crypto_core/validation/edge_leakage_bias_evidence.py` | `1f5c0083aada2594ae576ab30994d5ac787e9282` |
| `src/crypto_core/validation/edge_walk_forward_oos_evidence.py` | `54f4d50b8adb4a1fac908153c6dda69351f80b48` |
| `src/crypto_core/validation/edge_pre_paper_validation_evidence.py` | `a46ab2c44287e4293f4753af67155f97df222296` |
| `src/crypto_core/validation/edge_paper_admission_decision.py` | `c12893bcbbf840084943768b46293110976495fc` |
| `src/crypto_core/validation/edge_kill_quarantine_decision.py` | `ed3d1a763d7a4dd4eabb3b52f399a3fb09973fbf` |
| `src/crypto_core/validation/paper_portfolio_allocation_decision.py` | `b250fe22523b942780884d0a9422da622c79e0c1` |
| `src/crypto_core/validation/governed_paper_execution_authority.py` | `c9cccabd0b84f2021836bca14204cb90cf378f9d` |
| `src/crypto_core/validation/governed_paper_incubation_authority.py` | `b31a851ebe99f23b5af44df31c3c08da476f8ae3` |
| `src/crypto_core/validation/governed_paper_own_history_source.py` | `671b147991e48944dc528baef5b68dc65584df0a` |
| `src/crypto_core/validation/governed_admitted_variant_paper_execution.py` | `1df0911e26286ef457966ad5268a59c4f88fa050` |

[PRDV4]: ../PRDV4_MULTI_MARKET_CRYPTO.md
[Companion]: s1_approved_doctrine_adoption_v1.md
[own-history record]: s1_own_history_measurement_doctrine_adoption_v1.md
[own-history residual record]: s1_own_history_residual_doctrine_adoption_v1.md
[own-history construction]: s1_own_history_construction_v1.md
[protective record]: s1_unified_protective_doctrine_adoption_v2.md
[Edge Factory design]: edge_factory_design.md
[governance framework]: governance_decision_framework.md
[phase map]: paper_trading_phase_map.md
