"""LangGraph workflow definition — plan-execute-review topology."""

from typing import Any

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from {{ cookiecutter.module_name }}.agents.executor import executor_node
from {{ cookiecutter.module_name }}.agents.planner import planner_node
from {{ cookiecutter.module_name }}.agents.reviewer import reviewer_node
from {{ cookiecutter.module_name }}.config import settings
from {{ cookiecutter.module_name }}.nodes.routing import (
    route_after_executor,
    route_after_reviewer,
{% if cookiecutter.include_hitl == "y" %}
    route_after_human_review,
{% endif %}
)
from {{ cookiecutter.module_name }}.state import WorkflowState
{% if cookiecutter.include_hitl == "y" %}
from {{ cookiecutter.module_name }}.nodes.human_review import human_review_node
{% endif %}


def _get_checkpointer(*, force_memory: bool = False):
    """Return the appropriate checkpointer based on configuration."""
    if force_memory:
        return MemorySaver()

{% if cookiecutter.use_shared_database == "y" %}
    if settings.use_shared_database:
        try:
            from langgraph.checkpoint.postgres import PostgresSaver

            saver = PostgresSaver.from_conn_string(settings.deviq_shared_db_uri)
            if hasattr(saver, "__enter__"):
                return saver.__enter__()
            return saver
        except Exception:
            return MemorySaver()
{% endif %}
    return MemorySaver()


def build_graph(*, use_memory_checkpointer: bool = False):
    """Build and compile the plan-execute-review LangGraph workflow."""
    graph = StateGraph(WorkflowState)

    graph.add_node("planner", planner_node)
    graph.add_node("executor", executor_node)
    graph.add_node("reviewer", reviewer_node)
{% if cookiecutter.include_hitl == "y" %}
    graph.add_node("human_review", human_review_node)
{% endif %}

    graph.add_edge(START, "planner")
    graph.add_edge("planner", "executor")

    graph.add_conditional_edges(
        "executor",
        route_after_executor,
        {
            "continue": "executor",
            "review": "reviewer",
            "error": END,
        },
    )

    reviewer_routes: dict[str, str] = {
        "complete": END,
        "iterate": "planner",
{% if cookiecutter.include_hitl == "y" %}
        "human_review": "human_review",
{% endif %}
    }
    graph.add_conditional_edges("reviewer", route_after_reviewer, reviewer_routes)

{% if cookiecutter.include_hitl == "y" %}
    graph.add_conditional_edges(
        "human_review",
        route_after_human_review,
        {
            "approved": "executor",
            "rejected": END,
        },
    )
{% endif %}

    checkpointer = _get_checkpointer(force_memory=use_memory_checkpointer)
    return graph.compile(checkpointer=checkpointer)


def create_initial_state(
    execution_id: str,
    tenant_id: str,
    input_data: dict[str, Any],
) -> WorkflowState:
    """Create the initial workflow state for a new execution."""
    return WorkflowState(
        execution_id=execution_id,
        tenant_id=tenant_id,
        input_data=input_data,
        messages=[],
        plan=[],
        current_step=0,
        enriched_data={},
        decisions=[],
        needs_human_review=False,
        error=None,
        final_output=None,
    )
