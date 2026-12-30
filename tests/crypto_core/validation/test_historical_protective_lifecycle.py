"""The exact arithmetic of the S1 protective lifecycle (S1_UNIFIED_PROTECTIVE_CONSTRUCTION_V1): the stop, the position
schedule, the participation allowances, the splitting gate, one request and one impact.

Every number is written out from ``docs/crypto_core/s1_unified_protective_doctrine_adoption_v2.md`` (sections 3 to 7 and the
worked cases of section 13) and never computed by the module under test. T/R/E-nn and WC-nn name its requirements and cases.
"""

from __future__ import annotations

import ast
import functools
from fractions import Fraction
from pathlib import Path

import pytest

from crypto_core.validation import historical_protective_lifecycle as module
from crypto_core.validation.historical_ohlc_bar_archive import HistoricalOhlcPriceSemantics
from crypto_core.validation.historical_position_management_policy import (
    HISTORICAL_PROTECTIVE_NONURGENT_KINDS,
    TIGHTENING_DEC9_READING_V1,
    HistoricalProtectiveObligationKind,
    build_historical_position_management_policy,
    build_historical_position_management_policy_v2,
    build_historical_position_management_policy_v3,
)
from crypto_core.validation.historical_protective_lifecycle import (
    HistoricalProtectiveLifecycleError,
    HistoricalProtectiveReference,
    HistoricalProtectiveScheduleState,
    historical_protective_impact,
    historical_protective_numbers,
    historical_protective_opening_stop,
    historical_protective_request,
    historical_protective_stop_levels,
)

try:
    import test_historical_pit_dataset as pit
except ImportError:  # imported outside a pytest session
    from tests.crypto_core.validation import test_historical_pit_dataset as pit

F = Fraction
KIND = HistoricalProtectiveObligationKind
KS4, SS4, KS3, SS3 = KIND.KS4_FLATTEN, KIND.SS4_FLATTEN, KIND.KS3_CLOSE, KIND.SS3_CLOSE
KS2, SS2 = KIND.KS2_REDUCE, KIND.SS2_REDUCE
SECOND = 10**9
MINUTE, HOUR = 60 * SECOND, 3600 * SECOND
UNIT = F(1, 10**18)
FULL_RATE, HALF_RATE = F(1, 50), F(1, 100)


def policy_arguments() -> dict[str, object]:
    return {
        "policy_id": "pm-policy-arithmetic",
        "policy_version": "synthetic-1",
        "instrument": "BTCUSDT",
        "atr_bar_price_semantics": HistoricalOhlcPriceSemantics.MARK_PRICE,
        "atr_max_bar_age_ns": 8 * HOUR,
    }


@functools.cache
def numbers():  # noqa: ANN201
    return historical_protective_numbers(build_historical_position_management_policy_v3(**policy_arguments()))


def test_only_policy_v3_has_the_unified_numbers_and_they_are_the_adopted_ones() -> None:
    # VV-1
    found = numbers()
    assert (
        found.atr_multiple,
        found.initial_stop_fraction,
        found.tightening_period_ns,
        found.tightening_factor,
        found.tightening_milestones,
    ) == (F(3, 2), F(15, 1000), 8 * HOUR, F(4, 5), 2)
    assert (
        found.kill_switch_width_level,
        found.kill_switch_width_factor,
        found.system_state_1_width_factor,
        found.system_state_2_width_factor,
    ) == (1, F(3, 4), F(17, 20), F(1, 2))
    assert (
        found.reduction_fraction,
        found.system_state_2_reduction_period_ns,
        found.kill_switch_3_deadline_ns,
        found.system_state_3_deadline_ns,
    ) == (F(1, 2), 1800 * SECOND, 30 * MINUTE, 15 * MINUTE)
    assert (
        found.participation_rate,
        found.participation_rate_crisis_or_unknown,
        found.market_volume_parent_ratio,
        found.splitting_parent_ratio,
        found.splitting_construction_proven,
    ) == (F(1, 50), F(1, 100), F(1, 20), F(1, 100), False)
    assert (found.impact_pause_ratio, found.impact_pause_ns, found.unusable_book_retry_ns) == (
        F(1, 100),
        300 * SECOND,
        30 * SECOND,
    )
    v1 = build_historical_position_management_policy(
        **policy_arguments(), stop_tightening_method_id=TIGHTENING_DEC9_READING_V1
    )
    v2 = build_historical_position_management_policy_v2(
        **policy_arguments(), stop_tightening_method_id=TIGHTENING_DEC9_READING_V1
    )
    assert historical_protective_numbers(v1) is None
    assert historical_protective_numbers(v2) is None


