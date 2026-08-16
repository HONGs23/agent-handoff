#!/usr/bin/env python3
"""Validate the required structure of an agent-handoff task file."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


REQUIRED_HEADINGS = (
    "Metadata",
    "Objective",
    "Context",
    "Requirements",
    "Constraints",
    "Suggested Approach",
    "Acceptance Criteria",
    "Verification",
    "Implementation Notes",
    "Review",
)
ALLOWED_STATUSES = {
    "PLANNED",
    "IN_PROGRESS",
    "READY_FOR_REVIEW",
    "CHANGES_REQUESTED",
    "APPROVED",
    "BLOCKED",
    "CANCELLED",
}


def validate(path: Path) -> list[str]:
    if not path.is_file():
        return [f"File not found: {path}"]

    text = path.read_text(encoding="utf-8")
    errors: list[str] = []

    for heading in REQUIRED_HEADINGS:
        if not re.search(rf"^## {re.escape(heading)}\s*$", text, re.MULTILINE):
            errors.append(f"Missing heading: ## {heading}")

    status_matches = re.findall(
        r"^\s*-\s*Status\s*:\s*([A-Z_]+)\s*$", text, re.MULTILINE
    )
    if len(status_matches) != 1:
        errors.append(
            "Expected exactly one Metadata status line: '- Status: <STATUS>'"
        )
    elif status_matches[0] not in ALLOWED_STATUSES:
        errors.append(f"Unsupported status: {status_matches[0]}")

    if not re.search(r"^# Task:\s*\S+", text, re.MULTILINE):
        errors.append("The first title should look like '# Task: <short title>'")

    if not re.search(r"^\s*-\s*\[[ xX]\]\s+\S+", text, re.MULTILINE):
        errors.append("Add at least one checkbox under Acceptance Criteria")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task_file", type=Path)
    args = parser.parse_args()

    errors = validate(args.task_file)
    if errors:
        print("INVALID")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"VALID: {args.task_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
