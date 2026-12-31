"""Governed admitted-variant paper execution (GOVERNED_PAPER_TYPED_PROVENANCE_V2): day seals and lineage evidence.

Design authority: ``docs/crypto_core/multi_sleeve_risk_governance_design.md`` section 7. Paper-only, deterministic,
point-in-time and fail-closed. It creates no order, reserves no capital and proves no venue fill or readiness.

The ONE economics authority is ``historical_execution_economics``. Every day ``k`` (window ``[E_k, E_{k+1})``) is sealed
at ``E_{k+1}`` by an authenticated prefix replay from the immutable genesis G:

* the decision run over ``[G, E_{k+1})`` and its economics are BUILT here from the archive ``dataset_k`` and the
  genesis's canonical authorities (never supplied), then re-run under the neutral admission schedule of every
  AUTHORIZED cycle so far (``simulate_historical_execution_governed_paper``). The archive holds only records known at
  ``E_{k+1}``, and it must reproduce the cycle's opening quote ``m(E_k)``;
* entry safety (``S1_PAPER_ENTRY_SAFETY_CLOSURE_V1``, ``governed_paper_entry_safety``): every decision of the run whose
  resulting direction is LONG or SHORT is evaluated at its own decision instant against the PRDV4 §1.21 NO-TRADE
  conditions and the §1.9 Family B gates, over the archive and the genesis facts. The schedule lists every refused
  decision and the engine refuses its entry, never an exit. The seal carries the day's evaluations and the digest of
  the whole evaluation;
* the engine content of every event before ``E_k`` must equal the previous seal's (X1, the prefix digest); the intent
  the previous replay's end left pending is excluded from both prefixes and keeps its deciding-cycle lineage (B3);
* the closing head attestation at ``E_{k+1}`` validates or invalidates the day, never authorizes it (X3). A changed head
  needs the re-proven successor receipts, effective inside the day, and their earliest instant invalidates every later
  decision and fill inside the economics (X2). A successor inside an already sealed day is a contradiction;
* the day's executed fills are projected through the accepted generic paper chain (capacity gate over the deciding
  cycle's derived reservation, order request, signal bridge, admission, intent, pass-through fill, position, PnL report,
  episode run, realized PnL and end-to-end episode). Every primitive must equal the engine exactly (X4); a fill on a
  side its deciding cycle did not authorize blocks the day (B2, defence in depth: the engine already refuses it);
* funding (B4): a settlement whose rendered scale-18 amount is not EXACTLY ``-q * m * r`` over the engine's own factors
  blocks the day, and the cumulative funding of the sealed events must equal the engine's at the day boundary. Rounded
  values never re-enter accounting as exact truth;
* the day close is the engine's own visible mark at ``E_{k+1}`` and the chain position after the day's fills.

The governed outcome itself is re-provable by anyone through ``verify_governed_paper_outcome``: typed identity
against a re-run of the engine under the outcome's own schedule, so the engine never depends on this contract.

A seal is a LOCAL derivation that trusts its predecessor seal only after recomputing its self-digest and typed form.
Only ``GovernedPaperExecutionEvidence`` proves a lineage: it re-proves every cycle and every seal by typed identity
against its rebuild and binds them pairwise (history, closing attestation, prefix, archive growth, pending lineage,
invalidation). A forged or stale seal never inherits authentic status.

Protective lineage (``PROTECTIVE_POSITION_LIFECYCLE_V1``, seal v3 and evidence v3). Every seal of a protective lineage,
from day 0 on, carries ``GovernedPaperDayProtectionInputs``; a lineage never switches mid-way, in either direction:

* the protective authority (DEC-1, ``governed_paper_protective_authority``) is re-proven, of this genesis and the same
  on every day; an authentic authority that is not AUTHORIZED blocks the day. Its human revocations must be effective
  inside the day, and the earliest instant ever revoked persists. Its window, ended by its expiry or that revocation,
  is the schedule's protective window (schedule v3);
* the replay builds the economics under the authority's position-management policy and the day's authenticated OHLC
  archive (only bars known at ``E_{k+1}``, of the adopted source). The entry gate evaluates rule set v2 on the same
  protective context, so backtest and governed paper apply one protective semantics;
* X4 for a protective fill: it is projected through the reservation of the cycle that decided its excursion's opening
  intent, which is today's cycle, the pending cycle, or the excursion cycle the previous seal named. A protective fill
  must be close-only, never bound to the cycle's direction authority (DEC-1). An excursion still open at ``E_{k+1}``
  names its deciding cycle, and the next seal must be given exactly that cycle, re-proven;
* X1 for a protective attempt left pending by the replay's end: it is excluded from both prefixes by its attempt instant
  and fills, or not, in a later day's replay. The day's protective obligations, and those still outstanding, are
  counted.

Without protection inputs, every seal and evidence is exactly the accepted v2 artifact.

Native portfolio NO-TRADE lineage (``S1_NO_TRADE_NATIVE_MEASUREMENT_CLOSURE_V1``, seal v4 and evidence v4). A protective
lineage whose protection inputs set ``portfolio_no_trade`` does so on every day from day 0, and never switches. Its
schedule is the engine's information-time schedule v4: every admission of its replay, at a decision and at a fill, reads
the publication-visible equity, and an entry fill above 25% of NAV is refused at the fill. Its entry gate evaluates rule
set v3: NT-R02, NT-R03 and NT-R04 on the governed decision portfolio the one engine derives under the schedule. The
admissions are sequential (``governed_paper_entry_safety_sequential_refusals``): the replay starts from every entry
refused and re-evaluates under the previous round's refusals until the schedule refuses exactly the entries its own
evaluation refuses, the unique causal fixed point, so each entry is judged on the portfolio its admitted predecessors
produced. The engine then re-runs under that schedule. Every other rule is the v3 lineage's, and without
``portfolio_no_trade`` every protective seal and evidence is exactly the accepted v3 artifact.

Native market-data integrity lineage (``S1_MARKET_DATA_INTEGRITY_NATIVE_MEASUREMENT_CLOSURE_V1``, seal v5 and evidence
v5). A native portfolio lineage whose protection inputs set ``market_data_integrity`` does so on every day from day 0,
and never switches. Its entry gate evaluates rule set v4: rule set v3 with NT-D01, NT-D03, NT-D04 and NT-D05 measured
on the day's archive (its LAST_TRADE and INDEX_PRICE series under the genesis data contract) and on the protective OHLC
archive as the kline feed candidate. Those readings are facts of the archive at each decision and never of the
schedule, so the sequential admission and every other rule are the v4 lineage's, and without
``market_data_integrity`` every portfolio seal and evidence is exactly the accepted v4 artifact.

Proven kill-switch escalation lineage (``S1_KILL_SWITCH_PROVEN_ESCALATION_CLOSURE_V1``, seal v6 and evidence v6). A
market-data integrity lineage whose protection inputs set ``kill_switch_escalation`` does so on every day from day 0,
and never switches. Its entry gate evaluates rule set v5: rule set v4 with NT-R01 read on the proven lower bound of the
PRDV4 §1.19 ladder that each sequential-admission round derives from its own governed re-run
(``governed_paper_kill_switch``), and NT-T02 BLOCKED. The ladder is re-derived from G at every seal from authenticated
inputs only; no kill-switch state is ever an input, carried over or selected as the newest one. The seal binds the
ladder digest and the ladder's prefix before ``E_k`` and before ``E_{k+1}``, and the prefix before ``E_k`` must equal the
previous seal's (X1 for the ladder), so no replay rewrites a sealed kill-switch history. Without
``kill_switch_escalation`` every market-data seal and evidence is exactly the accepted v5 artifact, and no v2-v5
payload carries a seal v6 field.

Family B regime lineage (``S1_FAMILY_B_REGIME_TREND_ACTIVATION_GATE_CLOSURE_V1``, seal v7 and evidence v7).
* A kill-switch lineage whose protection inputs carry a regime context does so on every day from day 0, and never
  switches. The context is the regime policy, its approval and the policy's MARK bar archive known at ``E_{k+1}``.
* Its entry gate evaluates rule set v6: rule set v5 with the Family B regime, trend and activation readings of the
  regime evidence that each evaluation derives over ``[G, E_{k+1})`` (``governed_paper_regime_state``). That evidence is
  a frozen log of evaluations, each known at its own knowledge instant and never revised.
* The policy and its approval stay the same across the lineage.
* The seal binds the regime evidence digest and the log's prefix before ``E_k`` and before ``E_{k+1}``. The prefix before
  ``E_k`` must equal the previous seal's (X1 for the regime), so no replay rewrites a sealed regime history. The lineage
  evidence refuses a regime archive that rewrites or backfills a bar.
* Without a regime context every kill-switch seal and evidence is exactly the accepted v6 artifact, and no v2-v6 payload
  carries a seal v7 field. Only an approval the active table admits is ever used, and the production table admits none.

Integrated risk and system-safety lineage (``S1_INTEGRATED_RISK_AND_SYSTEM_SAFETY_CLOSURE_V1``, seal v8 and evidence v8).
* A regime lineage whose protection inputs set ``system_safety`` does so on every day from day 0, and never switches.
* Its entry gate evaluates rule set v7: rule set v6 with SYSTEM-STATE read on the PRDV4 §1.29 proven lower bound and
  HZ-STOP, HZ-LIMITS and SCALE-1 appended (``governed_paper_entry_safety``, ``governed_paper_system_state``). Each reading
  is a function of one decision's own facts at its own instant, so the sequential admission is unchanged.
* The seal binds the system-state evidence digest of the evaluation. Its readings derive from the decisions' ladder
  facts, archive facts and governed latency, whose sealed inputs the existing X1 rules (engine prefix, ladder prefix,
  regime prefix, archive growth) already bind; no state history is claimed, so no further prefix exists.
* HZ-STOP can pass only under a position-management policy v2, whose engine applies the PRDV4 §1.27/§8.3 INTRADAY initial
  stop beside the §1.9 stop. Without ``system_safety`` every regime seal and evidence is exactly the accepted v7
  artifact, and no v2-v7 payload carries a seal v8 field.

Approved sizing chain lineage (``S1_APPROVED_SIZING_CHAIN_CONSTRUCTION_V1``, seal v9 and evidence v9).
* An integrated lineage whose protection inputs carry a sizing context does so on every day from day 0, and never
  switches. The context is the CTR source known at ``E_{k+1}``, or none: one qualification for the whole lineage (or none
  on every day), its revocations append-only and each effective inside the day that adds it, and its capture complete
  through ``E_{k+1}``. The lineage evidence refuses a capture that rewrites a record or backfills one received at or
  before ``E_k``, so no reading at or before ``E_k`` can change.
* Its schedule is the engine's schedule v5: the information-time schedule v4 with the fill-time exposure envelopes and
  depth caps derived from the genesis, the run, the archive and the CTR source (``governed_paper_sizing_chain``), facts
  of the inputs alone. Its entry gate evaluates rule set v8: rule set v7 with ENVELOPE-FIT, SCALE-1 under A9' and
  CTR-DEPTH on the sizing evidence each evaluation derives, a function of the inputs and of each decision's own
  snapshot, so the sequential admission is unchanged.
* The seal binds the sizing evidence digest and the CTR source binding (qualification, revocations, capture and its
  record count). Without a sizing context every integrated seal and evidence is exactly the accepted v8 artifact, and no
  v2-v8 payload carries a seal v9 field.

Protective obligation ledger v2 lineage (``S1_PROTECTIVE_OBLIGATION_LEDGER_V2_ENGINE_CONSTRUCTION_V1``, seal v10 and
evidence v10).
* A sizing chain lineage whose protection inputs carry a protective ledger context does so on every day from day 0, and
  never switches. The context holds the IR-2 integrity trigger proofs known at ``E_{k+1}`` (none in production, whose
  approval table admits no anchor): append-only, each authentic and admitted, and each new proof's instant inside the
  day that adds it, so no sealed day gains a trigger after its seal.
* Its schedule is the engine's schedule v6: schedule v5 with the exposure halt and the flatten window the proofs imply
  (``governed_paper_protective_ledger``), facts of the inputs alone. Its entry gate evaluates rule set v9: rule set v8
  with PROTECTIVE-LEDGER on the v2 ledger each evaluation derives from the same engine re-run.
* A flatten child's fill is projected like a protective fill: close-only, never bound to the cycle's direction
  authority (DEC-1), through the reservation of the cycle that decided its excursion. A child left in flight by the
  replay's end is excluded from both prefixes by its instant; a seal's pending child is the previous seal's own (the
  same instant) or one made inside its own day.
* The seal binds the ledger evidence digest, the ledger's prefix before ``E_k`` and before ``E_{k+1}`` (X1 for the
  ledger: the prefix before ``E_k`` must equal the previous seal's), the integrity proof digests and the count of open
  obligations. Without a protective ledger context every sizing chain seal and evidence is exactly the accepted v9
  artifact, and no v2-v9 payload carries a seal v10 field.

Native risk measurement lineage (``S1_NATIVE_RISK_MEASUREMENT_CONSTRUCTION_V1``, seal v11 and evidence v11).
* A protective ledger lineage whose protection inputs carry a RECORD B risk context does so on every day from day 0, and
  never switches. The context is the risk policy and its approval, the same on every day, and the policy's MARK bar
  archive known at ``E_{k+1}``: every bar visible by then, none rewritten and none backfilled before the day.
* Its schedule is the engine's schedule v7: schedule v6 with the fill-time CVaR bounds the context and the archive imply
  (``governed_paper_risk_measurement``), facts of the inputs alone; the engine also refuses an exposure-increasing fill
  whose FCD-01 open risk at its stop exceeds 4% of equity. Its entry gate evaluates rule set v10: rule set v9 with
  NT-R03, NT-R05, NT-M01, NT-X03 and HZ-LIMITS read on the risk evidence each evaluation derives, the ladder v2 (T8) and
  the system state v2 (S3, S6), and the §1.18, HZB-1 and §7.2 checks appended.
* The seal binds the risk policy, approval and archive digests, the risk evidence digest and its prefix before ``E_k`` and
  before ``E_{k+1}`` (X1 for the risk evidence: the prefix before ``E_k`` must equal the previous seal's). Only an approval
  the active table admits is used, and the production table admits none. Without a risk context every protective ledger
  seal and evidence is exactly the accepted v10 artifact, and no v2-v10 payload carries a seal v11 field.

Kelly reading lineage (``S1_KELLY_DEFINED_READING_CONSTRUCTION_V1``, seal v12 and evidence v12).
* A native risk measurement lineage whose protection inputs opt in to the RECORD A Kelly reading does so on every day from
  day 0, and never switches. It needs no further input: every Kelly fact is derived from the day's own replay.
* Its schedule is the engine's schedule v8: schedule v7 with RECORD A's Kelly fit (KD-1..KD-12 with the D-A1 fit of
  ``S1_KELLY_DA1_DECISION_V1``) at every exposure-increasing fill. Its entry gate evaluates rule set v11: rule set v10 with
  SCALE-1's Kelly-fit term read on the Kelly evidence each evaluation derives from the same re-run.
* The seal binds the Kelly evidence digest and its prefix before ``E_k`` and before ``E_{k+1}`` (X1 for the Kelly evidence:
  the prefix before ``E_k`` must equal the previous seal's). No incubation record exists, so no reading is covered and
  every S1 entry stays refused. Without the opt-in every risk measurement seal and evidence is exactly the accepted v11
  artifact, and no v2-v11 payload carries a seal v12 field.

Unified temporal incubation authority lineage (``S1_TEMPORAL_AUTHORITY_UNIFIED_CONSTRUCTION_V1``, seal v13 and evidence v13).
* A Kelly reading lineage whose protection inputs carry an incubation context does so on every day from day 0, and never
  switches. The context is the incubation policy (the same on every day), the registry rows and the A3-A6 bases known at
  ``E_{k+1}``: both append-only, every one published at or before ``E_{k+1}`` and every new one published inside the day
  that adds it (at or after ``E_k``), so no sealed instant ever gains a fact (B1).
* Its entry gate evaluates rule set v12 (``governed_paper_incubation_authority``): rule set v11 read in decision order on
  the ONE point-in-time incubation authority of the genesis's lineage-edge key. Its schedule is the engine's schedule v9,
  carrying the incubation decisions, the FILL segments of the same authority and its U5 coverage. Those depend on the
  admissions, so the replay settles the one causal fixed point of the refusals and the incubation bounds together.
* The seal binds the policy, row and basis digests, the incubation evidence digest, the attempt count and the incubation
  prefix before ``E_k`` and before ``E_{k+1}`` (X1 for the incubation authority: the prefix before ``E_k`` must equal the
  previous seal's). The production table admits no row, basis, policy or C2 horizon, so no production record is ever
  ACTIVE. Without an incubation context every Kelly seal and evidence is exactly the accepted v12 artifact, and no v2-v12
  payload carries a seal v13 field.

Protective lifecycle lineage (``S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1``, seal v15 and evidence v15; no v14 exists on the
accepted line).
* An incubation lineage whose authority carries a position-management policy v3 and whose protection inputs carry a
  protective lifecycle context is one on every day from day 0, and never switches; neither exists without the other. The
  context is the market-volume source, or none: the same qualification on every day, its revocations append-only and
  effective inside the day that adds them, and its capture complete through ``E_{k+1}`` and, across the lineage, append-only
  and never backfilled. The integrity proofs and the CTR source stay in the contexts that already carry them.
* Its DEC-1 authority is proven once per day (``GovernedPaperProtectiveAuthorityProof``), and the entry gate, the plan and
  the ledger all read that one proof. Its protective revocations are append-only too: every day supplies and every seal binds
  all of them, each one effective inside the day that adds it. Seals v3 to v13 keep binding those of their own day alone.
* Its schedule is the engine's schedule v11: schedule v9 with the protective plan (``governed_paper_protective_plan``): the
  proven triggers and risk states, the ADV each reference freezes and the strict request bounds. A plan rests on the ladder
  and the system-state readings of its own re-run, so the replay settles the one causal fixed point of the refusals, the
  incubation bounds and the plan together. Its entry gate evaluates rule set v14, whose PROTECTIVE-LEDGER reads the
  lifecycle ledger (``governed_paper_protective_lifecycle_ledger``), the independent reconstruction of that re-run.
* The seal binds the market-volume qualification, revocation and capture digests, the lifecycle evidence digest and its
  prefix before ``E_k`` and before ``E_{k+1}`` (X1 for the lifecycle: the prefix before ``E_k`` must equal the previous
  seal's), and requires that ledger to be the one of the sealed re-run, over a plan that is the derived one. No v2 ledger
  exists in such a lineage, and its seals carry no digest of one; the count of open obligations is the lifecycle ledger's.
* A child of the linear path is cut to the scale-18 grid, so its exact realized PnL can need more decimals than the
  engine's rendering keeps. X4 therefore compares the generic chain with the exact product over the engine's own factors,
  and the engine's rendering must be that product's. Seals v2 to v13 keep refusing such a fill. B4 is unchanged: a funding
  amount that is not exact at scale 18 blocks the day, for the accepted funding evidence carries no longer one.
* Its incubation prefix is the run-independent form of ``governed_paper_incubation_prefix_digest``, so the lineage goes on
  after an entry decided with a known closed trade, where a seal v13 lineage ends, fail-closed.
* No human approved a policy v3, so no production authority over one is AUTHORIZED and every production day of such a
  lineage is BLOCKED. Without the context every incubation seal and evidence is exactly the accepted v13 artifact, and no
  v2-v13 payload carries a seal v15 field.

Own-history lineage (``S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1``, seal v16 and evidence v16).
* A protective lifecycle lineage whose protection inputs carry own-history inputs is one on every day from day 0, and never
  switches. They are the qualified source of the lineage's publications known at ``E_{k+1}``, with its coverage statements and
  quarantine releases, or none (``governed_paper_own_history_source``), and the EF-8 successor receipts of every earlier day.
* The receipts of all days are one chain from the genesis receipt to the closing head. The source only grows: each seal
  binds its qualification, revocations, releases and capture with the number of its segments, and the next one proves from
  those digests alone that it holds the same artifacts, and that every added one became known at or after ``E_k``.
* Its schedule is the engine's schedule v12, under which the replay also records what the own history is measured from. Its
  entry gate evaluates rule set v15 on the own history (``governed_paper_own_history``) of its own re-run. The fill-time
  exposure envelopes follow from that history, so the replay settles the one causal fixed point of the refusals, the
  incubation bounds, the plan and the envelopes together.
* The seal binds the own-history evidence digest and the prefixes before ``E_k`` and before ``E_{k+1}`` of that evidence and
  of the allocation derived from it (X1: each prefix before ``E_k`` must equal the previous seal's), and requires both to be
  those of the sealed re-run. A prefix holds what was visible before its end: a final rate published later, and every NAV and
  closed trade that carries it, enter with the first seal whose day saw it, and rewrite no earlier one.
* The production table admits no source and no release, so in production no reading of such a lineage is defined and no NAV is
  verified: of its own history only a fill rate no completion could lift can refuse. Without the inputs every protective
  lifecycle seal and evidence is exactly the accepted v15 artifact, and no v2-v15 payload carries a seal v16 field.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, fields, is_dataclass, replace
from enum import Enum
from fractions import Fraction

from crypto_core.strategy.spec import StrategySpec, strategy_spec_digest
from crypto_core.validation.edge_artifact_core import (
    EdgeArtifactError,
    EdgeEvidenceStatus,
    EdgeEvidenceVerification,
    EdgeGateVerdict,
    edge_canonical_json,
    edge_is_hex64,
    edge_payload_digest,
    edge_scope_violation,
    edge_sha256_text,
)
from crypto_core.validation.edge_kill_quarantine_decision import (
    EdgeKillQuarantineDecision,
    EdgeLifecycleState,
    verify_edge_kill_quarantine_decision,
)
from crypto_core.validation.governed_paper_allocation_envelope import (
    GovernedPaperAllocationError,
    governed_paper_allocation_timeline_prefix_digest,
)
from crypto_core.validation.governed_paper_ctr_qualification import (
    GovernedPaperCtrError,
    governed_paper_ctr_canonical_context,
)
from crypto_core.validation.governed_paper_entry_safety import (
    GovernedPaperEntrySafetyDecision,
    GovernedPaperEntrySafetyEvidence,
    GovernedPaperEntrySafetyOwnHistoryContext,
    GovernedPaperEntrySafetyPortfolio,
    GovernedPaperEntrySafetyProtection,
    GovernedPaperEntrySafetyRegimeContext,
    build_governed_paper_entry_safety_evidence,
    governed_paper_entry_safety_entry_sequences,
    governed_paper_entry_safety_sequential_refusals,
)
from crypto_core.validation.governed_paper_execution_authority import (
    GovernedPaperApprovalKind,
    GovernedPaperCycleAuthority,
    GovernedPaperCycleInputs,
    GovernedPaperCycleReservation,
    GovernedPaperCycleStatus,
    GovernedPaperGenesis,
    GovernedPaperGenesisAuthority,
    GovernedPaperGenesisInputs,
    governed_paper_cycle_admission_window,
    governed_paper_cycle_authority_digest,
    governed_paper_cycle_reservation,
    governed_paper_genesis_authority,
    governed_paper_sealed_history_digest,
    verify_governed_paper_cycle_authority,
)
from crypto_core.validation.governed_paper_incubation_authority import (
    GovernedPaperIncubationContext,
    GovernedPaperIncubationError,
    canonical_governed_paper_incubation_context,
    governed_paper_incubation_prefix_digest,
    governed_paper_incubation_schedule_bounds,
)
from crypto_core.validation.governed_paper_kelly_reading import governed_paper_kelly_prefix_digest
from crypto_core.validation.governed_paper_kill_switch import governed_paper_kill_switch_prefix_digest
from crypto_core.validation.governed_paper_market_volume import (
    GovernedPaperMarketVolumeError,
    governed_paper_market_volume_canonical_context,
)
from crypto_core.validation.governed_paper_own_history import governed_paper_own_history_prefix_digest
from crypto_core.validation.governed_paper_own_history_source import (
    GovernedPaperOwnHistoryBinding,
    GovernedPaperOwnHistoryContext,
    GovernedPaperOwnHistorySourceError,
    governed_paper_own_history_binding,
    governed_paper_own_history_canonical_context,
    governed_paper_own_history_extension,
    governed_paper_own_history_lifecycle_refused_from,
    governed_paper_own_history_lineage,
)
from crypto_core.validation.governed_paper_protective_authority import (
    GovernedPaperProtectiveAuthority,
    GovernedPaperProtectiveAuthorityError,
    GovernedPaperProtectiveAuthorityInputs,
    GovernedPaperProtectiveContext,
    GovernedPaperProtectiveRevocation,
    governed_paper_protective_authority_context,
    governed_paper_protective_window,
    verify_governed_paper_protective_revocation,
)
from crypto_core.validation.governed_paper_protective_ledger import (
    GovernedPaperProtectiveLedgerContext,
    GovernedPaperProtectiveLedgerError,
    governed_paper_protective_ledger_canonical_context,
    governed_paper_protective_ledger_prefix_digest,
    governed_paper_protective_ledger_schedule_bounds,
)
from crypto_core.validation.governed_paper_protective_lifecycle_ledger import (
    governed_paper_protective_lifecycle_prefix_digest,
)
from crypto_core.validation.governed_paper_protective_plan import (
    GovernedPaperProtectiveAuthorityProof,
    GovernedPaperProtectiveLifecycleContext,
    GovernedPaperProtectivePlanError,
    GovernedPaperProtectiveSources,
    derive_governed_paper_protective_plan,
)
from crypto_core.validation.governed_paper_regime_state import (
    governed_paper_regime_prefix_digest,
    verify_governed_paper_regime_approval,
    verify_governed_paper_regime_policy,
)
from crypto_core.validation.governed_paper_risk_measurement import (
    GovernedPaperRiskContext,
    GovernedPaperRiskError,
    derive_governed_paper_risk_market,
    governed_paper_risk_fill_bounds,
    governed_paper_risk_prefix_digest,
    verify_governed_paper_risk_approval,
    verify_governed_paper_risk_policy,
)
from crypto_core.validation.governed_paper_sizing_chain import (
    GovernedPaperSizingContext,
    GovernedPaperSizingError,
    governed_paper_sizing_fill_bounds,
)
from crypto_core.validation.governed_paper_typed_identity import (
    GovernedPaperTypeDomain,
    governed_paper_typed_image,
    governed_paper_verify_rebuilt,
)
from crypto_core.validation.historical_decision_run import build_historical_decision_run
from crypto_core.validation.historical_execution_economics import (
    HISTORICAL_EXECUTION_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_INCUBATION_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_INFORMATION_TIME_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_KELLY_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_PROTECTIVE_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_PROTECTIVE_PLAN_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_RISK_MEASUREMENT_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HISTORICAL_EXECUTION_SIZING_ADMISSION_SCHEDULE_SCHEMA_VERSION,
    HistoricalExecutionAdmissionSchedule,
    HistoricalExecutionAdmissionWindow,
    HistoricalExecutionExcursionProtection,
    HistoricalExecutionExposureEnvelope,
    HistoricalExecutionFill,
    HistoricalExecutionFillOutcome,
    HistoricalExecutionGovernedPaperOutcome,
    HistoricalExecutionIncubationWindow,
    HistoricalExecutionPositionManagementInputs,
    HistoricalExecutionPositionTransition,
    HistoricalExecutionProtectiveObligationStatus,
    HistoricalExecutionProtectivePlan,
    HistoricalExecutionProtectiveWindow,
    HistoricalExecutionScheduleChild,
    HistoricalExecutionSide,
    HistoricalExecutionTransitionKind,
    build_historical_execution_economics,
    historical_execution_admission_schedule_digest,
    historical_execution_admission_schedule_to_dict,
    historical_execution_governed_paper_outcome_to_dict,
    historical_execution_governed_paper_prefix_digest,
    historical_execution_latest_visible_mark,
    simulate_historical_execution_governed_paper,
)
from crypto_core.validation.historical_execution_economics_policy import (
    historical_execution_render_amount,
    historical_execution_wire_int_is_valid,
)
from crypto_core.validation.historical_ohlc_bar_archive import (
    HistoricalOhlcBar,
    HistoricalOhlcBarArchive,
    HistoricalOhlcPriceSemantics,
    verify_historical_ohlc_bar_archive,
)
from crypto_core.validation.historical_pit_dataset import HistoricalPitDataset, verify_historical_pit_dataset
from crypto_core.validation.historical_position_management_policy import (
    historical_position_management_protective_method,
)
from crypto_core.validation.paper_capacity_gate import PaperCapacityGateStatus, evaluate_paper_capacity_gate
from crypto_core.validation.paper_end_to_end_episode import PaperEndToEndEpisodeStatus, build_paper_end_to_end_episode
from crypto_core.validation.paper_episode_runner import PaperEpisodeRunStatus, run_paper_episode
from crypto_core.validation.paper_fill_simulator import (
    PaperFillSimulationStatus,
    build_paper_fill_market_snapshot,
    build_paper_fill_policy,
    simulate_paper_fill,
)
from crypto_core.validation.paper_order_intent import build_paper_order_intent
from crypto_core.validation.paper_order_intent_admission import (
    PaperOrderIntentAdmissionStatus,
    PaperOrderIntentType,
    PaperOrderSide,
    build_paper_order_intent_request,
    evaluate_paper_order_intent_admission,
)
from crypto_core.validation.paper_pnl_report import build_paper_mark_snapshot, compute_paper_pnl_report
from crypto_core.validation.paper_portfolio_allocation_decision import (
    PaperLifecycleHeadAuthority,
    PaperLifecycleHeadAuthorityApprovalKind,
    PaperLifecycleHeadAuthorityInputs,
    paper_lifecycle_head_authority_digest,
    verify_paper_lifecycle_head_authority,
)
from crypto_core.validation.paper_position_state import (
    PaperPositionState,
    apply_paper_fill_to_position,
    build_flat_paper_position_state,
    paper_position_state_digest,
)
from crypto_core.validation.paper_realized_pnl import compute_paper_realized_pnl_event
from crypto_core.validation.paper_sleeve_daily_valuation_evidence import (
    PaperSleeveDayCloseValuation,
    PaperSleeveEpisodeEvidence,
)
from crypto_core.validation.paper_sleeve_funding_evidence import PaperSleeveFundingEvent
from crypto_core.validation.strategy_signal_to_paper_intent import (
    StrategySignalToPaperIntentStatus,
    build_strategy_signal_to_paper_intent,
)

_PREFIX = "governed_admitted_variant_paper_execution"
_SEAL_SCHEMA_VERSION = "governed-paper-day-seal.v2"
_PROTECTIVE_SEAL_SCHEMA_VERSION = "governed-paper-day-seal.v3"
_PORTFOLIO_SEAL_SCHEMA_VERSION = "governed-paper-day-seal.v4"
_MARKET_DATA_SEAL_SCHEMA_VERSION = "governed-paper-day-seal.v5"
_KILL_SWITCH_SEAL_SCHEMA_VERSION = "governed-paper-day-seal.v6"
_REGIME_SEAL_SCHEMA_VERSION = "governed-paper-day-seal.v7"
_SYSTEM_SAFETY_SEAL_SCHEMA_VERSION = "governed-paper-day-seal.v8"
_SIZING_CHAIN_SEAL_SCHEMA_VERSION = "governed-paper-day-seal.v9"
_PROTECTIVE_LEDGER_SEAL_SCHEMA_VERSION = "governed-paper-day-seal.v10"
_RISK_SEAL_SCHEMA_VERSION = "governed-paper-day-seal.v11"
_KELLY_SEAL_SCHEMA_VERSION = "governed-paper-day-seal.v12"
_INCUBATION_SEAL_SCHEMA_VERSION = "governed-paper-day-seal.v13"
_LIFECYCLE_SEAL_SCHEMA_VERSION = "governed-paper-day-seal.v15"
_OWN_HISTORY_SEAL_SCHEMA_VERSION = "governed-paper-day-seal.v16"
_EVIDENCE_SCHEMA_VERSION = "governed-paper-execution-evidence.v2"
_PROTECTIVE_EVIDENCE_SCHEMA_VERSION = "governed-paper-execution-evidence.v3"
_PORTFOLIO_EVIDENCE_SCHEMA_VERSION = "governed-paper-execution-evidence.v4"
_MARKET_DATA_EVIDENCE_SCHEMA_VERSION = "governed-paper-execution-evidence.v5"
_KILL_SWITCH_EVIDENCE_SCHEMA_VERSION = "governed-paper-execution-evidence.v6"
_REGIME_EVIDENCE_SCHEMA_VERSION = "governed-paper-execution-evidence.v7"
_SYSTEM_SAFETY_EVIDENCE_SCHEMA_VERSION = "governed-paper-execution-evidence.v8"
_SIZING_CHAIN_EVIDENCE_SCHEMA_VERSION = "governed-paper-execution-evidence.v9"
_PROTECTIVE_LEDGER_EVIDENCE_SCHEMA_VERSION = "governed-paper-execution-evidence.v10"
_RISK_EVIDENCE_SCHEMA_VERSION = "governed-paper-execution-evidence.v11"
_KELLY_EVIDENCE_SCHEMA_VERSION = "governed-paper-execution-evidence.v12"
_INCUBATION_EVIDENCE_SCHEMA_VERSION = "governed-paper-execution-evidence.v13"
_LIFECYCLE_EVIDENCE_SCHEMA_VERSION = "governed-paper-execution-evidence.v15"
_OWN_HISTORY_EVIDENCE_SCHEMA_VERSION = "governed-paper-execution-evidence.v16"
_LIFECYCLE_SEALS = (_LIFECYCLE_SEAL_SCHEMA_VERSION, _OWN_HISTORY_SEAL_SCHEMA_VERSION)
_INCUBATION_SEALS = (_INCUBATION_SEAL_SCHEMA_VERSION, *_LIFECYCLE_SEALS)
_KELLY_SEALS = (_KELLY_SEAL_SCHEMA_VERSION, *_INCUBATION_SEALS)
_RISK_SEALS = (_RISK_SEAL_SCHEMA_VERSION, *_KELLY_SEALS)
_PROTECTIVE_LEDGER_SEALS = (_PROTECTIVE_LEDGER_SEAL_SCHEMA_VERSION, *_RISK_SEALS)
_SIZING_CHAIN_SEALS = (_SIZING_CHAIN_SEAL_SCHEMA_VERSION, *_PROTECTIVE_LEDGER_SEALS)
_SYSTEM_SAFETY_SEALS = (_SYSTEM_SAFETY_SEAL_SCHEMA_VERSION, *_SIZING_CHAIN_SEALS)
_REGIME_SEALS = (_REGIME_SEAL_SCHEMA_VERSION, *_SYSTEM_SAFETY_SEALS)
_KILL_SWITCH_SEALS = (_KILL_SWITCH_SEAL_SCHEMA_VERSION, *_REGIME_SEALS)
_MARKET_DATA_SEALS = (_MARKET_DATA_SEAL_SCHEMA_VERSION, *_KILL_SWITCH_SEALS)
_PORTFOLIO_SEALS = (_PORTFOLIO_SEAL_SCHEMA_VERSION, *_MARKET_DATA_SEALS)
_PROTECTIVE_SEALS = (_PROTECTIVE_SEAL_SCHEMA_VERSION, *_PORTFOLIO_SEALS)
_SEAL_DIGEST_FIELD = "seal_digest"
_EVIDENCE_DIGEST_FIELD = "evidence_digest"
_UTC_DAY_NS = 86_400_000_000_000
_BPS = Fraction(10_000)
_EXECUTED = (HistoricalExecutionFillOutcome.FILLED, HistoricalExecutionFillOutcome.PARTIALLY_FILLED)

GOVERNED_PAPER_EXECUTION_NON_CLAIM_FLAGS: tuple[tuple[str, bool], ...] = (
    ("paper_only", True),
    ("synthetic_paper_simulation", True),
    ("execution_authorized", False),
    ("venue_orders_created", False),
    ("venue_fill_truth_proven", False),
    ("real_orders_enabled", False),
    ("real_money_enabled", False),
    ("real_capital_reserved", False),
    ("capital_allocated", False),
    ("live_ready", False),
    ("shadow_ready", False),
    ("operational_readiness", False),
    ("live_api_called", False),
    ("connector_invoked", False),
    ("scheduler_enabled", False),
    ("auto_loop_enabled", False),
    ("venue_facts_proven", False),
    ("timestamp_origin_proven", False),
    ("archive_completeness_proven", False),
    ("edge_proven", False),
    ("profitability_proven", False),
)


class GovernedPaperExecutionError(EdgeArtifactError):
    """Malformed input or a provenance defect: an invalid seal or evidence is never represented."""


class GovernedPaperDaySealStatus(str, Enum):
    SEALED = "SEALED"
    BLOCKED = "BLOCKED"


class GovernedPaperExecutionStatus(str, Enum):
    READY = "READY"
    BLOCKED = "BLOCKED"


@dataclass(frozen=True)
class GovernedPaperDaySeal:
    """The retrospective seal of one UTC paper day: the replay's identities and the cumulative projected history."""

    schema_version: str
    status: GovernedPaperDaySealStatus
    sealed: bool
    seal_id: str
    correlation_id: str
    genesis_id: str
    genesis_digest: str
    sleeve_id: str
    instrument: str
    day_index: int
    window_start_ns: int
    window_end_ns: int
    cycle_id: str
    cycle_digest: str
    cycle_status: str
    cycle_phase: str
    prior_seal_digest: str
    schedule: HistoricalExecutionAdmissionSchedule
    schedule_digest: str
    authorized_day_indexes: tuple[int, ...]
    invalidated_from_ns: int | None
    closing_head_authority_digest: str
    closing_lifecycle_head_digest: str
    successor_receipt_digests: tuple[str, ...]
    dataset_digest: str
    dataset_record_count: int
    decision_run_digest: str
    economics_result_digest: str
    governed_outcome_digest: str
    prefix_digest_open: str
    prefix_digest_close: str
    pending_decision_sequence: int | None
    pending_deciding_day_index: int | None
    pending_deciding_cycle_digest: str | None
    governance_rejected_fill_count: int
    entry_safety_rule_set_digest: str
    entry_safety_evidence_digest: str
    entry_safety_decisions: tuple[GovernedPaperEntrySafetyDecision, ...]
    episodes: tuple[PaperSleeveEpisodeEvidence, ...]
    episode_deciding_cycle_digests: tuple[str, ...]
    day_closes: tuple[PaperSleeveDayCloseValuation, ...]
    funding_events: tuple[PaperSleeveFundingEvent, ...]
    day_episode_count: int
    day_funding_event_count: int
    sealed_history_digest: str
    close_position_quantity: str
    close_cumulative_funding: str
    reason_codes: tuple[str, ...]
    seal_digest: str
    paper_only: bool = True
    synthetic_paper_simulation: bool = True
    execution_authorized: bool = False
    venue_orders_created: bool = False
    venue_fill_truth_proven: bool = False
    real_orders_enabled: bool = False
    real_money_enabled: bool = False
    real_capital_reserved: bool = False
    capital_allocated: bool = False
    live_ready: bool = False
    shadow_ready: bool = False
    operational_readiness: bool = False
    live_api_called: bool = False
    connector_invoked: bool = False
    scheduler_enabled: bool = False
    auto_loop_enabled: bool = False
    venue_facts_proven: bool = False
    timestamp_origin_proven: bool = False
    archive_completeness_proven: bool = False
    edge_proven: bool = False
    profitability_proven: bool = False
    # Seal v3 only (a protective lineage, PROTECTIVE_POSITION_LIFECYCLE_V1): a v2 payload carries none of these.
    protective_authority_digest: str = ""
    protective_revocation_digests: tuple[str, ...] = ()
    protective_revoked_from_ns: int | None = None
    ohlc_archive_digest: str = ""
    ohlc_bar_count: int = 0
    open_excursion_deciding_day_index: int | None = None
    open_excursion_deciding_cycle_digest: str | None = None
    pending_protective_attempt_time_ns: int | None = None
    day_protective_obligation_count: int = 0
    outstanding_protective_obligation_count: int = 0
    # Seal v6 only (a kill-switch lineage, S1_KILL_SWITCH_PROVEN_ESCALATION_CLOSURE_V1): no v2-v5 payload carries these.
    kill_switch_ladder_digest: str = ""
    kill_switch_prefix_digest_open: str = ""
    kill_switch_prefix_digest_close: str = ""
    # Seal v7 only (a regime lineage, S1_FAMILY_B_REGIME_TREND_ACTIVATION_GATE_CLOSURE_V1): no v2-v6 payload carries these.
    regime_policy_digest: str = ""
    regime_approval_digest: str = ""
    regime_archive_digest: str = ""
    regime_evidence_digest: str = ""
    regime_prefix_digest_open: str = ""
    regime_prefix_digest_close: str = ""
    # Seal v8 on (a system-safety lineage, S1_INTEGRATED_RISK_AND_SYSTEM_SAFETY_CLOSURE_V1): no v2-v7 payload carries it.
    system_state_evidence_digest: str = ""
    # Seal v9 on (an approved sizing chain lineage, S1_APPROVED_SIZING_CHAIN_CONSTRUCTION_V1): no v2-v8 payload carries
    # these.
    sizing_evidence_digest: str = ""
    ctr_qualification_digest: str = ""
    ctr_revocation_digests: tuple[str, ...] = ()
    ctr_capture_digest: str = ""
    ctr_capture_record_count: int = 0
    # Seal v10 on (a protective ledger v2 lineage, S1_PROTECTIVE_OBLIGATION_LEDGER_V2_ENGINE_CONSTRUCTION_V1): no v2-v9
    # payload carries these. A seal v15 on carries the last three, over the lifecycle ledger, and none of the v2 ledger's own.
    protective_ledger_evidence_digest: str = ""
    protective_ledger_prefix_digest_open: str = ""
    protective_ledger_prefix_digest_close: str = ""
    integrity_proof_digests: tuple[str, ...] = ()
    pending_protective_child_time_ns: int | None = None
    open_protective_ledger_obligation_count: int = 0
    # Seal v11 only (a native risk measurement lineage, S1_NATIVE_RISK_MEASUREMENT_CONSTRUCTION_V1): no v2-v10 payload
    # carries these.
    risk_policy_digest: str = ""
    risk_approval_digest: str = ""
    risk_archive_digest: str = ""
    risk_evidence_digest: str = ""
    risk_prefix_digest_open: str = ""
    risk_prefix_digest_close: str = ""
    # Seal v12 only (a Kelly reading lineage, S1_KELLY_DEFINED_READING_CONSTRUCTION_V1): no v2-v11 payload carries these.
    kelly_evidence_digest: str = ""
    kelly_prefix_digest_open: str = ""
    kelly_prefix_digest_close: str = ""
    # Seal v13 on (an incubation authority lineage, S1_TEMPORAL_AUTHORITY_UNIFIED_CONSTRUCTION_V1): no v2-v12 payload
    # carries these.
    incubation_policy_digest: str = ""
    incubation_row_digests: tuple[str, ...] = ()
    incubation_basis_digests: tuple[str, ...] = ()
    incubation_evidence_digest: str = ""
    incubation_prefix_digest_open: str = ""
    incubation_prefix_digest_close: str = ""
    incubation_attempt_count: int = 0
    # Seal v15 on (a protective lifecycle lineage, S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1): no v2-v13 payload carries these.
    market_volume_qualification_digest: str = ""
    market_volume_revocation_digests: tuple[str, ...] = ()
    market_volume_capture_digest: str = ""
    market_volume_capture_record_count: int = 0
    protective_lifecycle_evidence_digest: str = ""
    protective_lifecycle_prefix_digest_open: str = ""
    protective_lifecycle_prefix_digest_close: str = ""
    # Seal v16 only (an own-history lineage, S1_OWN_HISTORY_C1_C7_CONSTRUCTION_V1): no v2-v15 payload carries these.
    own_history_qualification_digest: str = ""
    own_history_revocation_digests: tuple[str, ...] = ()
    own_history_capture_digest: str = ""
    own_history_capture_segment_count: int = 0
    own_history_release_digests: tuple[str, ...] = ()
    own_history_evidence_digest: str = ""
    own_history_prefix_digest_open: str = ""
    own_history_prefix_digest_close: str = ""
    allocation_prefix_digest_open: str = ""
    allocation_prefix_digest_close: str = ""


