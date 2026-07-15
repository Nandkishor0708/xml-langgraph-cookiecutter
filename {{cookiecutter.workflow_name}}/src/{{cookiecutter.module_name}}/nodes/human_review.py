"""Human-in-the-loop review node using LangGraph interrupt()."""

from typing import Any

from langchain_core.messages import AIMessage
from langgraph.types import interrupt

from {{ cookiecutter.module_name }}.state import WorkflowState


def human_review_node(state: WorkflowState) -> dict[str, Any]:
    """Pause for Intake Portal review and resume with approval or rejection."""
    review_payload = {
        "execution_id": state.get("execution_id"),
        "tenant_id": state.get("tenant_id"),
        "enriched_data_summary": {
            key: "present" for key in state.get("enriched_data", {})
        },
        "message": "Human review required before continuing execution.",
    }

    feedback = interrupt(review_payload)

    if not isinstance(feedback, dict):
        feedback = {"approved": bool(feedback)}

    if feedback.get("approved"):
        return {
            "needs_human_review": False,
            "error": None,
            "decisions": state.get("decisions", [])
            + [{"agent": "human_review", "action": "approved"}],
            "messages": [
                AIMessage(content="Human review approved. Resuming execution.", name="human_review")
            ],
        }

    rejection_reason = feedback.get("reason", "Rejected by human reviewer")
    return {
        "needs_human_review": False,
        "error": rejection_reason,
        "decisions": state.get("decisions", [])
        + [{"agent": "human_review", "action": "rejected", "reason": rejection_reason}],
        "messages": [
            AIMessage(
                content=f"Human review rejected: {rejection_reason}",
                name="human_review",
            )
        ],
    }
