"""Planner agent — builds execution plan from input data."""

from typing import Any

from langchain_core.messages import AIMessage

from {{ cookiecutter.module_name }}.state import WorkflowState


def _default_plan(input_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Build a deterministic plan for E2B XML parsing."""
    xml_content = input_data.get("xml_content", "")
    steps: list[dict[str, Any]] = [
        {
            "step_id": 1,
            "action": "validate_xml_structure",
            "description": "Validate XML structure and root element",
            "tool": "xml_parser",
        },
        {
            "step_id": 2,
            "action": "parse_xml_content",
            "description": "Parse XML content into structured data",
            "tool": "xml_parser",
        },
        {
            "step_id": 3,
            "action": "normalize_output",
            "description": "Normalize parsed output for downstream systems",
            "tool": "xml_parser",
        },
    ]
    if not xml_content:
        steps.insert(
            0,
            {
                "step_id": 0,
                "action": "load_xml_source",
                "description": "Load XML from provided source path or payload",
                "tool": "xml_parser",
            },
        )
    return steps


def planner_node(state: WorkflowState) -> dict[str, Any]:
    """Create or refresh the execution plan."""
    plan = _default_plan(state.get("input_data", {}))
    return {
        "plan": plan,
        "current_step": 0,
        "error": None,
        "needs_human_review": False,
        "messages": [
            AIMessage(
                content=f"Planner created {len(plan)} steps for execution.",
                name="planner",
            )
        ],
        "decisions": [
            {
                "agent": "planner",
                "action": "plan_created",
                "step_count": len(plan),
            }
        ],
    }