# --- the stop ---------------------------------------------------------------------------------------------------------------


def levels(
    sign: int, elapsed: int, favourable: object, previous: object, *, ks: int = 0, ss: int = 0, **changes: object
):  # noqa: ANN201
    values: dict[str, object] = {"basis": F(100), "atr": F(4, 5)}
    values.update(changes)
    return historical_protective_stop_levels(
        numbers(),
        sign=sign,
        elapsed_ns=elapsed,
        favourable=F(favourable),  # type: ignore[arg-type]
        previous=F(previous),  # type: ignore[arg-type]
        kill_switch_level=ks,
        system_state_level=ss,
        **values,  # type: ignore[arg-type]
    )


@pytest.mark.parametrize("sign", [1, -1])
def test_the_worked_stop_vector_holds_exactly_and_the_short_side_mirrors_it(sign: int) -> None:
    # 13.1; T-01, T-02, T-04, T-06, T-07, T-10
    def at(distance: str) -> Fraction:
        return 100 + sign * F(distance)  # a distance on the favourable side of the opening price

    opening = historical_protective_opening_stop(numbers(), sign=sign, basis=F(100), atr=F(4, 5))
    assert opening == at("-1.2")
    rows = (  # elapsed, favourable reference, KS, SS -> width, milestone, stop
        (0, "0", 0, 0, "1.2", 0, "-1.2"),
        (HOUR, "1", 0, 0, "1.2", 0, "-0.2"),
        (8 * HOUR, "1", 0, 0, "0.96", 1, "0.04"),
        (9 * HOUR, "1", 1, 0, "0.9", 1, "0.1"),
        (10 * HOUR, "1", 0, 0, "0.96", 1, "0.1"),  # KS-1 no longer proven: the width relaxes, the stop does not
        (16 * HOUR, "1", 0, 0, "0.768", 2, "0.232"),
        (17 * HOUR, "1", 0, 2, "0.6", 2, "0.4"),
    )
    stop = opening
    for elapsed, favourable, ks, ss, width, milestone, expected in rows:
        found = levels(sign, elapsed, at(favourable), stop, ks=ks, ss=ss)
        assert (found.width, found.milestone, found.effective_stop) == (F(width), milestone, at(expected)), elapsed
        assert found.initial_stop == at("-1.5")
        assert found.atr_stop == 100 - sign * F(6, 5) * F(4, 5) ** milestone
        assert found.trailing_stop == at(favourable) - sign * F(width)
        stop = found.effective_stop


def test_milestones_change_at_the_exact_nanosecond_and_stop_at_two() -> None:
    # WC-01, T-02
    expected = ((8 * HOUR - 1, 0), (8 * HOUR, 1), (8 * HOUR + 1, 1), (16 * HOUR - 1, 1), (16 * HOUR, 2))
    for elapsed, milestone in (*expected, (16 * HOUR + 1, 2), (24 * HOUR, 2), (400 * HOUR, 2)):
        assert levels(1, elapsed, 100, 0).milestone == milestone, elapsed


def test_factors_act_on_the_normal_width_alone_and_the_tightest_wins() -> None:
    # WC-03, T-06, T-07, T-08
    normal = F(6, 5)
    for ks, ss, factor in (
        (0, 0, F(1)),
        (1, 0, F(3, 4)),
        (4, 0, F(3, 4)),
        (0, 1, F(17, 20)),
        (0, 2, F(1, 2)),
        (0, 3, F(1, 2)),
        (0, 4, F(1, 2)),
        (1, 1, F(3, 4)),  # never the product 51/80
        (1, 2, F(1, 2)),
    ):
        assert levels(1, 0, 100, 0, ks=ks, ss=ss).width == factor * normal, (ks, ss)
    # after the first milestone 4/5 beats 17/20, and after the second 16/25 beats 3/4: a decayed width is never multiplied
    assert levels(1, 8 * HOUR, 100, 0, ss=1).width == F(4, 5) * normal
    assert levels(1, 16 * HOUR, 100, 0, ks=1).width == F(16, 25) * normal


