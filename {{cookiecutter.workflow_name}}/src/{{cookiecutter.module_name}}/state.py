"""Workflow state definition."""

from typing import Annotated, Any

from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class WorkflowState(TypedDict):
    """State for the plan-execute-review LangGraph workflow."""

    execution_id: str
    tenant_id: str
    input_data: dict[str, Any]
    messages: Annotated[list, add_messages]
    plan: list[dict[str, Any]]
    current_step: int
    enriched_data: dict[str, Any]
    decisions: list[dict[str, Any]]
    needs_human_review: bool
    error: str | None
    final_output: dict[str, Any] | None
