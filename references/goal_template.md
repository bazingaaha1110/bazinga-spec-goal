# GOAL.md 模板

使用下面 XML block body 生成 `.goal-specs/<feature>/GOAL.md`。文件中只保存 XML 内容，不要额外写 `/goal` 命令行，除非用户明确要求可粘贴命令 transcript。

```xml
<goal>
[交付物。具体、可衡量、面向结果，而不是过程描述。]
</goal>

<context>
[执行 agent 第一轮必须读取的文件、目录、系统、测试入口；如果未知，给出 rg/rg --files 等发现命令。]
</context>

<constraints>
[架构约束、非目标、风险边界、禁止的捷径和反模式。]
</constraints>

<scorecard>
[进度评分方式：主指标或检查表、通过阈值、回归检查、评分命令或检查路径、停止条件。]
</scorecard>

<done_when>
[用户已确认的完成条件。每项都必须对应命令、文件产物或可观察行为。]
</done_when>

<feedback_loop>
[快速迭代检查：命令/步骤、预期耗时、运行节奏、代表性说明，以及最终或升级检查。]
</feedback_loop>

<workflow>
[阶段化执行顺序：探索、确认计划、实现、快速验证、修正、最终验证。标出可并行读取和验证门。]
</workflow>

<goal_handoff>
[用户回复“确认执行 / 开始执行 / 进入 goal / 执行”后的执行入口：优先启动原生 /goal 或 goal tool；create_goal / update_goal / get_goal 这类 goal tracking 工具属于原生 goal 能力，不能仅因没有 slash-command /goal 就判定不可用。若 slash-command /goal 与 goal tracking 工具都不可用，再探测 Trae 等价目标执行能力；若仍不可用，说明降级原因，并在当前 Trae 对话中按本 GOAL.md 直接执行，不再要求用户二次确认。降级执行前必须重新读取 GOAL.md，检查 unresolved user decisions，初始化或更新 PLAN.md / ATTEMPTS.md / NOTES.md；如 agent_orchestration 授权，可指派其他 agent，否则当前 Trae agent 顺序执行。]
</goal_handoff>

<agent_orchestration>
[必填。若执行阶段允许使用 sub agents，写明 main agent owner、可并行 lanes、每个 lane 的只读/可写边界、禁止事项、状态文件更新时机、结果回收方式；若不启用，写“不启用 sub agents，原因是任务足够窄”。]
</agent_orchestration>

<working_memory>
[长任务需要维护的状态文件，例如 `.goal-specs/<feature>/PLAN.md`、`.goal-specs/<feature>/ATTEMPTS.md`、`.goal-specs/<feature>/NOTES.md`；写明每个文件的用途、必须字段和更新时机。短任务可说明不需要及原因。参考 references/observability_state.md。]
</working_memory>

<verification_loop>
[最终验证命令、手动检查、失败时如何回退到更小检查。]
</verification_loop>

<execution_rules>
[稳定执行规则：先读上下文、保护用户改动、优先 rg、使用 patch 工具、先跑 focused tests 再跑 broad tests、不扩大范围、不掩盖失败。]
</execution_rules>

<output_contract>
[最终必须存在的文件/产物、最终回复格式、完成信号、验证证据、未验证项披露要求；若维护状态文件，说明最终状态文件位置和状态。]
</output_contract>
```

## 编译规则

- `SPEC.md` 的目标映射到 `<goal>`。
- 相关文件、模块、发现命令映射到 `<context>`。
- 非目标、约束、风险和反模式映射到 `<constraints>`。
- scorecard 原样压实到 `<scorecard>`。
- 验收条件映射到 `<done_when>`。
- 快速检查和最终检查映射到 `<feedback_loop>` 与 `<verification_loop>`。
- 执行阶段映射到 `<workflow>`。
- Goal Handoff 和 Trae 降级执行策略映射到必填 `<goal_handoff>`。
- 如果 SPEC 启用了 Agent 协作计划，映射到 `<agent_orchestration>`；不启用时写明不启用原因。
- 可观测状态和长期记录映射到 `<working_memory>`。
- `SPEC.md` 的工作记忆与可观测性映射到 `<working_memory>` 和 `<output_contract>`；字段要求和更新时机参考 `references/observability_state.md`。

## 默认执行规则

可放入 `<execution_rules>`：

- 开始前检查 git status，理解并保护无关用户改动。
- 先读 `.goal-specs/<feature>/SPEC.md`、`.goal-specs/<feature>/GOAL.md` 中列出的上下文，再实现。
- 搜索优先使用 `rg`。
- 手工编辑优先使用运行时 patch 工具。
- 每次关键改动后运行快速反馈检查。
- 失败时记录证据，不要反复尝试同一方案。
- 先跑聚焦验证，再跑完整验证。
- 若使用 sub agents，main agent 仍是唯一 owner；sub agents 只能执行 GOAL 明确授权的 bounded lanes，结果必须回收到工作记忆后再由 main agent 裁决。
- 不扩大范围，不新增依赖，除非 GOAL 明确允许。
- 按 `<working_memory>` 的要求维护状态文件；验证失败和阶段切换必须更新状态。
- 最终回复必须说明验证证据和未覆盖风险。

## 默认 Goal Handoff 规则

必须放入 `<goal_handoff>`：

- 用户未明确回复“确认执行 / 开始执行 / 进入 goal / 执行”时，只交付 GOAL，不开始实现。
- 用户确认执行后，优先启动原生 `/goal` 或 goal tool。
- 启动前必须检查当前可用工具列表：`create_goal` / `update_goal` / `get_goal` 这类 goal tracking 工具属于原生 goal 能力；不能仅因为没有 slash-command 形态的 `/goal` 就声称“当前会话没有原生 /goal 工具”。
- 若当前 Trae 环境既没有 slash-command `/goal`，也没有可调用的 goal tracking 工具，才探测等价目标执行能力。
- 若仍不可用，声明降级为当前 Trae agent 按 `.goal-specs/<feature>/GOAL.md` 直接执行；该降级不需要用户再次确认。
- 降级执行前检查 `GOAL.md` 是否仍有 unresolved user decisions；如有，停止并回到用户决策。
- 初始化或更新 `.goal-specs/<feature>/PLAN.md`、`.goal-specs/<feature>/ATTEMPTS.md`、`.goal-specs/<feature>/NOTES.md`，并在阶段切换、验证失败、agent lane 回收和最终验证前更新。
- 如果 `<agent_orchestration>` 授权且当前环境支持指派其他 agent，可由 main agent 派发 bounded lanes；否则由当前 Trae agent 按同一边界顺序执行。

## Lint 规则

写入 `GOAL.md` 后运行：

```bash
python3 scripts/spec_goal_lint.py --goal .goal-specs/<feature>/GOAL.md
```

修正所有 ERROR；若保留 WARN，最终回复必须说明它为什么不阻塞执行。
