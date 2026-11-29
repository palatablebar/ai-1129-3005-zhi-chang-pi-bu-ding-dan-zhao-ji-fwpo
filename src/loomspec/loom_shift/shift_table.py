from collections import defaultdict
from .contracts import Loom, Catalogue, bounded_integer, labels, nonempty


def loom_shift_interval(bounds, label):
    if (
        not isinstance(bounds, (tuple, list))
        or len(bounds) != 2
        or any(type(value) is not int or value < 0 for value in bounds)
        or bounds[0] >= bounds[1]
    ):
        raise ValueError(label)
    return tuple(bounds)


def parse_loom_shift_entry(sheet):
    if not isinstance(sheet, dict):
        raise ValueError("object")
    start, stop = loom_shift_interval(sheet.get("effective"), "effective")
    bookable = sheet.get("withdrawn", False)
    slots = sheet.get("reservations", [])
    if type(bookable) is not bool or not isinstance(slots, list):
        raise ValueError("state")
    windows = tuple(
        sorted({loom_shift_interval(slot, "reservation") for slot in slots})
    )
    check = loom_shift_decode_limits(sheet)
    return Loom(
        loom_id=nonempty(sheet, "code", 36),
        machine_label=nonempty(sheet, "title", 120),
        fabric_specification=nonempty(sheet, "description", 500),
        workshop=nonempty(sheet, "group", 60),
        **measurements(check),
        machine_certificates=labels(sheet, "permits"),
        roll_quality=bounded_integer(sheet, "grade", 0, 100),
        inspected_rolls=bounded_integer(sheet, "observations", 0, 1000000),
        production_shift=(start, stop),
        logged_minute=bounded_integer(sheet, "recorded", 0, 1000000),
        shift_revision=bounded_integer(sheet, "revision", 1, 1000000),
        schedule_halted=bookable,
        shift_permissions=labels(sheet, "readers"),
        machine_blackouts=windows,
        reed_measurements=loom_shift_decode_site(sheet),
    )


def loom_shift_decode_limits(data):
    numbers = data.get("measures")
    if (
        not isinstance(numbers, list)
        or len(numbers) != 3
        or any(type(n) is not int or n < 0 or n > 10000000 for n in numbers)
    ):
        raise ValueError("measures")
    return tuple(numbers)


def loom_shift_decode_site(data):
    body = data.get("facts", {})
    if not isinstance(body, dict) or any(
        not isinstance(key, str) or type(number) is not int
        for key, number in body.items()
    ):
        raise ValueError("facts")
    return tuple(sorted(body.items()))


def build_loom_shift(loom_shift_rows, as_of, window, principal):
    if not isinstance(loom_shift_rows, list) or len(loom_shift_rows) > 600:
        raise ValueError("案卷需要列表且最多 600 条记录")
    inspected = defaultdict(list)
    exclusions = []
    for index, raw in enumerate(loom_shift_rows):
        try:
            item = parse_loom_shift_entry(raw)
        except ValueError as defect:
            exclusions.append((f"记录{index + 1}", f"BAD_RECORD/{defect}"))
            continue
        inspected[item.loom_id].append(item)
    loom_shift_visible = []
    for code, timeline in sorted(inspected.items()):
        loom_shift_entry, reason = choose_loom_shift_revision(
            timeline, as_of, window, principal
        )
        if reason:
            exclusions.append((code, reason))
        else:
            loom_shift_visible.append(loom_shift_entry)
    return Catalogue(
        tuple(loom_shift_visible), tuple(sorted(exclusions)), len(loom_shift_rows)
    )


def loom_shift_visible_at(item, minute):
    start, stop = item.production_shift
    return item.logged_minute <= minute and start <= minute < stop


def loom_shift_latest(loom_shift_rows, key):
    if not loom_shift_rows:
        return None, "NO_ACTIVE_REVISION"
    version = max(key(item) for item in loom_shift_rows)
    leaders = {item for item in loom_shift_rows if key(item) == version}
    if len(leaders) != 1:
        return None, "REVISION_COLLISION"
    loom_shift_entry = leaders.pop()
    return (
        (None, "WITHDRAWN")
        if loom_shift_entry.schedule_halted
        else (loom_shift_entry, "")
    )


def choose_loom_shift_revision(timeline, minute, slot, reader):
    loom_shift_entry, failure = loom_shift_latest(
        [r for r in timeline if loom_shift_visible_at(r, minute)],
        lambda r: (r.shift_revision, r.logged_minute),
    )
    if failure:
        return None, failure
    if (
        loom_shift_entry.shift_permissions
        and reader not in loom_shift_entry.shift_permissions
    ):
        return None, "RESTRICTED_READER"
    if slot[1] > loom_shift_entry.production_shift[1]:
        return None, "SPAN_NOT_COVERED"
    for start, stop in loom_shift_entry.machine_blackouts:
        if start < slot[1] and slot[0] < stop:
            return None, "BOOKING_OVERLAP"
    return loom_shift_entry, ""


def measurements(values):
    return dict(
        zip(("loom_width_cm", "queue_hours", "defects_per_roll"), values, strict=True)
    )
