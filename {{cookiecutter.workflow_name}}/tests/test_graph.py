"""Tests for LangGraph workflow compilation and routing."""

from {{ cookiecutter.module_name }}.graph import build_graph, create_initial_state
from {{ cookiecutter.module_name }}.nodes.routing import route_after_executor, route_after_reviewer


def test_graph_compiles():
    """Graph should compile with all expected nodes."""
    app = build_graph()
    nodes = set(app.get_graph().nodes.keys())

    assert "planner" in nodes
    assert "executor" in nodes
    assert "reviewer" in nodes
{% if cookiecutter.include_hitl == "y" %}
    assert "human_review" in nodes
{% endif %}


def test_route_after_executor_continue():
    """Executor should continue when plan steps remain."""
    state = create_initial_state("e1", "t1", {"xml_content": "<root/>"})
    state["plan"] = [{"action": "a"}, {"action": "b"}]
    state["current_step"] = 0

    assert route_after_executor(state) == "continue"


def test_route_after_executor_review():
    """Executor should route to review when all steps are done."""
    state = create_initial_state("e1", "t1", {"xml_content": "<root/>"})
    state["plan"] = [{"action": "a"}]
    state["current_step"] = 1

    assert route_after_executor(state) == "review"


def test_route_after_executor_error():
    """Executor should route to error when state contains an error."""
    state = create_initial_state("e1", "t1", {})
    state["error"] = "something failed"

    assert route_after_executor(state) == "error"


def test_route_after_reviewer_complete():
    """Reviewer should route to complete when final output is set."""
    state = create_initial_state("e1", "t1", {})
    state["final_output"] = {"parsed_data": {}}

    assert route_after_reviewer(state) == "complete"
