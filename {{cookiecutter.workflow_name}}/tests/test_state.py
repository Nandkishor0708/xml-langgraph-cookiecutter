"""Tests for WorkflowState and initial state creation."""

from {{ cookiecutter.module_name }}.graph import create_initial_state


def test_create_initial_state(sample_input):
    """Initial state should contain required fields with defaults."""
    state = create_initial_state("exec-001", "tenant-a", sample_input)

    assert state["execution_id"] == "exec-001"
    assert state["tenant_id"] == "tenant-a"
    assert state["input_data"] == sample_input
    assert state["plan"] == []
    assert state["current_step"] == 0
    assert state["enriched_data"] == {}
    assert state["decisions"] == []
    assert state["needs_human_review"] is False
    assert state["error"] is None
    assert state["final_output"] is None
