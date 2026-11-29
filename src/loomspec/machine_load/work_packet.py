def decision_packet(pick, work_order):
    machine = pick.beam_threshold_finding.weave_catalog_item.row
    physical = dict(machine.reed_measurements)
    useful = machine.loom_width_cm - physical["reed_loss"]
    hours = machine.queue_hours + physical["setup"]
    return {
        "扣筘工作幅": useful,
        "换经后开机小时": hours,
        "有效余幅": useful - work_order.loom_width_cm,
        "备用纱架": physical["spare"],
        "接单紧急": work_order.queue_hours - hours <= 2,
    }


def machine_load_preferences(schedule, ticket, margin, review, found):
    setup = schedule["换经后开机小时"]
    reserve = schedule["有效余幅"]
    usable = (reserve + 1) / (reserve + 9)
    delivery = (ticket.queue_hours - setup) / max(1, ticket.queue_hours)
    quality_margin = max(0, margin[2])
    buffer = min(4, schedule["备用纱架"]) * 0.012
    return (
        ("织物适配", found * 0.31),
        ("余幅容差", 0.15 * usable),
        ("工期余量", 0.19 * delivery),
        ("疵点余量", 0.11 * quality_margin),
        ("备用纱架", buffer),
        ("工艺复核", 0.16 * review),
    )
