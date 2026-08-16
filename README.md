# agent-handoff

A zero-dependency Markdown handoff protocol for cross-harness agent collaboration — one AI tool plans, another implements, a third reviews, and a shared task file carries the contract between them.

> 跨 harness（跨 AI 工具）协作交接协议：强推理模型做规划者，便宜模型做执行者，共享 Markdown 任务文件作为两者之间的"合同"。中文快速上手见下文。

## What problem it solves

Switching AI tools mid-task normally means copy-pasting chat context. `agent-handoff` replaces that with a durable task file (`agent/TASK.md` by default) that records not just the prompt, but the contract:

- Objective, context, hard requirements, and constraints
- Testable acceptance criteria and verification commands
- Implementation notes, review conclusions, and the current status

It is built for a planner/executor/reviewer division of labor across different products (Codex, ZCode, Claude Code, Antigravity, Gemini CLI, ...), so a strong reasoning model can plan while cheap high-volume models do the implementation work.

## Core idea

One task file, three roles, one state machine.

| Role | 中文 | Only allowed to | Never allowed to |
| --- | --- | --- | --- |
| PLANNER | 规划者 | Analyze the repository and write/update the handoff file | Modify source code, run builds or installs, install dependencies, make git commits |
| EXECUTOR | 执行者 | Implement the handoff file's requirements, run verification, record results | Re-plan, change Requirements/Constraints/Acceptance Criteria, review or grade its own work |
| REVIEWER | 审核者 | Inspect the diff, run verification, append a review conclusion | Modify code, fix problems as a side task, rewrite requirements |

Status flow:

```text
PLANNED ───────> IN_PROGRESS ───────> READY_FOR_REVIEW ───────> APPROVED
                    ▲                         │
                    │                         ▼
                    └──── CHANGES_REQUESTED

IN_PROGRESS ───────> BLOCKED
```

The handoff file keeps ten sections: Metadata, Objective, Context, Requirements, Constraints, Suggested Approach, Acceptance Criteria, Verification, Implementation Notes, Review. `Requirements`, `Constraints`, and `Acceptance Criteria` are contractual; `Suggested Approach` is advice the executor may adapt.

## Role Lock

Some harnesses have a strong default persona and may treat every conversation as an implementation task. When the user's message assigns a role explicitly — 你是规划者 / 你是执行者 / 你是审核者, or "you are the planner / executor / reviewer" — that sentence is the highest-priority instruction of the conversation: it overrides the product's default persona, the model name, other instructions, autonomy preferences, and any earlier role.

The agent must confirm the lock as the first line of its reply before taking any action, e.g.:

```text
角色锁定：PLANNER —— 只分析与编写交接文件；不改代码、不跑构建、不提交。
```

No explicit role in the message → the agent stays read-only and asks which role to take.

## Installation

Copy this folder into the skills directory of each harness you use. All copies stay identical; edit the source and re-sync.

| Harness | Skills directory |
| --- | --- |
| Claude Code | `~/.claude/skills/agent-handoff/` |
| Codex | `~/.codex/skills/agent-handoff/` or `~/.agents/skills/agent-handoff/` |
| ZCode | `~/.agents/skills/agent-handoff/` (or a junction from `~/.zcode/skills/`) |
| Gemini CLI / Antigravity | `~/.gemini/skills/agent-handoff/` and `~/.gemini/antigravity/skills/agent-handoff/` |

On Windows, use `mklink /J` to create a directory junction instead of copying, so one folder serves several harnesses.

## Quick start

1. **Plan** (strong reasoning model, e.g. ChatGPT/Codex):

```text
你现在是规划者。请分析这个仓库，并把登录状态修复任务写入 agent/TASK.md，不要修改源代码。
You are the planner. Analyze this repository and write the login-state fix task into agent/TASK.md. Do not modify source code.
```

2. **Implement** (cheap high-volume model, e.g. DeepSeek Flash on ZCode/Antigravity):

```text
你现在是执行者。请读取 agent/TASK.md，完成任务，运行验证，并更新实施记录。
You are the executor. Read agent/TASK.md, implement it, run the verification, and update the implementation notes.
```

3. **Review** (back to the strong model):

```text
你现在是审核者。请根据 agent/TASK.md 的验收标准检查 Git diff 和测试结果，并写入审核结论。
You are the reviewer. Check the Git diff and test results against the acceptance criteria in agent/TASK.md and write the review conclusion.
```

After every phase the agent reports: file path, current status, what changed, verification results, and the next agent action.

## 快速上手（中文）

- **用法一句话**：每次新对话，只说"**角色 + 任务文件路径**"，例如"你是执行者，请根据 `agent/TASK.md` 完成任务"。角色每次都要显式指定，不要省略。
- **角色只能做本职**：规划者只写交接文件（不改代码、不跑构建、不提交）；执行者只按文件实施并记录结果（不重新规划、不改验收标准、不替自己审核）；审核者只查 diff 和验证（不改代码、不顺手修问题）。请求与角色冲突时必须停下来问，不能自行扩大范围；完成本职即停止并报告。
- **状态机**：`PLANNED → IN_PROGRESS → READY_FOR_REVIEW → APPROVED`；审核不通过打回 `CHANGES_REQUESTED`，卡住标 `BLOCKED`，取消标 `CANCELLED`。
- **注意**：这是文件协议，不会实时通知下一个 Agent——必须告诉它去读任务文件；两个 Agent 需要能访问同一个仓库；并行任务请用不同的任务文件，不要共用同一个 `TASK.md`。

## Design story: why the roles are this strict

The first version let agents treat the role as advice. In practice, a high-reasoning agent told "you are the Planner" still went ahead and implemented the task, burning expensive tokens on work it was explicitly barred from. The fix hardened three things, now core to the skill: an explicit **Role Lock** with a mandatory confirmation line, hard role boundaries repeated at the start, middle, and end of the skill, and a "report and stop when your role's work is done" rule. If an agent still oversteps, first check that the skill was actually loaded.

## Limitations

- A file protocol, not a real-time message system: it never notifies the next agent.
- The next agent must be told to read the task file (or be configured to use this protocol).
- Both agents need access to the same repository.
- Parallel tasks should use separate task files, never the same `TASK.md`.

## Repository layout

```text
agent-handoff/
├── SKILL.md                      # Runtime instructions read by the agent
├── README.md
├── LICENSE                       # MIT
├── assets/TASK_TEMPLATE.md       # Task file template
├── references/protocol.md        # Detailed role/status protocol
├── scripts/validate_task.py      # Validates task file structure and status
└── evals/evals.json              # Example scenarios for testing the skill
```

## License

[MIT](LICENSE)