def test_a_wide_atr_leaves_the_initial_stop_in_force_until_decay_reaches_it() -> None:
    # 13.1; T-01
    wide = {"atr": F(75, 32)}  # d_A = 225/64: its second milestone is exactly 9/4, above d_I = 3/2
    for elapsed in (0, 8 * HOUR, 16 * HOUR):
        found = levels(1, elapsed, 100, 0, **wide)
        assert (found.width, found.initial_stop, found.effective_stop) == (F(3, 2), F(197, 2), F(197, 2))
    # d_A = 2: 8/5 at the first milestone still exceeds 3/2, 32/25 at the second does not
    assert [levels(1, k * 8 * HOUR, 100, 0, atr=F(4, 3)).width for k in range(3)] == [F(3, 2), F(3, 2), F(32, 25)]


def test_the_stop_never_loosens_whatever_the_previous_one_was() -> None:
    # T-05, T-10
    for sign in (1, -1):
        tight = F(100) + sign * F(1, 3)
        assert levels(sign, 0, 100, tight).effective_stop == tight
        assert levels(sign, 0, 100 + sign * 5, tight).effective_stop == 100 + sign * F(19, 5)


def test_stop_inputs_outside_the_domain_are_refused() -> None:
    for arguments in ((0, 0, 100, 0), (1, -1, 100, 0)):
        with pytest.raises(HistoricalProtectiveLifecycleError):
            levels(*arguments)


# --- targets ------------------------------------------------------------------------------------------------------------------


def opened(  # noqa: ANN201
    kind: HistoricalProtectiveObligationKind, quantity: object, *, at: int = 0, adv: object = 4800
):
    size = F(quantity)  # type: ignore[arg-type]
    state = HistoricalProtectiveScheduleState(numbers(), anchor_ns=at, quantity=size, reference=(size,))
    state.add(kind, time_ns=at, adv=None if adv is None else F(adv))  # type: ignore[arg-type]
    return state


def joined(
    state: HistoricalProtectiveScheduleState, kind: HistoricalProtectiveObligationKind, at: int, adv: object = 4800
):  # noqa: ANN201
    state.add(kind, time_ns=at, adv=None if adv is None else F(adv))  # type: ignore[arg-type]
    return state


def test_the_worked_target_vector_holds_exactly() -> None:
    # 13.2; R-02, R-09, R-10
    state = opened(SS2, 10)
    state.record_fill(F(2), child=True)
    joined(state, KS3, 12 * MINUTE)
    assert (state.closed_at_full, state.quantity_at_full, state.full_ns) == (2, 8, 12 * MINUTE)
    assert (state.reduction_target(12 * MINUTE), state.closure_target(12 * MINUTE)) == (2, 2)
    assert state.demand(12 * MINUTE) == 0
    joined(state, SS3, 20 * MINUTE)
    assert state.full_deadline() == 35 * MINUTE  # the earlier of 42 and 35: never the reduction's 30
    rows = (
        (20, F(10, 3), F(110, 23), F(64, 23)),
        (27, F(9, 2), F(166, 23), F(120, 23)),
        (35, F(5), F(10), F(8)),
        (36, F(5), F(10), F(8)),
    )
    for minute, reduction, closure, demand in rows:
        at = minute * MINUTE
        assert (state.reduction_target(at), state.closure_target(at), state.demand(at)) == (reduction, closure, demand)
    assert [state.deadline(kind) for kind in (SS2, KS3, SS3, KS2)] == [30 * MINUTE, 42 * MINUTE, 35 * MINUTE, None]
    assert state.serving() is KS3


