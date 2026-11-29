from dataclasses import asdict
from hashlib import sha256
from json import dumps

from .weave_order.service import (
    annotate_weave_order,
    parse_weave_order,
    explain_weave_order,
)
from .loom_shift.service import visible_loom_shift, replay_loom_shift
from .weave_catalog.service import project_weave_catalog, find_weave_catalog
from .beam_threshold.service import (
    brief_beam_threshold,
    run_beam_threshold,
    group_results,
)
from .machine_load.service import (
    build_machine_load,
    explain_machine_load,
    project_machine_load,
)
from .mill_dispatch.service import issue_mill_dispatch, totals_mill_dispatch

NAMES = (
    "weave_order",
    "loom_shift",
    "weave_catalog",
    "beam_threshold",
    "machine_load",
    "mill_dispatch",
)
LABELS = ("织造订单", "班组台账", "机台检索", "上机限制", "织机负载", "开机派单")


def run_case(case):
    if not isinstance(case, dict) or "request" not in case or "records" not in case:
        raise ValueError("场景需要 request 和 records")
    request = parse_weave_order(case["request"])
    catalogue = replay_loom_shift(
        case["records"],
        as_of=request.as_of,
        window=request.window,
        principal=request.principal,
    )
    accepted, excluded = visible_loom_shift(catalogue)
    candidates = find_weave_catalog(request, catalogue)
    findings = run_beam_threshold(candidates, request)
    ranks = build_machine_load(findings, request)
    receipt = issue_mill_dispatch(
        catalogue, findings, ranks, case.get("judgments", {}), request
    )
    stages = [
        stage(
            0,
            [
                {"id": str(index + 1), "title": entry["source"], **entry}
                for index, entry in enumerate(annotate_weave_order(request))
            ],
            explain_weave_order(request),
        ),
        stage(1, accepted, {"已处理记录": catalogue.inspected, "异常": excluded}),
        stage(
            2,
            project_weave_catalog(candidates),
            {"参与召回": len(accepted), "搜索命中": len(candidates)},
        ),
        stage(
            3,
            brief_beam_threshold(findings),
            {"按组获准和召回": group_results(findings)},
        ),
        stage(4, project_machine_load(ranks), explain_machine_load(ranks)),
        stage(5, receipt.rows, totals_mill_dispatch(receipt)),
    ]
    result = {
        "scenario": {
            "id": case.get("id", "custom"),
            "label": case.get("label", "自定义场景"),
        },
        "query": request.query,
        "as_of": request.as_of,
        "limit": request.limit,
        "stages": stages,
        "recommendations": project_machine_load(ranks),
    }
    result["digest"] = sha256(
        dumps(result, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()
    return result


def stage(index, rows, metrics):
    return {
        "key": NAMES[index],
        "label": LABELS[index],
        "rows": list(rows),
        "metrics": metrics,
    }
