from .width_fronts import explain_machine_load, order_machine_load


def build_machine_load(determinations, weave_order):
    return order_machine_load(determinations, weave_order)


def project_machine_load(outcome):
    items = []
    for option in outcome.shown:
        row = option.beam_threshold_finding.weave_catalog_item.row
        items.append(
            {
                "id": row.loom_id,
                "title": row.machine_label,
                "group": row.workshop,
                "rank": option.rank,
                "score": round(option.score_machine_load, 6),
                "measures": row.measures,
                "components": {
                    key: round(value, 6) for key, value in option.components
                },
                "adjustment": option.adjustment,
                "交接测算": option.field_report,
            }
        )
    return items
