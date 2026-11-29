# 织厂坯布订单找机业务规格

织造厂排产员的默认限制为 `门幅` min 180 cm、`等待` max 14 小时、`疵点` max 5 点/卷。`min` 和 `max` 均含边界，`tN` 表示中心值 ±N。
必备资格为「喷气」。若命中「整经未齐」或「停止接单」则停用。
现场记录需带 `reed_loss`、`setup`、`spare` 三项，该记录附加排序分量「备用纱架弹性」。

## 请求与回放

- `POST /api/replay/baseline` 接收 `query`、`as_of`、`thresholds`、`limit`、`principal`、`window`、`essentials`。其中 `query` 必填。时间为记录日相对业务起点的整数分钟，时间窗左闭右开。`limit` 在 1–20 之间。
- `POST /api/search` 以整个场景为请求体，含上述 `request` 及 `records`。`records` 每条有 `code`、`title`、`description`、`group`、三个 `measures`、`permits`、`grade`（0–100）、`observations`、半开 `effective`、`recorded`、`revision`、`facts`、可选 `readers`、`reservations`、`withdrawn`。
- 当前项目的完整字段和值见 `sample_data/loom_work_orders.json`。预置班组属于回放数据，系统预置资料无公网依赖。
- `judgments` 为可选的人工相关等级（0–3）。以通过时点与读取限制的可见候选为参与比较的总体。

## 排序与对账

主路为「前缀与编号」，另外两路为请求词覆盖和「接经余量」现场字段信号。每路以同分同秩处理，合并基础分为 `Σ 1/(12+rank)`。
三项业务余量各除以 `max(1, 实际值, 门槛)`。历史复核统计向 72 分先验收缩，相当于四次预先观察。
工作台同时保留召回分、排序分量、准入原因和复核指标。指标未评估时为 `null`。
快照、召回、过滤、入选按候选 ID 对账。回放摘要使用排序后的 JSON UTF-8 字节做 SHA-256。
