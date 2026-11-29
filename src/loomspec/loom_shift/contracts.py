from dataclasses import dataclass


@dataclass(frozen=True)
class Loom:
    loom_id: str
    machine_label: str
    fabric_specification: str
    workshop: str
    loom_width_cm: int
    queue_hours: int
    defects_per_roll: int
    machine_certificates: frozenset[str]
    roll_quality: int
    inspected_rolls: int
    production_shift: tuple[int, int]
    logged_minute: int
    shift_revision: int
    schedule_halted: bool
    shift_permissions: frozenset[str]
    machine_blackouts: tuple[tuple[int, int], ...]
    reed_measurements: tuple[tuple[str, int], ...]

    @property
    def measures(self):
        return self.loom_width_cm, self.queue_hours, self.defects_per_roll


@dataclass(frozen=True)
class Catalogue:
    loom_shift_visible: tuple[Loom, ...]
    exclusions: tuple[tuple[str, str], ...]
    inspected: int


def bounded_integer(raw, key, low, high):
    number = raw.get(key)
    if type(number) != int or not low <= number <= high:
        raise ValueError(key)
    return number


def nonempty(raw, field, upper):
    text = raw.get(field)
    if not isinstance(text, str) or not 1 <= len(text.strip()) <= upper:
        raise ValueError(field)
    return text.strip()


def labels(raw, field):
    data = raw.get(field, [])
    if not isinstance(data, list) or any(
        not isinstance(label, str) or not label for label in data
    ):
        raise ValueError(field)
    return frozenset(data)
