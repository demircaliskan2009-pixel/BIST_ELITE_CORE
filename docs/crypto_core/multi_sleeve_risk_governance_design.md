# Multi-Sleeve Risk Governance (RG) — Design Contract (Fable-authored, 2026-07-08)

Status: RG-2..RG-8 IMPLEMENTED; RG-7 is v2 (`paper-portfolio-allocation-decision.v2`), consuming only EF-7 v2
admissions and enforcing their admission cap fraction. Purpose: portfolio-level paper risk envelope + allocator
governance over
isolated sleeves. Extends (never replaces) the merged intra-sleeve layer
`paper_sleeve_risk_budget_decision.py` ("reservation never execution permission",
`total_reserved <= total_budget`). The existing `audit/portfolio_governor_*` readiness surfaces
stay OUT of scope. Everything is paper-only; allocation is evidence output, never an order.

## 1. Artifact sequence (RG-2..RG-8)

1. **RG-2 `paper_portfolio_risk_envelope.py`**: the portfolio constitution — total paper budget,
   per-sleeve caps, per-market caps, max sleeve count, correlation cap structure, drawdown ladder
   structure. Policy-only; numeric values GOVERNANCE_REQUIRED; digest is the anchor every later
   artifact re-pins.
2. **RG-3 `paper_sleeve_performance_evidence.py`**: per-sleeve deterministic performance snapshot
   (consumes merged return-series/Sharpe substrate per sleeve; day-index aligned).
3. **RG-4 `paper_sleeve_drawdown_evidence.py`**: per-sleeve + portfolio rolling peak-distance
   (exact `Fraction`, no rounding), re-pinning the envelope's ladder and portfolio-stop structure
   as provenance only. Prerequisite: the governed `paper_portfolio_performance_path_policy.py`,
   which carries one synthetic, dimensionless performance weight per envelope-declared sleeve
   (strictly positive, exact sum 1, GOVERNANCE_REQUIRED). These weights are never allocation,
   capital, risk-budget, cap or `paper_performance_reference_notional` semantics. Rules:
   - portfolio index `P_t = sum_i(w_i * I_i,t)` over the sleeves' exact normalized indices, with
     fixed initial weights and no rebalance within the evidence window
     (`NO_REBALANCE_WITHIN_EVIDENCE_WINDOW_V1`), so `P_0 = 1`;
   - every covered sleeve supplies re-proven RG-3 evidence on the exact same ordered UTC-day
     grid; a missing or uncomputable sleeve makes the portfolio NOT_COMPUTABLE, and nothing is
     dropped, interpolated or carried forward;
   - the start index 1 is the first running-peak observation, then
     `M_t = max(M_(t-1), X_t)` and peak distance `(M_t - X_t) / M_t`;
   - RG-4 outputs both the current (end-of-window) and the maximum peak distance of every
     sleeve and of the portfolio, and decides nothing.
4. **RG-5 `paper_sleeve_correlation_evidence.py`**: pairwise sleeve return correlations over
   aligned UTC-day indices, measurement evidence only (`RG5_PEARSON_CORRELATION_METHODOLOGY_V1`).
   FAIL-CLOSED RULE: insufficient overlap or missing data → correlation is treated as WORST-CASE
   1.0 for budget math (never 0, never skipped). Rules:
   - the complete canonical pair matrix: every unordered pair of envelope-declared sleeves exactly
     once as `(min, max)`, lexicographically sorted; a one-sleeve envelope has none;
   - exact UTC-day alignment: RG-3 daily return `i` is the UTC day starting at `window_start_ns`
     plus `i` days, so pairs align by day identity, never by position, interpolation,
     carry-forward or backfill;
   - the governed trailing lookback `[evaluation_end - lookback_window_days, evaluation_end)` and
     the governed `min_overlap_days`, both only from the re-pinned RG-2 envelope, with an injected
     UTC-day-aligned evaluation end; a sleeve counts only when its evidence window ends exactly at
     the evaluation end, so no later observation, and no readiness that depends on one, takes part;
   - Pearson product-moment `rho = Sxy / sqrt(Sxx * Syy)` over exact `Fraction` moments, so the
     sample-versus-population denominator cancels; zero variance in either aligned vector makes
     the pair unknown;
   - public values follow `decimal_quantized_scale_18_round_half_even_internal_precision_80.v1`:
     exactly 18 fractional digits, ROUND_HALF_EVEN, signed zero normalized; an explicit precision-80
     context only proposes a candidate for the irrational value, and exact rational comparisons
     against the half-unit boundaries decide the published digit, so it is correctly rounded for
     every accepted input;
   - an unknown pair's effective correlation is exactly `1.000000000000000000`; READY means the
     complete conservative matrix, never that every pair was observed.
   RG-5 decides no cap breach, diversification credit or allocation: RG-7 applies worst-case
   correlation. Regime-stratified correlation is a pending field until the RF chain merges.
