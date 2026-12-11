# Bazinga Spec Goal (`bazinga-spec-goal`)

将模糊的想法和需求澄清为可验证的 `SPEC.md`，经严苛的 `Grill` 审查后编译为可观测、可执行的 `GOAL.md` / `/goal` 执行合约，让智能体在长跑任务中更可靠、可控地交付。

## 核心工作流

```mermaid
flowchart LR
    A["模糊需求"] --> B["Context Scan / Unknowns"]
    B --> C["Interview"]
    C --> D["SPEC.md"]
    D -->|"确认"| E["Grill 审查"]
    E -->|"补问 / 打回"| C
    E -->|"通过 & 确认"| F["GOAL.md"]
    F --> G["Goal Handoff"]
```

1. **Context Scan（只读上下文扫描）**：优先读取本地仓库事实与上层指令（`AGENTS.md` / `CLAUDE.md` / runtime 能力）；联网搜默认按需触发，触发时必须包含 GitHub 开源项目横向对比。
2. **Unknowns Pass（盲点扫描）**：显性化四类未知（Known Knowns / Known Unknowns / Unknown Knowns / Unknown Unknowns），避免 agent 靠猜测做决定。
3. **Research / Brainstorm（只读发散）**：当需求存在多解或高不确定性时，先发散设计维度与候选方案，再进入提问。
4. **Interview（聚焦采访）**：每轮只问 1 个最高影响问题，通过互斥选择题收敛关键决策维度（至少覆盖 5 个维度）。
5. **SPEC（需求与约束规格）**：生成 `.goal-specs/<feature>/SPEC.md` 并通过 lint 校验，等待用户明确确认。
6. **Grill（严苛审查）**：挑战多义解释、弱验收、范围膨胀、风险边界与可观测性缺口；判定为 `通过` / `需补问` / `不适合 goal`。
7. **GOAL & Handoff（执行合约与交接）**：经用户确认后编译 `.goal-specs/<feature>/GOAL.md`，优先交接给 `/goal`、原生 goal tracking 工具或点名 workflow skill，不可用时按合约降级执行。

## 核心特性

- **严格的用户确认门**：默认值不能替代用户确认；未获得明确确认前不生成最终 `GOAL.md`，不改动业务代码；支持“打回”回滚并失效旧下游产物。
- **单问题选择题契约**：存在阻塞决策时，每轮只询问 1 个最高优先级问题，提供 2-3 个互斥选项、推荐项及“其他”补充入口，避免复合提问。
- **Main Agent / Sub Agents 协作**：Main agent 始终作为唯一流程 owner 守住确认门；可按需启用只读 sub agents（`context-scan`、`blindspot-pass`、`web-research`、`research-brainstorm`、`grill-critic`、`goal-verifier`）提升调研与审查质量。
- **可观测的工作记忆**：所有产物收敛在目标仓库的 `.goal-specs/<feature>/` 目录，支持长跑任务的进度追踪与中断恢复。

## 架构概览

```mermaid
flowchart LR
    User(["用户"]) <-->|"选择题 / 确认门"| Main["Main Agent（唯一 Owner）"]
    Main -.->|"按需只读"| Sub["Sub Agents（调研 / 审查）"]
    Main -->|"写入 & Lint"| SpecDir[".goal-specs/ 产物与工作记忆"]
    SpecDir -->|"确认后交接"| Exec["/goal 或降级执行"]
```

## 安装与使用

### 安装为 Skill

将本仓库克隆到你的 Codex / Agent skills 目录：

```bash
git clone https://github.com/bazingaaha1110/bazinga-spec-goal.git ~/.codex/skills/bazinga-spec-goal
```

### 使用方式

在对话中触发 `bazinga-spec-goal`，例如：

- 把一个模糊想法澄清成可执行 SPEC 与 `/goal` 合约
- 对已有 `SPEC.md` 做 Grill 审查，暴露盲点和弱验收标准
- 为长跑任务设计 `done_when`、`scorecard`、`feedback_loop` 与工作记忆文件

## 产物目录规范

所有由 `bazinga-spec-goal` 生成或维护的文件默认收敛在目标仓库的 `.goal-specs/<feature>/` 目录下：

```text
.goal-specs/<feature>/
├── SPEC.md        # 需求、约束、未知清单、验收与评分标准
├── GRILL.md       # Grill 审查判定、阻塞点与残余风险
├── GOAL.md        # 可执行 XML 格式 GOAL 合约
├── PLAN.md        # 阶段清单、当前状态与验证门
├── ATTEMPTS.md    # 关键尝试与失败/偏离记录
├── NOTES.md       # 调研结论、Unknowns Update 与 Deviations
└── prototypes/    # 可选，用于澄清隐性偏好的低保真草稿（非业务实现）
```

## 校验与测试

### 校验 SPEC / GOAL 产物

```bash
# 校验 SPEC.md
python3 scripts/spec_goal_lint.py --spec .goal-specs/<feature>/SPEC.md

# 校验 GOAL.md
python3 scripts/spec_goal_lint.py --goal .goal-specs/<feature>/GOAL.md

# 同时校验并将 WARN 视为失败
python3 scripts/spec_goal_lint.py --spec .goal-specs/<feature>/SPEC.md --goal .goal-specs/<feature>/GOAL.md --warnings-as-errors
```

### 运行 Skill 契约测试

```bash
python3 -m unittest scripts/test_skill_contract.py -v
```

## 仓库结构

```text
.
├── SKILL.md                           # Skill 主指令与流程契约
├── agents/
│   └── openai.yaml                    # Agent 元数据与默认提示配置
├── references/
│   ├── spec_template.md               # SPEC.md 模板
│   ├── grill_rubric.md                # Grill 审查清单与输出格式
│   ├── goal_template.md               # GOAL.md XML 模板
│   └── observability_state.md         # 长跑任务可观测状态规范
└── scripts/
    ├── spec_goal_lint.py              # SPEC.md / GOAL.md 结构化 lint 工具
    └── test_skill_contract.py         # Skill 规则契约单元测试
```