_SEAL_V16_FIELDS = (
    "own_history_qualification_digest",
    "own_history_revocation_digests",
    "own_history_capture_digest",
    "own_history_capture_segment_count",
    "own_history_release_digests",
    "own_history_evidence_digest",
    "own_history_prefix_digest_open",
    "own_history_prefix_digest_close",
    "allocation_prefix_digest_open",
    "allocation_prefix_digest_close",
)


_SEAL_V15_FIELDS = (
    "market_volume_qualification_digest",
    "market_volume_revocation_digests",
    "market_volume_capture_digest",
    "market_volume_capture_record_count",
    "protective_lifecycle_evidence_digest",
    "protective_lifecycle_prefix_digest_open",
    "protective_lifecycle_prefix_digest_close",
)


_SEAL_V13_FIELDS = (
    "incubation_policy_digest",
    "incubation_row_digests",
    "incubation_basis_digests",
    "incubation_evidence_digest",
    "incubation_prefix_digest_open",
    "incubation_prefix_digest_close",
    "incubation_attempt_count",
)


_SEAL_V12_FIELDS = (
    "kelly_evidence_digest",
    "kelly_prefix_digest_open",
    "kelly_prefix_digest_close",
)


_SEAL_V11_FIELDS = (
    "risk_policy_digest",
    "risk_approval_digest",
    "risk_archive_digest",
    "risk_evidence_digest",
    "risk_prefix_digest_open",
    "risk_prefix_digest_close",
)
_V2_LEDGER_FIELDS = (
    "protective_ledger_evidence_digest",
    "protective_ledger_prefix_digest_open",
    "protective_ledger_prefix_digest_close",
)
_SEAL_V10_FIELDS = (
    *_V2_LEDGER_FIELDS,
    "integrity_proof_digests",
    "pending_protective_child_time_ns",
    "open_protective_ledger_obligation_count",
)
_SEAL_V9_FIELDS = (
    "sizing_evidence_digest",
    "ctr_qualification_digest",
    "ctr_revocation_digests",
    "ctr_capture_digest",
    "ctr_capture_record_count",
)
_SEAL_V8_FIELDS = ("system_state_evidence_digest",)
_SEAL_V6_FIELDS = (
    "kill_switch_ladder_digest",
    "kill_switch_prefix_digest_open",
    "kill_switch_prefix_digest_close",
)
_SEAL_V7_FIELDS = (
    "regime_policy_digest",
    "regime_approval_digest",
    "regime_archive_digest",
    "regime_evidence_digest",
    "regime_prefix_digest_open",
    "regime_prefix_digest_close",
)
_SEAL_V3_FIELDS = (
    "protective_authority_digest",
    "protective_revocation_digests",
    "protective_revoked_from_ns",
    "ohlc_archive_digest",
    "ohlc_bar_count",
    "open_excursion_deciding_day_index",
    "open_excursion_deciding_cycle_digest",
    "pending_protective_attempt_time_ns",
    "day_protective_obligation_count",
    "outstanding_protective_obligation_count",
)


