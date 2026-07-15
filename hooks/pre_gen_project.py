#!/usr/bin/env python
"""Validate cookiecutter variables before project generation."""

import re
import sys

WORKFLOW_NAME = "{{ cookiecutter.workflow_name }}"
WORKFLOW_CLASS_NAME = "{{ cookiecutter.workflow_class_name }}"
PRIMARY_PATTERN = "{{ cookiecutter.primary_pattern }}"

KEBAB_CASE_RE = re.compile(r"^[a-z][a-z0-9-]*$")
PASCAL_CASE_RE = re.compile(r"^[A-Z][A-Za-z0-9]*$")

ERRORS: list[str] = []

if not KEBAB_CASE_RE.match(WORKFLOW_NAME):
    ERRORS.append(
        f"workflow_name '{WORKFLOW_NAME}' must be kebab-case "
        "(lowercase letters, digits, hyphens; start with a letter)."
    )

if not PASCAL_CASE_RE.match(WORKFLOW_CLASS_NAME):
    ERRORS.append(
        f"workflow_class_name '{WORKFLOW_CLASS_NAME}' must be PascalCase "
        "(start with uppercase letter, alphanumeric only)."
    )

if PRIMARY_PATTERN != "plan-execute-review":
    ERRORS.append(
        f"primary_pattern '{PRIMARY_PATTERN}' is not yet implemented. "
        "Only 'plan-execute-review' is supported."
    )

if ERRORS:
    for error in ERRORS:
        print(f"ERROR: {error}")
    sys.exit(1)