def test_reductions_take_the_larger_target_and_never_their_sum() -> None:
    # WC-07, R-01, R-02, R-08, R-18
    ks2 = opened(KS2, 10)
    assert [ks2.demand(at) for at in (0, 1, 10 * HOUR)] == [5, 5, 5]  # the whole half at once, with no deadline
    ss2 = opened(SS2, 10)
    assert [ss2.demand(minute * MINUTE) for minute in (0, 3, 15, 30, 31)] == [0, F(1, 2), F(5, 2), 5, 5]
    assert ss2.demand(1) == F(5, 1800 * SECOND)
    both = joined(opened(KS2, 10), SS2, 5 * MINUTE)
    assert [both.demand(minute * MINUTE) for minute in (5, 20, 35, 60)] == [5, 5, 5, 5]
    both.record_fill(F(5), child=True)
    assert both.demand(60 * MINUTE) == 0 and both.remaining == 5  # satisfied, not discharged


def test_full_closure_first_is_the_linear_path_on_the_anchor() -> None:
    # R-11, FC-3 to FC-5
    ks3 = opened(KS3, 12)
    assert (ks3.closed_at_full, ks3.quantity_at_full, len(ks3.references)) == (0, 12, 1)
    assert [ks3.closure_target(minute * MINUTE) for minute in (0, 10, 30, 31)] == [0, 4, 12, 12]
    joined(ks3, SS3, 5 * MINUTE)  # due at minute 20 now: one full closure, the earliest deadline, the same reference
    assert len(ks3.references) == 1 and ks3.closure_target(10 * MINUTE) == 6
    late = joined(opened(KS3, 12), SS3, 29 * MINUTE)
    assert late.full_deadline() == 30 * MINUTE  # a later deadline never extends


def test_the_integrity_class_demands_the_whole_remainder() -> None:
    # R-22
    for kind in (KS4, SS4):
        state = joined(opened(SS2, 10), kind, MINUTE)
        state.record_fill(F(3), child=True)
        assert (state.demand(MINUTE), state.deadline(kind), state.serving()) == (7, MINUTE, kind)


def test_the_strongest_obligation_is_served_first() -> None:
    # R-22, CO-4
    state = opened(SS2, 10)
    for step, kind in enumerate((KS2, SS3, KS3, SS4, KS4), start=1):
        joined(state, kind, step)
        assert state.serving() is kind
    with pytest.raises(HistoricalProtectiveLifecycleError):
        state.add(KS3, time_ns=9, adv=None)  # one obligation per kind


# --- participation and the splitting gate ------------------------------------------------------------------------------------


def allowed(state: HistoricalProtectiveScheduleState, at: int, rate: Fraction = FULL_RATE) -> object:
    return state.allowances(at, rate=rate)


def test_the_worked_allowances_after_a_reduction_hold_exactly() -> None:
    # 13.3; WC-83, R-12, R-13, R-16
    state = opened(SS2, 10)
    state.record_fill(F(5), child=True)
    assert allowed(state, 19 * MINUTE) == ()  # no participation cap of the time-weighted kind without KS-3
    joined(state, KS3, 20 * MINUTE)
    caps = [F(10, 3), F(2)]  # the shared reference and the full-closure one at minute 50
    assert [cap - 5 for cap in caps] == [F(-5, 3), F(-3)]
    assert allowed(state, 50 * MINUTE) == (0, 0)
    first = 20 * MINUTE + 75 * MINUTE  # 86,400 s x 5 / (1/50 x 4800) = 4,500 s from the full-closure reference
    assert allowed(state, first)[1] == 0 and allowed(state, first + 1)[1] > 0  # type: ignore[index]
    slow = 20 * MINUTE + 150 * MINUTE
    assert allowed(state, slow, HALF_RATE)[1] == 0 and allowed(state, slow + 1, HALF_RATE)[1] > 0  # type: ignore[index]