5. **RG-6 `paper_sleeve_promotion_demotion_decision.py`**: ladder transitions
   (PROBATION → STANDARD → EXPANDED, and demotions) of one sleeve from re-proven RG-3/4/5
   evidence against the re-pinned envelope thresholds
   (`RG6_LADDER_STATE_LINEAGE_AND_DRAWDOWN_CONSUMPTION_POLICY_V1`). Rules:
   - genesis is a governed ladder seed whose tier is always PROBATION, entered at an explicit
     UTC-day-aligned coordinate; only an exact HUMAN_GOVERNANCE approval of the seed policy and
     the RG-6 rule set lets it advance;
   - a later decision takes its current tier and tier entry only from its prior RG-6 decision of
     the same sleeve, envelope and seed, rebuilt from that prior's exact inputs, at a strictly later
     evaluation end; only a READY prior carries state, and any other prior propagates its status;
   - the lineage is re-proven without recursion
     (`RG6_ROOT_CAUSE_ESCAPE_ITERATIVE_LINEAGE_PORTABLE_VALIDATION_V1`): the nested priors are
     walked back to the seed iteratively, the seed is re-proven, and each ancestor is rebuilt once,
     oldest first, on the same assembly path as the current decision, so supported history of any
     length verifies; there is no depth cap, checkpoint or trusted prefix;
   - no registry, head or latest lookup exists: `current_ladder_head_proven` is structurally
     False, and a decision is history, never the current ladder state;
   - tenure is the exact number of UTC days from the current tier entry to the evaluation end;
     performance is the RG-3 `paper_sharpe_annualized`. RG-6 owns how ladder thresholds consume
     RG-4 sleeve drawdown evidence: the target sleeve's RG-4 `max_peak_distance` for promotion
     and demotion alike (`MAX_PEAK_DISTANCE`), never the current peak distance and never
     portfolio drawdown; RG-3 and RG-4 end exactly at the evaluation end;
   - RG-5 at the same evaluation end is re-proven provenance only: its cap is never evaluated and
     no worst-case pair moves a sleeve;
   - promotion needs tenure `>= min_probation_days`, Sharpe `>=` its floor and maximum drawdown
     `<=` its ceiling; demotion needs Sharpe `<` its floor or maximum drawdown `>` its ceiling.
     STANDARD evaluates demotion first and evaluates promotion only when no demotion breach
     applies; a ladder that contradicts the RG-2 consistency invariant fails closed;
   - at most one adjacent transition per record: HOLD keeps the tier and its entry, while PROMOTE
     or DEMOTE moves one tier and enters it at the evaluation end;
   - single-stratum-concentrated returns (via RF conditioned performance) remain a demotion
     reason that stays pending and unevaluated until the RF chain merges.
   RG-6 decides no allocation, cap breach, diversification credit, kill or quarantine, portfolio
   stop or execution, and chooses no production number: every threshold is GOVERNANCE_REQUIRED.