@dataclass(frozen=True)
class GovernedPaperDayOwnHistoryInputs:
    """The own-history inputs of one day: the source known at ``E_{k+1}``, and the EF-8 successor receipts of every earlier
    day in order (this day's own are the seal's ``successor_receipts``)."""

    source: GovernedPaperOwnHistoryContext
    earlier_receipts: tuple[EdgeKillQuarantineDecision, ...] = ()


@dataclass(frozen=True)
class GovernedPaperDayProtectionInputs:
    """The protective inputs of one day of a protective lineage (PROTECTIVE_POSITION_LIFECYCLE_V1).

    ``revocations`` are the human revocations effective inside this day; in a protective lifecycle lineage they are all of
    the lineage so far, those of earlier days first. ``ohlc_archive`` holds the adopted source's bars
    known at ``E_{k+1}``. The excursion cycle is the cycle that decided the opening intent of an excursion the previous
    seal left open; it is None exactly when no excursion was open then. ``portfolio_no_trade`` selects the native
    portfolio NO-TRADE lineage (seal v4, entry rule set v3) for the whole lineage, ``market_data_integrity`` (only
    with it) the native market-data integrity lineage (seal v5, entry rule set v4), and ``kill_switch_escalation`` (only
    with that) the proven kill-switch escalation lineage (seal v6, entry rule set v5). ``regime`` (only with that) is the
    Family B regime lineage's context (seal v7, entry rule set v6): the regime policy, its approval and the policy's MARK
    bar archive known at ``E_{k+1}``. ``system_safety`` (only with a regime context) selects the integrated risk and
    system-safety lineage (seal v8, entry rule set v7). ``sizing`` (only with ``system_safety``) is the approved sizing
    chain lineage's context (seal v9, entry rule set v7 -> v8, schedule v5): the CTR source known at ``E_{k+1}``
    (qualification, revocations, capture complete through ``E_{k+1}``) or none. ``protective_ledger`` (only with
    ``sizing``) is the protective obligation ledger v2 lineage's context (seal v10, entry rule set v9, schedule v6): the
    IR-2 integrity trigger proofs known at ``E_{k+1}`` (none in production). ``risk`` (only with ``protective_ledger``) is
    the native risk measurement lineage's context (seal v11, entry rule set v10, schedule v7): the RECORD B risk policy,
    its approval and the policy's MARK bar archive known at ``E_{k+1}``. ``kelly`` (only with ``risk``) selects the RECORD A
    Kelly reading lineage (seal v12, entry rule set v11, schedule v8); it needs no further input. ``incubation`` (only with
    ``kelly``) is the incubation authority lineage's context (seal v13, entry rule set v12, schedule v9): the policy, the
    registry rows and the A3-A6 bases known at ``E_{k+1}``. ``protective_lifecycle`` (only with ``incubation`` and an
    authority over a policy v3) is the protective lifecycle lineage's context (seal v15, entry rule set v14, schedule v11):
    the market-volume source known at ``E_{k+1}`` (qualification, revocations, capture complete through ``E_{k+1}``) or none.
    ``own_history`` (only with ``protective_lifecycle``) are the own-history lineage's inputs (seal v16, entry rule set v15,
    schedule v12).
    """

    authority_inputs: GovernedPaperProtectiveAuthorityInputs
    authority: GovernedPaperProtectiveAuthority
    revocations: tuple[GovernedPaperProtectiveRevocation, ...]
    ohlc_archive: HistoricalOhlcBarArchive
    excursion_cycle_inputs: GovernedPaperCycleInputs | None
    excursion_cycle: GovernedPaperCycleAuthority | None
    portfolio_no_trade: bool = False
    market_data_integrity: bool = False
    kill_switch_escalation: bool = False
    regime: GovernedPaperEntrySafetyRegimeContext | None = None
    system_safety: bool = False
    sizing: GovernedPaperSizingContext | None = None
    protective_ledger: GovernedPaperProtectiveLedgerContext | None = None
    risk: GovernedPaperRiskContext | None = None
    kelly: bool = False
    incubation: GovernedPaperIncubationContext | None = None
    protective_lifecycle: GovernedPaperProtectiveLifecycleContext | None = None
    own_history: GovernedPaperDayOwnHistoryInputs | None = None


@dataclass(frozen=True)
class GovernedPaperDaySealInputs:
    """Everything one day seal consumes; the pending cycle is the deciding cycle of the previous seal's pending intent."""

    seal_id: str
    correlation_id: str
    day_index: int
    genesis_inputs: GovernedPaperGenesisInputs
    genesis: GovernedPaperGenesis
    cycle_inputs: GovernedPaperCycleInputs
    cycle: GovernedPaperCycleAuthority
    prior_seal: GovernedPaperDaySeal | None
    pending_cycle_inputs: GovernedPaperCycleInputs | None
    pending_cycle: GovernedPaperCycleAuthority | None
    dataset: HistoricalPitDataset
    closing_head_authority_inputs: PaperLifecycleHeadAuthorityInputs
    closing_head_authority: PaperLifecycleHeadAuthority
    successor_receipts: tuple[EdgeKillQuarantineDecision, ...]
    protection: GovernedPaperDayProtectionInputs | None = None


@dataclass(frozen=True)
class GovernedPaperExecutionDay:
    """One day of the lineage: its cycle and its seal, each with the exact inputs it is rebuilt from."""

    cycle_inputs: GovernedPaperCycleInputs
    cycle: GovernedPaperCycleAuthority
    seal_inputs: GovernedPaperDaySealInputs
    seal: GovernedPaperDaySeal


@dataclass(frozen=True)
class GovernedPaperExecutionInputs:
    evidence_id: str
    correlation_id: str
    genesis_inputs: GovernedPaperGenesisInputs
    genesis: GovernedPaperGenesis
    days: tuple[GovernedPaperExecutionDay, ...]


@dataclass(frozen=True)
class GovernedPaperExecutionDayRecord:
    day_index: int
    cycle_digest: str
    cycle_status: str
    cycle_phase: str
    long_authorized: bool
    short_authorized: bool
    seal_digest: str
    seal_status: str
    day_episode_count: int
    day_funding_event_count: int
    governance_rejected_fill_count: int
    pending_decision_sequence: int | None
    sealed_history_digest: str


@dataclass(frozen=True)
class GovernedPaperExecutionEvidence:
    """Terminal public evidence of one governed paper lineage: every cycle and seal re-proven and bound pairwise."""

    schema_version: str
    status: GovernedPaperExecutionStatus
    ready: bool
    evidence_id: str
    correlation_id: str
    genesis_id: str
    genesis_digest: str
    genesis_inputs_identity_digest: str
    sleeve_id: str
    instrument: str
    genesis_start_ns: int
    day_count: int
    sealed_day_count: int
    days: tuple[GovernedPaperExecutionDayRecord, ...]
    bootstrap_b0_day_count: int
    bootstrap_b1_day_count: int
    ordinary_day_count: int
    first_ordinary_day_index: int | None
    terminal_seal_digest: str
    terminal_sealed_history_digest: str
    terminal_episode_count: int
    terminal_day_close_count: int
    terminal_funding_event_count: int
    terminal_invalidated_from_ns: int | None
    lineage_digest: str
    reason_codes: tuple[str, ...]
    evidence_digest: str
    paper_only: bool = True
    synthetic_paper_simulation: bool = True
    execution_authorized: bool = False
    venue_orders_created: bool = False
    venue_fill_truth_proven: bool = False
    real_orders_enabled: bool = False
    real_money_enabled: bool = False
    real_capital_reserved: bool = False
    capital_allocated: bool = False
    live_ready: bool = False
    shadow_ready: bool = False
    operational_readiness: bool = False
    live_api_called: bool = False
    connector_invoked: bool = False
    scheduler_enabled: bool = False
    auto_loop_enabled: bool = False
    venue_facts_proven: bool = False
    timestamp_origin_proven: bool = False
    archive_completeness_proven: bool = False
    edge_proven: bool = False
    profitability_proven: bool = False
    # Evidence v3 only (a protective lineage): a v2 payload carries none of these.
    protective_authority_digest: str = ""
    terminal_protective_revoked_from_ns: int | None = None
    terminal_outstanding_protective_obligation_count: int = 0


_EVIDENCE_V3_FIELDS = (
    "protective_authority_digest",
    "terminal_protective_revoked_from_ns",
    "terminal_outstanding_protective_obligation_count",
)


# --- helpers -----------------------------------------------------------------------------------------------------------


def _reason(code: str) -> str:
    return f"{_PREFIX}:{code}"


def _fail(code: str) -> GovernedPaperExecutionError:
    return GovernedPaperExecutionError(_reason(code))


