from dataclasses import asdict
from .loom_dispatch import assemble_mill_dispatch, measure


def issue_mill_dispatch(
    loom_shift_snapshot,
    beam_threshold_findings,
    machine_load_picks,
    judgments,
    weave_order,
):
    return assemble_mill_dispatch(
        loom_shift_snapshot,
        beam_threshold_findings,
        machine_load_picks,
        judgments,
        weave_order,
    )


def totals_mill_dispatch(mill_dispatch_record):
    return {
        "可见材料": mill_dispatch_record.input_count,
        "已召回": mill_dispatch_record.recalled,
        "已获准": mill_dispatch_record.passed,
        "已入选": mill_dispatch_record.selected,
        "原因统计": mill_dispatch_record.counts,
        "复核指标": asdict(mill_dispatch_record.metrics),
        "交接测算汇总": mill_dispatch_record.action_metrics,
    }