6. **RG-7 `paper_portfolio_allocation_decision.py`**: the allocator — inputs: envelope + per-sleeve
   evidence + EF-7 admissions + kill states. ORDER OF OPERATIONS IS THE P1 INVARIANT:
   (a) kill/quarantine override FIRST (killed sleeve → allocation 0 BEFORE any arithmetic);
   (b) worst-case correlation applied to combined exposure; (c) envelope check — ANY breach →
   `ALLOCATION_REJECTED` for the whole proposal (NO silent scaling, no partial fits);
   (d) only then per-sleeve arithmetic. Output is digest-bound allocation EVIDENCE. Rules, under the
   controller structural authority `RG7_ALLOCATION_AUTHORITY_AND_MATH_POLICY_V1`:
   - current lifecycle authority (`RG7_HUMAN_GOVERNANCE_PAPER_CURRENT_HEAD_ATTESTATION_V1`): EF-8 stays
     historical only and is not changed. A `PaperLifecycleHeadAuthority` is the bounded paper-only claim
     that, at one exact evaluation end, HUMAN_GOVERNANCE attests one re-proven, advancing EF-8 receipt as
     the current lifecycle head of one allocation subject. The approval supplies the "no later successor"
     fact, which is never inferred from the lifecycle sequence, an effective time, the newest object, a
     state, a digest or caller ordering; `TEST_ONLY_SYNTHETIC` never establishes it, and no global or live
     currentness is claimed;
   - exactly one allocation subject per envelope-declared sleeve
     (`RG7_ONE_ALLOCATION_SUBJECT_PER_SLEEVE_V1`): one re-proven EF-7 PASS admission that opened the
     governed head's current cycle, one lifecycle-head authority and one intra-sleeve risk-budget source;
     no duplicate, missing or extra sleeve;
   - a sleeve's pre-kill proposal is exactly its re-proven intra-sleeve `total_reserved_budget`: no
     performance, Sharpe, Kelly, volatility, risk-parity or tier sizing. RG-6 has no numeric effect,
     because RG-2 defines no tier-to-budget multiplier;
   - (a) a DISABLED or QUARANTINE governed head zeroes the sleeve and every record, and no numeric field
     of it enters the total, a sleeve or market sum, the positive-sleeve count or a correlation pair; an
     unproven head is never ACTIVE and leaves the decision NEEDS_GOVERNANCE_APPROVAL with no exposure
     evaluated;
   - (b) `RG7_CORRELATION_ACTIVE_PAIR_CAP_RULE_V1`: a pair is exposed only when both of its sleeves carry a
     positive post-kill budget, and its RG-5 effective correlation (exactly 1 for WORST_CASE_UNKNOWN) must
     not exceed the envelope's pairwise cap. No covariance, square-root portfolio risk,
     correlation-weighted scaling, diversification credit, averaging or matrix inversion;
   - (c) every positive post-kill record's instrument must equal an envelope market inside the EF-7 pinned
     universe, a market's exposure is the exact sum across sleeves, and the total, sleeve, market,
     positive-sleeve-count and exposed-pair caps are inclusive. A rejected proposal allocates zero
     everywhere and keeps its requests and exact breach reasons as evidence;
   - admission cap (`ADMISSION_CAP_FRACTION_V1`): the authenticated EF-7 v2 `admission_cap_fraction` (the
     stricter of the PBO band cap and the LIMITED_S1_PAPER_V1 regime cap, at most 1/4 while the regime-conditional
     PBO is UNPROVEN) times the sleeve's RG-2 `max_paper_risk_budget` is one more inclusive exact cap; a breach is
     `admission_cap_exceeded:<sleeve>` and rejects the whole proposal like any other breach, never scaled. RG-2
     keeps owning its base caps; an EF-7 v1 admission never verifies;
   - (d) READY sets every final allocation to its exact post-kill reservation. READY is accepted paper
     allocation evidence, never capital allocated, an order or execution permitted, or live, shadow or
     operational readiness.
