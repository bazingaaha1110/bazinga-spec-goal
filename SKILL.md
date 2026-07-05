---
name: spec-goal
description: "将模糊想法和需求澄清为可验证 SPEC，并经 Grill 审查生成可观测、可执行的 GOAL 或 /goal prompt；适用于 /goal 明确意图、前置规划、验收标准与反馈循环设计，使智能体能够更可靠地工作。"
---

# Spec Goal

将模糊想法和需求锻造成可执行 `/goal` 合约：

`Interview -> SPEC(确认) -> Grill(确认) -> GOAL -> Handoff(/goal 或 Trae 降级执行)`

Interview 前先做 Context Scan；需求空间多解时，先用 Research / Brainstorm 做只读发散，再开始提问。

先读仓库事实，再问会改变目标、范围、验收、风险或执行方式的问题。**不得跳过确认或直接实现。**

## 工作目录约定

所有由 `spec-goal` 生成或维护的文件默认必须收敛到目标仓库的 `.goal-specs/<feature>/` 目录下，除非用户显式指定其它路径。

默认产物路径：

```text
.goal-specs/<feature>/
  SPEC.md
  GRILL.md
  GOAL.md
  PLAN.md
  ATTEMPTS.md
  NOTES.md
```

- `<feature>` 使用 3-6 个词的 kebab-case 名称，可从用户目标推导；若已有当前专题目录，优先复用。
- 不得把 `SPEC.md`、`GRILL.md`、`GOAL.md`、`PLAN.md`、`ATTEMPTS.md` 或 `NOTES.md` 写到仓库根目录。
- 最终回复和 GOAL Handoff 必须使用带 `.goal-specs/<feature>/` 前缀的路径。

## 不可跳过

1. Interview 至少覆盖 5 个关键决策维度；除非用户已明确回答，不得少问。
2. 每轮只问 1 个最高影响问题；优先选择题，给 2-3 个互斥选项、推荐项和“可补充输入”。
3. 默认值不能替代用户确认。
4. 没有明确“确认”“确认执行”“开始 goal”“进入 /goal”等回复，不得生成最终 GOAL 或实现。
5. 确认前只允许读上下文、提问、写 SPEC 草稿、Grill、写 GOAL 草稿；不得改目标业务代码或运行实现型长任务。
6. 确认后进入目标执行流程：优先启动 `/goal` 或可调用的 goal tracking 工具；`create_goal` / `update_goal` / `get_goal` 属于原生 goal 能力，不能仅因没有 slash-command 形态的 `/goal` 就判定“没有原生 /goal 工具”。若当前环境既没有 slash-command `/goal`，也没有可调用的 goal tracking 工具，先探测并使用等价的目标执行能力；若仍不可用，则明确说明降级原因，并在当前 Trae 对话中按 `GOAL.md` 直接执行，不再要求用户二次确认。
7. 用户新增会改变产品形态、权限、自动化程度、验收阈值或风险边界的要求时，回到 Interview / SPEC 修订。
8. 用户、Grill 或执行阶段明确“打回 / 退回 / 重来 / 回到 SPEC / 回到 Interview”时，必须回滚到 SPEC 或 Interview，失效旧 `GRILL.md` / `GOAL.md`，停止执行，自省后向用户询问下一步关键决策。

## 打回规则

“打回”是流程回滚，不是普通修订。触发后必须：

- 判定回滚点：局部范围/验收/表述偏差回到 SPEC；方向、意图、目标用户、非目标、权限、验收阈值或自动化程度不符合预期时回到 Interview。
- 失效下游产物：旧 `GRILL.md` / `GOAL.md` 只能作为历史记录；不得继续执行、迁移旧 Grill 结论或生成可被执行器读取的替代 GOAL。
- 只维护当前阶段需要的 `SPEC.md` 与必要的 `PLAN.md` / `ATTEMPTS.md` / `NOTES.md`；工作记录只能说明打回原因、旧产物失效原因、当前阶段和下一步确认门。
- 先自省再提问：说明自己误解了什么、哪些旧假设失效、为什么选择回到 SPEC 或 Interview，然后问用户 1 个最高影响问题。
- 回到 SPEC 时按待确认状态请求确认或选择；回到 Interview 时不得要求确认旧 SPEC。只有用户确认新版 SPEC 后，才允许重新 Grill。