def test_the_boundary_of_a_closure_that_runs_out_of_allowance() -> None:
    # 13.3; R-13, E-25
    state = opened(KS2, 4)
    state.record_fill(F(2), child=True)
    joined(state, KS3, 0)
    assert min(allowed(state, 30 * MINUTE)) == 0  # type: ignore[type-var]
    near = opened(KS2, F(39, 10))
    near.record_fill(F(39, 20), child=True)
    joined(near, KS3, 0)
    assert min(allowed(near, 1755 * SECOND)) == 0 < min(allowed(near, 1755 * SECOND + 1))  # type: ignore[type-var]
    assert min(allowed(near, 30 * MINUTE)) == F(1, 20)  # type: ignore[type-var]


def test_only_child_fills_consume_the_budget_and_nothing_resets_it() -> None:
    # WC-16, WC-17, R-06, R-13
    state = opened(KS3, 10)
    state.record_fill(F(3), child=False)  # a v1 or decision fill counts in C alone
    assert (state.closed, state.consumed, state.remaining) == (3, 0, 7)
    state.record_fill(F(1), child=True)
    assert (state.closed, state.consumed, state.remaining) == (4, 1, 6)
    joined(state, KS4, MINUTE)
    state.record_fill(F(2), child=True)  # an integrity child consumes too
    assert (state.closed, state.consumed) == (6, 3)
    for quantity in (F(0), F(-1), F(5)):
        with pytest.raises(HistoricalProtectiveLifecycleError):
            state.record_fill(quantity, child=True)


def test_the_gate_and_the_market_volume_test_are_strict_on_the_parent_quantity() -> None:
    # WC-10, WC-24, WC-36, WC-37, R-14, E-34
    for quantity, gate, volume in (
        (F(10), False, False),
        (F(48), False, False),
        (F(48) + UNIT, True, False),
        (F(240), True, False),
        (F(240) + UNIT, True, True),
    ):
        reference = HistoricalProtectiveReference(0, (quantity,), F(4800))
        assert (reference.exceeds(F(1, 100)), reference.exceeds(F(1, 20))) == (gate, volume), quantity
        state = opened(KS3, quantity)
        assert state.splitting_gates() == (gate,)
        state.record_fill(quantity - F(1, 2), child=True)  # the position shrinks; the answer does not
        assert state.splitting_gates() == (gate,)
        assert (allowed(state, MINUTE) is None) is volume  # an applicable market-volume cap leaves nothing proven here


def test_an_unproven_adv_answers_neither_test_and_blocks_every_allowance() -> None:
    # WC-11, WC-43, R-15
    state = opened(SS2, 10, adv=None)
    assert (state.splitting_gates(), allowed(state, MINUTE)) == ((None,), None)
    late = joined(opened(SS2, 10), KS3, MINUTE, adv=None)
    assert (late.splitting_gates(), allowed(late, 2 * MINUTE)) == ((False, None), None)


def test_every_reference_keeps_its_own_gate() -> None:
    # WC-41, WC-42, R-12
    first = opened(SS2, 40)
    first.record_fill(F(2), child=True)
    joined(first, KS3, MINUTE, adv=3600)
    assert first.splitting_gates() == (False, True)  # 40 <= 48, 38 > 36
    second = joined(opened(SS2, 100), KS3, MINUTE, adv=12_000)
    assert second.splitting_gates() == (True, False)  # 100 > 48 still blocks behind 100 <= 120
    opened_by_closure = joined(opened(KS3, 40), KS4, MINUTE, adv=100)
    assert opened_by_closure.splitting_gates() == (False,)  # KS-4 joins an open full closure and starts nothing


def test_a_reference_with_two_possible_parents_answers_no_test_on_its_parent() -> None:
    # WC-24, WC-77, FC-3, CO-5; R-14, E-34
    # at an ADV of 4,800 the splitting gate starts above 48 and the market-volume test above 240
    for ratio, bound in ((F(1, 100), F(48)), (F(1, 20), F(240))):
        for parents in (
            (bound - 1, bound - 2),  # both below
            (bound, bound - UNIT),  # equality is below
            (bound + UNIT, bound),  # the smallest pair on both sides of it
            (bound + 2, bound - 2),
            (bound + 2, bound + UNIT),  # both above
        ):
            assert HistoricalProtectiveReference(0, parents, F(4800)).exceeds(ratio) is None
            # each of the two has its answer as soon as it is the proven one
            alone = [HistoricalProtectiveReference(0, (one,), F(4800)).exceeds(ratio) for one in parents]
            assert alone == [one > bound for one in parents]