7. **RG-8 `paper_portfolio_governance_decision.py`**: the terminal governance record — binds
   envelope + all evidence + allocation into one decision; portfolio-stop conditions evaluated
   from envelope rules only (advisory regime-drift warnings never trigger stops by themselves).
   RG-8 owns how portfolio-stop levels consume RG-4 portfolio drawdown evidence. Rules, under the
   controller structural authority `RG8_TERMINAL_GOVERNANCE_AND_PORTFOLIO_STOP_POLICY_V1`:
   - inputs: the RG-2 envelope, the RG-4 drawdown evidence, exactly one RG-6 decision per
     envelope-declared sleeve and the RG-7 allocation decision, each rebuilt from its exact inputs
     and canonically equal. They form one evaluation world:
     - one envelope digest throughout;
     - RG-4 ending at one UTC-day evaluation end, with every RG-6 and RG-7 evaluated there;
     - every RG-6 bound to the supplied RG-4, to the RG-5 that RG-7 re-proved and to its sleeve's
       RG-3 digest.
     Any contradiction fails closed;
   - RG-6 is bound as historical provenance only. Its status gates terminal completeness, its
     tier and transition never reach the stop or the allocation, and `current_ladder_head_proven`
     stays False;
   - portfolio stop (`RG8_PORTFOLIO_STOP_MAX_PEAK_DISTANCE_V1`):
     - only the RG-4 portfolio `max_peak_distance` is consumed, because a governed maximum allowed
       portfolio drawdown limits the largest drawdown the evidence window ever reached. The
       current peak distance is evidence only;
     - a level is breached iff the maximum is strictly greater than its threshold; equality does
       not breach. Every breached level and the highest one are recorded;
     - the stop is evaluated only with a governed envelope and a READY RG-4 portfolio measurement,
       never from a fabricated zero;
     - no correlation, tier, allocation amount, Sharpe, lifecycle state or regime marker creates
       or suppresses it;
   - terminal status, first match wins:
     1. NEEDS_GOVERNANCE_APPROVAL without stop authority;
     2. NOT_COMPUTABLE without a portfolio measurement;
     3. PORTFOLIO_STOP_TRIGGERED for a valid stop, whatever RG-6 or RG-7 say;
     4. NEEDS_GOVERNANCE_APPROVAL, NOT_COMPUTABLE and ALLOCATION_REJECTED from RG-6 and RG-7, in
        that order;
     5. READY only with every RG-6 and RG-7 READY;
   - READY carries every RG-7 final allocation exactly (`paper_allocation_governance_accepted`).
     Every other status governs zero for every sleeve while keeping the RG-7 proposal as evidence.
     There is no sizing, scaling or partial fit. This is paper governance only: never capital, an
     order, execution or readiness.

## 2. Cross-cutting invariants

- Sleeve isolation is preserved: RG reads sleeve evidence, never reaches into sleeve internals.
- Unknown = worst case, everywhere (correlation 1.0, missing evidence → REJECTED, stale digest →
  REJECTED). A sleeve that cannot prove its state gets NOTHING allocated.
- No silent scaling: an allocator that quietly shrinks requests hides envelope pressure; breach
  must be loud (`ALLOCATION_REJECTED` + exact breach reasons).
- Non-overclaim: allocation evidence is paper governance output — never an order, never capital,
  never readiness. All execution/live/capital flags structurally False.

## 3. GOVERNANCE_REQUIRED

Total budget; per-sleeve/per-market caps; correlation cap; ladder thresholds (promotion/demotion
levels, probation windows); portfolio-stop levels; portfolio performance weights
(`paper_portfolio_performance_path_policy.py`). See `governance_decision_framework.md`.

## 4. Test-matrix skeleton

Happy allocation; kill-override-before-arithmetic proof (killed sleeve with huge "performance"
gets 0 and arithmetic never sees it); worst-case-correlation on missing overlap; envelope breach
→ whole-proposal rejection (no partial fit); ladder transition matrix; digest tamper per input;
pending-RF fields correctness; structural-False AST.

## 5. Dependencies

RG-2 can merge early (structure + rejection of unapproved values). RG-3 needs only merged
substrate; RG-4 needs merged RG-3 plus the governed `paper_portfolio_performance_path_policy.py`.
RG-5 full value arrives with RF labels (pending pattern until then). RG-6/7/8 need
governance numbers. EF-7 admissions are allocator inputs — EF chain should land first.

## 6. Stop conditions

Any temptation to scale silently; any allocation to an unproven/killed sleeve; any envelope number
invented by a model; any coupling into `audit/portfolio_governor_*` readiness surfaces.

## 7. Governed admitted-variant paper execution (`GOVERNED_PAPER_TYPED_PROVENANCE_V2`)

One authenticated EF-7 v2 admitted variant runs as a governed, paper-only, synthetic-construction paper period. RG-2..RG-8
are consumed unchanged; nothing here sizes, scales, allocates capital, routes an order or proves venue truth.

