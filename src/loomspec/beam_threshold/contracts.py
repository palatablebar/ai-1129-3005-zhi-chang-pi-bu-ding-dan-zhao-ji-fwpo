from dataclasses import dataclass
from ..weave_catalog.contracts import LoomHit

MEASURE_LABELS = ("门幅", "等待", "疵点")
MEASURE_UNITS = ("cm", "小时", "点/卷")
CONDITIONS = ("min", "max", "max")
RESTRICTED = ("整经未齐", "停止接单")


@dataclass(frozen=True)
class RuleCheck:
    label: str
    operator: str
    actual: int
    target: int
    margin: int
    unit: str

    @property
    def passes(self):
        return self.margin >= 0


@dataclass(frozen=True)
class BeamClearance:
    weave_catalog_item: LoomHit
    checks: tuple[RuleCheck, ...]
    missing: tuple[str, ...]
    blocks: tuple[str, ...]
    breaches: tuple[str, ...]
    reserve: float
    signal: str

    @property
    def passes(self):
        return not (self.missing or self.blocks or self.breaches)
