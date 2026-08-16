# Agent Handoff Protocol

## Purpose

The handoff document is a durable task contract shared by Agents. It should answer five questions:

1. What outcome is wanted?
2. Why is it wanted?
3. What must and must not change?
4. How will completion be verified?
5. What is the current state and what should happen next?

## Identity versus role

The protocol does not identify the Agent reading it. The user or the host application must provide the current role for the current request. A task file may record the planned participants, but that is an assignment, not proof of identity.

If no role is stated, interpret a read-only question normally. Before creating or modifying a handoff file, source file, status, or review, ask the user to specify `PLANNER`, `EXECUTOR`, or `REVIEWER` when the intended role is not clear from the request.

## Role ownership

| Content | Planner | Executor | Reviewer |
| --- | --- | --- | --- |
| Objective and Context | create/update | read | read |
| Requirements and Constraints | define | preserve; report conflicts | check |
| Suggested Approach | propose | adapt when needed | assess outcome |
| Acceptance Criteria | define | verify; do not weaken | verify |
| Verification | define | run and record | rerun when practical |
| Implementation Notes | read | write | read |
| Review | read | read | write |
| Status | set `PLANNED` | set `IN_PROGRESS`, `READY_FOR_REVIEW`, `BLOCKED` | set `APPROVED`, `CHANGES_REQUESTED` |

## Status rules

```text
PLANNED -> IN_PROGRESS -> READY_FOR_REVIEW -> APPROVED
                         \-> CHANGES_REQUESTED -> IN_PROGRESS
IN_PROGRESS -> BLOCKED
```

`APPROVED` and `CANCELLED` are terminal for the current task. Use a new task for unrelated follow-up work. Reopening a terminal task requires an explicit user decision.

## Conflict handling

When the plan and repository disagree:

1. Preserve the hard requirements and constraints.
2. Adapt the suggested approach to the actual code when the outcome remains the same.
3. Record the deviation in `Implementation Notes`.
4. Mark `BLOCKED` and explain the blocker if a hard requirement cannot be met safely.

When the handoff file and Git diff disagree, inspect the diff and tests, then update the notes before making a final status decision. Never mark work complete solely because the status was set by a previous Agent.