**Trust rule** (`DERIVE_NOT_ACCEPT + CANONICAL_TYPED_IDENTITY + RECOMPUTED_DIGEST + PUBLIC_VERIFIER_REPROOF`):

- every consumed upstream artifact is re-proven by its own public verifier; its self-digest is recomputed and must equal
  its upstream anchor; only its strict canonical reconstruction flows downstream;
- an authority an authenticated upstream already binds is derived from that binding, never accepted again. The
  risk-budget policy is NOT a genesis input: it is rebuilt from the EF-7 `risk_budget_policy_binding` (exact snapshot
  shape, public builder, canonical JSON equal to the bound snapshot, recomputed digest equal to the snapshot, the
  binding anchor and the EF-7 digest). Each cycle's reservation chain (ticks → journal → sleeve state → risk-budget
  decision → promotion candidate → readiness → allocator draft) is derived by the public builders;
- `governed_paper_typed_identity.py` (`TCI_V1`) is the contract-local typed identity: an image records the exact type
  of every node (`None`, exact `bool`, exact `int`, exact `str`, `tuple` vs `list`, exact-str-key `dict`, approved Enum
  by class identity, approved dataclass by class identity, references re-proven to their recomputed digest) and refuses
  everything else (float, `Fraction`, `Decimal`, bytes, sets, primitive subclasses, foreign or spoofed classes).
  Python equality is never a trust decision, so `False`/`0`, `True`/`1` and str-Enum/str substitutions never verify,
  even resealed. The wire serialization of every artifact is unchanged;
- every owned artifact (governed outcome, genesis, cycle, day seal, lineage evidence) is verified by
  `governed_paper_verify_rebuilt`: exact type, typed image, carried self-digest recomputation, typed identity field by
  field against its single assembly path. Total: it never raises.

**Artifacts.**

1. *Engine* (`historical_execution_economics.py`, `GOVERNED_PAPER_ADMISSION_HOOKS_V1`). Two refuse-only hooks are
   identities in every historical run (the accepted-main result digests are pinned byte-identical).
   `simulate_historical_execution_governed_paper` re-runs an authenticated READY + PASS result under a neutral
   `HistoricalExecutionAdmissionSchedule` (ordered disjoint windows with long/short post-fill ceilings and a
   reservation price, plus one invalidation instant). Decision time refuses: no window, invalidated, a zero-ceiling
   side (exits included), a same-side addition, a ceiling breach. Fill time refuses: no window, invalidated,
   non-contiguous windows from the deciding window to the fill window, `filled x price > requested x L_deciding`. A
   refusal is `REJECTED` with no fee, transition or state change. The last intent left unfilled only by the evaluation
   end is PENDING.
2. *Genesis* (`GovernedPaperGenesis`, one per sleeve, single-sleeve). It binds the EF-7 v2 admission (READY, PASS,
   admitted) and its EF-8 INITIAL_ACTIVATION, the executable binding, one admitted variant and its exact canonical
   assignment, the parameter approval, the EF-6 economics policy (its recomputed digest must equal the EF-6
   `economics_policy_digest`) and approval, the RG-2 envelope, the equity-basis policy (reference notional ==
   `initial_equity`), the RG-6 seed, the RG-4 path policy, G (a UTC day at or after the activation), H (>= 30 UTC
   days) and the band beta. Only the supported EF-7 capacity measure (`max_open_position_notional` /
   `quote_currency_notional` / `per_instrument_open_position`) is consumed; any other measure for the instrument blocks.
   `genesis_inputs_identity_digest` is the typed identity of the whole input record. AUTHORIZED needs an exact
   HUMAN_GOVERNANCE approval of the genesis policy.
