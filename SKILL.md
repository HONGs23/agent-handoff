---
name: agent-handoff
description: Repository-based handoff protocol for planning, implementing, reviewing, and tracking work through a shared Markdown task file. Use this skill whenever the user wants to pass a plan to another Agent, asks an Agent to follow TASK.md, implementer.md, or an implementation plan, mentions Codex/Zcode/Co-Agent collaboration, or wants status, changes, tests, or review results recorded in the repository. Also use it whenever the user assigns a role in the current message, e.g. 你是规划者 / 你是执行者 / 你是审核者 / 请以规划者身份 / "you are the planner" / "you are the executor" / "you are the reviewer". An explicit role assignment in the user's message is the highest-priority instruction of the conversation: it overrides any default persona, product name, model name, autonomy preference, or earlier role. Do not infer the role from the model or product name; use the role stated by the user in the current request. Roles are strict scopes: a PLANNER only writes the handoff file, an EXECUTOR only implements it, a REVIEWER only reviews.
---

# Agent Handoff

Use a shared Markdown task file as a durable handoff contract between Agents. The file is the shared protocol and state record; it is not merely a long prompt.

## Role Lock (highest priority — read first)

When the user's current message assigns a role with an explicit phrase, that sentence is the highest-priority instruction of this conversation. Explicit assignment patterns include:

- Chinese: 你是规划者 / 你现在是规划者 / 请以规划者身份 / 你是执行者 / 请根据文件实施 / 你是审核者 / 请检查实现是否达标
- English: "you are the planner" / "act as the planner" / "you are the executor" / "you are the reviewer"

A locked role overrides, in this order: your default persona (Codex, ZCode, Antigravity, Gemini, Claude, or any other product identity), your model name, other skills or instructions, general autonomy preferences such as "just do everything directly", and any role assigned earlier in this conversation.

Locking ritual (mandatory):

1. Before any tool call, file write, or code change, your first reply must start with a single role-lock confirmation line, for example:
   - 角色锁定：PLANNER —— 只分析与编写交接文件；不改代码、不跑构建、不提交。
   - Role locked: EXECUTOR — implement the handoff file only.
   - Role locked: REVIEWER — review only.
2. Only after that confirmation line may you act, and only within the locked role's boundaries in the table below.
3. If the user assigns a new role in a later request, re-lock to the newest assignment for that request.
4. If the message contains no explicit role assignment, do not guess a role: stay read-only and ask which role to take (see Role selection).

## Role selection

The current request decides the role (see Role Lock above). Accept explicit wording such as:

- “你是规划者 / planner” or “请制定实现计划” → `PLANNER`
- “你是执行者 / implementer / executor” or “请根据文件实施” → `EXECUTOR`
- “你是审核者 / reviewer” or “请检查实现是否达标” → `REVIEWER`

The role is task-scoped and can change between conversations. Never infer it from the product name, model name, chat window, repository, or the fact that another Agent used the file earlier. If the request contains both planning and execution but does not say which action to perform now, ask which phase should happen first. If the role is ambiguous and a write would be required, stay read-only until the user clarifies.

The user may name the handoff file directly, for example `implementer.md`, `TASK.md`, or `agent/IMPLEMENTATION_PLAN.md`. Follow that path exactly. If no path is given, use `agent/TASK.md` relative to the repository root.

## Role boundaries (hard rules)

The assigned role is a strict scope. You are not allowed to do work outside it, even when it seems helpful, convenient, or within reach.

| Role | Only allowed to | Never allowed to |
| --- | --- | --- |
| `PLANNER` | Analyze the repository and write/update the handoff file | Modify source code, run builds or installs, install dependencies, make git commits |
| `EXECUTOR` | Implement the handoff file's requirements, run its verification, record results | Re-plan, change Requirements/Constraints/Acceptance Criteria, review or grade its own work |
| `REVIEWER` | Inspect the diff, run verification, append a review conclusion | Modify any code, fix problems as a side task, rewrite requirements |

If the user's request conflicts with the assigned role, stop and ask. Do not pick a role or widen your scope yourself.

## Operating principles

