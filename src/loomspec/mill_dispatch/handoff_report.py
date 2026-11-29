def review_packet(rows, order_spec):
    workshops = {}
    for line in rows:
        offset = line["换经后开机小时"]
        actual_width = line["扣筘工作幅"]
        if offset > order_spec.queue_hours or actual_width < order_spec.loom_width_cm:
            raise ValueError("开机工单超出机台允许范围")
        workshop = line["group"]
        incumbent = workshops.get(workshop)
        candidate = (offset, -actual_width, line["id"])
        if incumbent is None or candidate < incumbent:
            workshops[workshop] = candidate
    return {
        "分车间最早可派": {
            shop: values[2] for shop, values in sorted(workshops.items())
        },
        "备用纱架合计": sum(line["备用纱架"] for line in rows),
        "最早接经": min((value[0] for value in workshops.values()), default=None),
    }
