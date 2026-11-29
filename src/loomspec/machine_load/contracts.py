from dataclasses import dataclass
from ..beam_threshold.contracts import BeamClearance


@dataclass(frozen=True)
class Option:
    beam_threshold_finding: BeamClearance
    score_machine_load: float
    components: tuple[tuple[str, float], ...]
    rank: int = 0
    adjustment: str = ""
    field_report: dict | None = None

    @property
    def code(self):
        return self.beam_threshold_finding.weave_catalog_item.row.loom_id

    @property
    def group(self):
        return self.beam_threshold_finding.weave_catalog_item.row.workshop


@dataclass(frozen=True)
class MillOptions:
    shown: tuple[Option, ...]
    remaining: tuple[str, ...]
    eligible: int