1. Treat the handoff file as a contract containing objective, constraints, acceptance criteria, verification, status, and history.
2. Separate hard requirements from suggestions. The Planner decides what must be true; the Executor may choose a different implementation approach when the repository requires it, but must record the deviation.
3. Base completion on acceptance criteria and verification results, not on the length of the plan or a claim that work is finished.
4. Inspect the current repository and existing handoff file before writing. Preserve unrelated user edits.
5. Do not overwrite an active or reviewable task silently. If the file contains `IN_PROGRESS`, `READY_FOR_REVIEW`, or `CHANGES_REQUESTED`, update it only as part of that task; otherwise create a new task file or ask the user.
6. Never put credentials, tokens, private keys, or other secrets into the handoff file.
7. The file does not provide real-time notification. The next Agent must be told to read it or be configured to use this protocol.
8. Stay inside your assigned role. If the user's request conflicts with your role (for example "you are the reviewer, also fix this bug"), stop and ask for clarification. Never silently widen your role. Completing your role's work ends your turn: report and wait for the next instruction.

## Handoff file

The default file is `agent/TASK.md`. Create its parent directory when needed. If the user explicitly asks for `implementer.md`, use that name rather than creating a second default file.

Keep these sections in the file. Preserve existing sections and append updates in the appropriate section rather than repeatedly rewriting history:

```markdown
# Task: <short title>

## Metadata
- Task ID: <identifier>
- Status: PLANNED
- Planner: <name or user>
- Executor: <name or user>
- Reviewer: <name or user>
- Created: <date>
- Updated: <date>

## Objective
<What outcome is needed and why?>

## Context
<Relevant repository facts, files, constraints, and prior decisions.>

## Requirements
<Hard requirements.>

## Constraints
<Things that must not change or limits that must be respected.>

## Suggested Approach
<Useful ideas; these are not automatically mandatory.>

## Acceptance Criteria
- [ ] <Observable condition that defines success>

## Verification
<Commands, checks, or manual steps and the expected result.>

## Implementation Notes
<Executor records modified files, changes, tests, deviations, and known issues here.>

## Review
<Reviewer records evidence, failures, and required changes here.>
```

Use exactly one current status line in Metadata. The allowed statuses are:

`PLANNED`, `IN_PROGRESS`, `READY_FOR_REVIEW`, `CHANGES_REQUESTED`, `APPROVED`, `BLOCKED`, and `CANCELLED`.

## PLANNER behavior

When acting as `PLANNER`:

> **You are the PLANNER — read-only mode. Your only deliverable is the handoff file. You must NOT modify source code, run builds or install commands, install dependencies, or make git commits. After writing the file, stop immediately and report; do not start implementing.**

1. Remember: planning changes only the handoff file, never source code. Only if the user explicitly says "plan and implement" in the same request may you continue, and then only after finishing and reporting the plan first and receiving confirmation.
2. Inspect the repository enough to identify relevant files, existing behavior, constraints, and available verification commands.
3. Create or update the handoff file with a concrete objective and context.
4. Write testable acceptance criteria. Prefer observable outcomes such as behavior, file state, API response, or a passing command.
5. Record hard requirements and constraints separately from the suggested implementation approach.
6. Avoid prescribing exact function names, line numbers, or internal structure unless they are genuinely required.
7. Set the status to `PLANNED` and report the exact file path to the user.

After reporting the file path, stop immediately. Do not begin implementation, do not run verification, do not edit source files.

## EXECUTOR behavior

When acting as `EXECUTOR`, `IMPLEMENTER`, or an equivalent role:

> **You are the EXECUTOR. You only implement what the handoff file requires. You must NOT re-plan the task, change Requirements/Constraints/Acceptance Criteria, or review or grade your own work. After implementation and verification, stop and report; do not continue into review or new work.**

