from dataclasses import asdict
from .loom_limits import check_beam_threshold, group_results


def run_beam_threshold(hits, weave_order):
    return tuple(
        check_beam_threshold(weave_catalog_item, weave_order)
        for weave_catalog_item in hits
    )


def reasons(beam_threshold_finding):
    return [
        *beam_threshold_finding.breaches,
        *("缺资格/" + value for value in beam_threshold_finding.missing),
        *("限制/" + value for value in beam_threshold_finding.blocks),
    ]


def brief_beam_threshold(records):
    view = []
    for beam_threshold_finding in records:
        item = beam_threshold_finding.weave_catalog_item.row
        view.append(
            {
                "id": item.loom_id,
                "title": item.machine_label,
                "group": item.workshop,
                "passed": beam_threshold_finding.passes,
                "measurements": [
                    asdict(rule) for rule in beam_threshold_finding.checks
                ],
                "reasons": reasons(beam_threshold_finding),
                beam_threshold_finding.signal: round(beam_threshold_finding.reserve, 4),
            }
        )
    return view