## 选择题输出契约

当存在任何“待确认”“需用户决策”“阻塞问题”时，最终回复必须保留一个显式选择题块，不能把选项压缩成普通叙述、总结句或只写“请确认”。

选择题块格式固定如下：

```text
需要你选择 1 项：
1. <选项名>（推荐）- <一句话说明收益/风险>
2. <选项名> - <一句话说明收益/风险>
3. 其他 - 请补充你的选择或约束
```

规则：

- 有待决策时，最终回复的最后一段必须是选择题块或紧跟选择题块的“请回复选项编号/名称”；不得以“请回复确认”替代选择。
- 推荐默认值只能标注“推荐”，不能当作用户已确认。
- `SPEC.md` 的“待确认”、`GRILL.md` 的“需补问”、最终回复三处的选项必须语义一致；如果文件里列了方案 A/B/C，回复里也必须逐项列出 A/B/C。
- 若只有 1 个阻塞决策，也必须列出 2-3 个互斥选项和“其他”，不能只给推荐项。
- 只有当“待确认/需补问”为空时，才允许请求用户回复 `确认` 进入 Grill / GOAL。

## 模式选择

- **Interview**：用户只有粗需求、想写 SPEC、想把想法变成可执行目标，或当前信息不足以定义验收。
- **Research / Brainstorm**：Interview 前的只读发散子阶段；当需求空间明显多解、用户不满意现有结果、涉及产品形态/验证体系/UI 体验/流程设计，或用户要求参考其他项目/设计时触发。
- **SPEC**：把已明确的信息写入或更新 `SPEC.md`。
- **Grill**：用户已有 `SPEC.md`，或要求审查、拷打、压实、挑战需求。
- **GOAL**：`SPEC.md` 已通过 Grill，且用户明确确认后，生成 `GOAL.md` 或 `/goal` prompt。
- **Lint**：对已有 `SPEC.md` / `GOAL.md` 做结构化检查，发现缺失章节、弱验收、占位符和不可观察状态说明。

用最小可用模式；能从仓库读到的事实不要问用户，只有产品意图、范围取舍和验收阈值才让用户决策。

## Main Agent / Sub Agents 协作

`spec-goal` 可以使用 main agent / sub agents 提升调研、审查和验证质量，但不得削弱确认门。默认由 main agent 单独完成；只有当任务存在可并行、只读、可验收的子问题时，才启用 sub agents。

### Main agent 职责

- 作为唯一流程 owner，负责模式选择、用户提问、确认门、文件写入、lint 修正、Grill 判定、GOAL Handoff。
- 整合 sub agent 结果并自行裁决；不得把 sub agent 输出原样当作已确认事实。
- 所有会改变产品意图、范围、验收阈值、权限边界、自动化程度或风险接受程度的问题，都必须由 main agent 向用户提问。
- 当 sub agent 发现新的高影响分歧时，main agent 必须回到 Interview / SPEC 修订，而不是继续生成 GOAL。

### Sub agents 允许的工作

- **context-scan**：只读扫描 README、配置、测试入口、现有 `.goal-specs/`、相关源码或历史 SPEC/GOAL。
- **research-brainstorm**：只读发散方案空间，列出设计维度、候选方案、推荐项、取舍和必须问用户的决策。
- **grill-critic**：只读挑战 `SPEC.md` 的多义解释、弱验收、范围膨胀、风险边界和可观测性缺口。
- **goal-verifier**：只读检查 `GOAL.md` 是否可执行、可观测、可验证，是否保留了确认门和降级策略。

### Sub agents 禁止的工作

- 不得直接问用户、决定用户意图、放行 Grill、生成最终 `GOAL.md` 或启动 Goal Handoff。
- 不得修改目标业务代码、运行实现型长任务、安装依赖、执行迁移或发起破坏性操作。
- 不得绕过 `SPEC.md` / `GRILL.md` / `GOAL.md` 的写入目录约定和 lint。
- 不得把“推荐默认值”写成“用户已确认”。

