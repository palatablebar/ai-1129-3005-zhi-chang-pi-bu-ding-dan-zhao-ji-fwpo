from copy import deepcopy
from loomspec.cases import load_case
from loomspec.loom_shift.service import visible_loom_shift, replay_loom_shift


def view(records, at=120, reader="desk"):
    return replay_loom_shift(records, as_of=at, window=(at, at + 6), principal=reader)


def test_future_facts_are_invisible():
    # TRAP-42
    rows = load_case("baseline")["records"]
    code = rows[0]["code"]
    changed = [
        {**item, "grade": 4} if item["recorded"] > 120 else item for item in rows
    ]
    before = view(rows)
    assert view(changed) == before
    assert (
        next(
            row for row in before.loom_shift_visible if row.loom_id == code
        ).shift_revision
        == 2
    )
    assert all(row.loom_id != code for row in view(rows, 144).loom_shift_visible)


def test_bad_records_are_quarantined():
    rows = load_case("baseline")["records"]
    ledger = view(rows)
    assert ledger.inspected == len(rows)
    assert sum(reason.startswith("BAD_RECORD/") for _, reason in ledger.exclusions) == 1
    assert all(row.loom_id != "INCOMPLETE" for row in ledger.loom_shift_visible)


def test_latest_conflict_fails_closed():
    raw = load_case("baseline")["records"][1]
    ledger = view([raw, {**raw, "grade": raw["grade"] - 1}])
    assert ledger.loom_shift_visible == ()
    assert ledger.exclusions == ((raw["code"], "REVISION_COLLISION"),)


def test_identity_is_not_published_for_read_restriction():
    raw = deepcopy(load_case("baseline")["records"][0])
    raw["readers"] = ["internal-only"]
    ledger = view([raw])
    assert ledger.exclusions == ((raw["code"], "RESTRICTED_READER"),)
    assert visible_loom_shift(ledger) == ([], [])


def test_same_version_try_again_deduplicates():
    preferred = load_case("baseline")["records"][0]
    replay = view([preferred, deepcopy(preferred)])
    assert len(replay.loom_shift_visible) == 1 and not replay.exclusions


def test_upper_expiry_blocks_entire_shift():
    raw = load_case("baseline")["records"][0]
    expired = {**raw, "effective": [10, 120]}
    assert not view([expired]).loom_shift_visible