class _Blocked(Exception):
    """Internal: a represented BLOCKED day (never escapes the module)."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def _require_text(value: object, field_name: str) -> str:
    if (
        type(value) is not str
        or value == ""
        or len(value) > 256
        or value != value.strip()
        or any(ord(char) < 32 or ord(char) == 127 for char in value)
    ):
        raise _fail(f"{field_name}_invalid")
    violation = edge_scope_violation(value)
    if violation is not None:
        raise _fail(f"{violation}:{field_name}")
    return value


def _serialize(value: object) -> object:
    if is_dataclass(value) and not isinstance(value, type):
        if type(value) is StrategySpec:
            return {"strategy_spec_digest": strategy_spec_digest(value)}
        if type(value) is HistoricalExecutionAdmissionSchedule:  # the engine's own (versioned) wire payload
            return historical_execution_admission_schedule_to_dict(value)
        return _to_payload(value)
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, (tuple, list)):
        return [_serialize(item) for item in value]
    return value


def _is_neutral(value: object) -> bool:
    return (
        value is None
        or (type(value) is tuple and value == ())
        or (type(value) is str and value == "")
        or (type(value) is int and value == 0)
    )


def _to_payload(artifact: object) -> dict[str, object]:
    """The wire payload of one artifact; a v2 seal or evidence carries exactly its v2 fields, a v3-v5 seal its v5 ones.

    A legacy artifact holding a non-neutral extension field is never serialized (``ValueError``): a forged protective or
    kill-switch fact never hides behind a legacy payload.
    """

    payload = {item.name: _serialize(getattr(artifact, item.name)) for item in fields(artifact)}  # type: ignore[arg-type]
    version = getattr(artifact, "schema_version", None)
    for versions, names in _LEGACY_PAYLOADS.get(type(artifact), ()):
        if version not in versions:
            continue
        for name in names:
            if not _is_neutral(getattr(artifact, name)):
                raise ValueError(f"{_PREFIX}:legacy_schema_carries_an_extension_field:{name}")
            del payload[name]
    return payload


# Per artifact type: schema versions and the fields their payloads never carry (an earlier schema's extension fields, and
# the v2 ledger's own from a seal v15 on, whose lineage has none).
_LEGACY_PAYLOADS: dict[type, tuple[tuple[tuple[str, ...], tuple[str, ...]], ...]] = {
    GovernedPaperDaySeal: (
        (
            (_SEAL_SCHEMA_VERSION,),
            (*_SEAL_V3_FIELDS, *_SEAL_V6_FIELDS, *_SEAL_V7_FIELDS, *_SEAL_V8_FIELDS, *_SEAL_V9_FIELDS),
        ),
        (
            (_PROTECTIVE_SEAL_SCHEMA_VERSION, _PORTFOLIO_SEAL_SCHEMA_VERSION, _MARKET_DATA_SEAL_SCHEMA_VERSION),
            (*_SEAL_V6_FIELDS, *_SEAL_V7_FIELDS, *_SEAL_V8_FIELDS, *_SEAL_V9_FIELDS),
        ),
        ((_KILL_SWITCH_SEAL_SCHEMA_VERSION,), (*_SEAL_V7_FIELDS, *_SEAL_V8_FIELDS, *_SEAL_V9_FIELDS)),
        ((_REGIME_SEAL_SCHEMA_VERSION,), (*_SEAL_V8_FIELDS, *_SEAL_V9_FIELDS)),
        ((_SYSTEM_SAFETY_SEAL_SCHEMA_VERSION,), _SEAL_V9_FIELDS),
        (
            (
                _SEAL_SCHEMA_VERSION,
                _PROTECTIVE_SEAL_SCHEMA_VERSION,
                _PORTFOLIO_SEAL_SCHEMA_VERSION,
                _MARKET_DATA_SEAL_SCHEMA_VERSION,
                _KILL_SWITCH_SEAL_SCHEMA_VERSION,
                _REGIME_SEAL_SCHEMA_VERSION,
                _SYSTEM_SAFETY_SEAL_SCHEMA_VERSION,
                _SIZING_CHAIN_SEAL_SCHEMA_VERSION,
            ),
            _SEAL_V10_FIELDS,
        ),
        (
            (
                _SEAL_SCHEMA_VERSION,
                _PROTECTIVE_SEAL_SCHEMA_VERSION,
                _PORTFOLIO_SEAL_SCHEMA_VERSION,
                _MARKET_DATA_SEAL_SCHEMA_VERSION,
                _KILL_SWITCH_SEAL_SCHEMA_VERSION,
                _REGIME_SEAL_SCHEMA_VERSION,
                _SYSTEM_SAFETY_SEAL_SCHEMA_VERSION,
                _SIZING_CHAIN_SEAL_SCHEMA_VERSION,
                _PROTECTIVE_LEDGER_SEAL_SCHEMA_VERSION,
            ),
            _SEAL_V11_FIELDS,
        ),
        (
            (
                _SEAL_SCHEMA_VERSION,
                _PROTECTIVE_SEAL_SCHEMA_VERSION,
                _PORTFOLIO_SEAL_SCHEMA_VERSION,
                _MARKET_DATA_SEAL_SCHEMA_VERSION,
                _KILL_SWITCH_SEAL_SCHEMA_VERSION,
                _REGIME_SEAL_SCHEMA_VERSION,
                _SYSTEM_SAFETY_SEAL_SCHEMA_VERSION,
                _SIZING_CHAIN_SEAL_SCHEMA_VERSION,
                _PROTECTIVE_LEDGER_SEAL_SCHEMA_VERSION,
                _RISK_SEAL_SCHEMA_VERSION,
            ),
            _SEAL_V12_FIELDS,
        ),
        (
            (
                _SEAL_SCHEMA_VERSION,
                _PROTECTIVE_SEAL_SCHEMA_VERSION,
                _PORTFOLIO_SEAL_SCHEMA_VERSION,
                _MARKET_DATA_SEAL_SCHEMA_VERSION,
                _KILL_SWITCH_SEAL_SCHEMA_VERSION,
                _REGIME_SEAL_SCHEMA_VERSION,
                _SYSTEM_SAFETY_SEAL_SCHEMA_VERSION,
                _SIZING_CHAIN_SEAL_SCHEMA_VERSION,
                _PROTECTIVE_LEDGER_SEAL_SCHEMA_VERSION,
                _RISK_SEAL_SCHEMA_VERSION,
                _KELLY_SEAL_SCHEMA_VERSION,
            ),
            _SEAL_V13_FIELDS,
        ),
        (
            (
                _SEAL_SCHEMA_VERSION,
                _PROTECTIVE_SEAL_SCHEMA_VERSION,
                _PORTFOLIO_SEAL_SCHEMA_VERSION,
                _MARKET_DATA_SEAL_SCHEMA_VERSION,
                _KILL_SWITCH_SEAL_SCHEMA_VERSION,
                _REGIME_SEAL_SCHEMA_VERSION,
                _SYSTEM_SAFETY_SEAL_SCHEMA_VERSION,
                _SIZING_CHAIN_SEAL_SCHEMA_VERSION,
                _PROTECTIVE_LEDGER_SEAL_SCHEMA_VERSION,
                _RISK_SEAL_SCHEMA_VERSION,
                _KELLY_SEAL_SCHEMA_VERSION,
                _INCUBATION_SEAL_SCHEMA_VERSION,
            ),
            _SEAL_V15_FIELDS,
        ),
        (
            (
                _SEAL_SCHEMA_VERSION,
                _PROTECTIVE_SEAL_SCHEMA_VERSION,
                _PORTFOLIO_SEAL_SCHEMA_VERSION,
                _MARKET_DATA_SEAL_SCHEMA_VERSION,
                _KILL_SWITCH_SEAL_SCHEMA_VERSION,
                _REGIME_SEAL_SCHEMA_VERSION,
                _SYSTEM_SAFETY_SEAL_SCHEMA_VERSION,
                _SIZING_CHAIN_SEAL_SCHEMA_VERSION,
                _PROTECTIVE_LEDGER_SEAL_SCHEMA_VERSION,
                _RISK_SEAL_SCHEMA_VERSION,
                _KELLY_SEAL_SCHEMA_VERSION,
                _INCUBATION_SEAL_SCHEMA_VERSION,
                _LIFECYCLE_SEAL_SCHEMA_VERSION,
            ),
            _SEAL_V16_FIELDS,
        ),
        (_LIFECYCLE_SEALS, _V2_LEDGER_FIELDS),
    ),
    GovernedPaperExecutionEvidence: (((_EVIDENCE_SCHEMA_VERSION,), _EVIDENCE_V3_FIELDS),),
}


def _plain(value: Fraction) -> str:
    """Exact plain decimal text of a terminating value (the generic paper grammar)."""

    numerator, denominator = value.numerator, value.denominator
    scale = 0
    while denominator != 1:
        if denominator % 10 == 0:
            denominator //= 10
        elif denominator % 2 == 0:
            denominator //= 2
            numerator *= 5
        elif denominator % 5 == 0:
            denominator //= 5
            numerator *= 2
        else:
            raise _Blocked("projection_value_not_terminating")
        scale += 1
    digits = str(abs(numerator)).rjust(scale + 1, "0")
    text = f"{digits[:-scale]}.{digits[-scale:]}".rstrip("0").rstrip(".") if scale else digits
    return f"-{text}" if numerator < 0 else text


def _visibility(record: object) -> int:
    finalized = record.finalized_at_ns  # type: ignore[attr-defined]
    return record.available_at_ns if finalized is None else max(record.available_at_ns, finalized)  # type: ignore[attr-defined]


def _spec_resolver() -> Mapping[type, Callable[[object], str]]:
    return {StrategySpec: lambda spec: strategy_spec_digest(spec)}  # type: ignore[arg-type]


_SEAL_DOMAIN = GovernedPaperTypeDomain(_SEAL_SCHEMA_VERSION, roots=(GovernedPaperDaySeal,), references=(StrategySpec,))
# The typed identity domain of the engine's governed outcome: the closure of its declared schema (TCI_V1).
_OUTCOME_DOMAIN = GovernedPaperTypeDomain(
    HISTORICAL_EXECUTION_GOVERNED_PAPER_OUTCOME_SCHEMA_VERSION, roots=(HistoricalExecutionGovernedPaperOutcome,)
)
_EVIDENCE_DOMAIN = GovernedPaperTypeDomain(_EVIDENCE_SCHEMA_VERSION, roots=(GovernedPaperExecutionEvidence,))


def verify_governed_paper_outcome(
    outcome: object, *, result: object, expected_result_digest: object
) -> EdgeEvidenceVerification:
    """Re-prove one governed engine outcome by typed identity against a re-run under its own schedule. Total.

    Exact type, typed image, the carried ``outcome_digest`` recomputed over the engine's wire payload, then typed
    identity field by field against ``simulate_historical_execution_governed_paper`` over the authenticated ``result``.
    It proves what the engine does under that schedule, not that anyone authorized it: the admissions, windows, bounds and
    plan a schedule states stay claims until the day seal, or the ledger that reads them, proves them.
    """

    def rebuild() -> object:
        return simulate_historical_execution_governed_paper(
            result,  # type: ignore[arg-type]
            expected_result_digest=expected_result_digest,  # type: ignore[arg-type]
            schedule=outcome.schedule,  # type: ignore[attr-defined]
        )

    return governed_paper_verify_rebuilt(
        outcome,
        cls=HistoricalExecutionGovernedPaperOutcome,
        domain=_OUTCOME_DOMAIN,
        to_payload=historical_execution_governed_paper_outcome_to_dict,  # type: ignore[arg-type]
        digest_field="outcome_digest",
        rebuild=rebuild,
        code="governed_paper_outcome",
        reason=_reason,
    )


def governed_paper_day_seal_to_dict(seal: GovernedPaperDaySeal) -> dict[str, object]:
    """Canonical JSON-ready mapping of a seal; a StrategySpec appears as its public digest."""

    return _to_payload(seal)


def governed_paper_day_seal_digest(seal: GovernedPaperDaySeal) -> str:
    return edge_payload_digest(_to_payload(seal), _SEAL_DIGEST_FIELD)


def _prior_seal(seal: object, *, day: int, genesis_digest: str) -> GovernedPaperDaySeal:
    """The previous seal, trusted locally only after its self-digest and typed form are recomputed."""

    if type(seal) is not GovernedPaperDaySeal:
        raise _fail("prior_seal_malformed")
    try:
        governed_paper_typed_image(seal, _SEAL_DOMAIN, resolve=_spec_resolver())
        recomputed = governed_paper_day_seal_digest(seal)
    except Exception as exc:  # noqa: BLE001 - an uncanonical seal is never a predecessor
        raise _fail("prior_seal_not_canonically_typed") from exc
    if recomputed != seal.seal_digest:
        raise _fail("prior_seal_digest_mismatch")
    if seal.day_index != day - 1 or seal.genesis_digest != genesis_digest:
        raise _fail("prior_seal_not_the_previous_day")
    if seal.status is not GovernedPaperDaySealStatus.SEALED or seal.sealed is not True:
        raise _fail("prior_seal_not_sealed")
    return seal


# --- the projection (X4): the accepted generic chain over each executed engine fill --------------------------------------


@dataclass
class _Chain:
    state: PaperPositionState
    episodes: list[PaperSleeveEpisodeEvidence]
    deciding: list[str]


def _exact(text: object, expected: Fraction, field_name: str) -> None:
    if type(text) is not str or Fraction(text) != expected:
        raise _Blocked(f"projection_not_exact:{field_name}")


def _realized_over_factors(
    fill: HistoricalExecutionFill, transition: HistoricalExecutionPositionTransition
) -> Fraction:
    """The exact gross PnL a fill realizes over the engine's own scale-18 factors, which the engine rendered (seal v15 on).

    A quantity that uses the whole grid leaves a product with more decimals than the engine's rendering keeps. The day
    binds the exact product, which the generic chain carries, and the rendering must be that product's own. A factor off
    the grid still blocks the day: the chain's product then differs.
    """

    closed = Fraction(transition.closed_quantity)
    exact = Fraction(0)
    if closed != 0:
        gain = Fraction(fill.fill_price) - Fraction(transition.prior_average_entry_price)  # type: ignore[arg-type]
        exact = closed * (gain if Fraction(transition.prior_quantity) > 0 else -gain)
    if historical_execution_render_amount(exact) != transition.realized_gross_pnl:
        raise _Blocked("projection_not_exact:realized_pnl_rendering")
    return exact


def _episode(
    authority: GovernedPaperGenesisAuthority,
    reservation: GovernedPaperCycleReservation,
    fill: HistoricalExecutionFill,
    prior: PaperPositionState,
    *,
    base: str,
    side: HistoricalExecutionSide,
    requested_quantity: str,
    mark_price: str,
    transition: HistoricalExecutionPositionTransition,
    realized: Fraction,
) -> PaperSleeveEpisodeEvidence:
    """One executed engine fill projected onto the generic paper chain; ``base`` names the decision or attempt, and
    ``realized`` is the gross PnL the chain must reproduce."""

    genesis = authority.genesis
    correlation = f"corr-{base}"
    order_side = PaperOrderSide.BUY if side is HistoricalExecutionSide.BUY else PaperOrderSide.SELL
    requested = Fraction(requested_quantity)
    units = _plain(requested)
    notional = _plain(requested * Fraction(reservation.cycle.reservation_price))
    decision = evaluate_paper_capacity_gate(
        reservation.allocator_draft,
        reservation.capacity_policy,
        requested_notional=notional,
        requested_units=units,
        correlation_id=correlation,
    )
    if decision.status is not PaperCapacityGateStatus.ADMITTED:
        raise _Blocked("projection_capacity_not_admitted")
    request = build_paper_order_intent_request(
        request_id=f"req-{base}",
        capacity_decision_digest=decision.decision_digest,
        market_symbol=genesis.instrument,
        side=order_side,
        intent_type=PaperOrderIntentType.MARKET,
        requested_notional=notional,
        requested_units=units,
        limit_price=None,
        correlation_id=correlation,
    )
    spec = authority.strategy_spec
    bridge = build_strategy_signal_to_paper_intent(
        spec,
        expected_spec_digest=genesis.strategy_spec_digest,
        signal_id=f"req-{base}",
        run_id=f"run-{base}",
        correlation_id=correlation,
        market_symbol=genesis.instrument,
        side=order_side,
        intent_type=PaperOrderIntentType.MARKET,
        requested_units=units,
        requested_notional=notional,
        capacity_decision_digest=decision.decision_digest,
        limit_price=None,
    )
    admission = evaluate_paper_order_intent_admission(decision, request, correlation_id=correlation)
    if (
        bridge.status is not StrategySignalToPaperIntentStatus.READY
        or admission.status is not PaperOrderIntentAdmissionStatus.ADMITTED
    ):
        raise _Blocked("projection_intent_not_admitted")
    order_intent = build_paper_order_intent(admission, intent_id=f"intent-{base}", correlation_id=correlation)
    executed_at = fill.execution_time_ns
    snapshot = build_paper_fill_market_snapshot(
        snapshot_id=f"snap-{base}",
        market_symbol=genesis.instrument,
        reference_price=_plain(Fraction(fill.fill_price)),  # type: ignore[arg-type]
        available_units=_plain(Fraction(fill.filled_quantity)),
        observed_at_ns=executed_at,
    )
    fill_policy = build_paper_fill_policy(
        policy_id=f"{genesis.genesis_id}-pass-through",
        slippage_bps="0",
        fee_rate_bps=_plain(Fraction(authority.economics_policy.taker_fee_bps)),
        allow_partial_fill=True,
    )
    mark = build_paper_mark_snapshot(
        mark_snapshot_id=f"mark-{base}",
        market_symbol=genesis.instrument,
        mark_price=_plain(Fraction(mark_price)),
        observed_at_ns=executed_at,
        correlation_id=correlation,
    )
    ids = {
        "fill_simulation_id": f"fill-{base}",
        "position_transition_id": f"trans-{base}",
        "new_position_state_id": f"pos-{base}",
        "pnl_report_id": f"pnl-{base}",
    }
    run = run_paper_episode(
        order_intent,
        prior,
        snapshot,
        fill_policy,
        mark,
        **ids,
        episode_run_id=f"run-result-{base}",
        correlation_id=correlation,
    )
    result = simulate_paper_fill(
        order_intent, snapshot, fill_policy, fill_simulation_id=ids["fill_simulation_id"], correlation_id=correlation
    )
    position_transition, new_state = apply_paper_fill_to_position(
        prior,
        result,
        transition_id=ids["position_transition_id"],
        new_position_state_id=ids["new_position_state_id"],
        correlation_id=correlation,
    )
    if run.status is not PaperEpisodeRunStatus.COMPUTED or new_state is None:
        raise _Blocked("projection_episode_not_computed")
    report = compute_paper_pnl_report(new_state, mark, pnl_report_id=ids["pnl_report_id"], correlation_id=correlation)
    event = compute_paper_realized_pnl_event(
        prior, result, position_transition, new_state, realized_pnl_event_id=f"rpnl-{base}", correlation_id=correlation
    )
    episode = build_paper_end_to_end_episode(
        bridge,
        order_intent,
        run,
        event,
        expected_bridge_digest=bridge.bridge_digest,
        expected_order_intent_digest=order_intent.intent_digest,
        expected_episode_run_digest=run.episode_run_digest,
        expected_realized_pnl_event_digest=event.realized_pnl_event_digest,
        episode_id=f"episode-{base}",
        run_id=f"run-{base}",
        correlation_id=correlation,
    )
    if episode.status is not PaperEndToEndEpisodeStatus.READY:
        raise _Blocked("projection_episode_not_ready")
    # X4: every primitive is the engine's, exactly; nothing is recomputed into a second economics.
    expected_status = (
        PaperFillSimulationStatus.FILLED
        if fill.outcome is HistoricalExecutionFillOutcome.FILLED
        else PaperFillSimulationStatus.PARTIALLY_FILLED
    )
    if result.status is not expected_status:
        raise _Blocked("projection_not_exact:fill_status")
    _exact(result.fill_price, Fraction(fill.fill_price), "fill_price")  # type: ignore[arg-type]
    _exact(result.filled_units, Fraction(fill.filled_quantity), "filled_units")
    _exact(
        result.fee_amount,
        Fraction(fill.fill_price)
        * Fraction(fill.filled_quantity)
        * Fraction(authority.economics_policy.taker_fee_bps)
        / _BPS,  # type: ignore[arg-type]
        "fee_amount",
    )
    _exact(new_state.signed_units, Fraction(transition.post_quantity), "post_position")
    _exact(event.realized_pnl, realized, "realized_pnl")
    return PaperSleeveEpisodeEvidence(
        capacity_policy=reservation.capacity_policy,
        allocator_draft=reservation.allocator_draft,
        capacity_decision=decision,
        order_intent_request=request,
        admission_decision=admission,
        order_intent=order_intent,
        strategy_spec=spec,
        signal_bridge=bridge,
        prior_position_state=prior,
        fill_market_snapshot=snapshot,
        fill_policy=fill_policy,
        episode_mark_snapshot=mark,
        fill_result=result,
        position_transition=position_transition,
        new_position_state=new_state,
        episode_pnl_report=report,
        episode_run=run,
        realized_pnl_event=event,
        end_to_end_episode=episode,
    )


# --- the day seal --------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class _SealProof:
    facts: dict[str, object]
    blocked: tuple[str, ...]
    protective: bool = False
    portfolio: bool = False
    market_data: bool = False
    kill_switch: bool = False
    regime: bool = False
    system_safety: bool = False
    sizing_chain: bool = False
    protective_ledger: bool = False
    risk: bool = False
    kelly: bool = False
    incubation: bool = False
    protective_lifecycle: bool = False
    own_history: bool = False


def _closing(inputs: GovernedPaperDaySealInputs, cycle: GovernedPaperCycleAuthority, sleeve_id: str, end: int):  # noqa: ANN202
    head, head_inputs = inputs.closing_head_authority, inputs.closing_head_authority_inputs
    if type(head) is not PaperLifecycleHeadAuthority or type(head_inputs) is not PaperLifecycleHeadAuthorityInputs:
        raise _fail("closing_head_authority_malformed")
    verification = verify_paper_lifecycle_head_authority(head, head_inputs)
    if not verification.intact or verification.recomputed_digest != head.authority_digest:
        raise _fail("closing_head_authority_not_authentic")
    if head.sleeve_id != sleeve_id or head.evaluation_end_ns != end:
        raise _fail("closing_head_authority_not_at_the_seal")
    attested = (
        head.paper_current_head_attested is True
        and head.synthetic_test_approval_used is False
        and head.approval is not None
        and head.approval.approval_kind is PaperLifecycleHeadAuthorityApprovalKind.HUMAN_GOVERNANCE
    )
    receipts = inputs.successor_receipts
    if type(receipts) is not tuple or any(type(item) is not EdgeKillQuarantineDecision for item in receipts):
        raise _fail("successor_receipts_malformed")
    digests: list[str] = []
    previous = cycle.lifecycle_head_digest
    effective: int | None = None
    for receipt in receipts:
        verification = verify_edge_kill_quarantine_decision(receipt)
        if not verification.intact or not edge_is_hex64(verification.recomputed_digest):
            raise _fail("successor_receipt_not_authentic")
        if receipt.prior_digest != previous or receipt.paper_sleeve_id != sleeve_id:
            raise _fail("successor_receipt_not_a_direct_successor")
        if not cycle.window_start_ns < receipt.effective_at_ns <= end:
            raise _fail("successor_receipt_outside_the_sealed_day")
        if receipt.resulting_lifecycle_state is EdgeLifecycleState.ACTIVE:
            raise _fail("successor_receipt_reactivates_inside_the_day")
        effective = receipt.effective_at_ns if effective is None else effective
        previous = verification.recomputed_digest
        digests.append(previous)
    if head.lifecycle_head_digest != previous:
        raise _fail("closing_head_not_reached_by_the_successors")
    return paper_lifecycle_head_authority_digest(head), head.lifecycle_head_digest, tuple(digests), effective, attested


@dataclass(frozen=True)
class _DayProtection:
    """The verified protective inputs of one day of a protective lineage (``context`` is None unless AUTHORIZED)."""

    authority: GovernedPaperProtectiveAuthority
    context: GovernedPaperProtectiveContext | None
    revocation_digests: tuple[str, ...]
    revoked_from_ns: int | None
    window: HistoricalExecutionProtectiveWindow | None
    archive: HistoricalOhlcBarArchive
    archive_digest: str
    excursion: GovernedPaperCycleReservation | None
    portfolio_no_trade: bool
    market_data_integrity: bool
    kill_switch_escalation: bool
    regime: GovernedPaperEntrySafetyRegimeContext | None = None
    regime_digests: tuple[str, str, str] = ("", "", "")  # policy, approval, archive (re-proven)
    system_safety: bool = False
    sizing: GovernedPaperSizingContext | None = None
    # the CTR source binding: qualification digest, revocation digests, capture digest and record count (re-proven)
    ctr_binding: tuple[str, tuple[str, ...], str, int] = ("", (), "", 0)
    protective_ledger: GovernedPaperProtectiveLedgerContext | None = None
    integrity_proof_digests: tuple[str, ...] = ()  # re-proven: append-only, each new one inside this day
    risk: GovernedPaperRiskContext | None = None
    risk_digests: tuple[str, str, str] = ("", "", "")  # policy, approval, archive (re-proven)
    kelly: bool = False
    incubation: GovernedPaperIncubationContext | None = (
        None  # re-proven: append-only, each new artifact inside this day
    )
    protective_lifecycle: GovernedPaperProtectiveLifecycleContext | None = None
    # the market-volume source binding, like the CTR source's (re-proven)
    volume_binding: tuple[str, tuple[str, ...], str, int] = ("", (), "", 0)
    # the one proof behind ``authority``, ``context`` and ``window`` (a protective lifecycle lineage only)
    authority_proof: GovernedPaperProtectiveAuthorityProof | None = None
    # re-proven: the source and the receipts from the genesis on, and the identities the seal binds
    own_history: GovernedPaperEntrySafetyOwnHistoryContext | None = None
    own_history_binding: GovernedPaperOwnHistoryBinding = GovernedPaperOwnHistoryBinding()


def _risk_context(
    risk: GovernedPaperRiskContext,
    prior: GovernedPaperDaySeal | None,
    *,
    genesis: GovernedPaperGenesis,
    end: int,
) -> tuple[str, str, str]:
    """Re-prove one day's risk context; its policy and approval stay the same across the lineage, and its MARK archive
    holds only bars known at the seal."""

    policy_check = verify_governed_paper_risk_policy(risk.policy)
    if not policy_check.intact:
        raise _fail("risk_policy_not_authentic")
    approval_check = verify_governed_paper_risk_approval(risk.approval)
    if not approval_check.intact or risk.approval.policy_digest != policy_check.recomputed_digest:
        raise _fail("risk_approval_not_of_the_policy")
    if risk.policy.instrument != genesis.instrument:
        raise _fail("risk_policy_not_of_the_genesis_instrument")
    archive = risk.archive
    if type(archive) is not HistoricalOhlcBarArchive:
        raise _fail("risk_archive_malformed")
    archive_check = verify_historical_ohlc_bar_archive(archive)
    if not archive_check.intact:
        raise _fail("risk_archive_not_authentic")
    source = archive.source
    if (
        archive.source_digest != risk.policy.mark_source_digest
        or source.instrument != genesis.instrument
        or source.price_semantics is not HistoricalOhlcPriceSemantics.MARK_PRICE
        or risk.policy.mark_interval_ns not in source.bar_intervals_ns
    ):
        raise _fail("risk_archive_not_of_the_policy_source")
    if any(max(bar.available_at_ns, bar.finalized_at_ns) > end for bar in archive.bars):
        raise _fail("risk_archive_holds_a_bar_unknown_at_the_seal")
    if prior is not None and (prior.risk_policy_digest, prior.risk_approval_digest) != (
        policy_check.recomputed_digest,
        approval_check.recomputed_digest,
    ):
        raise _fail("risk_policy_changed_inside_the_lineage")
    return policy_check.recomputed_digest, approval_check.recomputed_digest, archive_check.recomputed_digest


def _integrity_proofs(
    context: GovernedPaperProtectiveLedgerContext,
    prior: GovernedPaperDaySeal | None,
    *,
    genesis: GovernedPaperGenesis,
    start: int,
    end: int,
) -> tuple[str, ...]:
    """Re-prove one day's IR-2 integrity proofs: each authentic and admitted (``governed_paper_protective_ledger``), the
    ones the previous seal bound kept in order, and every new one known inside this day, never before it."""

    try:
        governed_paper_protective_ledger_canonical_context(
            context, genesis_digest=genesis.genesis_digest, horizon_ns=end
        )
    except GovernedPaperProtectiveLedgerError as exc:
        raise _fail("integrity_proofs_not_authentic") from exc
    digests = tuple(item.proof_digest for item in context.integrity_proofs)
    previous = () if prior is None else prior.integrity_proof_digests
    if digests[: len(previous)] != previous:
        raise _fail("integrity_proofs_rewritten")
    for proof in context.integrity_proofs[len(previous) :]:
        if prior is not None and proof.trigger_time_ns < start:
            raise _fail("integrity_proof_outside_the_sealed_day")
    return digests


def _incubation_context(
    context: GovernedPaperIncubationContext,
    prior: GovernedPaperDaySeal | None,
    *,
    start: int,
    end: int,
) -> None:
    """Re-prove one day's incubation context: canonical, every artifact published at or before ``E_{k+1}``, the policy the
    previous seal bound, its rows and bases kept in order, and every new one published inside this day, never before it."""

    try:
        canonical_governed_paper_incubation_context(context)
    except GovernedPaperIncubationError as exc:
        raise _fail("incubation_context_not_canonical") from exc
    if any(item.published_at_ns > end for item in (*context.rows, *context.bases)):
        raise _fail("incubation_artifact_published_after_the_seal")
    if prior is None:
        return
    if context.policy.policy_digest != prior.incubation_policy_digest:
        raise _fail("incubation_policy_changed_inside_the_lineage")
    rows = tuple(item.row_digest for item in context.rows)
    bases = tuple(item.basis_digest for item in context.bases)
    if rows[: len(prior.incubation_row_digests)] != prior.incubation_row_digests:
        raise _fail("incubation_registry_rewritten")
    if bases[: len(prior.incubation_basis_digests)] != prior.incubation_basis_digests:
        raise _fail("incubation_bases_rewritten")
    added = (
        *context.rows[len(prior.incubation_row_digests) :],
        *context.bases[len(prior.incubation_basis_digests) :],
    )
    if any(item.published_at_ns < start for item in added):
        raise _fail("incubation_artifact_backdated_before_the_day")


def _ctr_source(
    sizing: GovernedPaperSizingContext,
    prior: GovernedPaperDaySeal | None,
    *,
    genesis: GovernedPaperGenesis,
    start: int,
    end: int,
) -> tuple[str, tuple[str, ...], str, int]:
    """Re-prove one day's CTR source: the same qualification (or none) on every day of the lineage, its revocations
    append-only and effective inside the day that adds them, and its capture complete through ``E_{k+1}``."""

    source = sizing.ctr_source
    if source is None:
        if prior is not None and prior.ctr_qualification_digest != "":
            raise _fail("ctr_source_changed_inside_the_lineage")
        return "", (), "", 0
    try:
        governed_paper_ctr_canonical_context(source, instrument=genesis.instrument)
    except GovernedPaperCtrError as exc:
        raise _fail("ctr_source_not_authentic") from exc
    qualification, capture = source.qualification, source.capture
    if prior is not None and prior.ctr_qualification_digest != qualification.qualification_digest:
        raise _fail("ctr_source_changed_inside_the_lineage")
    digests = tuple(item.revocation_digest for item in source.revocations)
    previous = () if prior is None else prior.ctr_revocation_digests
    if digests[: len(previous)] != previous:
        raise _fail("ctr_revocations_rewritten")
    for revocation in source.revocations[len(previous) :]:
        if revocation.effective_from_ns > end or (prior is not None and revocation.effective_from_ns <= start):
            raise _fail("ctr_revocation_outside_the_sealed_day")
    if capture.complete_through_receipt_ns != end:
        raise _fail("ctr_capture_not_complete_through_the_seal")
    return qualification.qualification_digest, digests, capture.capture_digest, len(capture.records)


def _market_volume_source(
    lifecycle: GovernedPaperProtectiveLifecycleContext,
    prior: GovernedPaperDaySeal | None,
    *,
    genesis: GovernedPaperGenesis,
    start: int,
    end: int,
) -> tuple[str, tuple[str, ...], str, int]:
    """Re-prove one day's market-volume source, by the rules of the CTR source: the same qualification (or none) on every
    day of the lineage, its revocations append-only and effective inside the day that adds them, and its capture complete
    through ``E_{k+1}``."""

    source = lifecycle.market_volume_source
    if source is None:
        if prior is not None and prior.market_volume_qualification_digest != "":
            raise _fail("market_volume_source_changed_inside_the_lineage")
        return "", (), "", 0
    try:
        governed_paper_market_volume_canonical_context(source, instrument=genesis.instrument)
    except GovernedPaperMarketVolumeError as exc:
        raise _fail("market_volume_source_not_authentic") from exc
    qualification, capture = source.qualification, source.capture
    if prior is not None and prior.market_volume_qualification_digest != qualification.qualification_digest:
        raise _fail("market_volume_source_changed_inside_the_lineage")
    digests = tuple(item.revocation_digest for item in source.revocations)
    previous = () if prior is None else prior.market_volume_revocation_digests
    if digests[: len(previous)] != previous:
        raise _fail("market_volume_revocations_rewritten")
    for revocation in source.revocations[len(previous) :]:
        if revocation.effective_from_ns > end or (prior is not None and revocation.effective_from_ns <= start):
            raise _fail("market_volume_revocation_outside_the_sealed_day")
    if capture.complete_through_receipt_ns != end:
        raise _fail("market_volume_capture_not_complete_through_the_seal")
    records = len(capture.trades) + len(capture.statements)
    return qualification.qualification_digest, digests, capture.capture_digest, records


def _own_history_source(
    own: GovernedPaperDayOwnHistoryInputs,
    prior: GovernedPaperDaySeal | None,
    *,
    authority: GovernedPaperGenesisAuthority,
    successors: tuple[EdgeKillQuarantineDecision, ...],
    closing_head: str,
    start: int,
    end: int,
) -> GovernedPaperEntrySafetyOwnHistoryContext:
    """Re-prove one day's own-history inputs: the EF-8 receipts of the lineage are one chain from its genesis to the closing
    head, the source is authentic, of this lineage and known at ``E_{k+1}``, and it holds what the previous seal bound, with
    nothing added that was already known before ``E_k``."""

    lineage = governed_paper_own_history_lineage(authority)
    receipts = (authority.lifecycle_genesis, *own.earlier_receipts, *successors)
    try:
        governed_paper_own_history_canonical_context(own.source, lineage=lineage, horizon_ns=end)
        governed_paper_own_history_lifecycle_refused_from(receipts, lineage=lineage, horizon_ns=end)
    except GovernedPaperOwnHistorySourceError as exc:
        raise _fail("own_history_inputs_not_authentic") from exc
    if receipts[-1].kill_quarantine_decision_digest != closing_head:
        raise _fail("own_history_receipts_do_not_reach_the_closing_head")
    if prior is not None:
        bound = GovernedPaperOwnHistoryBinding(
            qualification_digest=prior.own_history_qualification_digest,
            revocation_digests=prior.own_history_revocation_digests,
            capture_digest=prior.own_history_capture_digest,
            capture_segment_count=prior.own_history_capture_segment_count,
            release_digests=prior.own_history_release_digests,
        )
        refusal = governed_paper_own_history_extension(bound, own.source, start_ns=start)
        if refusal:
            raise _fail(f"own_history_source_{refusal}")
    return GovernedPaperEntrySafetyOwnHistoryContext(own.source, receipts)


def _lifecycle_revocations(
    proof: GovernedPaperProtectiveAuthorityProof, prior: GovernedPaperDaySeal | None, *, start: int, end: int
) -> tuple[tuple[str, ...], int | None]:
    """The proven protective revocations of a lifecycle lineage: append-only across its days, each one effective inside the
    day that adds it. Their digests, and the instant of the earliest."""

    digests = tuple(item.revocation_digest for item in proof.revocations)
    previous = () if prior is None else prior.protective_revocation_digests
    if digests[: len(previous)] != previous:
        raise _fail("protective_revocations_rewritten")
    if any(not start < item.effective_at_ns <= end for item in proof.revocations[len(previous) :]):
        raise _fail("protective_revocation_outside_the_sealed_day")
    return digests, proof.revoked_from_ns


def _regime_context(
    regime: GovernedPaperEntrySafetyRegimeContext,
    prior: GovernedPaperDaySeal | None,
    *,
    genesis: GovernedPaperGenesis,
    end: int,
) -> tuple[str, str, str]:
    """Re-prove one day's regime context; its policy and approval stay the same across the lineage."""

    policy_check = verify_governed_paper_regime_policy(regime.policy)
    if not policy_check.intact:
        raise _fail("regime_policy_not_authentic")
    approval_check = verify_governed_paper_regime_approval(regime.approval)
    if not approval_check.intact or regime.approval.policy_digest != policy_check.recomputed_digest:
        raise _fail("regime_approval_not_of_the_policy")
    if regime.policy.instrument != genesis.instrument:
        raise _fail("regime_policy_not_of_the_genesis_instrument")
    archive = regime.archive
    if type(archive) is not HistoricalOhlcBarArchive:
        raise _fail("regime_archive_malformed")
    archive_check = verify_historical_ohlc_bar_archive(archive)
    if not archive_check.intact:
        raise _fail("regime_archive_not_authentic")
    source = archive.source
    if (
        archive.source_digest != regime.policy.bar_source_digest
        or source.instrument != genesis.instrument
        or source.price_semantics is not HistoricalOhlcPriceSemantics.MARK_PRICE
        or regime.policy.bar_interval_ns not in source.bar_intervals_ns
    ):
        raise _fail("regime_archive_not_of_the_policy_source")
    if any(max(bar.available_at_ns, bar.finalized_at_ns) > end for bar in archive.bars):
        raise _fail("regime_archive_holds_a_bar_unknown_at_the_seal")
    if prior is not None and (prior.regime_policy_digest, prior.regime_approval_digest) != (
        policy_check.recomputed_digest,
        approval_check.recomputed_digest,
    ):
        raise _fail("regime_policy_changed_inside_the_lineage")
    return policy_check.recomputed_digest, approval_check.recomputed_digest, archive_check.recomputed_digest