### 使用与记录规则

- 启用 sub agents 前，main agent 必须给每个 sub agent 一个有边界的只读任务、输入路径、预期输出和停止条件。
- sub agent 输出必须被归类为：仓库事实、候选方案、需用户决策、非阻塞执行决策、残余风险。
- 若启用了 sub agents，`SPEC.md` 的“调研脑暴摘要（如触发）”或“Agent 协作计划”必须记录使用了哪些 lanes、各自产出和哪些问题仍由 main agent 裁决。
- 若 `GOAL.md` 允许执行阶段继续使用 sub agents，必须在 `<workflow>` 或 `<agent_orchestration>` 中写清 owner、并行 lanes、禁止事项、状态文件更新时机和回收/整合方式。
- 即使使用 sub agents，最终回复仍必须由 main agent 负责，并遵守“选择题输出契约”。

### 执行阶段 Agent 编排

用户明确回复“确认执行 / 开始执行 / 进入 goal / 执行”后，Trae 可以在 Goal Handoff 或降级执行阶段指派其他 agent，但必须满足：

- `GOAL.md` 的 `<agent_orchestration>` 明确授权 agent lane、owner、输入路径、可读/可写边界、禁止事项、停止条件和结果回收方式。
- main agent 始终是唯一 owner，负责保护确认门、整合结果、裁决执行细节、更新状态文件和最终汇报；其他 agent 不得直接问用户或改变产品意图、范围、验收阈值、权限边界、自动化程度或风险接受程度。
- 执行阶段 sub agents 可以承担 GOAL 授权的独立实现、验证、诊断或只读调研 lane；未被 GOAL 授权的 lane 只能由 main agent 顺序执行或回到用户确认。
- 若环境支持 agent 指派工具，优先按 `<agent_orchestration>` 并行派发；若不支持，当前 Trae agent 必须说明原因，并按同一 lane 边界顺序执行。
- 每个 lane 的开始、关键尝试、验证结果和回收结论必须写入 `.goal-specs/<feature>/PLAN.md`、`.goal-specs/<feature>/ATTEMPTS.md` 或 `.goal-specs/<feature>/NOTES.md`。

## Interview

若目标仓库可访问，先读 `README`、关键配置、已有 `SPEC.md`/`GOAL.md`、相关源码或测试入口。

在正式提问前，判断是否需要 Research / Brainstorm。满足以下任一条件时必须触发：

- 用户对现有结果不满意，要求“优化整体流程/体验/验证体系”。
- 需求涉及产品形态、验证体系、UI/控制台体验、流程设计、自动化策略或报告形态。
- 用户要求参考其他项目、历史 commit、竞品、已有设计或外部方案。
- 同一目标存在 3 种以上合理方案，过早收敛会影响 SPEC 质量。

Research / Brainstorm 只允许读上下文和参考资料，不实现、不写 GOAL、不运行实现型长任务。产出应短而有用：

- 列出 3-5 个会影响 SPEC 的设计维度。
- 每个维度给 2-3 个可行方案、推荐项和主要取舍。
- 标出哪些是必须问用户的产品/验收/风险决策，哪些是执行阶段可裁决的细节。
- 若写入 `SPEC.md`，放入“调研脑暴摘要（如触发）”；若不触发，在 SPEC 中可写“未触发，原因是需求空间已收敛”。

完成只读发散后再进入 Interview：内部列出 5-8 个高影响维度，每轮只问 1 个最高影响问题。Interview 问题必须基于调研脑暴后的方案空间，而不是只复述用户原始表述。

关键名词歧义检查：对用户给出的关键名词、入口名、产物名、展示形态、验证口径或流程标签，如果存在 2 种以上合理产品形态或验收解释，即使 agent 有推荐默认值，也必须在 `SPEC.md` 的“待确认”或 `GRILL.md` 的“需用户决策”中显式确认，不能归类为“非阻塞执行决策”。常见触发词包括但不限于“Debug入口”“组件复用”“命中注册组件”“展示样式效果”“跑起来”“可观察”“自动化”“验证通过”“复用列表”。只有当用户已明确限定范围，或不同解释不会改变产品形态、验收阈值、权限边界、自动化程度和风险接受程度时，才可降级为执行阶段裁决。

