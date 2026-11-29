from .contracts import (
    WeaveOrder,
    DEFAULTS,
    LABELS,
    MUST_HAVE,
    RESTRICTED,
    UNITS,
    weave_order_label,
    weave_order_integer,
)
from .fabric_spec import interpret, segments


ALLOWED = frozenset(
    {"query", "as_of", "limit", "thresholds", "principal", "window", "essentials"}
)


def weave_order_fields(raw):
    if not isinstance(raw, dict):
        raise ValueError("请求应为对象")
    unknown = set(raw) - ALLOWED
    if unknown:
        raise ValueError("未识别字段 " + ", ".join(sorted(unknown)))
    return raw


def weave_order_limits(values):
    if not isinstance(values, (list, tuple)) or len(values) != 3:
        raise ValueError("需要三项业务边界")
    return tuple(
        weave_order_integer(quantity, label, 0, 10000000)
        for label, quantity in zip(LABELS, values)
    )


def weave_order_window(raw, start):
    if not isinstance(raw, (tuple, list)) or len(raw) != 2:
        raise ValueError("工作窗需要起止时点")
    first, last = (weave_order_integer(at, "工作窗", 0, 600000) for at in raw)
    if first < start or first >= last:
        raise ValueError("工作窗须在回放时点之后并且终点大于起点")
    return first, last


def weave_order_requirements(raw):
    if not isinstance(raw, (tuple, list)) or len(raw) > 6:
        raise ValueError("业务资格最多六项")
    return tuple(
        dict.fromkeys(
            (MUST_HAVE, *(weave_order_label(label, "资格", 32) for label in raw))
        )
    )


def weave_order_measurements(values):
    return dict(
        zip(("loom_width_cm", "queue_hours", "defects_per_roll"), values, strict=True)
    )


def parse_weave_order(ticket):
    inputs = weave_order_fields(ticket)
    label = weave_order_label(inputs.get("query"), "织造订单", 180)
    clock = weave_order_integer(inputs.get("as_of", 120), "回放时点", 0, 525600)
    selected = inputs.get("thresholds", DEFAULTS)
    explain_weave_order = weave_order_measurements(weave_order_limits(selected))
    slot_range = inputs.get("window", [clock, clock + 6])
    permission = inputs.get("principal", "desk")
    limit = weave_order_integer(inputs.get("limit", 3), "推荐上限", 1, 20)
    return WeaveOrder(
        query=label,
        as_of=clock,
        **explain_weave_order,
        limit=limit,
        principal=weave_order_label(permission, "班组", 30),
        window=weave_order_window(slot_range, clock),
        essentials=weave_order_requirements(inputs.get("essentials", [MUST_HAVE])),
        terms=interpret(label),
    )


def annotate_weave_order(weave_order):
    return [
        {
            "term": item.key,
            "source": weave_order.query[item.start : item.stop],
            "span": [item.start, item.stop],
            "derived": item.derived,
        }
        for item in weave_order.terms
    ]


def explain_weave_order(weave_order):
    limits = [
        f"{field} {amount} {unit}"
        for field, amount, unit in zip(LABELS, weave_order.need, UNITS)
    ]
    return {
        "业务限制": limits,
        "班组": weave_order.principal,
        "时点": weave_order.as_of,
        "工作窗": list(weave_order.window),
        "准入资格": list(weave_order.essentials),
        "排除": list(RESTRICTED),
    }
