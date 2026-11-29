from .shift_table import build_loom_shift


def replay_loom_shift(records, *, as_of, window, principal):
    return build_loom_shift(records, as_of, window, principal)


def visible_loom_shift(catalogue):
    loom_shift_rows = []
    for item in catalogue.loom_shift_visible:
        loom_shift_rows.append(
            {
                "id": item.loom_id,
                "title": item.machine_label,
                "group": item.workshop,
                "revision": item.shift_revision,
                "from": item.production_shift[0],
                "to": item.production_shift[1],
            }
        )
    rejected = [
        {"id": code, "reason": reason}
        for code, reason in catalogue.exclusions
        if reason != "RESTRICTED_READER"
    ]
    return loom_shift_rows, rejected
