from .loom_prefix import collect_weave_catalog


def find_weave_catalog(weave_order, loom_shift_snapshot):
    return collect_weave_catalog(weave_order, loom_shift_snapshot.loom_shift_visible)


def project_weave_catalog(hits):
    return [
        {
            "id": weave_catalog_item.row.loom_id,
            "title": weave_catalog_item.row.machine_label,
            "group": weave_catalog_item.row.workshop,
            "score": round(weave_catalog_item.score, 6),
            "matched": weave_catalog_item.matched,
            "channelRanks": dict(weave_catalog_item.signals),
            "通道原分": {
                label: round(value, 6)
                for label, value in weave_catalog_item.signal_scores
            },
        }
        for weave_catalog_item in hits
    ]