def _day_revocations(
    protection: GovernedPaperDayProtectionInputs, prior: GovernedPaperDaySeal | None, *, start: int, end: int
) -> tuple[tuple[str, ...], int | None]:
    """Human revocations effective inside this day; the earliest instant ever revoked persists."""

    revocations = protection.revocations
    if type(revocations) is not tuple or any(
        type(item) is not GovernedPaperProtectiveRevocation for item in revocations
    ):
        raise _fail("protective_revocations_malformed")
    digests: list[str] = []
    previous_at: int | None = None
    for revocation in revocations:
        verification = verify_governed_paper_protective_revocation(revocation)
        if not verification.intact:
            raise _fail("protective_revocation_not_authentic")
        if revocation.authority_digest != protection.authority.authority_digest:
            raise _fail("protective_revocation_foreign")
        if revocation.approval_kind is not GovernedPaperApprovalKind.HUMAN_GOVERNANCE:
            raise _fail("protective_revocation_not_human_governance")
        if not start < revocation.effective_at_ns <= end:
            raise _fail("protective_revocation_outside_the_sealed_day")
        if previous_at is not None and revocation.effective_at_ns <= previous_at:
            raise _fail("protective_revocations_not_ordered")
        previous_at = revocation.effective_at_ns
        digests.append(verification.recomputed_digest)
    revoked_from = None if prior is None else prior.protective_revoked_from_ns
    if revoked_from is None and revocations:
        revoked_from = revocations[0].effective_at_ns
    return tuple(digests), revoked_from


def _day_protection(  # noqa: C901 - one linear proof of the protective inputs
    inputs: GovernedPaperDaySealInputs,
    prior: GovernedPaperDaySeal | None,
    *,
    genesis_authority: GovernedPaperGenesisAuthority,
    closing_head: str,
    start: int,
    end: int,
) -> _DayProtection | None:
    """Re-prove the protective inputs of one day; a lineage is protective from day 0 on, or never."""

    genesis = genesis_authority.genesis
    protection = inputs.protection
    if protection is not None and type(protection) is not GovernedPaperDayProtectionInputs:
        raise _fail("protection_inputs_malformed")
    if prior is not None and (prior.schema_version in _PROTECTIVE_SEALS) is not (protection is not None):
        raise _fail("protective_lineage_switched")
    if protection is None:
        return None
    if type(protection.portfolio_no_trade) is not bool:
        raise _fail("protection_inputs_malformed:portfolio_no_trade")
    if type(protection.market_data_integrity) is not bool:
        raise _fail("protection_inputs_malformed:market_data_integrity")
    if type(protection.kill_switch_escalation) is not bool:
        raise _fail("protection_inputs_malformed:kill_switch_escalation")
    if protection.market_data_integrity and not protection.portfolio_no_trade:
        raise _fail("market_data_integrity_needs_the_portfolio_lineage")
    if protection.kill_switch_escalation and not protection.market_data_integrity:
        raise _fail("kill_switch_escalation_needs_the_market_data_lineage")
    if prior is not None and (prior.schema_version in _PORTFOLIO_SEALS) is not protection.portfolio_no_trade:
        raise _fail("portfolio_no_trade_lineage_switched")
    if prior is not None and (prior.schema_version in _MARKET_DATA_SEALS) is not protection.market_data_integrity:
        raise _fail("market_data_integrity_lineage_switched")
    if prior is not None and (prior.schema_version in _KILL_SWITCH_SEALS) is not protection.kill_switch_escalation:
        raise _fail("kill_switch_escalation_lineage_switched")
    regime = protection.regime
    if regime is not None and type(regime) is not GovernedPaperEntrySafetyRegimeContext:
        raise _fail("protection_inputs_malformed:regime")
    if regime is not None and not protection.kill_switch_escalation:
        raise _fail("regime_gate_needs_the_kill_switch_lineage")
    if prior is not None and (prior.schema_version in _REGIME_SEALS) is not (regime is not None):
        raise _fail("regime_gate_lineage_switched")
    if type(protection.system_safety) is not bool:
        raise _fail("protection_inputs_malformed:system_safety")
    if protection.system_safety and regime is None:
        raise _fail("system_safety_gate_needs_the_regime_lineage")
    if prior is not None and (prior.schema_version in _SYSTEM_SAFETY_SEALS) is not protection.system_safety:
        raise _fail("system_safety_gate_lineage_switched")
    sizing = protection.sizing
    if sizing is not None and type(sizing) is not GovernedPaperSizingContext:
        raise _fail("protection_inputs_malformed:sizing")
    if sizing is not None and not protection.system_safety:
        raise _fail("sizing_chain_needs_the_system_safety_lineage")
    if prior is not None and (prior.schema_version in _SIZING_CHAIN_SEALS) is not (sizing is not None):
        raise _fail("sizing_chain_lineage_switched")
    ledger = protection.protective_ledger
    if ledger is not None and type(ledger) is not GovernedPaperProtectiveLedgerContext:
        raise _fail("protection_inputs_malformed:protective_ledger")
    if ledger is not None and sizing is None:
        raise _fail("protective_ledger_needs_the_sizing_chain_lineage")
    if prior is not None and (prior.schema_version in _PROTECTIVE_LEDGER_SEALS) is not (ledger is not None):
        raise _fail("protective_ledger_lineage_switched")
    risk = protection.risk
    if risk is not None and type(risk) is not GovernedPaperRiskContext:
        raise _fail("protection_inputs_malformed:risk")
    if risk is not None and ledger is None:
        raise _fail("risk_measurement_needs_the_protective_ledger_lineage")
    if prior is not None and (prior.schema_version in _RISK_SEALS) is not (risk is not None):
        raise _fail("risk_measurement_lineage_switched")
    kelly = protection.kelly
    if type(kelly) is not bool:
        raise _fail("protection_inputs_malformed:kelly")
    if kelly and risk is None:
        raise _fail("kelly_reading_needs_the_risk_measurement_lineage")
    if prior is not None and (prior.schema_version in _KELLY_SEALS) is not kelly:
        raise _fail("kelly_reading_lineage_switched")
    incubation = protection.incubation
    if incubation is not None and type(incubation) is not GovernedPaperIncubationContext:
        raise _fail("protection_inputs_malformed:incubation")
    if incubation is not None and not kelly:
        raise _fail("incubation_authority_needs_the_kelly_lineage")
    if prior is not None and (prior.schema_version in _INCUBATION_SEALS) is not (incubation is not None):
        raise _fail("incubation_authority_lineage_switched")
    lifecycle = protection.protective_lifecycle
    if lifecycle is not None and type(lifecycle) is not GovernedPaperProtectiveLifecycleContext:
        raise _fail("protection_inputs_malformed:protective_lifecycle")
    if lifecycle is not None and incubation is None:
        raise _fail("protective_lifecycle_needs_the_incubation_lineage")
    if prior is not None and (prior.schema_version in _LIFECYCLE_SEALS) is not (lifecycle is not None):
        raise _fail("protective_lifecycle_lineage_switched")
    own = protection.own_history
    if own is not None and (
        type(own) is not GovernedPaperDayOwnHistoryInputs or type(own.earlier_receipts) is not tuple
    ):
        raise _fail("protection_inputs_malformed:own_history")
    if own is not None and lifecycle is None:
        raise _fail("own_history_needs_the_protective_lifecycle_lineage")
    if prior is not None and (prior.schema_version == _OWN_HISTORY_SEAL_SCHEMA_VERSION) is not (own is not None):
        raise _fail("own_history_lineage_switched")
    if incubation is not None:
        _incubation_context(incubation, prior, start=start, end=end)
    own_history = (
        None
        if own is None
        else _own_history_source(
            own,
            prior,
            authority=genesis_authority,
            successors=inputs.successor_receipts,
            closing_head=closing_head,
            start=start,
            end=end,
        )
    )
    volume_binding = (
        ("", (), "", 0)
        if lifecycle is None
        else _market_volume_source(lifecycle, prior, genesis=genesis, start=start, end=end)
    )
    risk_digests = ("", "", "") if risk is None else _risk_context(risk, prior, genesis=genesis, end=end)
    proof_digests = () if ledger is None else _integrity_proofs(ledger, prior, genesis=genesis, start=start, end=end)
    ctr_binding = (
        ("", (), "", 0) if sizing is None else _ctr_source(sizing, prior, genesis=genesis, start=start, end=end)
    )
    regime_digests = ("", "", "") if regime is None else _regime_context(regime, prior, genesis=genesis, end=end)
    authority, authority_inputs = protection.authority, protection.authority_inputs
    if type(authority) is not GovernedPaperProtectiveAuthority:
        raise _fail("protective_authority_malformed")
    proof: GovernedPaperProtectiveAuthorityProof | None = None
    try:  # one re-proof: the canonical context of an AUTHORIZED authority, None for an authentic unauthorized one
        if lifecycle is None:
            context = governed_paper_protective_authority_context(authority, authority_inputs)
        else:
            proof = GovernedPaperProtectiveAuthorityProof(authority, authority_inputs, protection.revocations)
            context = proof.context
    except GovernedPaperProtectiveAuthorityError as exc:
        raise _fail("protective_authority_not_authentic") from exc
    except GovernedPaperProtectivePlanError as exc:
        raise _fail("protective_revocations_not_authentic") from exc
    if authority.genesis_digest != genesis.genesis_digest:
        raise _fail("protective_authority_foreign")
    unified = historical_position_management_protective_method(authority_inputs.position_management_policy) is not None
    if unified is not (lifecycle is not None):  # the policy v3 and the lifecycle context exist together or not at all
        raise _fail("protective_lifecycle_and_position_management_policy_mismatch")
    if prior is not None and authority.authority_digest != prior.protective_authority_digest:
        raise _fail("protective_authority_changed_inside_the_lineage")

    digests, revoked_from = (
        _day_revocations(protection, prior, start=start, end=end)
        if proof is None
        else _lifecycle_revocations(proof, prior, start=start, end=end)
    )

    # The adopted source's bars known at E_{k+1}.
    archive = protection.ohlc_archive
    if type(archive) is not HistoricalOhlcBarArchive:
        raise _fail("ohlc_archive_malformed")
    archive_verification = verify_historical_ohlc_bar_archive(archive)
    if not archive_verification.intact:
        raise _fail("ohlc_archive_not_authentic")
    if archive.source_digest != authority.ohlc_source_digest:
        raise _fail("ohlc_archive_not_of_the_adopted_source")
    if any(max(bar.available_at_ns, bar.finalized_at_ns) > end for bar in archive.bars):
        raise _fail("ohlc_archive_holds_a_bar_unknown_at_the_seal")

    # The deciding cycle of the excursion the previous seal left open, re-proven against what that seal named.
    open_digest = None if prior is None else prior.open_excursion_deciding_cycle_digest
    excursion: GovernedPaperCycleReservation | None = None
    if open_digest is None:
        if protection.excursion_cycle is not None or protection.excursion_cycle_inputs is not None:
            raise _fail("excursion_cycle_without_an_open_excursion")
    else:
        cycle = protection.excursion_cycle
        if (
            cycle is None
            or not verify_governed_paper_cycle_authority(cycle, protection.excursion_cycle_inputs).intact
            or governed_paper_cycle_authority_digest(cycle) != open_digest
            or cycle.day_index != prior.open_excursion_deciding_day_index  # type: ignore[union-attr]
            or cycle.genesis_digest != genesis.genesis_digest
        ):
            raise _fail("excursion_deciding_cycle_not_authentic")
        excursion = governed_paper_cycle_reservation(cycle, protection.excursion_cycle_inputs)
    return _DayProtection(
        authority=authority,
        context=context,
        revocation_digests=digests,
        revoked_from_ns=revoked_from,
        window=governed_paper_protective_window(authority, revoked_from_ns=revoked_from),
        archive=archive,
        archive_digest=archive_verification.recomputed_digest,
        excursion=excursion,
        portfolio_no_trade=protection.portfolio_no_trade,
        market_data_integrity=protection.market_data_integrity,
        kill_switch_escalation=protection.kill_switch_escalation,
        regime=regime,
        regime_digests=regime_digests,
        system_safety=protection.system_safety,
        sizing=sizing,
        ctr_binding=ctr_binding,
        protective_ledger=ledger,
        integrity_proof_digests=proof_digests,
        risk=risk,
        risk_digests=risk_digests,
        kelly=kelly,
        incubation=incubation,
        protective_lifecycle=lifecycle,
        volume_binding=volume_binding,
        authority_proof=proof,
        own_history=own_history,
        own_history_binding=GovernedPaperOwnHistoryBinding()
        if own_history is None
        else governed_paper_own_history_binding(own_history.source),
    )