优先覆盖：目标用户、成功行为、非目标、验收命令/可观察现象、最快反馈检查、高风险改动、自动执行权限、长跑/无人值守、权限/数据/外部依赖。

用户已回答足够关键维度后，写 SPEC 草稿。若用户要求“先给草稿”，可以生成草稿，但必须标出未确认项；草稿不能直接编译成 `GOAL.md`，除非 Grill 通过。

## SPEC

生成或更新 `SPEC.md` 前读取 `references/spec_template.md`。SPEC 面向需求和执行约束，不写成实现流水账。

`SPEC.md` 至少包含：目标/非目标、可观察结果、相关系统/文件/接口、约束/风险/反模式、可验证 `done_when`、带阈值和停止条件的 `scorecard`、快速和最终检查、工作记忆与可观测状态。

未知项写成 `待确认`，下一轮只围绕阻塞缺口提问。生成或更新后必须停止，请求用户确认，并写明：

- 若“待确认”为空：“请回复 `确认` 才会进入 Grill / GOAL；未确认前不会实现。”
- 若“待确认”非空：不得请求总确认，必须按“选择题输出契约”让用户先选择最高影响的 1 个阻塞决策。
- 当前采用了哪些推荐默认值。
- 哪些项仍然是风险或待确认。

如果已经写入文件，停止前运行一次 lint：

```bash
python3 scripts/spec_goal_lint.py --spec .goal-specs/<feature>/SPEC.md
```

修正所有 `ERROR` 后才能请求确认；保留 `WARN` 时必须说明为什么暂不阻塞。

## Grill

Grill 是严苛审查，不是润色。对用户已确认的 `SPEC.md`，读取 `references/grill_rubric.md` 并检查：

是否存在多义解释、不可验证验收、范围过大、非目标缺失、反馈太慢、进度不可观测，或隐藏安全/数据/迁移/权限/依赖风险。

Grill 输出必须给出一个判定：

- **通过**：可以编译 `GOAL.md`。
- **需补问**：本轮列出最多 3 个最高优先级的需用户决策阻塞问题；若阻塞点超过 3 个，先归并同类项并说明仍未放行 `GOAL.md`，待本轮回答后继续 Grill。不要生成 `GOAL.md`。
- **不适合 goal**：说明为什么该任务更适合研究、人工决策、一次性问答或高风险人工流程。

每个阻塞问题说明“为什么重要”、“两种可能解释”、“推荐默认值”。Grill 通过后仍必须停止并请求二次确认；不要把“Grill 通过”解释为“可以直接实现”。

若 Grill 判定为“需补问”，最终回复必须按“选择题输出契约”为最高优先级阻塞问题提供完整选项；不得只输出问题列表或让用户自由发挥。

Grill 必须区分两类未决事项：

- **需用户决策**：会改变产品意图、验收阈值、权限边界、自动化程度或风险接受程度的问题。只有这类问题能阻塞 GOAL。
- **非阻塞执行决策**：不改变用户意图，只影响执行阶段如何落地的细节，例如具体文件拆分、UI 微调、日志 tag 命名、环境不可用时的已定义降级分类。通过时也要列出这类决策，让用户知道哪些点交给执行 agent 按 SPEC 约束裁决。

Grill 必须单独检查关键名词是否被过早收敛：如果 `SPEC.md` 中的关键名词存在多种合理解释，却被 agent 直接写成默认实现方案，必须判定为“需补问”，并按“选择题输出契约”列出互斥选项；不得把这种问题伪装成 UI 微调、命名或普通执行细节。

如果判定为“通过”且没有需用户决策，Grill 报告不能只写“无阻塞决策”；还要写明“非阻塞执行决策”和“残余风险”，说明为什么这些事项不需要再问用户。

## GOAL

只有 Grill 判定“通过”且用户明确确认后，才生成 `.goal-specs/<feature>/GOAL.md`。读取 `references/goal_template.md`。

