"""Conditional routing helpers for the LangGraph workflow."""

from typing import Literal

from {{ cookiecutter.module_name }}.state import WorkflowState

ExecutorRoute = Literal["continue", "review", "error"]
ReviewerRoute = Literal["complete", "iterate", "human_review"]
HumanReviewRoute = Literal["approved", "rejected"]


def route_after_executor(state: WorkflowState) -> ExecutorRoute:
    """Route after executor based on errors and remaining plan steps."""
    if state.get("error"):
        return "error"

    plan = state.get("plan", [])
    current_step = state.get("current_step", 0)
    if current_step < len(plan):
        return "continue"
    return "review"


def route_after_reviewer(state: WorkflowState) -> ReviewerRoute:
    """Route after reviewer based on audit outcome."""
    if state.get("final_output"):
        return "complete"

{% if cookiecutter.include_hitl == "y" %}
    if state.get("needs_human_review"):
        return "human_review"
{% endif %}

    decisions = state.get("decisions", [])
    if decisions:
        last_decision = decisions[-1]
        if last_decision.get("action") == "iterate":
            return "iterate"

    return "iterate"


{% if cookiecutter.include_hitl == "y" %}
def route_after_human_review(state: WorkflowState) -> HumanReviewRoute:
    """Route after human review interrupt resumes."""
    if state.get("error"):
        return "rejected"
    return "approved"
{% endif %}
