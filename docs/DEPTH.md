# 织厂坯布订单找机的深度登记

- 领域：AI/ML - 搜索与推荐
- 规模：小型
- 使用人：织造厂排产员。任务：按门幅、开机等待和疵点上限推荐合适织机。

## 功能模块

| 模块 | 使用者动作 | 入口 | 核心文件 | 测试 |
|---|---|---|---|---|
| M1 织造订单 | 原输入保形与工作窗 | `GET /api/replay/baseline` | `src/loomspec/weave_order/fabric_spec.py` `src/loomspec/weave_order/contracts.py` | `tests/test_weave_order.py` |
| M2 班组台账 | 已知时点生效记录 | `GET /api/replay/baseline` | `src/loomspec/loom_shift/shift_table.py` `src/loomspec/loom_shift/contracts.py` | `tests/test_loom_shift.py` |
| M3 机台检索 | 两路检索与秩融合 | `GET /api/replay/baseline` | `src/loomspec/weave_catalog/loom_prefix.py` `src/loomspec/weave_catalog/contracts.py` | `tests/test_weave_catalog.py` |
| M4 上机限制 | 业务门槛与现场复核 | `GET /api/replay/baseline` | `src/loomspec/beam_threshold/loom_limits.py` `src/loomspec/beam_threshold/contracts.py` | `tests/test_beam_threshold.py` |
| M5 织机负载 | 排序分量与多选 | `GET /api/replay/baseline` | `src/loomspec/machine_load/width_fronts.py` `src/loomspec/machine_load/contracts.py` | `tests/test_machine_load.py` |
| M6 开机派单 | 折损原因与复核 | `GET /api/replay/baseline` | `src/loomspec/mill_dispatch/loom_dispatch.py` `src/loomspec/mill_dispatch/contracts.py` | `tests/test_mill_dispatch.py` |

## 陷阱登记

| TRAP | 现象 | 朴素处理风险 | 处理 | 代码 | 测试 |
|---|---|---|---|---|---|
| TRAP-45 | 全半角和组合字符 | 原始字符区间回切错误 | 保留原始位置映射 | `src/loomspec/weave_order/fabric_spec.py` | `tests/test_weave_order.py::test_fullwidth_offsets` |
| TRAP-42 | 晚到版本 | 未来撤销提前影响推荐 | 同时检查生效和知晓时点 | `src/loomspec/loom_shift/shift_table.py` | `tests/test_loom_shift.py::test_future_facts_are_invisible` |
| TRAP-50 | 通道量纲不同 | 一路分值垄断 | 对通道排序后做倒数秩融合 | `src/loomspec/weave_catalog/loom_prefix.py` | `tests/test_weave_catalog.py::test_channel_magnitude_invariance` |
| TRAP-19 | 多条准入规则重叠 | 覆盖并丢失原因 | 同时保留名额、证据和资质原因 | `src/loomspec/beam_threshold/loom_limits.py` | `tests/test_beam_threshold.py::test_keeps_all_reason_codes` |
| TRAP-53 | 不合格候选混入 | 不合格项拉伸合格分数 | 每条候选独立缩放，过滤后排序 | `src/loomspec/machine_load/width_fronts.py` | `tests/test_machine_load.py::test_rejected_candidate_does_not_change_admitted_rank` |
| TRAP-43 | 没有相关评级 | 报告 0/0 或虚高 | 空正样本返回无评级状态 | `src/loomspec/mill_dispatch/loom_dispatch.py` | `tests/test_mill_dispatch.py::test_unknown_relevance_is_reported` |