def test_a_schedule_on_two_possible_parents_proves_no_gate_and_no_allowance() -> None:
    # WC-77, FC-3, CO-5; R-15, E-34
    for parents in ((F(40), F(20)), (F(60), F(50))):  # both below the gate, both above it
        anchored = HistoricalProtectiveScheduleState(numbers(), anchor_ns=0, quantity=parents[-1], reference=parents)
        anchored.add(KS4, time_ns=0, adv=F(4800))
        joining = opened(SS2, 60)
        joining.add(KS4, time_ns=MINUTE, adv=F(4800), parents=parents)
        for state, gates in ((anchored, (None,)), (joining, (True, None))):
            assert state.splitting_gates() == gates
            assert allowed(state, 2 * MINUTE) is None
            assert state.demand(2 * MINUTE) == state.remaining  # the whole remainder is demanded all the same


def test_an_anchor_needs_a_position() -> None:
    # RD-2
    with pytest.raises(HistoricalProtectiveLifecycleError):
        HistoricalProtectiveScheduleState(numbers(), anchor_ns=0, quantity=F(0), reference=(F(0),))


# --- one request and one impact ------------------------------------------------------------------------------------------------


def test_a_request_is_truncated_and_stays_strictly_below_its_strict_bound() -> None:
    # 13.4, 13.8; WC-58, R-17, R-34, E-10, E-29
    assert historical_protective_request((F(10),), strictly_below=F(3)) == 3 - UNIT
    assert historical_protective_request((F(2, 3),), strictly_below=F(3)) == F(666_666_666_666_666_666, 10**18)
    for bound, expected in (
        (F(2), "1.999999999999999999"),
        (F(4, 3), "1.333333333333333333"),
        (F(1), "0.999999999999999999"),
    ):
        assert historical_protective_request((F(10),), strictly_below=bound) == F(expected)
    assert historical_protective_request((F(2),), strictly_below=2 + UNIT) == 2  # one unit above, the whole passes
    assert historical_protective_request((F(10),), strictly_below=UNIT) == 0  # nothing on the grid lies below one unit
    assert historical_protective_request((F(10),), strictly_below=F(0)) == 0
    assert historical_protective_request((F(0),), strictly_below=F(3)) == 0
    assert historical_protective_request((F(1, 3 * 10**18),), strictly_below=F(3)) == 0  # never rounded up


def test_the_impact_is_exact_on_both_sides_of_the_mid() -> None:
    # WC-12, E-26
    limit = numbers().impact_pause_ratio
    for price, over in (("101", False), ("99", False), ("101.01", True), ("100.99", False)):
        assert (historical_protective_impact(F(price), F(100)) > limit) is over, price
    assert historical_protective_impact(F("7.07") + F(1, 10**30), F(7)) > limit
    with pytest.raises(HistoricalProtectiveLifecycleError):
        historical_protective_impact(F(1), F(0))


# --- the module itself ----------------------------------------------------------------------------------------------------------


def test_the_module_is_pure_and_reads_only_the_policy() -> None:
    # T-23, R-30
    source = Path(module.__file__).read_text(encoding="utf-8")
    imports: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ImportFrom) and node.module is not None:
            assert not any(node.module == item or node.module.startswith(f"{item}.") for item in pit.FORBIDDEN_MODULES)
            if node.module.startswith("crypto_core"):
                imports.add(node.module)
        if isinstance(node, ast.Call):
            name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", None)
            assert name not in pit.FORBIDDEN_CALLS and name not in pit.FORBIDDEN_BUILTINS, name
        if isinstance(node, ast.Constant):
            assert type(node.value) is not float
    assert imports == {
        "crypto_core.validation.edge_artifact_core",
        "crypto_core.validation.historical_position_management_policy",
    }
    assert all(hasattr(module, name) for name in module.__all__)
    assert {KS3, SS3, KS2, SS2} == set(HISTORICAL_PROTECTIVE_NONURGENT_KINDS)
