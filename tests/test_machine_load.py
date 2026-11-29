from dataclasses import replace
from pytest import approx
from loomspec.cases import load_case
from loomspec.weave_order.service import parse_weave_order
from loomspec.loom_shift.service import replay_loom_shift
from loomspec.weave_catalog.service import find_weave_catalog
from loomspec.beam_threshold.service import run_beam_threshold
from loomspec.machine_load.service import (
    build_machine_load,
    explain_machine_load,
    project_machine_load,
)


def slate():
    case = load_case("baseline")
    need = parse_weave_order(case["request"])
    book = replay_loom_shift(
        case["records"], as_of=need.as_of, window=need.window, principal=need.principal
    )
    return need, run_beam_threshold(find_weave_catalog(need, book), need)


def test_rejected_candidate_does_not_change_admitted_rank():
    # TRAP-53
    request, verdicts = slate()
    survivors = tuple(result for result in verdicts if result.passes)
    assert build_machine_load(survivors, request) == build_machine_load(
        verdicts, request
    )


def test_zero_eligible_reports_empty_order():
    request, _ = slate()
    empty = build_machine_load([], request)
    assert not empty.shown and not empty.remaining and empty.eligible == 0


def test_money_and_time_weight_components_reconcile():
    request, verdicts = slate()
    out = project_machine_load(build_machine_load(verdicts, request))
    assert len(out) >= 2
    assert all(
        sum(row["components"].values()) == approx(row["score"], abs=4e-6) for row in out
    )


def test_limit_caps_verified_order_and_reports_waitlist():
    request, verdicts = slate()
    ordered = build_machine_load(verdicts, replace(request, limit=1))
    assert len(ordered.shown) == 1 and len(ordered.remaining) == ordered.eligible - 1
    assert explain_machine_load(ordered)["展示数量"] == 1


def test_same_batch_permutation_keeps_order():
    request, verdicts = slate()
    assert build_machine_load(verdicts, request) == build_machine_load(
        verdicts[::-1], request
    )