def _seal_proof(inputs: GovernedPaperDaySealInputs) -> _SealProof:  # noqa: C901 - one linear derivation
    if type(inputs) is not GovernedPaperDaySealInputs:
        raise _fail("seal_inputs_malformed")
    seal_id = _require_text(inputs.seal_id, "seal_id")
    correlation_id = _require_text(inputs.correlation_id, "seal_correlation_id")
    day = inputs.day_index
    if type(day) is not int or day < 0:
        raise _fail("day_index_invalid")
    authority = governed_paper_genesis_authority(inputs.genesis, inputs.genesis_inputs)
    genesis = authority.genesis
    start = genesis.genesis_start_ns + day * _UTC_DAY_NS
    end = start + _UTC_DAY_NS
    if not historical_execution_wire_int_is_valid(end, minimum=0):
        raise _fail("day_index_invalid")

    # The day's cycle (re-proven) and the previous seal (locally consistent; the evidence proves the lineage).
    cycle = inputs.cycle
    verification = verify_governed_paper_cycle_authority(cycle, inputs.cycle_inputs)
    if not verification.intact:
        raise _fail("cycle_not_authentic")
    if cycle.day_index != day or cycle.genesis_digest != genesis.genesis_digest:
        raise _fail("cycle_not_this_day")
    if day == 0:
        if inputs.prior_seal is not None:
            raise _fail("prior_seal_before_the_first_day")
        prior = None
        empty = governed_paper_sealed_history_digest(
            (), (), (), strategy_spec_digest_anchor=genesis.strategy_spec_digest
        )
        if cycle.sealed_history_digest != empty:
            raise _fail("cycle_not_opened_on_the_sealed_history")
    else:
        prior = _prior_seal(inputs.prior_seal, day=day, genesis_digest=genesis.genesis_digest)
        if cycle.sealed_history_digest != prior.sealed_history_digest:
            raise _fail("cycle_not_opened_on_the_sealed_history")
        if cycle.lifecycle_head_authority_digest != prior.closing_head_authority_digest:
            raise _fail("cycle_not_opened_on_the_closing_attestation")
    reservation = (
        governed_paper_cycle_reservation(cycle, inputs.cycle_inputs)
        if cycle.status is GovernedPaperCycleStatus.AUTHORIZED
        else None
    )
    pending_sequence = None if prior is None else prior.pending_decision_sequence
    pending_reservation: GovernedPaperCycleReservation | None = None
    if pending_sequence is None:
        if inputs.pending_cycle is not None or inputs.pending_cycle_inputs is not None:
            raise _fail("pending_cycle_without_a_pending_intent")
    else:
        pending = inputs.pending_cycle
        if (
            pending is None
            or not verify_governed_paper_cycle_authority(pending, inputs.pending_cycle_inputs).intact
            or governed_paper_cycle_authority_digest(pending) != prior.pending_deciding_cycle_digest  # type: ignore[union-attr]
            or pending.day_index != prior.pending_deciding_day_index  # type: ignore[union-attr]
            or pending.genesis_digest != genesis.genesis_digest
        ):
            raise _fail("pending_deciding_cycle_not_authentic")
        pending_reservation = governed_paper_cycle_reservation(pending, inputs.pending_cycle_inputs)

    # The archive at E_{k+1}: authentic, of the genesis manifest, holding only records known at the sealing instant.
    dataset = inputs.dataset
    if type(dataset) is not HistoricalPitDataset:
        raise _fail("dataset_malformed")
    dataset_verification = verify_historical_pit_dataset(dataset)
    if not dataset_verification.intact:
        raise _fail("dataset_not_authentic")
    if dataset.status is not EdgeEvidenceStatus.READY or dataset.advances is not True:
        raise _fail("dataset_not_ready")
    if (
        dataset.source_manifest_digest != genesis.source_manifest_digest
        or dataset.data_requirement_registry_digest != genesis.data_requirement_registry_digest
    ):
        raise _fail("dataset_foreign")
    if any(_visibility(record) > end for record in dataset.records):
        raise _fail("dataset_holds_a_record_unknown_at_the_seal")
    if cycle.reservation_mark_record_digest:
        mark = historical_execution_latest_visible_mark(
            dataset, policy=authority.economics_policy, instrument=genesis.instrument, at_ns=start
        )
        if mark != (cycle.reservation_mark_record_digest, cycle.reservation_mark_price):
            raise _fail("reservation_mark_not_reproduced_by_the_archive")
    head_digest, closing_head, successors, effective, attested = _closing(inputs, cycle, genesis.sleeve_id, end)
    protection = _day_protection(
        inputs, prior, genesis_authority=authority, closing_head=closing_head, start=start, end=end
    )
    invalidated = (
        prior.invalidated_from_ns if prior is not None and prior.invalidated_from_ns is not None else effective
    )
    window = governed_paper_cycle_admission_window(cycle)
    windows: tuple[HistoricalExecutionAdmissionWindow, ...] = (*(() if prior is None else prior.schedule.windows),)
    days = (*(() if prior is None else prior.authorized_day_indexes),)
    if window is not None:
        windows, days = (*windows, window), (*days, day)
    schedule = HistoricalExecutionAdmissionSchedule(
        schema_version=HISTORICAL_EXECUTION_ADMISSION_SCHEDULE_SCHEMA_VERSION
        if protection is None
        else HISTORICAL_EXECUTION_OWN_HISTORY_ADMISSION_SCHEDULE_SCHEMA_VERSION
        if protection.own_history is not None
        else HISTORICAL_EXECUTION_PROTECTIVE_PLAN_ADMISSION_SCHEDULE_SCHEMA_VERSION
        if protection.protective_lifecycle is not None
        else HISTORICAL_EXECUTION_INCUBATION_ADMISSION_SCHEDULE_SCHEMA_VERSION
        if protection.incubation is not None
        else HISTORICAL_EXECUTION_KELLY_ADMISSION_SCHEDULE_SCHEMA_VERSION
        if protection.kelly
        else HISTORICAL_EXECUTION_RISK_MEASUREMENT_ADMISSION_SCHEDULE_SCHEMA_VERSION
        if protection.risk is not None
        else HISTORICAL_EXECUTION_PROTECTIVE_LEDGER_ADMISSION_SCHEDULE_SCHEMA_VERSION
        if protection.protective_ledger is not None
        else HISTORICAL_EXECUTION_SIZING_ADMISSION_SCHEDULE_SCHEMA_VERSION
        if protection.sizing is not None
        else HISTORICAL_EXECUTION_INFORMATION_TIME_ADMISSION_SCHEDULE_SCHEMA_VERSION
        if protection.portfolio_no_trade
        else HISTORICAL_EXECUTION_PROTECTIVE_ADMISSION_SCHEDULE_SCHEMA_VERSION,
        schedule_id=f"{genesis.genesis_id}-schedule",
        windows=windows,
        invalidated_from_ns=invalidated,
        protective_windows=() if protection is None or protection.window is None else (protection.window,),
        protective_plan=None  # an empty plan proves nothing; the replay settles the derived one
        if protection is None or protection.protective_lifecycle is None
        else HistoricalExecutionProtectivePlan(),
    )
    facts: dict[str, object] = {
        "seal_id": seal_id,
        "correlation_id": correlation_id,
        "genesis_id": genesis.genesis_id,
        "genesis_digest": genesis.genesis_digest,
        "sleeve_id": genesis.sleeve_id,
        "instrument": genesis.instrument,
        "day_index": day,
        "window_start_ns": start,
        "window_end_ns": end,
        "cycle_id": cycle.cycle_id,
        "cycle_digest": cycle.cycle_digest,
        "cycle_status": cycle.status.value,
        "cycle_phase": cycle.phase.value,
        "prior_seal_digest": "" if prior is None else prior.seal_digest,
        "schedule": schedule,
        "schedule_digest": historical_execution_admission_schedule_digest(schedule),
        "authorized_day_indexes": days,
        "invalidated_from_ns": invalidated,
        "closing_head_authority_digest": head_digest,
        "closing_lifecycle_head_digest": closing_head,
        "successor_receipt_digests": successors,
        "dataset_digest": dataset_verification.recomputed_digest,
        "dataset_record_count": len(dataset.records),
    }
    empty: dict[str, object] = {
        "decision_run_digest": "",
        "economics_result_digest": "",
        "governed_outcome_digest": "",
        "prefix_digest_open": "",
        "prefix_digest_close": "",
        "pending_decision_sequence": None,
        "pending_deciding_day_index": None,
        "pending_deciding_cycle_digest": None,
        "governance_rejected_fill_count": 0,
        "entry_safety_rule_set_digest": "",
        "entry_safety_evidence_digest": "",
        "entry_safety_decisions": (),
        "episodes": (),
        "episode_deciding_cycle_digests": (),
        "day_closes": (),
        "funding_events": (),
        "day_episode_count": 0,
        "day_funding_event_count": 0,
        "sealed_history_digest": "",
        "close_position_quantity": "",
        "close_cumulative_funding": "",
    }
    if protection is not None:
        facts.update(
            protective_authority_digest=protection.authority.authority_digest,
            protective_revocation_digests=protection.revocation_digests,
            protective_revoked_from_ns=protection.revoked_from_ns,
            ohlc_archive_digest=protection.archive_digest,
            ohlc_bar_count=len(protection.archive.bars),
        )
        if protection.regime is not None:
            facts.update(
                regime_policy_digest=protection.regime_digests[0],
                regime_approval_digest=protection.regime_digests[1],
                regime_archive_digest=protection.regime_digests[2],
            )
        if protection.sizing is not None:
            facts.update(
                ctr_qualification_digest=protection.ctr_binding[0],
                ctr_revocation_digests=protection.ctr_binding[1],
                ctr_capture_digest=protection.ctr_binding[2],
                ctr_capture_record_count=protection.ctr_binding[3],
            )
        if protection.protective_ledger is not None:
            facts.update(integrity_proof_digests=protection.integrity_proof_digests)
        if protection.risk is not None:
            facts.update(
                risk_policy_digest=protection.risk_digests[0],
                risk_approval_digest=protection.risk_digests[1],
                risk_archive_digest=protection.risk_digests[2],
            )
        if protection.incubation is not None:
            facts.update(
                incubation_policy_digest=protection.incubation.policy.policy_digest,
                incubation_row_digests=tuple(item.row_digest for item in protection.incubation.rows),
                incubation_basis_digests=tuple(item.basis_digest for item in protection.incubation.bases),
            )
        if protection.protective_lifecycle is not None:
            facts.update(
                market_volume_qualification_digest=protection.volume_binding[0],
                market_volume_revocation_digests=protection.volume_binding[1],
                market_volume_capture_digest=protection.volume_binding[2],
                market_volume_capture_record_count=protection.volume_binding[3],
            )
        if protection.own_history is not None:
            own = protection.own_history_binding
            facts.update(
                own_history_qualification_digest=own.qualification_digest,
                own_history_revocation_digests=own.revocation_digests,
                own_history_capture_digest=own.capture_digest,
                own_history_capture_segment_count=own.capture_segment_count,
                own_history_release_digests=own.release_digests,
            )
        empty.update(
            open_excursion_deciding_day_index=None,
            open_excursion_deciding_cycle_digest=None,
            pending_protective_attempt_time_ns=None,
            day_protective_obligation_count=0,
            outstanding_protective_obligation_count=0,
        )
    protective = protection is not None
    portfolio = protection is not None and protection.portfolio_no_trade
    market_data = protection is not None and protection.market_data_integrity
    kill_switch = protection is not None and protection.kill_switch_escalation
    regime = protection is not None and protection.regime is not None
    system_safety = protection is not None and protection.system_safety
    sizing_chain = protection is not None and protection.sizing is not None
    ledger = protection is not None and protection.protective_ledger is not None
    risk = protection is not None and protection.risk is not None
    kelly = protection is not None and protection.kelly
    incubation = protection is not None and protection.incubation is not None
    lifecycle = protection is not None and protection.protective_lifecycle is not None
    own_history = protection is not None and protection.own_history is not None
    lineage = (
        protective,
        portfolio,
        market_data,
        kill_switch,
        regime,
        system_safety,
        sizing_chain,
        ledger,
        risk,
        kelly,
        incubation,
        lifecycle,
        own_history,
    )
    try:
        if not attested:
            raise _Blocked("closing_head_not_attested")
        if protection is not None and protection.context is None:
            raise _Blocked("protective_authority_not_authorized")
        replay = _replay(inputs, authority, schedule, start, end, protection)
        facts.update(
            _derive_day(
                authority, cycle, prior, reservation, pending_reservation, protection, replay, dataset, start, end
            )
        )
        # The engine ran under the schedule the entry-safety refusals completed; a blocked day keeps the opening one.
        facts["schedule"] = replay.schedule
        facts["schedule_digest"] = historical_execution_admission_schedule_digest(replay.schedule)
        return _SealProof(facts, (), *lineage)
    except _Blocked as blocked:
        facts.update(empty)
        return _SealProof(facts, (_reason(blocked.code),), *lineage)


_IncubationBounds = tuple[tuple[int, ...], tuple[tuple[int, int], ...], bool]


def _incubation_fields(bounds: _IncubationBounds | None) -> dict[str, object]:
    """The incubation fields of a schedule v9, v11 or v12 (none for every other lineage, so a v2-v8 one is unchanged)."""

    if bounds is None:
        return {}
    decisions, windows, covered = bounds
    return {
        "incubation_decision_sequences": decisions,
        "incubation_fill_windows": tuple(HistoricalExecutionIncubationWindow(start, end) for start, end in windows),
        "incubation_kelly_covered": covered,
    }


def _incubation_fixed_point(
    entries: tuple[int, ...],
    evaluated: Callable[[tuple[int, ...], _IncubationBounds | None], GovernedPaperEntrySafetyEvidence],
) -> tuple[tuple[int, ...], _IncubationBounds]:
    """The unique schedule v9 whose refusals AND incubation bounds are its own evaluation's (rule set v12).

    Starting from every entry refused and no incubation bound, each round replaces both by the evaluation under them. A
    decision's admission, attempt and authority read only the admissions and fills before it, and the fill segments at an
    instant only the attempts and trades before it, so each round settles one more entry; the bounds lag the admissions by
    at most one round, hence at most ``len(entries) + 2`` evaluations. A non-converging evaluation raises.
    """

    state: tuple[tuple[int, ...], _IncubationBounds] = (entries, ((), (), False))
    for _ in range(len(entries) + 2):
        found = evaluated(*state)
        incubation_evidence = found.incubation_evidence
        if incubation_evidence is None:  # pragma: no cover - rule set v12 always binds its incubation evidence
            raise _fail("incubation_evidence_missing")
        following = (found.refused_decision_sequences, governed_paper_incubation_schedule_bounds(incubation_evidence))
        if following == state:
            return state
        state = following
    raise _fail("incubation_fixed_point_not_converged")


# the refusals, the incubation bounds, the protective plan and, in an own-history lineage, the exposure envelopes
_LifecycleState = (
    tuple[tuple[int, ...], _IncubationBounds, HistoricalExecutionProtectivePlan]
    | tuple[
        tuple[int, ...],
        _IncubationBounds,
        HistoricalExecutionProtectivePlan,
        tuple[HistoricalExecutionExposureEnvelope, ...],
    ]
)


def _lifecycle_fixed_point(
    entries: tuple[int, ...],
    evaluated: Callable[..., GovernedPaperEntrySafetyEvidence],
    plan_of: Callable[[GovernedPaperEntrySafetyEvidence | None], HistoricalExecutionProtectivePlan],
    envelopes_of: Callable[[GovernedPaperEntrySafetyEvidence], tuple[HistoricalExecutionExposureEnvelope, ...]]
    | None = None,
) -> _LifecycleState:
    """The unique schedule v11 whose refusals, incubation bounds and protective plan are its own evaluation's (rule set v14),
    or the unique schedule v12 whose exposure envelopes (``envelopes_of``) are too (rule set v15).

    Starting from every entry refused, no incubation bound, the plan of the integrity proofs alone and no envelope, each round
    replaces all of them by those of the evaluation under them. A trigger is proven from what the re-run did before its
    coordinate, and a decision's admission, attempt and system state read the admissions before it and the triggers up to its
    instant. So once a state is right before a coordinate, the next one is right there too, for the plan at once and for the
    admission one round later, and it never becomes wrong again. The same holds for the own history: a reading, a completion,
    a rebalance and a decay alert rest on what the re-run did before their coordinate, and an envelope starts where its
    rebalance, or the alert that sets its limit, can first be read and binds later fills alone. A state that returns without
    having reproduced itself shows that this order was broken, and raises: no order is chosen to settle it.
    """

    state: _LifecycleState = (entries, ((), (), False), plan_of(None))
    if envelopes_of is not None:
        state = (*state, ())
    visited: set[_LifecycleState] = set()
    while state not in visited:
        visited.add(state)
        found = evaluated(*state)
        incubation_evidence = found.incubation_evidence
        if incubation_evidence is None:  # pragma: no cover - rule set v14 always binds its incubation evidence
            raise _fail("incubation_evidence_missing")
        following: _LifecycleState = (
            found.refused_decision_sequences,
            governed_paper_incubation_schedule_bounds(incubation_evidence),
            plan_of(found),
        )
        if envelopes_of is not None:
            following = (*following, envelopes_of(found))
        if following == state:
            return state
        state = following
    raise _fail("protective_lifecycle_fixed_point_not_converged")


def _derived_envelopes(
    found: GovernedPaperEntrySafetyEvidence,
) -> tuple[HistoricalExecutionExposureEnvelope, ...]:
    """The fill-time exposure envelopes one evaluation's own allocation implies."""

    if found.sizing_evidence is None:  # pragma: no cover - rule set v15 always binds its sizing evidence
        raise _fail("sizing_evidence_missing")
    return found.sizing_evidence.exposure_envelopes


@dataclass(frozen=True)
class _Replay:
    run_digest: str
    economics_digest: str
    outcome: HistoricalExecutionGovernedPaperOutcome
    entry_safety: GovernedPaperEntrySafetyEvidence
    schedule: HistoricalExecutionAdmissionSchedule


def _replay(
    inputs: GovernedPaperDaySealInputs,
    authority: GovernedPaperGenesisAuthority,
    schedule: HistoricalExecutionAdmissionSchedule,
    start: int,
    end: int,
    protection: _DayProtection | None,
) -> _Replay:
    """The authenticated prefix replay over ``[G, E_{k+1})``: run, economics, entry safety and governed outcome.

    Every artifact is built here. The economics validates the archive's economic series first, so an archive it cannot
    compute keeps its BLOCKED day; only then do the entry-safety refusals complete the schedule the engine re-runs under.
    A protective lineage builds the economics under the authority's position-management policy and the day's OHLC
    archive, and the entry gate evaluates rule set v2 on the same protective context; a native portfolio lineage
    evaluates rule set v3 on the decision portfolio of its information-time schedule v4, a market-data integrity
    lineage rule set v4, with the day's archive's market data on top, and a kill-switch lineage rule set v5, with each
    round's proven lower-bound ladder on top.
    """

    genesis = authority.genesis
    position_management: HistoricalExecutionPositionManagementInputs | None = None
    gate_protection: GovernedPaperEntrySafetyProtection | None = None
    if protection is not None:
        context = protection.context
        if context is None:
            raise _Blocked("protective_authority_not_authorized")
        position_management = HistoricalExecutionPositionManagementInputs(
            policy=context.position_management_policy,
            expected_policy_digest=context.authority.position_management_policy_digest,
            approval=context.position_management_approval,
            ohlc_archive=protection.archive,
            expected_ohlc_archive_digest=protection.archive_digest,
        )
        gate_protection = GovernedPaperEntrySafetyProtection(
            position_management_policy=context.position_management_policy,
            ohlc_archive=protection.archive,
            protective_window=protection.window,
            protective_authority=protection.authority_proof,
        )
    run = build_historical_decision_run(
        inputs.dataset,
        authority.executable_binding,
        expected_dataset_digest=inputs.dataset.dataset_digest,
        expected_executable_binding_digest=genesis.executable_binding_digest,
        run_id=f"{inputs.seal_id}-run",
        correlation_id=inputs.correlation_id,
        parameter_assignment=authority.parameter_assignment,
        instrument=genesis.instrument,
        evaluation_start_ns=genesis.genesis_start_ns,
        evaluation_end_ns=end,
        parameter_approval=authority.parameter_approval,
    )
    if run.status is not EdgeEvidenceStatus.READY or run.gate_verdict is not EdgeGateVerdict.PASS:
        raise _Blocked(f"decision_run_not_ready:{run.gate_verdict.value}")
    economics = build_historical_execution_economics(
        run,
        expected_run_digest=run.run_digest,
        economics_policy=authority.economics_policy,
        expected_economics_policy_digest=genesis.economics_policy_digest,
        economics_approval=authority.economics_approval,
        result_id=f"{inputs.seal_id}-economics",
        correlation_id=inputs.correlation_id,
        position_management=position_management,
    )
    if (
        economics.status is not EdgeEvidenceStatus.READY
        or economics.gate_verdict is not EdgeGateVerdict.PASS
        or economics.simulated_economics_computed is not True
    ):
        raise _Blocked(f"economics_not_computed:{economics.gate_verdict.value}")
    if protection is not None and protection.sizing is not None:
        # The schedule v5 fill-time bounds: facts of the authenticated inputs alone, never of the admissions.
        try:
            envelopes, caps = governed_paper_sizing_fill_bounds(
                authority=authority, run=run, dataset=inputs.dataset, context=protection.sizing
            )
        except (GovernedPaperSizingError, GovernedPaperCtrError, GovernedPaperAllocationError) as exc:
            raise _fail("sizing_fill_bounds_not_derivable") from exc
        schedule = replace(schedule, exposure_envelopes=envelopes, depth_caps=caps)
    if protection is not None and protection.protective_ledger is not None:
        # The schedule v6 bounds: the exposure halt and the flatten window the re-proven IR-2 proofs imply, with the
        # archive's source manifest as the book's authentication identity; facts of the inputs alone.
        halt, flatten = governed_paper_protective_ledger_schedule_bounds(
            protection.protective_ledger, book_source_digest=inputs.dataset.source_manifest_digest, horizon_ns=end
        )
        schedule = replace(schedule, exposure_halt_from_ns=halt, flatten_windows=flatten)
    if protection is not None and protection.risk is not None:
        # The schedule v7 CVaR bounds: the spans of C-1 readability of the risk context's archive over [G, E_{k+1}) and
        # their exact unit CVaR99*; facts of the inputs alone (none without an admitted approval).
        try:
            market = derive_governed_paper_risk_market(
                protection.risk,
                dataset=inputs.dataset,
                instrument=genesis.instrument,
                start_ns=genesis.genesis_start_ns,
                horizon_ns=end,
            )
        except GovernedPaperRiskError as exc:
            raise _fail("risk_fill_bounds_not_derivable") from exc
        schedule = replace(schedule, cvar_bounds=governed_paper_risk_fill_bounds(market))

    evaluations: dict[tuple[object, ...], GovernedPaperEntrySafetyEvidence] = {}

    def evaluated(
        refused: tuple[int, ...],
        bounds: _IncubationBounds | None = None,
        plan: HistoricalExecutionProtectivePlan | None = None,
        envelopes: tuple[HistoricalExecutionExposureEnvelope, ...] | None = None,
    ) -> GovernedPaperEntrySafetyEvidence:
        """The gate under the schedule refusing ``refused`` (and, from rule set v12 on, carrying the incubation ``bounds``,
        from v14 on the protective ``plan``, and for v15 the exposure ``envelopes``); with a governed portfolio (rule set v3)
        only.

        Pure in its key within this replay, so each schedule is evaluated once: the fixed point's own evaluation is the
        one sealed.
        """

        key = (refused, bounds, plan, envelopes)
        if key not in evaluations:
            trial = replace(
                schedule,
                entry_refused_decision_sequences=refused,
                protective_plan=plan,
                exposure_envelopes=schedule.exposure_envelopes if envelopes is None else envelopes,
                **_incubation_fields(bounds),
            )
            evaluations[key] = build_governed_paper_entry_safety_evidence(
                authority=authority,
                run=run,
                dataset=inputs.dataset,
                invalidated_from_ns=schedule.invalidated_from_ns,
                protection=gate_protection,
                portfolio=GovernedPaperEntrySafetyPortfolio(economics, trial),
                market_data=protection.market_data_integrity,  # type: ignore[union-attr]
                kill_switch=protection.kill_switch_escalation,  # type: ignore[union-attr]
                regime=protection.regime,  # type: ignore[union-attr]
                system_safety=protection.system_safety,  # type: ignore[union-attr]
                sizing=protection.sizing,  # type: ignore[union-attr]
                protective_ledger=protection.protective_ledger,  # type: ignore[union-attr]
                risk=protection.risk,  # type: ignore[union-attr]
                kelly=protection.kelly,  # type: ignore[union-attr]
                incubation=protection.incubation,  # type: ignore[union-attr]
                protective_lifecycle=protection.protective_lifecycle,  # type: ignore[union-attr]
                own_history=protection.own_history,  # type: ignore[union-attr]
            )
        return evaluations[key]

    if protection is not None and protection.protective_lifecycle is not None:
        try:  # the plan is derived, never accepted: from the authenticated inputs and each round's own ladder and readings
            sources = GovernedPaperProtectiveSources(
                genesis_digest=genesis.genesis_digest,
                dataset=inputs.dataset,
                economics=economics,
                economics_policy=authority.economics_policy,
                management_policy=protection.context.position_management_policy,  # type: ignore[union-attr]
                ohlc_archive=protection.archive,
                authority=protection.authority_proof,
                integrity=protection.protective_ledger,  # type: ignore[arg-type]
                ctr=protection.sizing.ctr_source,  # type: ignore[union-attr]
                market_volume=protection.protective_lifecycle.market_volume_source,
            )
            state = _lifecycle_fixed_point(
                governed_paper_entry_safety_entry_sequences(run),
                evaluated,
                lambda found: derive_governed_paper_protective_plan(
                    sources,
                    ladder=None if found is None else found.kill_switch_ladder,
                    system_states=() if found is None else found.system_state_evidence.readings,  # type: ignore[union-attr]
                ),
                None if protection.own_history is None else _derived_envelopes,
            )
        except GovernedPaperProtectivePlanError as exc:
            raise _fail("protective_plan_not_derivable") from exc
        entry_safety = evaluated(*state)
        schedule = replace(schedule, protective_plan=state[2], **_incubation_fields(state[1]))
        if protection.own_history is not None:
            schedule = replace(schedule, exposure_envelopes=_derived_envelopes(entry_safety))
    elif protection is not None and protection.incubation is not None:
        refused, bounds = _incubation_fixed_point(governed_paper_entry_safety_entry_sequences(run), evaluated)
        entry_safety = evaluated(refused, bounds)
        schedule = replace(schedule, **_incubation_fields(bounds))
    elif protection is not None and protection.portfolio_no_trade:
        refused = governed_paper_entry_safety_sequential_refusals(
            governed_paper_entry_safety_entry_sequences(run),
            lambda current: evaluated(current).refused_decision_sequences,
        )
        entry_safety = evaluated(refused)
    else:
        entry_safety = build_governed_paper_entry_safety_evidence(
            authority=authority,
            run=run,
            dataset=inputs.dataset,
            invalidated_from_ns=schedule.invalidated_from_ns,
            protection=gate_protection,
        )
    schedule = replace(schedule, entry_refused_decision_sequences=entry_safety.refused_decision_sequences)
    outcome = simulate_historical_execution_governed_paper(
        economics, expected_result_digest=economics.result_digest, schedule=schedule
    )
    if outcome.simulated is not True:
        raise _Blocked("governed_economics_not_computed")
    return _Replay(run.run_digest, economics.result_digest, outcome, entry_safety, schedule)


