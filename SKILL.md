---
name: spec-goal
description: "将粗需求整理为可验证的 SPEC.md，并在 Grill 审查后生成可执行、可观测的 GOAL.md（或可粘贴的 /goal prompt）。适用于需求意图澄清、SPEC/GOAL 编写、验收标准与 feedback loop 设计、/goal 前置规划。"
---

# Spec Goal

将模糊开发想法锻造成可执行 `/goal` 合约： 

`Interview -> SPEC -> 用户确认 -> Grill -> 用户确认 -> GOAL -> Codex /goal`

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
6. 确认后进入目标执行流程：优先启动 `/goal`；若当前环境不能启动 `/goal`，先探测并使用等价的目标执行能力；若仍不可用，则明确说明降级原因，并在当前对话中按 `GOAL.md` 直接执行。
7. 用户新增会改变产品形态、权限、自动化程度、验收阈值或风险边界的要求时，回到 Interview / SPEC 修订。

## 模式选择

- **Interview**：用户只有粗需求、想写 SPEC、想把想法变成可执行目标，或当前信息不足以定义验收。
- **Research / Brainstorm**：Interview 前的只读发散子阶段；当需求空间明显多解、用户不满意现有结果、涉及产品形态/验证体系/UI 体验/流程设计，或用户要求参考其他项目/设计时触发。
- **SPEC**：把已明确的信息写入或更新 `SPEC.md`。
- **Grill**：用户已有 `SPEC.md`，或要求审查、拷打、压实、挑战需求。
- **GOAL**：`SPEC.md` 已通过 Grill，且用户明确确认后，生成 `GOAL.md` 或 `/goal` prompt。
- **Lint**：对已有 `SPEC.md` / `GOAL.md` 做结构化检查，发现缺失章节、弱验收、占位符和不可观察状态说明。

用最小可用模式；能从仓库读到的事实不要问用户，只有产品意图、范围取舍和验收阈值才让用户决策。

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

优先覆盖：目标用户、成功行为、非目标、验收命令/可观察现象、最快反馈检查、高风险改动、自动执行权限、长跑/无人值守、权限/数据/外部依赖。

用户已回答足够关键维度后，写 SPEC 草稿。若用户要求“先给草稿”，可以生成草稿，但必须标出未确认项；草稿不能直接编译成 `GOAL.md`，除非 Grill 通过。

## SPEC

生成或更新 `SPEC.md` 前读取 `references/spec_template.md`。SPEC 面向需求和执行约束，不写成实现流水账。

`SPEC.md` 至少包含：目标/非目标、可观察结果、相关系统/文件/接口、约束/风险/反模式、可验证 `done_when`、带阈值和停止条件的 `scorecard`、快速和最终检查、工作记忆与可观测状态。

未知项写成 `待确认`，下一轮只围绕阻塞缺口提问。生成或更新后必须停止，请求用户确认，并写明：

- “请回复 `确认` 才会进入 Grill / GOAL；未确认前不会实现。”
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

Grill 必须区分两类未决事项：

- **需用户决策**：会改变产品意图、验收阈值、权限边界、自动化程度或风险接受程度的问题。只有这类问题能阻塞 GOAL。
- **非阻塞执行决策**：不改变用户意图，只影响执行阶段如何落地的细节，例如具体文件拆分、UI 微调、日志 tag 命名、环境不可用时的已定义降级分类。通过时也要列出这类决策，让用户知道哪些点交给执行 agent 按 SPEC 约束裁决。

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
- 工作记忆文件，例如 `PLAN.md`、`ATTEMPTS.md`、`NOTES.md`，或说明为什么不需要
- 输出契约和最终回复格式

生成 `.goal-specs/<feature>/GOAL.md` 时读取 `references/observability_state.md`，把适合该任务的状态文件、字段和更新时机写入 `<working_memory>` 与 `<output_contract>`。这只是执行合约，不代表 `spec-goal` 自己开始实现。

写入文件后运行 lint：

```bash
python3 scripts/spec_goal_lint.py --goal .goal-specs/<feature>/GOAL.md
```

修正所有 `ERROR` 后才能交付；保留 `WARN` 时必须列为残余风险。

生成后按目标执行流程处理：

- 如果用户没有明确确认执行，只交付 `GOAL.md` / `/goal` prompt 草稿并停止。
- 如果用户回复“执行”“开始执行”“确认执行”等执行意图，必须进入 Goal Handoff。
- Goal Handoff 优先启动 `/goal` 目标模式或 goal 工具；若当前环境不能直接启动 `/goal`，先探测并使用等价的目标执行能力；若仍不可用，则明确说明降级原因，并在当前对话中按 `GOAL.md` 直接执行。
- 不得跳过 Goal Handoff 探测而直接手动实现。

## 安全边界

不要默认推荐高权限长跑配置。若用户要无人值守长时间运行，先解释分层：

- 默认安全档：`workspace-write` + 按需审批，适合多数仓库任务。
- 长跑高权限档：仅在用户明确信任项目路径、理解风险、确实需要无人值守时，才考虑更高权限。

不要修改 `~/.codex/config.toml`，除非用户明确要求配置变更。

## 输出约定

根据请求输出：`.goal-specs/<feature>/SPEC.md`、Grill 审查报告、`.goal-specs/<feature>/GOAL.md`、可粘贴到 `/goal` 的 prompt body、必要的 `.goal-specs/<feature>/PLAN.md` / `.goal-specs/<feature>/ATTEMPTS.md` / `.goal-specs/<feature>/NOTES.md` scaffold、`scripts/spec_goal_lint.py` 检查结果。

最终回复保持简洁，说明生成了什么、Grill 判定、还剩哪些风险或待确认项，并明确下一步需要用户回复“确认”还是进入 `/goal`。
