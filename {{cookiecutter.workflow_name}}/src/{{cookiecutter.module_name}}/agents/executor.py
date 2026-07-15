"""Executor agent — runs the current plan step."""

from typing import Any

from langchain_core.messages import AIMessage

from {{ cookiecutter.module_name }}.state import WorkflowState
from {{ cookiecutter.module_name }}.tools.xml_parser import parse_xml_content, validate_xml_structure
{% if cookiecutter.include_guardrails == "y" %}
from {{ cookiecutter.module_name }}.guardrails import run_guardrails
{% endif %}

TOOL_MAP = {
    "validate_xml_structure": validate_xml_structure,
    "parse_xml_content": parse_xml_content,
    "normalize_output": parse_xml_content,
    "load_xml_source": parse_xml_content,
}


def executor_node(state: WorkflowState) -> dict[str, Any]:
    """Execute the current plan step and advance the step counter."""
    plan = state.get("plan", [])
    current_step = state.get("current_step", 0)

    if current_step >= len(plan):
        return {
            "messages": [
                AIMessage(content="Executor: all plan steps completed.", name="executor")
            ]
        }

    step = plan[current_step]
    action = step.get("action", "")
    input_data = state.get("input_data", {})
    xml_content = input_data.get("xml_content", "")

{% if cookiecutter.include_guardrails == "y" %}
    guardrail_result = run_guardrails(xml_content, action)
    if not guardrail_result["passed"]:
        return {
            "error": guardrail_result["message"],
            "decisions": state.get("decisions", [])
            + [
                {
                    "agent": "executor",
                    "action": "guardrail_failed",
                    "step": current_step,
                    "detail": guardrail_result,
                }
            ],
            "messages": [
                AIMessage(
                    content=f"Executor guardrail failed: {guardrail_result['message']}",
                    name="executor",
                )
            ],
        }
{% endif %}

    tool_fn = TOOL_MAP.get(action)
    if tool_fn is None:
        return {
            "error": f"Unknown action '{action}' at step {current_step}",
            "messages": [
                AIMessage(
                    content=f"Executor error: unknown action '{action}'.",
                    name="executor",
                )
            ],
        }

    try:
        result = tool_fn.invoke({"xml_content": xml_content})
        enriched_data = dict(state.get("enriched_data", {}))
        enriched_data[action] = result
        return {
            "enriched_data": enriched_data,
            "current_step": current_step + 1,
            "error": None,
            "decisions": state.get("decisions", [])
            + [
                {
                    "agent": "executor",
                    "action": "step_completed",
                    "step": current_step,
                    "step_action": action,
                }
            ],
            "messages": [
                AIMessage(
                    content=f"Executor completed step {current_step + 1}: {action}.",
                    name="executor",
                )
            ],
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "error": str(exc),
            "messages": [
                AIMessage(
                    content=f"Executor error at step {current_step + 1}: {exc}",
                    name="executor",
                )
            ],
        }