def _derive_day(  # noqa: C901, PLR0912, PLR0915 - one linear derivation of the day
    authority: GovernedPaperGenesisAuthority,
    cycle: GovernedPaperCycleAuthority,
    prior: GovernedPaperDaySeal | None,
    reservation: GovernedPaperCycleReservation | None,
    pending_reservation: GovernedPaperCycleReservation | None,
    protection: _DayProtection | None,
    replay: _Replay,
    dataset: HistoricalPitDataset,
    start: int,
    end: int,
) -> dict[str, object]:
    genesis = authority.genesis
    outcome = replay.outcome
    decided = {item.intent_id: item for item in outcome.intents}

    # Pending lineage (B3) and the prefix preservation of every earlier event (X1).
    pending_sequence = outcome.pending_decision_sequence
    pending_day: int | None = None
    pending_digest: str | None = None
    prior_pending = None if prior is None else prior.pending_decision_sequence
    if pending_sequence is not None:
        if prior is not None and pending_sequence == prior_pending:
            pending_day, pending_digest = prior.pending_deciding_day_index, prior.pending_deciding_cycle_digest
        else:
            intent = [item for item in outcome.intents if item.decision_sequence == pending_sequence][0]
            if not start <= intent.decision_time_ns < end:
                raise _fail("pending_intent_without_its_deciding_cycle")
            pending_day, pending_digest = cycle.day_index, cycle.cycle_digest
    # A protective attempt the replay's end left in flight (outcome v3): made today, or the previous seal's own.
    pending_attempt = outcome.pending_protective_attempt_time_ns
    prior_attempt = None if prior is None else prior.pending_protective_attempt_time_ns
    if pending_attempt is not None and pending_attempt != prior_attempt and not start <= pending_attempt < end:
        raise _fail("pending_protective_attempt_without_its_day")
    # A child the replay's end left in flight (outcome v4: a flatten child, outcome v6: a schedule child): made today, or
    # the previous seal's own.
    pending_child = outcome.pending_protective_child_time_ns
    prior_child = None if prior is None else prior.pending_protective_child_time_ns
    if pending_child is not None and pending_child != prior_child and not start <= pending_child < end:
        raise _fail("pending_protective_child_without_its_day")
    excluded_open = () if prior_pending is None else (prior_pending,)
    prefix_open = historical_execution_governed_paper_prefix_digest(
        outcome,
        before_ns=start,
        excluded_decision_sequences=excluded_open,
        excluded_protective_attempt_times=() if prior_attempt is None else (prior_attempt,),
        excluded_protective_child_times=() if prior_child is None else (prior_child,),
    )
    if prior is not None and prefix_open != prior.prefix_digest_close:
        raise _fail("sealed_prefix_rewritten")
    prefix_close = historical_execution_governed_paper_prefix_digest(
        outcome,
        before_ns=end,
        excluded_decision_sequences=() if pending_sequence is None else (pending_sequence,),
        excluded_protective_attempt_times=() if pending_attempt is None else (pending_attempt,),
        excluded_protective_child_times=() if pending_child is None else (pending_child,),
    )

    # The deciding cycle of an excursion (DEC-1 lineage): the cycle that decided its opening intent, which is today's,
    # the pending cycle, or the excursion cycle the previous seal named for the excursion open at E_k.
    def opening_cycle(record: HistoricalExecutionExcursionProtection) -> tuple[int, str, GovernedPaperCycleReservation]:
        opening = decided[record.opening_intent_id]
        deciding_day = (opening.decision_time_ns - genesis.genesis_start_ns) // _UTC_DAY_NS
        if deciding_day == cycle.day_index and reservation is not None:
            return cycle.day_index, cycle.cycle_digest, reservation
        if prior is not None and opening.decision_sequence == prior_pending and pending_reservation is not None:
            return prior.pending_deciding_day_index, prior.pending_deciding_cycle_digest, pending_reservation  # type: ignore[return-value]
        excursion = None if protection is None else protection.excursion
        if record.opened_at_ns < start and excursion is not None and deciding_day == excursion.cycle.day_index:
            return excursion.cycle.day_index, excursion.cycle.cycle_digest, excursion
        raise _fail("excursion_without_its_deciding_cycle")

    # B4: every settlement of the day must be exactly representable over the engine's own factors.
    day_funding = [item for item in outcome.funding_cashflows if start <= item.liability_time_ns < end]
    for item in day_funding:
        exact = -Fraction(item.position_quantity) * Fraction(item.mark_price) * Fraction(item.funding_rate)
        if Fraction(item.cashflow_amount) != exact:
            raise _Blocked(f"funding_settlement_not_exactly_representable:{item.funding_sequence_id}")

    # X4: project the day's executed fills, in engine order, onto the generic position chain.
    if prior is None:
        state = build_flat_paper_position_state(
            position_state_id=f"pos-{genesis.genesis_id}-genesis",
            market_symbol=genesis.instrument,
            correlation_id=f"corr-{genesis.genesis_id}-genesis",
        )
        chain = _Chain(state, [], [])
    else:
        last = prior.episodes[-1].new_position_state if prior.episodes else None
        state = (
            last
            if last is not None
            else build_flat_paper_position_state(
                position_state_id=f"pos-{genesis.genesis_id}-genesis",
                market_symbol=genesis.instrument,
                correlation_id=f"corr-{genesis.genesis_id}-genesis",
            )
        )
        chain = _Chain(state, list(prior.episodes), list(prior.episode_deciding_cycle_digests))
    transitions = {item.fill_digest: item for item in outcome.position_transitions}
    marks = {item.trigger_digest: item for item in outcome.valuations if item.trigger_digest is not None}
    attempted = {item.attempt_id: item for item in outcome.protective_attempts}
    obligations = {item.obligation_id: item for item in outcome.protective_obligations}
    protections = {item.protection_id: item for item in outcome.excursion_protections}
    children = {item.child_id: item for item in outcome.protective_children}
    states_at: list[tuple[int, PaperPositionState]] = []
    day_fills = [
        item
        for item in outcome.fills
        if item.outcome in _EXECUTED and item.execution_time_ns is not None and start <= item.execution_time_ns < end
    ]
    for fill in day_fills:
        attempt = attempted.get(fill.intent_id)
        child = children.get(fill.intent_id)
        if child is not None:
            # A flatten child (schedule v6) is close-only and never bound to a cycle's direction authority (DEC-1): it is
            # projected like a protective fill, through the reservation of the cycle that decided its excursion. A schedule
            # child (schedule v11) names that excursion itself.
            instant = fill.execution_time_ns
            held = (
                [protections[child.protection_id]]
                if type(child) is HistoricalExecutionScheduleChild
                else [
                    item
                    for item in outcome.excursion_protections
                    if item.opened_at_ns <= instant and (item.closed_at_ns is None or item.closed_at_ns >= instant)  # type: ignore[operator]
                ]
            )
            if not held:
                raise _fail("flatten_fill_without_its_excursion")
            deciding = opening_cycle(held[-1])[2]
            if transitions[fill.fill_digest].transition_kind not in (
                HistoricalExecutionTransitionKind.REDUCE,
                HistoricalExecutionTransitionKind.CLOSE,
            ):
                raise _Blocked("flatten_fill_not_close_only")
            base, side, requested = (
                f"{genesis.genesis_id}-c{child.attempt_time_ns}",
                child.side,
                child.requested_quantity,
            )
        elif attempt is None:
            intent = decided[fill.intent_id]
            deciding_day = (intent.decision_time_ns - genesis.genesis_start_ns) // _UTC_DAY_NS
            if deciding_day == cycle.day_index and reservation is not None:
                deciding = reservation
            elif (
                prior_pending is not None
                and intent.decision_sequence == prior_pending
                and pending_reservation is not None
            ):
                deciding = pending_reservation
            else:
                raise _fail("fill_without_its_deciding_cycle")
            authorized = (
                deciding.cycle.long_authorized
                if fill.side is HistoricalExecutionSide.BUY
                else deciding.cycle.short_authorized
            )
            if authorized is not True:
                raise _Blocked("fill_side_not_authorized_by_its_deciding_cycle")
            base, side, requested = (
                f"{genesis.genesis_id}-d{intent.decision_sequence}",
                intent.side,
                intent.requested_quantity,
            )
        else:
            # DEC-1: a protective fill is close-only and never bound to a cycle's direction authority; it is projected
            # through the reservation of the cycle that decided its excursion.
            deciding = opening_cycle(protections[obligations[attempt.obligation_id].protection_id])[2]
            if transitions[fill.fill_digest].transition_kind not in (
                HistoricalExecutionTransitionKind.REDUCE,
                HistoricalExecutionTransitionKind.CLOSE,
            ):
                raise _Blocked("protective_fill_not_close_only")
            base, side, requested = (
                f"{genesis.genesis_id}-p{attempt.attempt_time_ns}",
                attempt.side,
                attempt.requested_quantity,
            )
        valuation = marks.get(fill.fill_digest)
        mark_price = None if valuation is None else valuation.mark_price
        if mark_price is None:
            visible = historical_execution_latest_visible_mark(
                dataset,
                policy=authority.economics_policy,
                instrument=genesis.instrument,
                at_ns=fill.execution_time_ns,  # type: ignore[arg-type]
            )
            if visible is None:
                raise _Blocked("projection_mark_unavailable")
            mark_price = visible[1]
        transition = transitions[fill.fill_digest]
        episode = _episode(
            authority,
            deciding,
            fill,
            chain.state,
            base=base,
            side=side,
            requested_quantity=requested,
            mark_price=mark_price,
            transition=transition,
            realized=(
                Fraction(transition.realized_gross_pnl)
                if protection is None or protection.protective_lifecycle is None
                else _realized_over_factors(fill, transition)
            ),
        )
        chain.episodes.append(episode)
        chain.deciding.append(deciding.cycle.cycle_digest)
        chain.state = episode.new_position_state
        states_at.append((fill.execution_time_ns, chain.state))  # type: ignore[arg-type]

    # Funding events, each bound to the chain position liable at its instant (before any fill at that instant).
    events = list(() if prior is None else prior.funding_events)
    opening_state = state
    for item in day_funding:
        liable = opening_state
        for instant, after in states_at:
            if instant < item.liability_time_ns:
                liable = after
        _exact(liable.signed_units, Fraction(item.position_quantity), "funding_position")
        events.append(
            PaperSleeveFundingEvent(
                event_id=f"{genesis.genesis_id}-funding-{item.funding_sequence_id}",
                settlement_at_ns=item.liability_time_ns,
                position_state_digest=paper_position_state_digest(liable),
                funding_amount=item.cashflow_amount,
            )
        )

    # The day close at E_{k+1}: the engine's own visible mark and the chain position after the day's fills.
    closing = outcome.valuations[-1]
    if closing.time_ns != end:
        raise _fail("replay_did_not_end_at_the_seal")
    _exact(chain.state.signed_units, Fraction(closing.position_quantity), "close_position")
    visible = historical_execution_latest_visible_mark(
        dataset, policy=authority.economics_policy, instrument=genesis.instrument, at_ns=end
    )
    if visible is None:
        raise _Blocked("day_close_mark_unavailable")
    if closing.mark_price is not None and Fraction(closing.mark_price) != Fraction(visible[1]):
        raise _Blocked("projection_not_exact:close_mark")
    close_mark = build_paper_mark_snapshot(
        mark_snapshot_id=f"close-mark-{genesis.genesis_id}-{cycle.day_index}",
        market_symbol=genesis.instrument,
        mark_price=_plain(Fraction(visible[1])),
        observed_at_ns=end,
        correlation_id=f"corr-{genesis.genesis_id}-close",
    )
    close_report = compute_paper_pnl_report(
        chain.state,
        close_mark,
        pnl_report_id=f"close-pnl-{genesis.genesis_id}-{cycle.day_index}",
        correlation_id=f"corr-{genesis.genesis_id}-close",
    )
    closes = (*(() if prior is None else prior.day_closes), PaperSleeveDayCloseValuation(close_mark, close_report))
    # B4 reconciliation: the sealed funding events sum EXACTLY to the engine's cumulative funding at the boundary.
    if sum((Fraction(item.funding_amount) for item in events), Fraction(0)) != Fraction(closing.cumulative_funding):
        raise _Blocked("funding_reconciliation_failed")
    episodes = tuple(chain.episodes)
    funding = tuple(events)
    derived: dict[str, object] = {}
    if protection is not None:
        # The excursion still open at E_{k+1} names its deciding cycle; the next seal must be given exactly that cycle.
        still_open = [item for item in outcome.excursion_protections if item.closed_at_ns is None]
        open_day, open_digest = (None, None) if not still_open else opening_cycle(still_open[-1])[:2]
        derived = {
            "open_excursion_deciding_day_index": open_day,
            "open_excursion_deciding_cycle_digest": open_digest,
            "pending_protective_attempt_time_ns": pending_attempt,
            "day_protective_obligation_count": sum(
                1 for item in outcome.protective_obligations if start <= item.created_at_ns < end
            ),
            "outstanding_protective_obligation_count": sum(
                1
                for item in outcome.protective_obligations
                if item.status is HistoricalExecutionProtectiveObligationStatus.OUTSTANDING
            ),
        }
        if protection.kill_switch_escalation:
            # X1 for the ladder: re-derived from G, its prefix before E_k must be the previous seal's prefix at E_{k+1}.
            ladder = replay.entry_safety.kill_switch_ladder
            if ladder is None:  # pragma: no cover - rule set v5 always binds its ladder
                raise _fail("kill_switch_ladder_missing")
            ladder_open = governed_paper_kill_switch_prefix_digest(ladder, before_ns=start)
            if prior is not None and ladder_open != prior.kill_switch_prefix_digest_close:
                raise _fail("kill_switch_prefix_rewritten")
            derived.update(
                kill_switch_ladder_digest=ladder.ladder_digest,
                kill_switch_prefix_digest_open=ladder_open,
                kill_switch_prefix_digest_close=governed_paper_kill_switch_prefix_digest(ladder, before_ns=end),
            )
        if protection.regime is not None:
            # X1 for the regime: the frozen log re-derived from G; its prefix before E_k is the previous seal's at E_{k+1}.
            evidence = replay.entry_safety.regime_evidence
            if evidence is None:  # pragma: no cover - rule set v6 always binds its regime evidence
                raise _fail("regime_evidence_missing")
            regime_open = governed_paper_regime_prefix_digest(evidence, before_ns=start)
            if prior is not None and regime_open != prior.regime_prefix_digest_close:
                raise _fail("regime_prefix_rewritten")
            derived.update(
                regime_evidence_digest=evidence.evidence_digest,
                regime_prefix_digest_open=regime_open,
                regime_prefix_digest_close=governed_paper_regime_prefix_digest(evidence, before_ns=end),
            )
        if protection.system_safety:
            # The §1.29 lower bounds of every entry since G; each is a function of the decision's own facts at its own
            # instant (the ladder, the archive and the governed latency), whose sealed inputs the X1 rules above bind.
            system_state = replay.entry_safety.system_state_evidence
            if system_state is None:  # pragma: no cover - rule set v7 always binds its system-state evidence
                raise _fail("system_state_evidence_missing")
            derived.update(system_state_evidence_digest=system_state.evidence_digest)
        if protection.sizing is not None:
            # The sizing readings of every entry since G and the schedule v5 bounds: each is a fact of the inputs the
            # seal binds (the genesis, the archive, the engine prefix and the CTR source) and of a decision's own
            # snapshot; the CTR capture is complete through E_{k+1} and append-only, so no sealed reading is revised.
            sizing = replay.entry_safety.sizing_evidence
            if sizing is None:  # pragma: no cover - rule set v8 always binds its sizing evidence
                raise _fail("sizing_evidence_missing")
            derived.update(sizing_evidence_digest=sizing.evidence_digest)
        if protection.own_history is not None:
            # X1 for the own history and the allocation derived from it: re-derived from G over the sealed re-run, the prefix
            # of each before E_k must be the previous seal's at E_{k+1}; what a day learns later never rewrites a reading.
            own, sizing = replay.entry_safety.own_history_evidence, replay.entry_safety.sizing_evidence
            if own is None or sizing is None:  # pragma: no cover - rule set v15 always binds both
                raise _fail("own_history_evidence_missing")
            if own.outcome_digest != outcome.outcome_digest:  # pragma: no cover - the fixed point's own re-run
                raise _fail("own_history_not_of_the_sealed_re_run")
            own_open = governed_paper_own_history_prefix_digest(own, before_ns=start)
            allocation_open = governed_paper_allocation_timeline_prefix_digest(
                sizing.allocation_timeline,  # type: ignore[arg-type]
                before_ns=start,
            )
            if prior is not None and own_open != prior.own_history_prefix_digest_close:
                raise _fail("own_history_prefix_rewritten")
            if prior is not None and allocation_open != prior.allocation_prefix_digest_close:
                raise _fail("allocation_prefix_rewritten")
            derived.update(
                own_history_evidence_digest=own.evidence_digest,
                own_history_prefix_digest_open=own_open,
                own_history_prefix_digest_close=governed_paper_own_history_prefix_digest(own, before_ns=end),
                allocation_prefix_digest_open=allocation_open,
                allocation_prefix_digest_close=governed_paper_allocation_timeline_prefix_digest(
                    sizing.allocation_timeline,  # type: ignore[arg-type]
                    before_ns=end,
                ),
            )
        if protection.protective_lifecycle is not None:
            # X1 for the lifecycle ledger: re-derived from G over the sealed re-run, its prefix before E_k must be the
            # previous seal's prefix at E_{k+1}. The plan that re-run declared must be the one its own ladder, readings and
            # sources imply; the fixed point settled exactly that, and the ledger states it independently.
            lifecycle = replay.entry_safety.protective_lifecycle_evidence
            if lifecycle is None:  # pragma: no cover - rule set v14 always binds its lifecycle evidence
                raise _fail("protective_lifecycle_evidence_missing")
            if lifecycle.governed_outcome_digest != outcome.outcome_digest:  # pragma: no cover - the fixed point's own
                raise _fail("protective_lifecycle_not_of_the_sealed_re_run")
            if lifecycle.plan_is_derived is not True:  # pragma: no cover - the fixed point's own plan
                raise _fail("protective_plan_not_the_derived_plan")
            lifecycle_open = governed_paper_protective_lifecycle_prefix_digest(lifecycle, before_ns=start)
            if prior is not None and lifecycle_open != prior.protective_lifecycle_prefix_digest_close:
                raise _fail("protective_lifecycle_prefix_rewritten")
            derived.update(
                protective_lifecycle_evidence_digest=lifecycle.evidence_digest,
                protective_lifecycle_prefix_digest_open=lifecycle_open,
                protective_lifecycle_prefix_digest_close=governed_paper_protective_lifecycle_prefix_digest(
                    lifecycle, before_ns=end
                ),
                pending_protective_child_time_ns=pending_child,
                open_protective_ledger_obligation_count=lifecycle.open_obligation_count,
            )
        elif protection.protective_ledger is not None:
            # X1 for the ledger: re-derived from G over the sealed re-run, its prefix before E_k must be the previous
            # seal's prefix at E_{k+1}; every ledger identity is a content identity, so no replay rewrites a sealed event.
            ledger = replay.entry_safety.protective_ledger_evidence
            if ledger is None:  # pragma: no cover - rule set v9 always binds its ledger evidence
                raise _fail("protective_ledger_evidence_missing")
            if ledger.governed_outcome_digest != outcome.outcome_digest:  # pragma: no cover - the fixed point's re-run
                raise _fail("protective_ledger_not_of_the_sealed_re_run")
            ledger_open = governed_paper_protective_ledger_prefix_digest(ledger, before_ns=start)
            if prior is not None and ledger_open != prior.protective_ledger_prefix_digest_close:
                raise _fail("protective_ledger_prefix_rewritten")
            derived.update(
                protective_ledger_evidence_digest=ledger.evidence_digest,
                protective_ledger_prefix_digest_open=ledger_open,
                protective_ledger_prefix_digest_close=governed_paper_protective_ledger_prefix_digest(
                    ledger, before_ns=end
                ),
                pending_protective_child_time_ns=pending_child,
                open_protective_ledger_obligation_count=ledger.open_obligation_count,
            )
        if protection.risk is not None:
            # X1 for the risk evidence: re-derived from G; nothing known before E_k ever changes (RECORD B L-9), so its
            # prefix before E_k must be the previous seal's prefix at E_{k+1}.
            risk_evidence = replay.entry_safety.risk_evidence
            if risk_evidence is None:  # pragma: no cover - rule set v10 always binds its risk evidence
                raise _fail("risk_evidence_missing")
            risk_open = governed_paper_risk_prefix_digest(risk_evidence, before_ns=start)
            if prior is not None and risk_open != prior.risk_prefix_digest_close:
                raise _fail("risk_prefix_rewritten")
            derived.update(
                risk_evidence_digest=risk_evidence.evidence_digest,
                risk_prefix_digest_open=risk_open,
                risk_prefix_digest_close=governed_paper_risk_prefix_digest(risk_evidence, before_ns=end),
            )
        if protection.kelly:
            # X1 for the Kelly evidence: re-derived from G; a trade or a reading known before E_k never changes, so its
            # prefix before E_k must be the previous seal's prefix at E_{k+1}.
            kelly_evidence = replay.entry_safety.kelly_evidence
            if kelly_evidence is None:  # pragma: no cover - rule set v11 always binds its Kelly evidence
                raise _fail("kelly_evidence_missing")
            kelly_open = governed_paper_kelly_prefix_digest(kelly_evidence, before_ns=start)
            if prior is not None and kelly_open != prior.kelly_prefix_digest_close:
                raise _fail("kelly_prefix_rewritten")
            derived.update(
                kelly_evidence_digest=kelly_evidence.evidence_digest,
                kelly_prefix_digest_open=kelly_open,
                kelly_prefix_digest_close=governed_paper_kelly_prefix_digest(kelly_evidence, before_ns=end),
            )
        if protection.incubation is not None:
            # X1 for the incubation authority: every fact is knowledge only from its own publication, so the authority,
            # readings and attempts before E_k never change, and its prefix before E_k must be the previous seal's at E_k.
            incubation_evidence = replay.entry_safety.incubation_evidence
            if incubation_evidence is None:  # pragma: no cover - rule set v12 always binds its incubation evidence
                raise _fail("incubation_evidence_missing")
            if governed_paper_incubation_schedule_bounds(incubation_evidence) != (
                replay.schedule.incubation_decision_sequences,
                tuple((item.window_start_ns, item.window_end_ns) for item in replay.schedule.incubation_fill_windows),
                replay.schedule.incubation_kelly_covered,
            ):  # pragma: no cover - the fixed point carries exactly its own evaluation's bounds
                raise _fail("incubation_schedule_bounds_not_the_derived_bounds")
            # From seal v15 on the run-independent form, so the lineage outlives an entry decided with a known closed trade.
            stable = protection.protective_lifecycle is not None
            incubation_open = governed_paper_incubation_prefix_digest(
                incubation_evidence, before_ns=start, run_independent=stable
            )
            if prior is not None and incubation_open != prior.incubation_prefix_digest_close:
                raise _fail("incubation_prefix_rewritten")
            derived.update(
                incubation_evidence_digest=incubation_evidence.evidence_digest,
                incubation_prefix_digest_open=incubation_open,
                incubation_prefix_digest_close=governed_paper_incubation_prefix_digest(
                    incubation_evidence, before_ns=end, run_independent=stable
                ),
                incubation_attempt_count=len(incubation_evidence.attempts),
            )
    return {
        **derived,
        "decision_run_digest": replay.run_digest,
        "economics_result_digest": replay.economics_digest,
        "governed_outcome_digest": outcome.outcome_digest,
        "prefix_digest_open": prefix_open,
        "prefix_digest_close": prefix_close,
        "pending_decision_sequence": pending_sequence,
        "pending_deciding_day_index": pending_day,
        "pending_deciding_cycle_digest": pending_digest,
        "governance_rejected_fill_count": len(outcome.governance_rejected_fill_digests),
        "entry_safety_rule_set_digest": replay.entry_safety.rule_set_digest,
        "entry_safety_evidence_digest": replay.entry_safety.evidence_digest,
        "entry_safety_decisions": tuple(
            item for item in replay.entry_safety.decisions if start <= item.decision_time_ns < end
        ),
        "episodes": episodes,
        "episode_deciding_cycle_digests": tuple(chain.deciding),
        "day_closes": closes,
        "funding_events": funding,
        "day_episode_count": len(day_fills),
        "day_funding_event_count": len(day_funding),
        "sealed_history_digest": governed_paper_sealed_history_digest(
            episodes, closes, funding, strategy_spec_digest_anchor=genesis.strategy_spec_digest
        ),
        "close_position_quantity": closing.position_quantity,
        "close_cumulative_funding": closing.cumulative_funding,
    }


