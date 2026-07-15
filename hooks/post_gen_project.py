#!/usr/bin/env python
"""Post-generation cleanup and summary."""

import os
import shutil

INCLUDE_HITL = "{{ cookiecutter.include_hitl }}"
INCLUDE_GUARDRAILS = "{{ cookiecutter.include_guardrails }}"
USE_LANGGRAPH_SERVER = "{{ cookiecutter.use_langgraph_server }}"
WORKFLOW_TITLE = "{{ cookiecutter.workflow_title }}"
WORKFLOW_NAME = "{{ cookiecutter.workflow_name }}"

OPTIONAL_PATHS: list[tuple[str, str]] = [
    ("src/{{ cookiecutter.module_name }}/nodes/human_review.py", INCLUDE_HITL),
    ("src/{{ cookiecutter.module_name }}/guardrails.py", INCLUDE_GUARDRAILS),
    ("tests/test_guardrails.py", INCLUDE_GUARDRAILS),
    ("Dockerfile", USE_LANGGRAPH_SERVER),
    ("langgraph.json", USE_LANGGRAPH_SERVER),
]

for relative_path, enabled in OPTIONAL_PATHS:
    if enabled == "y":
        continue
    path = os.path.join(os.getcwd(), relative_path)
    if os.path.isfile(path):
        os.remove(path)
    elif os.path.isdir(path):
        shutil.rmtree(path)

print(f"\nGenerated '{WORKFLOW_TITLE}' workflow at ./{WORKFLOW_NAME}/")
print("Enabled features:")
print(f"  - HITL (interrupt):           {INCLUDE_HITL}")
print(f"  - Guardrails:                 {INCLUDE_GUARDRAILS}")
print(f"  - LangGraph server deploy:    {USE_LANGGRAPH_SERVER}")
print(f"  - Shared PostgreSQL:          {{ cookiecutter.use_shared_database }}")
print("\nNext steps:")
print(f"  cd {WORKFLOW_NAME}")
print("  pip install -e \".[dev]\"")
print("  cp .env.example .env")
print("  pytest")
print("  python -m {{ cookiecutter.module_name }}.main --dry-run")
print("  python -m {{ cookiecutter.module_name }}.main --demo")
