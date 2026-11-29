from collections import Counter
from math import fsum, log2
from .contracts import MillDispatch, ReviewMetrics, valid_judgments
from .handoff_report import review_packet


def discounted(grades):
    return fsum((2**value - 1) / log2(index + 2) for index, value in enumerate(grades))


def measure(order_machine_load, labels, head):
    labels = valid_judgments(labels)
    shown = tuple(dict.fromkeys(order_machine_load))[:head]
    relevant = {code for code, grade in labels.items() if grade > 0}
    assessed = sum(code in labels for code in shown)
    if not relevant:
        return ReviewMetrics(
            None, None, assessed, 0 if assessed else None, "NO_RELEVANT_JUDGMENTS"
        )
    true_positive = len(set(shown) & relevant)
    best = discounted(sorted(labels.values(), reverse=True)[:head])
    ranked = discounted([labels.get(code, 0) for code in shown])
    return ReviewMetrics(
        round(ranked / best, 6),
        round(true_positive / len(relevant), 6),
        assessed,
        round(true_positive / assessed, 6) if assessed else None,
        "ASSESSED",
    )


def assemble_mill_dispatch(
    loom_shift_snapshot,
    beam_threshold_findings,
    machine_load_picks,
    judgments,
    weave_order,
):
    loom_shift_visible = {
        entry.loom_id for entry in loom_shift_snapshot.loom_shift_visible
    }
    assessed = {
        code: grade
        for code, grade in valid_judgments(judgments).items()
        if code in loom_shift_visible
    }
    chosen = [item.code for item in machine_load_picks.shown]
    reason_totals = Counter(
        reason for finding in beam_threshold_findings for reason in finding.breaches
    )
    for beam_threshold_finding in beam_threshold_findings:
        reason_totals.update("缺资格/" + tag for tag in beam_threshold_finding.missing)
        reason_totals.update("限制/" + tag for tag in beam_threshold_finding.blocks)
    reason_totals.update(
        f"目录/{reason}"
        for _, reason in loom_shift_snapshot.exclusions
        if reason != "RESTRICTED_READER"
    )
    stages = (
        len(loom_shift_snapshot.loom_shift_visible),
        len(beam_threshold_findings),
        machine_load_picks.eligible,
        len(machine_load_picks.shown),
    )
    if any(later > previous for previous, later in zip(stages, stages[1:])):
        raise ValueError("候选流量不守恒")
    measured = measure(chosen, assessed, weave_order.limit)
    rows = itemize_mill_dispatch(
        beam_threshold_findings, machine_load_picks, assessed, weave_order
    )
    transfer = [
        {"id": item.code, "group": item.group, **item.field_report}
        for item in machine_load_picks.shown
    ]
    handoff = review_packet(transfer, weave_order)
    if any(item.code not in loom_shift_visible for item in machine_load_picks.shown):
        raise ValueError("交接单含目录之外的候选")
    return MillDispatch(
        *stages, dict(sorted(reason_totals.items())), measured, tuple(rows), handoff
    )


def itemize_mill_dispatch(
    beam_threshold_findings, machine_load_picks, assessed, weave_order
):
    ranks = {item.code: item.rank for item in machine_load_picks.shown}
    for index, verdict in enumerate(beam_threshold_findings, 1):
        row = verdict.weave_catalog_item.row
        rank = ranks.get(row.loom_id)
        action = "入选" if rank else "候补" if verdict.passes else "停止"
        yield {
            "id": row.loom_id,
            "title": row.machine_label,
            "group": row.workshop,
            "status": action,
            "rank": rank,
            "召回位置": index,
            "变动": index - rank if rank else None,
            "最低剩余": min(rule.margin for rule in verdict.checks),
            "复核评级": assessed.get(row.loom_id),
        }
