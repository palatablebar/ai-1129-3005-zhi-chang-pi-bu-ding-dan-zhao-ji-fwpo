from dataclasses import replace
from loomspec.cases import load_case
from loomspec.weave_order.service import parse_weave_order
from loomspec.loom_shift.service import replay_loom_shift
from loomspec.weave_catalog.service import find_weave_catalog
from loomspec.beam_threshold.loom_limits import signed_room
from loomspec.beam_threshold.service import run_beam_threshold, group_results, reasons


def findings():
    case = load_case("baseline")
    request = parse_weave_order(case["request"])
    catalogue = replay_loom_shift(
        case["records"],
        as_of=request.as_of,
        window=request.window,
        principal=request.principal,
    )
    return request, find_weave_catalog(request, catalogue)


def test_keeps_all_reason_codes():
    # TRAP-19
    request, hits = findings()
    base = hits[0]
    decisions = run_beam_threshold(
        [
            replace(
                base,
                row=replace(
                    base.row,
                    machine_certificates=frozenset(("整经未齐",)),
                    reed_measurements=(),
                ),
            )
        ],
        request,
    )
    detail = reasons(decisions[0])
    assert not decisions[0].passes
    assert "限制/" + "整经未齐" in detail and "缺资格/" + "喷气" in detail
    assert sum(reason.startswith("现场未登记/") for reason in detail) == 3


def test_exact_threshold_is_accepted_by_scalar_rule():
    assert [signed_room(16, 16, operation) for operation in ["min", "max", "t2"]] == [
        0,
        0,
        2,
    ]
    assert [signed_room(17, 16, operation) for operation in ["min", "max", "t2"]] == [
        1,
        -1,
        1,
    ]


def test_catalogue_contains_real_rejections_and_passes():
    request, hits = findings()
    verdicts = run_beam_threshold(hits, request)
    assert sum(result.passes for result in verdicts) >= 2
    assert sum(not result.passes for result in verdicts) >= 3


def test_extra_attestation_refuses_every_candidate():
    request, hits = findings()
    stricter = replace(request, essentials=(*request.essentials, "复核人未签"))
    assert all(
        not result.passes and "复核人未签" in result.missing
        for result in run_beam_threshold(hits, stricter)
    )


def test_area_totals_match_route_counts():
    request, hits = findings()
    verdicts = run_beam_threshold(hits, request)
    groups = group_results(verdicts)
    assert sum(count for _, count in groups.values()) == len(hits)
    assert sum(count for count, _ in groups.values()) == sum(
        verdict.passes for verdict in verdicts
    )