3. *Cycle* (`GovernedPaperCycleAuthority`, UTC day k, window `[E_k, E_k+1)`): opened on `E_k`-visible facts only —
   the typed digest of the history sealed before `E_k`, `m(E_k)` by the engine's own visible-mark rule, RG-7 (and RG-4
   from day 1) at `E_k` on the genesis envelope and, once episodes exist, RG-8. `L_k = m(E_k) x (1 + beta)` on the price
   grid; one MARKETABLE_LIMIT reservation tick per direction (BUY u, SELL u at `L_k`); `u x L_k <=` the capacity value.
   **B2:** a direction is authorized only by its own record (ELIGIBLE, requested == reserved == `u x L_k`) and its own
   RG-7 record (ELIGIBLE, `final_allocated_budget == u x L_k`) on a READY allocation with an attested ACTIVE head and
   no kill override; otherwise its ceiling is zero. There is no aggregate-to-symmetric shortcut. Phases:
   - `BOOTSTRAP_B0`: no sealed episode; RG-8 cannot be built; RG-4 (absent on day 0, whose window is empty)
     NOT_COMPUTABLE for exactly the missing sleeve;
   - `BOOTSTRAP_B1`: episodes exist; RG-8, RG-4, RG-6 (seeded from the genesis seed) and RG-3 NOT_COMPUTABLE with
     exactly the pinned reason sets of the bootstrap sleeve's insufficient sample; the bootstrap stop (max peak
     distance of the RG-3 index path strictly above any RG-2 stop level) not triggered;
   - `ORDINARY`: RG-3 and RG-8 READY and the RG-8 terminal allocation equal to RG-7's.
   Bootstrap phases need `E_k < G + H` and no other sleeve with a post-kill reservation. A stop, a rejected
   allocation, a governance gap or a kill is never excepted. AUTHORIZED needs an exact HUMAN_GOVERNANCE cycle approval.
4. *Day seal* (`GovernedPaperDaySeal`, sealed at `E_k+1`): the decision run over `[G, E_k+1)` and its economics are
   built from the archive and the genesis's canonical authorities and re-run under the schedule of every AUTHORIZED
   cycle. Rules:
   - **X1:** the archive holds only records known at `E_k+1`, is READY, and reproduces `m(E_k)`; the engine content
     before `E_k` must equal the previous seal's prefix (the previous pending intent excluded from both);
   - **X3:** the closing head attestation at `E_k+1` must be HUMAN-attested; it validates or invalidates, never
     authorizes. A changed head needs the re-proven successor receipts effective inside `(E_k, E_k+1]`; a successor in
     an already sealed day is a contradiction;
   - **X2:** the earliest successor instant invalidates every later decision and fill inside the economics, and an
     invalidation is never undone;
   - **B3:** a pending intent keeps its deciding day and cycle digest; the next seal must be given exactly that cycle,
     re-proven; its fill uses that cycle's derived reservation, and every window from deciding to fill must exist;
   - **X4:** each executed fill is projected through the accepted generic chain (capacity gate, request, bridge,
     admission, intent, pass-through fill, position, PnL, run, realized event, end-to-end episode); price, units, fee,
     position and realized PnL must equal the engine exactly (seal v15 compares realized PnL as the exact product, see
     section 7 of the [S1 protective construction record](s1_unified_protective_construction_v1.md)); a fill on a side
     its deciding cycle did not authorize blocks the day;
   - **B4:** a settlement whose rendered amount is not exactly `-q x m x r` over the engine's own factors blocks the
     day; the sealed funding events must sum exactly to the engine's cumulative funding at the day boundary.
   A blocked seal carries no history and ends the lineage.
5. *Lineage evidence* (`GovernedPaperExecutionEvidence`): every cycle and seal is re-proven by typed identity against
   its rebuild and bound pairwise (prior seal digest, sealed history, closing attestation, archive growth with no
   backfill before the day, pending lineage, invalidation). A seal alone is a local derivation; only the evidence proves
   a lineage.

**Synthetic worlds** (`tests/crypto_core/validation/test_governed_admitted_variant_paper_execution.py`): world G (32
days: B0 x4, B1 x26, ORDINARY x2, 10 episodes, terminal RG-3 READY over 32 returns), budget-50 (BUY only), a long mirror,
a 3-day-delay EF-6..EF-7 chain (decided k, pending k+1, filled k+2), kills at four offsets, an inexact-funding archive,
a sign flip, a bootstrap stop and a rejected cap.

**Blocked for real paper use** until C1-C9 and D1 (see `governance_decision_framework.md` §6a) exist. No synthetic
artifact proves venue, capital or machine-time authority.
