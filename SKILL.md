---
name: spec-goal
description: "将模糊想法和需求澄清为可验证 SPEC，并经 Grill 审查生成可观测、可执行的 GOAL 或 /goal prompt；适用于 /goal 明确意图、前置规划、验收标准与反馈循环设计，使智能体能够更可靠地工作。"
---

# Spec Goal

将模糊想法和需求锻造成可执行 `/goal` 合约：

`Context Scan -> Unknowns Pass -> Research/Brainstorm -> Interview -> SPEC(确认) -> Grill(确认) -> GOAL -> Handoff(/goal 或 Trae 降级执行)`

Interview 前先做 Context Scan 和 Unknowns Pass：本地仓库事实优先；联网搜和知识搜能力默认开启，按相关性自动补充，跳过时必须记录原因；同时读取目标仓库或用户消息提供的 `AGENTS.md` / agent guidance / runtime overlay，抽取执行协议、验证门和 workflow 能力边界；把已知事实、待决问题、隐性偏好和潜在盲区写成可追踪清单；需求空间多解时，先用 Research / Brainstorm 做只读发散，再开始提问。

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
  prototypes/   # 可选，仅用于澄清 Unknown Knowns 的低保真草稿，不是业务实现
```

- `<feature>` 使用 3-6 个词的 kebab-case 名称，可从用户目标推导；若已有当前专题目录，优先复用。
- 不得把 `SPEC.md`、`GRILL.md`、`GOAL.md`、`PLAN.md`、`ATTEMPTS.md` 或 `NOTES.md` 写到仓库根目录。
- 最终回复和 GOAL Handoff 必须使用带 `.goal-specs/<feature>/` 前缀的路径。

## Context Scan / 联网搜 / 知识搜

Context Scan 是 Interview 前的只读阶段，用于减少无效提问；它不能替代用户确认门，也不能启动实现。先读本地仓库事实，再默认判定联网搜和知识搜是否相关；命中触发条件时自动执行，跳过时必须写明本地上下文为何足够收敛。

### Agent guidance / Runtime 契约扫描

每次 Context Scan 还必须做一次只读的执行环境扫描，用来把仓库级 agent 协议和当前会话能力写入 SPEC/GOAL，而不是留给执行 agent 猜测。

- **读取范围**：目标仓库根目录或上级目录中的 `AGENTS.md`、`CLAUDE.md`、`.codex` / `.agents` / `.omx` 中可见的只读说明、用户消息内粘贴的 agent guidance、以及当前会话可用的 goal/sub-agent/tool 能力。找不到时必须记录“未发现”或权限缺口。
- **提取内容**：模式/技能触发规则、确认门、可用与 runtime-only workflow、sub agent 使用边界、验证顺序、提交信息协议、禁止新增依赖/破坏性操作/高权限长跑等约束。
- **冲突处理**：仓库级 autonomy 或 runtime 指令不能覆盖 `spec-goal` 的用户确认门。若上层指令与 `spec-goal` 冲突，按系统/用户/skill 优先级裁决并记录；若裁决会改变目标、权限、验收或风险接受程度，回到 Interview 让用户选择。
- **Runtime-only 能力**：例如 OMX `$team`、`$ralph`、`$autopilot` 等，只有在当前会话确实具备对应 runtime 时，才能写成 GOAL Handoff 的主入口；否则只能写成“可选/不可用”，并优先使用原生 goal tool、可用 sub agent 或当前 agent 降级执行。
- **记录位置**：`SPEC.md` 必须写入“执行环境与上层指令”，`GOAL.md` 必须写入 `<runtime_contract>`。若外部参考链接（例如 X article）不可访问，只记录 URL、访问时间、失败形态和缺口，不得推断正文观点。

### 默认开启与触发条件

- **默认开启**：每次 Interview 前都必须对联网搜和知识搜做一次相关性判定。匹配任一触发条件时自动执行，不需要向用户预先确认；不触发时也要记录跳过原因。默认开启不是无差别全网/全飞书扫描，仍必须遵守最小必要、只读和权限边界。
- **联网搜**：需求依赖外部 SDK/API/平台规则、竞品或公开资料、实时变化信息，用户要求参考外部方案，或本地仓库无法解释关键约束时触发。优先官方文档、标准、源码仓库、发布说明等一手来源；必须记录查询词、来源 URL、访问时间和哪些结论仍可能过期。
- **知识搜**：需求可能已有组织内部上下文、历史讨论、需求文档、项目群、owner 或组织架构线索时触发。优先使用当前用户身份可见的飞书消息、飞书文档/云空间搜索、通讯录或原生 OpenAPI 探索；权限不足、工具缺失或搜索不可用时必须记录缺口，不得用猜测补齐。
- **不触发**：纯本地窄改、无外部/内部上下文依赖，且仓库事实足够定义 SPEC 时，可以写“未触发，原因是需求空间已由本地上下文收敛”。

### 知识搜优先级

按最小必要、只读、可审计原则检索，不能发送消息、改文档权限、批量下载敏感内容或扩大到无关私人内容。

1. **用户个人可见消息与文档**：用户提供的飞书链接、用户自己可见/创建/近期编辑的文档、个人收藏或与关键词直接相关的私聊/消息优先。能通过仓库名、feature 名、用户原话、时间范围收敛时必须先收敛再搜。
2. **需求群 / 项目群**：搜索与需求、项目、仓库或 feature 名相关的群聊、话题、消息、置顶或文件线索；记录群名或 chat_id、关键词、时间范围和命中摘要。
3. **组织架构 / owner 线索**：用通讯录解析人员、部门、邮箱或 open_id；若需要部门树、按部门列人或组织架构图且现有技能不覆盖，先用飞书 OpenAPI 探索原生接口。不可用时记录为权限/能力缺口。
4. **更广泛可见知识库**：在团队 Wiki、共享云空间、公开可见文档中补充检索，只采纳与目标直接相关的事实，并标注来源优先级低于前 3 类。

### 记录规则

如果触发联网搜或知识搜，`SPEC.md` 必须在“外部与知识来源（如触发）”或“相关上下文”中记录：

- 来源类型：`web` / `lark_im` / `lark_doc` / `lark_drive` / `lark_contact` / `lark_openapi` / `local`。
- 查询范围：关键词、URL/token、chat_id/群名、文档标题、人员或部门、时间范围。
- 采纳事实：哪些事实进入 SPEC，哪些只是候选方案。
- 缺口与降级：权限不足、工具不可用、无命中、结果过旧或需要用户提供链接/群名。

不得把搜索结果写成用户已确认的产品意图；联网搜和知识搜只补充事实、方案和风险，凡会改变目标、范围、验收阈值、权限或自动化程度的结论仍必须进入待确认。

## Unknowns Pass / 盲点扫描

Unknowns Pass 是 Interview 前的只读澄清阶段，用来把“agent 可能会猜”的地方显性化。它不能替代用户确认，也不能启动实现；它只产出 `SPEC.md` 的“未知清单 / Unknowns Ledger”和后续 Interview 问题。

必须按四类记录：

- **Known Knowns / 已知已知**：用户明确说过、仓库事实已验证、外部/知识来源已采纳的事实。
- **Known Unknowns / 已知未知**：用户或仓库已经暴露但尚未决策的问题，通常进入“待确认”或 Grill “需用户决策”。
- **Unknown Knowns / 隐性已知**：用户可能“看到才知道对不对”的偏好或经验，例如视觉风格、交互手感、报告形态、命名口径、业务默认值。若会改变产品形态或验收阈值，必须通过选择题、reference 或 prototype 澄清。
- **Unknown Unknowns / 未知未知**：agent 通过 blindspot pass 发现的盲区，例如不熟悉模块、历史方案、隐藏数据/权限/迁移风险、平台限制、模型默认实现可能不适配当前仓库。

触发规则：

- 每次 Interview 前都必须做一次轻量 Unknowns Pass，并在 `SPEC.md` 记录四类未知；若某类为空，写明“未发现”和依据。
- 当任务涉及新领域/新模块、产品形态、UI/体验、验证体系、自动化策略、外部平台、跨团队上下文、或用户表达“不确定/看看/优化/参考”时，必须升级为 **Blind Spot Pass**：主动搜索代码库、历史 SPEC/GOAL、外部/知识来源或参考实现，列出 3-8 个最可能影响方向的盲点。
- 当存在 Unknown Knowns 时，优先让用户提供 reference；如果 reference 不足且不会触碰业务代码，可以在 `.goal-specs/<feature>/prototypes/` 下建议或生成一次性低保真 artifact 草稿用于反应偏好。prototype 只能帮助澄清，不得作为业务实现或绕过确认门。
- 如果同一目标有 3 种以上合理方案，或 agent 无法判断“好”的标准，必须先 Brainstorm / prototype / reference 对齐，再问最高影响问题。

执行阶段回收：

- `GOAL.md` 必须写入 `<unknowns_handling>`：执行 agent 遇到新 unknown、edge case 或计划偏离时，如何记录、何时保守裁决、何时回到 Interview / SPEC。
- 只有不改变产品意图、范围、验收阈值、权限边界或风险接受程度的偏离，执行 agent 才能选择保守方案继续；必须在 `NOTES.md` 的 `Deviations` 或 `ATTEMPTS.md` 记录原因和证据。
- 会改变目标、产品形态、权限、自动化程度、验收阈值或风险接受程度的未知，必须停止执行并回到 Interview / SPEC 修订。

## 不可跳过

1. Interview 至少覆盖 5 个关键决策维度；除非用户已明确回答或仓库事实已收敛并记录，不得少问。
2. 每轮只问 1 个最高影响问题；优先选择题，给 2-3 个互斥选项、推荐项和“可补充输入”。
3. 默认值不能替代用户确认。
4. 没有明确“确认”“确认执行”“开始 goal”“进入 /goal”等回复，不得生成最终 GOAL 或实现。
5. 确认前只允许读上下文、提问、写 SPEC 草稿、Grill、写 GOAL 草稿，以及在 `.goal-specs/<feature>/prototypes/` 写澄清 Unknown Knowns 的低保真草稿；不得改目标业务代码或运行实现型长任务。
6. 确认后进入目标执行流程：优先启动 `/goal` 或可调用的 goal tracking 工具；`create_goal` / `update_goal` / `get_goal` 属于原生 goal 能力，不能仅因没有 slash-command 形态的 `/goal` 就判定“没有原生 /goal 工具”。若 `GOAL.md` 或用户确认中点名了具体 workflow skill（例如 `/bazinga-coding <feature>`），必须先把该 skill 作为等价执行入口启动或明确 handoff，不能跳过点名 workflow 直接手工实现；只有 slash-command `/goal`、goal tracking 工具和点名 workflow 都不可用时，才探测其它等价目标执行能力；若仍不可用，则明确说明降级原因，并在当前 Trae 对话中按 `GOAL.md` 直接执行，不再要求用户二次确认。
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

## Interview 完成门

Interview 不是用户回答 1 个选项就结束。每次准备把 `SPEC.md` 的“待确认”写成“无”、请求用户回复“确认”、进入 Grill 或生成 GOAL 前，必须先通过完成门：

1. 在 `SPEC.md` 写入“Interview 覆盖状态”。
2. 至少 5 个关键决策维度状态为“已确认”“仓库事实已收敛”或“不适用且不影响目标/验收/权限/风险”；只记录推荐默认值不算完成。
3. 覆盖维度必须从以下类型中选择：目标用户、成功行为、非目标、验收命令/可观察现象、最快反馈检查、高风险改动、自动执行权限、长跑/无人值守、权限/数据/外部依赖、执行入口/agent 编排、质量门强度。
4. “Interview 覆盖状态”中只要仍有会改变产品意图、范围、验收阈值、权限边界、自动化程度或风险接受程度的 `待确认`，就不得把“待确认”总节写成“无”。
5. 用户回答某个选择题后，只能更新对应维度；除非完成门已满足，否则必须继续问下一个最高影响问题。
6. 如果发现自己已过早清空“待确认”或请求总确认，必须回到 Interview：说明误判、标记旧假设失效、修订 `SPEC.md` 的“Interview 覆盖状态”和“待确认”，再问 1 个最高影响问题。

## 模式选择

- **Interview**：用户只有粗需求、想写 SPEC、想把想法变成可执行目标，或当前信息不足以定义验收。
- **Unknowns Pass**：Interview 前的只读盲点扫描；每次都触发，任务高不确定时升级为 Blind Spot Pass，输出四类未知并决定是否需要 reference/prototype/Brainstorm。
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
- **blindspot-pass**：只读识别 Known Knowns / Known Unknowns / Unknown Knowns / Unknown Unknowns，输出会影响 SPEC 的盲点、reference/prototype 需求和必须问用户的问题。
- **web-research**：只读联网搜外部 SDK/API/标准/竞品/公开资料，输出来源 URL、访问时间、采纳事实、过期风险和需用户决策。
- **knowledge-search**：只读检索飞书消息、飞书文档/云空间、通讯录或组织架构线索，按“用户个人可见消息与文档 -> 需求群 / 项目群 -> 组织架构 / owner -> 更广泛知识库”的优先级输出命中、缺口和风险。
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
- sub agent 输出必须被归类为：仓库事实、外部/知识来源事实、候选方案、需用户决策、非阻塞执行决策、权限或能力缺口、残余风险。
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

若目标仓库可访问，先读 `README`、关键配置、已有 `SPEC.md`/`GOAL.md`、相关源码或测试入口；再按 Context Scan 默认开启规则判定并执行联网搜或知识搜。搜索结果只能作为事实和方案输入，不能替代用户确认。

正式提问前必须完成 Unknowns Pass：把用户原话、仓库事实、外部/知识来源、agent guidance 和当前会话能力归类为四类未知。对 Unknown Knowns 和 Unknown Unknowns，先判断是否需要 reference、prototype、Blind Spot Pass 或 Brainstorm；若需要，完成只读发散后再问用户。

在正式提问前，判断是否需要 Research / Brainstorm。满足以下任一条件时必须触发：

- 用户对现有结果不满意，要求“优化整体流程/体验/验证体系”。
- 需求涉及产品形态、验证体系、UI/控制台体验、流程设计、自动化策略或报告形态。
- 用户要求参考其他项目、历史 commit、竞品、已有设计或外部方案。
- 用户要求或上下文明示参考飞书消息、飞书文档、需求群、owner、组织架构、公开网络资料或最新平台规则。
- 同一目标存在 3 种以上合理方案，过早收敛会影响 SPEC 质量。
- Unknowns Pass 暴露 Unknown Knowns 或 Unknown Unknowns，且这些未知会影响产品形态、验收阈值、权限边界、自动化程度或风险接受程度。

Research / Brainstorm 只允许读上下文和参考资料，不实现、不写 GOAL、不运行实现型长任务。产出应短而有用：

- 列出 3-5 个会影响 SPEC 的设计维度。
- 每个维度给 2-3 个可行方案、推荐项和主要取舍。
- 标出哪些是必须问用户的产品/验收/风险决策，哪些是执行阶段可裁决的细节。
- 若写入 `SPEC.md`，放入“调研脑暴摘要（如触发）”和“外部与知识来源（如触发）”；若不触发，在 SPEC 中可写“未触发，原因是需求空间已收敛”。

完成只读发散后再进入 Interview：内部列出 5-8 个高影响维度，并把状态写入 `SPEC.md` 的“Interview 覆盖状态”；每轮只问 1 个最高影响问题。Interview 问题必须基于调研脑暴后的方案空间，而不是只复述用户原始表述。

关键名词歧义检查：对用户给出的关键名词、入口名、产物名、展示形态、验证口径或流程标签，如果存在 2 种以上合理产品形态或验收解释，即使 agent 有推荐默认值，也必须在 `SPEC.md` 的“待确认”或 `GRILL.md` 的“需用户决策”中显式确认，不能归类为“非阻塞执行决策”。常见触发词包括但不限于“Debug入口”“组件复用”“命中注册组件”“展示样式效果”“跑起来”“可观察”“自动化”“验证通过”“复用列表”。只有当用户已明确限定范围，或不同解释不会改变产品形态、验收阈值、权限边界、自动化程度和风险接受程度时，才可降级为执行阶段裁决。

优先覆盖：目标用户、成功行为、非目标、验收命令/可观察现象、最快反馈检查、高风险改动、自动执行权限、长跑/无人值守、权限/数据/外部依赖。

用户已回答足够关键维度后，写 SPEC 草稿。若用户要求“先给草稿”，可以生成草稿，但必须标出未确认项；草稿不能直接编译成 `GOAL.md`，除非 Grill 通过。

## SPEC

生成或更新 `SPEC.md` 前读取 `references/spec_template.md`。SPEC 面向需求和执行约束，不写成实现流水账。

`SPEC.md` 至少包含：目标/非目标、可观察结果、相关系统/文件/接口、外部与知识来源缺口（如触发）、约束/风险/反模式、可验证 `done_when`、带阈值和停止条件的 `scorecard`、快速和最终检查、工作记忆与可观测状态。
同时必须包含“执行环境与上层指令”：列出已读取的 agent guidance、runtime-only workflow 可用性、提交/验证协议、禁止事项、以及和 `spec-goal` 确认门的冲突裁决。
同时必须包含“未知清单 / Unknowns Ledger”：列出四类未知、哪些已收敛、哪些进入待确认、哪些交给执行阶段保守裁决、哪些需要 reference/prototype 或执行中回收。

未知项写成 `待确认`，下一轮只围绕阻塞缺口提问。生成或更新后必须停止，请求用户确认，并写明：

- 写入或更新“Interview 覆盖状态”；若完成门不满足，不得请求总确认。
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

是否存在多义解释、不可验证验收、范围过大、非目标缺失、反馈太慢、进度不可观测，外部/知识来源缺失或过期，或隐藏安全/数据/迁移/权限/依赖风险。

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
如果 `SPEC.md` 没有记录“执行环境与上层指令”，或 runtime-only workflow 被写成无条件可用，也必须拒绝生成 GOAL，先回到 SPEC 修订。
如果 `SPEC.md` 没有记录“未知清单 / Unknowns Ledger”，或 Unknown Knowns / Unknown Unknowns 被直接写成默认实现，也必须拒绝生成 GOAL，先回到 Interview / SPEC 修订。

`GOAL.md` 必须让长跑过程可观测，至少包含：

- 当前目标和第一批要读的上下文
- 执行环境与上层指令：AGENTS/agent guidance、runtime-only workflow 可用性、提交协议、验证门、禁止事项和冲突裁决
- Unknowns handling：四类未知、执行中发现新未知/偏离计划时的记录位置、保守裁决边界和回到 SPEC 的条件
- 如果 SPEC 依赖联网搜或知识搜，执行前要刷新对应来源并记录查询范围、命中、缺口和过期风险
- 约束、非目标和风险边界
- 评分方式和停止条件
- 可执行验收标准
- 快速反馈循环和最终验证
- 阶段化 workflow
- Goal Handoff：用户确认执行后如何启动 `/goal`、探测等价能力、降级为 Trae 当前 agent 执行，以及是否允许指派其他 agent
- Agent 编排策略：执行阶段启用哪些 sub agent lanes；若不启用，必须写明原因
- 工作记忆文件，例如 `PLAN.md`、`ATTEMPTS.md`、`NOTES.md`，或说明为什么不需要
- 输出契约和最终回复格式；高不确定或高风险任务要包含 explainer / quiz / review checklist 中至少一种理解确认方式

生成 `.goal-specs/<feature>/GOAL.md` 时读取 `references/observability_state.md`，把适合该任务的状态文件、字段和更新时机写入 `<working_memory>` 与 `<output_contract>`，并把 Goal Handoff 降级步骤写入 `<goal_handoff>`。这只是执行合约，不代表 `spec-goal` 自己开始实现。

写入文件后运行 lint：

```bash
python3 scripts/spec_goal_lint.py --goal .goal-specs/<feature>/GOAL.md
```

修正所有 `ERROR` 后才能交付；保留 `WARN` 时必须列为残余风险。

生成后按目标执行流程处理：

- 如果用户没有明确确认执行，只交付 `GOAL.md` / `/goal` prompt 草稿并停止。
- 如果用户回复“执行”“开始执行”“确认执行”等执行意图，必须进入 Goal Handoff。
- Goal Handoff 优先启动 `/goal` 目标模式或 goal 工具。判定时必须先检查当前可用工具列表：`create_goal` / `update_goal` / `get_goal` 这类 goal tracking 工具属于原生 goal 能力；不能仅因为没有 slash-command 形态的 `/goal` 就声称“当前会话没有原生 /goal 工具”。若 `GOAL.md` 或用户确认中点名了具体 workflow skill（例如 `/bazinga-coding <feature>`），该 workflow skill 是必须优先尝试的等价执行入口。只有在确认无法调用点名 workflow 后，才允许降级为当前 agent 执行，并且必须先说明降级原因；若当前环境既没有 slash-command `/goal`，也没有可调用的 goal tracking 工具，且点名 workflow skill 也不可用，再探测并使用等价的目标执行能力；若仍不可用，则在当前对话中按 `GOAL.md` 直接执行。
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
