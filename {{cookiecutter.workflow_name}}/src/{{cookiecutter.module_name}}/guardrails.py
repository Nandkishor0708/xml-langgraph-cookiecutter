"""Rule-based guardrails for E2B XML validation."""

from typing import Any


def run_guardrails(xml_content: str, action: str) -> dict[str, Any]:
    """Run rule-based validations before executor tool invocation."""
    if action in {"load_xml_source", "validate_xml_structure", "parse_xml_content"}:
        if not xml_content or not xml_content.strip():
            return {
                "passed": False,
                "message": "XML content is empty or missing.",
                "rule": "non_empty_xml",
            }
        if "<" not in xml_content or ">" not in xml_content:
            return {
                "passed": False,
                "message": "Input does not appear to contain valid XML markup.",
                "rule": "xml_markup_present",
            }

    if action == "validate_xml_structure":
        if "xmlns" not in xml_content:
            return {
                "passed": False,
                "message": "XML namespace declaration is missing.",
                "rule": "namespace_required",
            }

    return {"passed": True, "message": "Guardrails passed.", "rule": "all_checks"}