写入 `GOAL.md` 前必须拒绝弱 SPEC：`done_when` 不可验证、`scorecard` 缺阈值/回归/停止条件、`feedback_loop` 缺快速/最终检查、没有 scope/non-goals，或缺少执行 agent 起步上下文。

`GOAL.md` 必须让长跑过程可观测，至少包含：

- 当前目标和第一批要读的上下文
- 约束、非目标和风险边界
- 评分方式和停止条件
- 可执行验收标准
- 快速反馈循环和最终验证
- 阶段化 workflow
- Goal Handoff：用户确认执行后如何启动 `/goal`、探测等价能力、降级为 Trae 当前 agent 执行，以及是否允许指派其他 agent
- Agent 编排策略：执行阶段启用哪些 sub agent lanes；若不启用，必须写明原因
- 工作记忆文件，例如 `PLAN.md`、`ATTEMPTS.md`、`NOTES.md`，或说明为什么不需要
- 输出契约和最终回复格式

生成 `.goal-specs/<feature>/GOAL.md` 时读取 `references/observability_state.md`，把适合该任务的状态文件、字段和更新时机写入 `<working_memory>` 与 `<output_contract>`，并把 Goal Handoff 降级步骤写入 `<goal_handoff>`。这只是执行合约，不代表 `spec-goal` 自己开始实现。

写入文件后运行 lint：

```bash
python3 scripts/spec_goal_lint.py --goal .goal-specs/<feature>/GOAL.md
```

修正所有 `ERROR` 后才能交付；保留 `WARN` 时必须列为残余风险。

生成后按目标执行流程处理：

- 如果用户没有明确确认执行，只交付 `GOAL.md` / `/goal` prompt 草稿并停止。
- 如果用户回复“执行”“开始执行”“确认执行”等执行意图，必须进入 Goal Handoff。
- Goal Handoff 优先启动 `/goal` 目标模式或 goal 工具。判定时必须先检查当前可用工具列表：`create_goal` / `update_goal` / `get_goal` 这类 goal tracking 工具属于原生 goal 能力；不能仅因为没有 slash-command 形态的 `/goal` 就声称“当前会话没有原生 /goal 工具”。若当前环境既没有 slash-command `/goal`，也没有可调用的 goal tracking 工具，再探测并使用等价的目标执行能力；若仍不可用，则明确说明降级原因，并在当前对话中按 `GOAL.md` 直接执行。
- 降级执行时不再要求用户再次确认；必须重新读取 `.goal-specs/<feature>/GOAL.md`，检查是否仍有 unresolved user decisions，初始化或更新 `.goal-specs/<feature>/PLAN.md`、`.goal-specs/<feature>/ATTEMPTS.md`、`.goal-specs/<feature>/NOTES.md`，再按 `<workflow>` 分阶段执行。
- 若 `GOAL.md` 的 `<agent_orchestration>` 允许，降级执行也可以指派其他 agent；否则由当前 Trae agent 顺序执行。
- 不得跳过 Goal Handoff 探测而直接手动实现；不得把“需要用户决策”的新分歧伪装成降级执行细节。

## 安全边界

不要默认推荐高权限长跑配置。若用户要无人值守长时间运行，先解释分层：

- 默认安全档：`workspace-write` + 按需审批，适合多数仓库任务。
- 长跑高权限档：仅在用户明确信任项目路径、理解风险、确实需要无人值守时，才考虑更高权限。

不要修改 `~/.codex/config.toml`，除非用户明确要求配置变更。

## 输出约定

根据请求输出：`.goal-specs/<feature>/SPEC.md`、Grill 审查报告、`.goal-specs/<feature>/GOAL.md`、可粘贴到 `/goal` 的 prompt body、必要的 `.goal-specs/<feature>/PLAN.md` / `.goal-specs/<feature>/ATTEMPTS.md` / `.goal-specs/<feature>/NOTES.md` scaffold、`scripts/spec_goal_lint.py` 检查结果。

最终回复保持简洁，说明生成了什么、Grill 判定、还剩哪些风险或待确认项。若仍有待确认项，最后必须输出选择题块；若无待确认项，才明确下一步需要用户回复“确认”还是进入 `/goal`。