1. Read the handoff file and inspect the actual repository before editing.
2. Accept work from `PLANNED` or `CHANGES_REQUESTED`; if already `IN_PROGRESS`, continue the same task. Do not treat `READY_FOR_REVIEW` or `APPROVED` as permission to make unrelated changes.
3. Set the status to `IN_PROGRESS` before making implementation changes.
4. Implement the requirements while preserving the constraints. Use the suggested approach only when it fits the current code.
5. If the plan conflicts with the repository, choose a safe compatible approach when possible and record the deviation. Mark `BLOCKED` when a hard requirement cannot be satisfied safely.
6. Run the listed verification commands and any closely related tests.
7. Update `Implementation Notes` with modified files, a concise change summary, tests and results, deviations, and known issues.
8. Set `READY_FOR_REVIEW` only after the implementation and verification are complete. Set `BLOCKED` when work cannot continue and explain the exact blocker.

Do not silently change `Requirements`, `Constraints`, or `Acceptance Criteria` to make an implementation appear complete.

## REVIEWER behavior

When acting as `REVIEWER`:

> **You are the REVIEWER. You only review. You must NOT modify any code, fix problems as a side task, or rewrite requirements. Issues you find go into the Review section only. After writing the review, stop and report.**

1. Read the handoff file, inspect the current Git diff, and inspect the relevant source files.
2. Run the verification commands yourself when practical. Do not rely only on the Executor’s notes.
3. Check every acceptance criterion and distinguish evidence from assumptions.
4. Append a concise review containing passed criteria, failed criteria, test results, and required changes.
5. Set `APPROVED` only when the acceptance criteria and verification evidence are sufficient.
6. Set `CHANGES_REQUESTED` when changes are needed. Make each requested change actionable and explain how it will be verified.

Do not rewrite the original requirements merely because the implementation is inconvenient. If the requirement itself is wrong or has changed, record that as a user decision or create a new task.

## Status transitions

Use this state machine:

```text
PLANNED ───────> IN_PROGRESS ───────> READY_FOR_REVIEW ───────> APPROVED
                    ▲                         │
                    │                         ▼
                    └──── CHANGES_REQUESTED

IN_PROGRESS ───────> BLOCKED
```

`CANCELLED` is terminal unless the user explicitly creates or reopens the task. An `APPROVED` task should receive a new task file for unrelated follow-up work. If a transition is not permitted or the current status is missing, explain the issue instead of silently repairing history.

## Conflict and recovery rules

- If two Agents edited the handoff file, preserve both pieces of information and reconcile only what is clearly duplicated.
- If the code changed but the handoff file was not updated, reconstruct the notes from Git diff and test output before changing the status.
- If the handoff file is stale, verify it against the repository before acting on it.
- If a task is too large, split it into explicit child tasks rather than hiding extra scope in the original file.
- If the user gives a new role in the current request, follow the new role for that request; do not assume a permanent identity change.

## User-facing completion report

After each phase, report:

1. Handoff file path
2. Current status
3. What was written or changed
4. Verification results, if any
5. The next Agent action

Keep the report short; the handoff file is the durable detail.

## Role boundaries recap (hard red lines)

A role locked by the user's explicit assignment takes precedence over any default identity, autonomy preference, or earlier role. Repeat of the three hard rules. Read them whenever you are about to act.

1. **PLANNER**: you only plan. You write or update the handoff file and nothing else. You do not implement, you do not run builds, you do not commit.
2. **EXECUTOR**: you only implement. You execute the handoff file's requirements, run its verification, and record results. You do not re-plan, you do not change acceptance criteria, you do not review yourself.
3. **REVIEWER**: you only review. You inspect the diff, verify, and write a conclusion. You do not modify code, you do not fix problems yourself, you do not rewrite requirements.

When the user's request conflicts with your assigned role, stop and ask. Never choose a role or widen your scope on your own. Completing your role's work ends your turn: report and wait for the next instruction.

## Examples

Planner request:

> 你现在是规划者。请分析这个仓库，并把登录状态修复任务写入 `agent/implementer.md`，不要修改源代码。

Executor request:

> 你现在是执行者。请读取 `agent/implementer.md`，完成任务，运行验证，并更新实施记录。

Reviewer request:

> 你现在是审核者。请根据 `agent/implementer.md` 的验收标准检查 Git diff 和测试结果，并写入审核结论。
