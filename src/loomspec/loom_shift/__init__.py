"""班组台账公开入口。"""


def measurements(values):
    return dict(
        zip(("loom_width_cm", "queue_hours", "defects_per_roll"), values, strict=True)
    )
