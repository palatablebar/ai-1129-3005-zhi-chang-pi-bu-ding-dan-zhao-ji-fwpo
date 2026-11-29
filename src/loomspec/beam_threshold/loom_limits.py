from .field_review import verify_beam_threshold_site
from .contracts import (
    BeamClearance,
    CONDITIONS,
    MEASURE_LABELS,
    MEASURE_UNITS,
    RESTRICTED,
    RuleCheck,
)


def signed_room(actual, limit, operation):
    if operation == "min":
        return actual - limit
    if operation == "max":
        return limit - actual
    return int(operation[1:]) - abs(actual - limit)


def check_beam_threshold(weave_catalog_item, weave_order):
    row = weave_catalog_item.row
    checks = []
    for label, unit, operation, observed, threshold in zip(
        MEASURE_LABELS,
        MEASURE_UNITS,
        CONDITIONS,
        row.measures,
        weave_order.need,
    ):
        checks.append(
            RuleCheck(
                label,
                operation,
                observed,
                threshold,
                signed_room(observed, threshold, operation),
                unit,
            )
        )
    lacking = tuple(sorted(set(weave_order.essentials) - row.machine_certificates))
    blocks = tuple(tag for tag in RESTRICTED if tag in row.machine_certificates)
    violations = issue_beam_threshold_codes(
        tuple(checks), weave_catalog_item, weave_order
    )
    field = verify_beam_threshold_site(row, weave_order)
    return BeamClearance(
        weave_catalog_item,
        tuple(checks),
        lacking,
        blocks,
        (*violations, *field.constraints),
        field.reserve,
        field.signal,
    )


def group_results(verdicts):
    counts = {}
    for item in verdicts:
        group = item.weave_catalog_item.row.workshop
        passed, total = counts.get(group, (0, 0))
        counts[group] = (passed + item.passes, total + 1)
    return dict(sorted(counts.items()))


def issue_beam_threshold_codes(checks, weave_catalog_item, weave_order):
    breached = tuple(f"{rule.label}/超出技术门槛" for rule in checks if not rule.passes)
    if not breached and weave_catalog_item.row.roll_quality < 35:
        return ("复检分未达到交接线",)
    return breached
