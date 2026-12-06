# 可观测状态规范

本规范用于让 `GOAL.md` 描述清楚长跑任务如何被观察、恢复和审计。它不要求 `bazinga-spec-goal` 执行实现，只要求生成的 goal 明确执行 agent 应维护哪些状态。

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
- Unknowns gates：当前阶段要收敛的 Known Unknowns / Unknown Knowns / Unknown Unknowns，以及进入下一阶段前的处理方式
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
- Unknowns Update / Deviations：是否发现新 unknown、edge case 或计划偏离；保守裁决依据或回到 SPEC 的原因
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
- Unknowns Ledger：Known Knowns、Known Unknowns、Unknown Knowns、Unknown Unknowns 的当前状态
- Deviations：执行中偏离 SPEC/PLAN 的原因、证据、保守裁决和是否需要回到 Interview / SPEC
- 执行环境与上层指令：AGENTS.md / agent guidance / runtime overlay 来源、runtime-only workflow 可用性、提交协议、验证门、禁止事项和冲突裁决
- 联网搜来源：URL、查询词、站点范围、时间范围、刷新时间、采纳事实
- GitHub 开源项目对比：GitHub 查询词、候选仓库 URL、ref/release 或访问时间、问题匹配度、核心方案/可复用思路、维护状态、许可证、采纳或不采纳理由；不足 2 个可用仓库时记录筛选过程和缺口
- Agent 协作决策：启用/未启用原因、sub agent lanes、禁止事项、结果回收方式
- 外部依赖或权限状态
- 网络或工具缺口：不可访问来源、降级方式、是否需要用户提供公开链接或时间范围
- 残余风险

更新时机：

- 用户新增或修改需求后
- 发现隐藏约束后
- 发现新 unknown、edge case、计划偏离或用户隐性偏好需要澄清时
- 联网搜命中、失效、网络失败或需要刷新时
- GitHub 候选仓库的 ref/release、维护状态、许可证或对比结论发生变化时
- 需要交接给后续 agent 前

## 最终汇报证据

`GOAL.md` 的 `output_contract` 应要求最终回复至少包含：

- 改动或产物列表
- 已运行的验证命令及结果
- 未覆盖或未能验证的风险
- 若维护了状态文件，说明它们的最终位置和状态
