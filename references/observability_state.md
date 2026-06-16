# 可观测状态规范

本规范用于让 `GOAL.md` 描述清楚长跑任务如何被观察、恢复和审计。它不要求 `spec-goal` 执行实现，只要求生成的 goal 明确执行 agent 应维护哪些状态。

## 选择规则

- 短任务：如果预计一次会话即可完成，可以在 `working_memory` 中写明“不需要额外状态文件”，但仍要说明最终验证证据如何汇报。
- 中长任务：至少要求 `.goal-specs/<feature>/PLAN.md` 和 `.goal-specs/<feature>/ATTEMPTS.md`。
- 高不确定、跨模块或长时间无人值守任务：要求 `.goal-specs/<feature>/PLAN.md`、`.goal-specs/<feature>/ATTEMPTS.md`、`.goal-specs/<feature>/NOTES.md`，必要时再要求报告、截图、日志或机器可读状态文件。

## `.goal-specs/<feature>/PLAN.md`

用途：让用户和后续 agent 看到当前阶段、剩余工作和验证门。

必须包含：

- 当前目标
- 阶段清单及状态：`pending` / `in_progress` / `blocked` / `done`
- 当前正在处理的阶段
- Agent lanes（如启用）：lane 名称、owner、状态、只读/可写边界、回收目标
- 下一步
- 验证门：进入下一阶段前必须通过的检查
- 最近一次更新时间

更新时机：

- 开始实现前
- 每个阶段切换时
- 发现阻塞或调整计划时
- 最终验证前

## `.goal-specs/<feature>/ATTEMPTS.md`

用途：避免执行 agent 反复尝试同一失败方案，并保留失败证据。

必须包含：

- 尝试编号和时间
- 执行者：main agent 或具体 sub agent lane
- 假设或改动方向
- 修改过的文件或命令
- 验证命令和结果
- 失败证据或通过证据
- 后续决定：继续、回退、换方案、升级风险

更新时机：

- 每次关键实现尝试后
- 每次验证失败后
- 采用新方案前

## `.goal-specs/<feature>/NOTES.md`

用途：记录不适合放入代码注释或最终回复的上下文。

必须包含：

- 已确认事实
- 重要约束
- 用户决策
- Agent 协作决策：启用/未启用原因、sub agent lanes、禁止事项、结果回收方式
- 外部依赖或权限状态
- 残余风险

更新时机：

- 用户新增或修改需求后
- 发现隐藏约束后
- 需要交接给后续 agent 前

## 最终汇报证据

`GOAL.md` 的 `output_contract` 应要求最终回复至少包含：

- 改动或产物列表
- 已运行的验证命令及结果
- 未覆盖或未能验证的风险
- 若维护了状态文件，说明它们的最终位置和状态
