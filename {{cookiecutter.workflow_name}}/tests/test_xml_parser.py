"""Tests for E2B XML parsing tools."""

from {{ cookiecutter.module_name }}.tools.xml_parser import parse_xml_content, validate_xml_structure
from tests.conftest import SAMPLE_XML


def test_validate_xml_structure(sample_input):
    """Validation tool should detect root tag and namespace."""
    result = validate_xml_structure.invoke({"xml_content": sample_input["xml_content"]})

    assert result["root_tag"] == "e2b:Submission"
    assert result["has_namespace"] is True
    assert result["validation"]["valid"] is True


def test_parse_xml_content(sample_input):
    """Parse tool should return structured output."""
    result = parse_xml_content.invoke({"xml_content": sample_input["xml_content"]})

    assert result["root_tag"] == "e2b:Submission"
    assert result["parsed"]["root"] == "e2b:Submission"
    assert result["validation"]["valid"] is True


def test_parse_empty_xml():
    """Parse tool should handle empty input gracefully."""
    result = parse_xml_content.invoke({"xml_content": ""})

    assert result["validation"]["valid"] is False
