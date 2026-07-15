"""Tests for rule-based guardrails."""

from {{ cookiecutter.module_name }}.guardrails import run_guardrails
from tests.conftest import SAMPLE_XML


def test_guardrails_pass_valid_xml():
    """Guardrails should pass for valid E2B XML."""
    result = run_guardrails(SAMPLE_XML, "validate_xml_structure")

    assert result["passed"] is True


def test_guardrails_fail_empty_xml():
    """Guardrails should fail for empty XML content."""
    result = run_guardrails("", "parse_xml_content")

    assert result["passed"] is False
    assert result["rule"] == "non_empty_xml"


def test_guardrails_fail_missing_namespace():
    """Guardrails should fail when namespace is missing."""
    xml_without_ns = "<Submission><Header/></Submission>"
    result = run_guardrails(xml_without_ns, "validate_xml_structure")

    assert result["passed"] is False
    assert result["rule"] == "namespace_required"
