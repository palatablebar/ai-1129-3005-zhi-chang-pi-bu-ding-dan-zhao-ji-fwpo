from collections import Counter
from dataclasses import replace
from math import fsum, sqrt
from .contracts import MillOptions, Option
from .work_packet import decision_packet, machine_load_preferences


def score_machine_load(beam_threshold_finding, weave_order):
    weave_catalog_item = beam_threshold_finding.weave_catalog_item
    row = weave_catalog_item.row
    normalized = tuple(
        rule.margin / max(1, rule.target, rule.actual)
        for rule in beam_threshold_finding.checks
    )
    prior = (
        (row.roll_quality * row.inspected_rolls + 72 * 4)
        / (row.inspected_rolls + 4)
        / 100
    )
    retrieval = min(1, weave_catalog_item.score * 4.6)
    provisional = Option(beam_threshold_finding, 0, ())
    sheet = decision_packet(provisional, weave_order)
    feature_weights = machine_load_preferences(
        sheet, weave_order, normalized, prior, retrieval
    )
    parts = (
        *feature_weights,
        (beam_threshold_finding.signal, 0.12 * beam_threshold_finding.reserve),
    )
    return replace(
        provisional,
        score_machine_load=fsum(amount for _, amount in parts),
        components=parts,
        field_report=sheet,
    )


def order_machine_load(beam_threshold_findings, weave_order):
    limit = weave_order.limit
    machine_load_eligible = [
        score_machine_load(choice, weave_order)
        for choice in beam_threshold_findings
        if choice.passes
    ]
    if not machine_load_eligible:
        return MillOptions((), (), 0)
    selected = select_machine_load(machine_load_eligible, limit)
    shown = tuple(
        replace(candidate, rank=index) for index, candidate in enumerate(selected, 1)
    )
    delivered = {candidate.code for candidate in shown}
    withheld = tuple(
        sorted(
            candidate.code
            for candidate in machine_load_eligible
            if candidate.code not in delivered
        )
    )
    return MillOptions(shown, withheld, len(machine_load_eligible))


def explain_machine_load(ordered):
    return {
        "合格候选": ordered.eligible,
        "展示数量": len(ordered.shown),
        "延后候选": len(ordered.remaining),
        "分组覆盖": len({option.group for option in ordered.shown}),
    }


def dominates(a, b):
    first = (
        a.score_machine_load,
        *(rule.margin for rule in a.beam_threshold_finding.checks),
    )
    second = (
        b.score_machine_load,
        *(rule.margin for rule in b.beam_threshold_finding.checks),
    )
    return all(left >= right for left, right in zip(first, second)) and first != second


def select_machine_load(machine_load_eligible, limit):
    taken = []
    remaining = machine_load_eligible[:]
    while remaining and len(taken) < limit:
        frontier = [
            candidate
            for candidate in remaining
            if not any(dominates(other, candidate) for other in remaining)
        ]
        frontier.sort(key=lambda item: (-item.score_machine_load, item.code))
        for option in frontier[: limit - len(taken)]:
            taken.append(replace(option, adjustment="同轮无完全优于它的候选"))
        for option in frontier:
            remaining.remove(option)
    return taken