def _assemble_seal(proof: _SealProof) -> GovernedPaperDaySeal:
    status = GovernedPaperDaySealStatus.BLOCKED if proof.blocked else GovernedPaperDaySealStatus.SEALED
    seed = GovernedPaperDaySeal(
        schema_version=_OWN_HISTORY_SEAL_SCHEMA_VERSION
        if proof.own_history
        else _LIFECYCLE_SEAL_SCHEMA_VERSION
        if proof.protective_lifecycle
        else _INCUBATION_SEAL_SCHEMA_VERSION
        if proof.incubation
        else _KELLY_SEAL_SCHEMA_VERSION
        if proof.kelly
        else _RISK_SEAL_SCHEMA_VERSION
        if proof.risk
        else _PROTECTIVE_LEDGER_SEAL_SCHEMA_VERSION
        if proof.protective_ledger
        else _SIZING_CHAIN_SEAL_SCHEMA_VERSION
        if proof.sizing_chain
        else _SYSTEM_SAFETY_SEAL_SCHEMA_VERSION
        if proof.system_safety
        else _REGIME_SEAL_SCHEMA_VERSION
        if proof.regime
        else _KILL_SWITCH_SEAL_SCHEMA_VERSION
        if proof.kill_switch
        else _MARKET_DATA_SEAL_SCHEMA_VERSION
        if proof.market_data
        else _PORTFOLIO_SEAL_SCHEMA_VERSION
        if proof.portfolio
        else _PROTECTIVE_SEAL_SCHEMA_VERSION
        if proof.protective
        else _SEAL_SCHEMA_VERSION,
        status=status,
        sealed=status is GovernedPaperDaySealStatus.SEALED,
        **proof.facts,  # type: ignore[arg-type]
        reason_codes=tuple(sorted(proof.blocked)),
        seal_digest="",
    )
    return replace(seed, seal_digest=governed_paper_day_seal_digest(seed))


def build_governed_paper_day_seal(inputs: GovernedPaperDaySealInputs) -> GovernedPaperDaySeal:
    """Seal one governed paper day at ``E_{k+1}`` (see the module docstring).

    Malformed input or any provenance defect raises ``GovernedPaperExecutionError``. A day that cannot be sealed
    truthfully (an unattested closing head, an unready run or economics, an inexact settlement or projection) is
    ``BLOCKED`` with its reason and carries no history. Pure.
    """

    return _assemble_seal(_seal_proof(inputs))


def verify_governed_paper_day_seal(seal: object, inputs: object) -> EdgeEvidenceVerification:
    """Re-prove a seal by typed identity against its rebuild from ``inputs``. Total: never raises."""

    return governed_paper_verify_rebuilt(
        seal,
        cls=GovernedPaperDaySeal,
        domain=_SEAL_DOMAIN,
        to_payload=_to_payload,
        digest_field=_SEAL_DIGEST_FIELD,
        rebuild=lambda: build_governed_paper_day_seal(inputs),  # type: ignore[arg-type]
        code="day_seal",
        reason=_reason,
        resolve=_spec_resolver(),
    )


# --- the lineage evidence ------------------------------------------------------------------------------------------------


def _record_digests(dataset: HistoricalPitDataset) -> dict[str, object]:
    return {record.record_digest: record for record in dataset.records}


def _bar_digests(archive: HistoricalOhlcBarArchive) -> dict[str, HistoricalOhlcBar]:
    return {bar.bar_digest: bar for bar in archive.bars}


def build_governed_paper_execution_evidence(inputs: GovernedPaperExecutionInputs) -> GovernedPaperExecutionEvidence:  # noqa: C901
    """Re-prove one whole governed paper lineage and bind every day pairwise (see the module docstring).

    Malformed input or any lineage defect raises ``GovernedPaperExecutionError``. A lineage whose last seal is BLOCKED
    is ``BLOCKED``; no day may follow a blocked seal. Pure.
    """

    if type(inputs) is not GovernedPaperExecutionInputs:
        raise _fail("evidence_inputs_malformed")
    evidence_id = _require_text(inputs.evidence_id, "evidence_id")
    correlation_id = _require_text(inputs.correlation_id, "evidence_correlation_id")
    genesis = governed_paper_genesis_authority(inputs.genesis, inputs.genesis_inputs).genesis
    if type(inputs.days) is not tuple or not inputs.days:
        raise _fail("evidence_days_missing")
    records: list[GovernedPaperExecutionDayRecord] = []
    cycles: list[GovernedPaperCycleAuthority] = []
    seals: list[GovernedPaperDaySeal] = []
    lineage: list[list[str]] = []
    reasons: list[str] = []
    for day, item in enumerate(inputs.days):
        if type(item) is not GovernedPaperExecutionDay:
            raise _fail("evidence_day_malformed")
        if seals and seals[-1].status is not GovernedPaperDaySealStatus.SEALED:
            raise _fail("a_day_follows_a_blocked_seal")
        cycle, seal = item.cycle, item.seal
        if not verify_governed_paper_cycle_authority(cycle, item.cycle_inputs).intact:
            raise _fail(f"cycle_not_authentic:{day}")
        if not verify_governed_paper_day_seal(seal, item.seal_inputs).intact:
            raise _fail(f"seal_not_authentic:{day}")
        if (
            cycle.day_index != day
            or seal.day_index != day
            or cycle.genesis_digest != genesis.genesis_digest
            or seal.genesis_digest != genesis.genesis_digest
            or seal.cycle_digest != cycle.cycle_digest
            or governed_paper_cycle_authority_digest(item.seal_inputs.cycle) != cycle.cycle_digest
        ):
            raise _fail(f"day_not_bound_to_its_cycle:{day}")
        if day == 0:
            empty = governed_paper_sealed_history_digest(
                (), (), (), strategy_spec_digest_anchor=genesis.strategy_spec_digest
            )
            if seal.prior_seal_digest != "" or cycle.sealed_history_digest != empty:
                raise _fail("first_day_not_opened_on_the_genesis")
            if cycle.lifecycle_head_digest != genesis.lifecycle_genesis_digest:
                raise _fail("first_day_not_opened_on_the_genesis_head")
        else:
            previous = seals[-1]
            if seal.prior_seal_digest != previous.seal_digest or item.seal_inputs.prior_seal is None:
                raise _fail(f"seal_not_chained:{day}")
            if governed_paper_day_seal_digest(item.seal_inputs.prior_seal) != previous.seal_digest:
                raise _fail(f"seal_not_chained:{day}")
            if cycle.sealed_history_digest != previous.sealed_history_digest:
                raise _fail(f"cycle_not_opened_on_the_sealed_history:{day}")
            if cycle.lifecycle_head_authority_digest != previous.closing_head_authority_digest:
                raise _fail(f"cycle_not_opened_on_the_closing_attestation:{day}")
            if previous.invalidated_from_ns is not None and seal.invalidated_from_ns != previous.invalidated_from_ns:
                raise _fail(f"invalidation_undone:{day}")
            earlier = _record_digests(inputs.days[day - 1].seal_inputs.dataset)
            current = _record_digests(item.seal_inputs.dataset)
            if not set(earlier) <= set(current):
                raise _fail(f"archive_rewritten:{day}")
            if any(_visibility(current[name]) <= cycle.window_start_ns for name in set(current) - set(earlier)):
                raise _fail(f"archive_backfilled_before_the_day:{day}")
            protection = item.seal_inputs.protection
            if protection is not None:  # the seal proved the lineage is protective on both days
                earlier_bars = _bar_digests(inputs.days[day - 1].seal_inputs.protection.ohlc_archive)  # type: ignore[union-attr]
                current_bars = _bar_digests(protection.ohlc_archive)
                if not set(earlier_bars) <= set(current_bars):
                    raise _fail(f"ohlc_archive_rewritten:{day}")
                if any(
                    max(current_bars[name].available_at_ns, current_bars[name].finalized_at_ns) <= cycle.window_start_ns
                    for name in set(current_bars) - set(earlier_bars)
                ):
                    raise _fail(f"ohlc_archive_backfilled_before_the_day:{day}")
                if protection.regime is not None:  # the seal proved the regime lineage on both days
                    earlier_regime = _bar_digests(inputs.days[day - 1].seal_inputs.protection.regime.archive)  # type: ignore[union-attr]
                    current_regime = _bar_digests(protection.regime.archive)
                    if not set(earlier_regime) <= set(current_regime):
                        raise _fail(f"regime_archive_rewritten:{day}")
                    if any(
                        max(current_regime[name].available_at_ns, current_regime[name].finalized_at_ns)
                        <= cycle.window_start_ns
                        for name in set(current_regime) - set(earlier_regime)
                    ):
                        raise _fail(f"regime_archive_backfilled_before_the_day:{day}")
                if protection.risk is not None:  # the seal proved the risk lineage on both days
                    earlier_risk = _bar_digests(inputs.days[day - 1].seal_inputs.protection.risk.archive)  # type: ignore[union-attr]
                    current_risk = _bar_digests(protection.risk.archive)
                    if not set(earlier_risk) <= set(current_risk):
                        raise _fail(f"risk_archive_rewritten:{day}")
                    if any(
                        max(current_risk[name].available_at_ns, current_risk[name].finalized_at_ns)
                        <= cycle.window_start_ns
                        for name in set(current_risk) - set(earlier_risk)
                    ):
                        raise _fail(f"risk_archive_backfilled_before_the_day:{day}")
                sizing = protection.sizing
                if sizing is not None and sizing.ctr_source is not None:  # the seal proved one source on both days
                    earlier_sizing = inputs.days[day - 1].seal_inputs.protection.sizing  # type: ignore[union-attr]
                    earlier_records = earlier_sizing.ctr_source.capture.records  # type: ignore[union-attr]
                    current_records = sizing.ctr_source.capture.records
                    if current_records[: len(earlier_records)] != earlier_records:
                        raise _fail(f"ctr_capture_rewritten:{day}")
                    if any(
                        item.receipt_time_ns <= cycle.window_start_ns
                        for item in current_records[len(earlier_records) :]
                    ):
                        raise _fail(f"ctr_capture_backfilled_before_the_day:{day}")
                lifecycle = protection.protective_lifecycle
                if lifecycle is not None and lifecycle.market_volume_source is not None:  # one source on both days
                    earlier_lifecycle = inputs.days[day - 1].seal_inputs.protection.protective_lifecycle  # type: ignore[union-attr]
                    earlier_capture = earlier_lifecycle.market_volume_source.capture  # type: ignore[union-attr]
                    current_capture = lifecycle.market_volume_source.capture
                    for sealed, received in (
                        (earlier_capture.trades, current_capture.trades),
                        (earlier_capture.statements, current_capture.statements),
                    ):
                        if received[: len(sealed)] != sealed:
                            raise _fail(f"market_volume_capture_rewritten:{day}")
                        if any(item.receipt_time_ns <= cycle.window_start_ns for item in received[len(sealed) :]):  # type: ignore[attr-defined]
                            raise _fail(f"market_volume_capture_backfilled_before_the_day:{day}")
                # The IR-2 integrity proofs need no lineage check here: each seal binds the digests of its own proofs,
                # and the seal re-proof above already refuses a proof the previous seal bound being dropped, reordered
                # or rewritten, and a new proof triggered before the day (``_integrity_proofs``). The same holds for the
                # own-history source and receipts (``_own_history_source``).
        pending = item.seal_inputs.pending_cycle
        if pending is not None:
            index = pending.day_index
            if not 0 <= index < day or governed_paper_cycle_authority_digest(pending) != cycles[index].cycle_digest:
                raise _fail(f"pending_cycle_not_the_lineage_cycle:{day}")
        excursion = None if item.seal_inputs.protection is None else item.seal_inputs.protection.excursion_cycle
        if excursion is not None:
            index = excursion.day_index
            if not 0 <= index < day or governed_paper_cycle_authority_digest(excursion) != cycles[index].cycle_digest:
                raise _fail(f"excursion_cycle_not_the_lineage_cycle:{day}")
        cycles.append(cycle)
        seals.append(seal)
        lineage.append([cycle.cycle_digest, seal.seal_digest])
        records.append(
            GovernedPaperExecutionDayRecord(
                day_index=day,
                cycle_digest=cycle.cycle_digest,
                cycle_status=cycle.status.value,
                cycle_phase=cycle.phase.value,
                long_authorized=cycle.long_authorized,
                short_authorized=cycle.short_authorized,
                seal_digest=seal.seal_digest,
                seal_status=seal.status.value,
                day_episode_count=seal.day_episode_count,
                day_funding_event_count=seal.day_funding_event_count,
                governance_rejected_fill_count=seal.governance_rejected_fill_count,
                pending_decision_sequence=seal.pending_decision_sequence,
                sealed_history_digest=seal.sealed_history_digest,
            )
        )
        reasons.extend(seal.reason_codes)
    terminal = seals[-1]
    status = (
        GovernedPaperExecutionStatus.READY
        if all(item.status is GovernedPaperDaySealStatus.SEALED for item in seals)
        else GovernedPaperExecutionStatus.BLOCKED
    )
    phases = [item.phase.value for item in cycles]
    ordinary = [index for index, value in enumerate(phases) if value == "ORDINARY"]
    protective = terminal.schema_version in _PROTECTIVE_SEALS
    extension: dict[str, object] = {}
    if protective:
        extension = {
            "protective_authority_digest": terminal.protective_authority_digest,
            "terminal_protective_revoked_from_ns": terminal.protective_revoked_from_ns,
            "terminal_outstanding_protective_obligation_count": terminal.outstanding_protective_obligation_count,
        }
    seed = GovernedPaperExecutionEvidence(
        schema_version=_OWN_HISTORY_EVIDENCE_SCHEMA_VERSION
        if terminal.schema_version == _OWN_HISTORY_SEAL_SCHEMA_VERSION
        else _LIFECYCLE_EVIDENCE_SCHEMA_VERSION
        if terminal.schema_version == _LIFECYCLE_SEAL_SCHEMA_VERSION
        else _INCUBATION_EVIDENCE_SCHEMA_VERSION
        if terminal.schema_version == _INCUBATION_SEAL_SCHEMA_VERSION
        else _KELLY_EVIDENCE_SCHEMA_VERSION
        if terminal.schema_version == _KELLY_SEAL_SCHEMA_VERSION
        else _RISK_EVIDENCE_SCHEMA_VERSION
        if terminal.schema_version == _RISK_SEAL_SCHEMA_VERSION
        else _PROTECTIVE_LEDGER_EVIDENCE_SCHEMA_VERSION
        if terminal.schema_version == _PROTECTIVE_LEDGER_SEAL_SCHEMA_VERSION
        else _SIZING_CHAIN_EVIDENCE_SCHEMA_VERSION
        if terminal.schema_version == _SIZING_CHAIN_SEAL_SCHEMA_VERSION
        else _SYSTEM_SAFETY_EVIDENCE_SCHEMA_VERSION
        if terminal.schema_version == _SYSTEM_SAFETY_SEAL_SCHEMA_VERSION
        else _REGIME_EVIDENCE_SCHEMA_VERSION
        if terminal.schema_version == _REGIME_SEAL_SCHEMA_VERSION
        else _KILL_SWITCH_EVIDENCE_SCHEMA_VERSION
        if terminal.schema_version == _KILL_SWITCH_SEAL_SCHEMA_VERSION
        else _MARKET_DATA_EVIDENCE_SCHEMA_VERSION
        if terminal.schema_version == _MARKET_DATA_SEAL_SCHEMA_VERSION
        else _PORTFOLIO_EVIDENCE_SCHEMA_VERSION
        if terminal.schema_version == _PORTFOLIO_SEAL_SCHEMA_VERSION
        else _PROTECTIVE_EVIDENCE_SCHEMA_VERSION
        if protective
        else _EVIDENCE_SCHEMA_VERSION,
        status=status,
        ready=status is GovernedPaperExecutionStatus.READY,
        evidence_id=evidence_id,
        correlation_id=correlation_id,
        genesis_id=genesis.genesis_id,
        genesis_digest=genesis.genesis_digest,
        genesis_inputs_identity_digest=genesis.genesis_inputs_identity_digest,
        sleeve_id=genesis.sleeve_id,
        instrument=genesis.instrument,
        genesis_start_ns=genesis.genesis_start_ns,
        day_count=len(seals),
        sealed_day_count=sum(1 for item in seals if item.status is GovernedPaperDaySealStatus.SEALED),
        days=tuple(records),
        bootstrap_b0_day_count=phases.count("BOOTSTRAP_B0"),
        bootstrap_b1_day_count=phases.count("BOOTSTRAP_B1"),
        ordinary_day_count=len(ordinary),
        first_ordinary_day_index=ordinary[0] if ordinary else None,
        terminal_seal_digest=terminal.seal_digest,
        terminal_sealed_history_digest=terminal.sealed_history_digest,
        terminal_episode_count=len(terminal.episodes),
        terminal_day_close_count=len(terminal.day_closes),
        terminal_funding_event_count=len(terminal.funding_events),
        terminal_invalidated_from_ns=terminal.invalidated_from_ns,
        lineage_digest=edge_sha256_text(edge_canonical_json(lineage)),
        reason_codes=tuple(sorted(set(reasons))),
        evidence_digest="",
        **extension,  # type: ignore[arg-type]
    )
    return replace(seed, evidence_digest=edge_payload_digest(_to_payload(seed), _EVIDENCE_DIGEST_FIELD))


def governed_paper_execution_evidence_to_dict(evidence: GovernedPaperExecutionEvidence) -> dict[str, object]:
    return _to_payload(evidence)


def governed_paper_execution_evidence_digest(evidence: GovernedPaperExecutionEvidence) -> str:
    return edge_payload_digest(_to_payload(evidence), _EVIDENCE_DIGEST_FIELD)


def verify_governed_paper_execution_evidence(evidence: object, inputs: object) -> EdgeEvidenceVerification:
    """Re-prove a lineage evidence by typed identity against its rebuild from ``inputs``. Total: never raises."""

    return governed_paper_verify_rebuilt(
        evidence,
        cls=GovernedPaperExecutionEvidence,
        domain=_EVIDENCE_DOMAIN,
        to_payload=_to_payload,
        digest_field=_EVIDENCE_DIGEST_FIELD,
        rebuild=lambda: build_governed_paper_execution_evidence(inputs),  # type: ignore[arg-type]
        code="execution_evidence",
        reason=_reason,
    )


def governed_paper_cumulative_history(
    seal: GovernedPaperDaySeal,
) -> tuple[
    tuple[PaperSleeveEpisodeEvidence, ...],
    tuple[PaperSleeveDayCloseValuation, ...],
    tuple[PaperSleeveFundingEvent, ...],
]:
    """The cumulative history a SEALED seal carries (what the next cycle opens on); raises for any other seal."""

    if type(seal) is not GovernedPaperDaySeal or seal.status is not GovernedPaperDaySealStatus.SEALED:
        raise _fail("seal_not_sealed")
    return seal.episodes, seal.day_closes, seal.funding_events


__all__ = [
    "GOVERNED_PAPER_EXECUTION_NON_CLAIM_FLAGS",
    "GovernedPaperDayOwnHistoryInputs",
    "GovernedPaperDayProtectionInputs",
    "GovernedPaperDaySeal",
    "GovernedPaperDaySealInputs",
    "GovernedPaperDaySealStatus",
    "GovernedPaperExecutionDay",
    "GovernedPaperExecutionDayRecord",
    "GovernedPaperExecutionError",
    "GovernedPaperExecutionEvidence",
    "GovernedPaperExecutionInputs",
    "GovernedPaperExecutionStatus",
    "build_governed_paper_day_seal",
    "build_governed_paper_execution_evidence",
    "governed_paper_cumulative_history",
    "governed_paper_day_seal_digest",
    "governed_paper_day_seal_to_dict",
    "governed_paper_execution_evidence_digest",
    "governed_paper_execution_evidence_to_dict",
    "verify_governed_paper_day_seal",
    "verify_governed_paper_outcome",
    "verify_governed_paper_execution_evidence",
]
