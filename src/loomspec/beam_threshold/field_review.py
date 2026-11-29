from dataclasses import dataclass

FACT_KEYS = ("reed_loss", "setup", "spare")


@dataclass(frozen=True)
class FieldCheck:
    constraints: tuple[str, ...]
    reserve: float
    signal: str


def verify_beam_threshold_site(row, weave_order):
    reed_measurements = dict(row.reed_measurements)
    missing = set(FACT_KEYS) - reed_measurements.keys()
    if missing:
        return FieldCheck(
            tuple("现场未登记/" + key for key in sorted(missing)), 0.0, "备用纱架弹性"
        )
    veto = []
    working_width = row.loom_width_cm - reed_measurements["reed_loss"]
    install_time = reed_measurements["setup"] + row.queue_hours
    if working_width < weave_order.loom_width_cm:
        veto.append("扣掉筘边后的实际门幅不足")
    if install_time > weave_order.queue_hours:
        veto.append("接经后上机时间超限")
    if reed_measurements["spare"] < 2:
        veto.append("备用纱架未留双件")
    value = (reed_measurements["spare"] - 2) / max(2, reed_measurements["spare"])
    return FieldCheck(tuple(veto), min(1.0, max(0.0, value)), "备用纱架弹性")
