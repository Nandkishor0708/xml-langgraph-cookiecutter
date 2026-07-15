"""Reviewer agent — audits execution and decides next action."""

from typing import Any

from langchain_core.messages import AIMessage

from {{ cookiecutter.module_name }}.state import WorkflowState


def reviewer_node(state: WorkflowState) -> dict[str, Any]:
    """Review enriched data and determine completion, iteration, or human review."""
    enriched_data = state.get("enriched_data", {})
    error = state.get("error")
    input_data = state.get("input_data", {})

    if error:
        return {
            "decisions": state.get("decisions", [])
            + [{"agent": "reviewer", "action": "error_detected", "error": error}],
            "messages": [
                AIMessage(content=f"Reviewer detected error: {error}", name="reviewer")
            ],
        }

    parsed = enriched_data.get("parse_xml_content") or enriched_data.get("normalize_output")
    force_human_review = input_data.get("force_human_review", False)

    if not parsed:
        return {
            "decisions": state.get("decisions", [])
            + [{"agent": "reviewer", "action": "iterate", "reason": "missing_parsed_output"}],
            "messages": [
                AIMessage(
                    content="Reviewer: parsed output missing, requesting replan.",
                    name="reviewer",
                )
            ],
        }

{% if cookiecutter.include_hitl == "y" %}
    if force_human_review or state.get("needs_human_review"):
        return {
            "needs_human_review": True,
            "decisions": state.get("decisions", [])
            + [{"agent": "reviewer", "action": "human_review", "reason": "manual_escalation"}],
            "messages": [
                AIMessage(
                    content="Reviewer escalated to human review via Intake Portal.",
                    name="reviewer",
                )
            ],
        }
{% endif %}

    validation = parsed.get("validation", {}) if isinstance(parsed, dict) else {}
    if validation.get("valid") is False:
        return {
            "decisions": state.get("decisions", [])
            + [{"agent": "reviewer", "action": "iterate", "reason": "validation_failed"}],
            "messages": [
                AIMessage(
                    content="Reviewer: validation failed, requesting replan.",
                    name="reviewer",
                )
            ],
        }

    return {
        "final_output": {
            "parsed_data": parsed,
            "execution_id": state.get("execution_id"),
            "tenant_id": state.get("tenant_id"),
        },
        "needs_human_review": False,
        "decisions": state.get("decisions", [])
        + [{"agent": "reviewer", "action": "complete", "reason": "validation_passed"}],
        "messages": [
            AIMessage(content="Reviewer approved workflow output.", name="reviewer")
        ],
    }
