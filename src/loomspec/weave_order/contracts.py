from dataclasses import dataclass
from unicodedata import normalize

LABELS = ("门幅", "等待", "疵点")
UNITS = ("cm", "小时", "点/卷")
DEFAULTS = (180, 14, 5)
MUST_HAVE, *RESTRICTED = ("喷气", "整经未齐", "停止接单")


@dataclass(frozen=True)
class SearchTerm:
    key: str
    start: int
    stop: int
    derived: bool = False


@dataclass(frozen=True)
class WeaveOrder:
    query: str
    as_of: int
    loom_width_cm: int
    queue_hours: int
    defects_per_roll: int
    limit: int
    principal: str
    window: tuple[int, int]
    essentials: tuple[str, ...]
    terms: tuple[SearchTerm, ...]

    @property
    def need(self):
        return self.loom_width_cm, self.queue_hours, self.defects_per_roll


def weave_order_integer(value, field, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{field}需要 {low}–{high} 的整数")
    return value


def weave_order_label(value, field, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"{field}需要 1–{limit} 字符")
    if any(ord(char) < 32 and char not in "\t\n" for char in value):
        raise ValueError(f"{field}包含控制字符")
    return value.strip()
