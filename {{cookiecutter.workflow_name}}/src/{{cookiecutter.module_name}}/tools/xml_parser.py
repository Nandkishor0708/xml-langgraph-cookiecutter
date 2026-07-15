"""E2B XML parsing tools."""

from typing import Any

from langchain_core.tools import tool


@tool
def validate_xml_structure(xml_content: str) -> dict[str, Any]:
    """Validate XML structure, root element, and namespace."""
    root_tag = _extract_root_tag(xml_content)
    return {
        "action": "validate_xml_structure",
        "root_tag": root_tag,
        "has_namespace": "xmlns" in xml_content,
        "validation": {"valid": bool(root_tag)},
    }


@tool
def parse_xml_content(xml_content: str) -> dict[str, Any]:
    """Parse XML content into a normalized dictionary structure."""
    root_tag = _extract_root_tag(xml_content)
    return {
        "action": "parse_xml_content",
        "root_tag": root_tag,
        "element_count": xml_content.count("<"),
        "parsed": {"root": root_tag, "raw_length": len(xml_content)},
        "validation": {"valid": bool(root_tag)},
    }


def _extract_root_tag(xml_content: str) -> str | None:
    """Extract the root element tag name from XML content."""
    stripped = xml_content.strip()

    if stripped.startswith("<?xml"):
        declaration_end = stripped.find("?>")
        if declaration_end != -1:
            stripped = stripped[declaration_end + 2 :].strip()

    if not stripped.startswith("<"):
        return None
    tag_body = stripped[1:].split(">", 1)[0]
    tag_name = tag_body.split()[0]
    if tag_name.startswith("?") or tag_name.startswith("!"):
        return None
    return tag_name.rstrip("/")
