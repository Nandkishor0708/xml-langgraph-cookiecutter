"""Shared test fixtures."""

import os

import pytest

os.environ.setdefault("USE_SHARED_DATABASE", "false")

SAMPLE_XML = """<?xml version="1.0" encoding="UTF-8"?>
<e2b:Submission xmlns:e2b="urn:e2b">
  <e2b:Header>
    <e2b:MessageId>MSG-001</e2b:MessageId>
  </e2b:Header>
  <e2b:Body>
    <e2b:ProductName>Sample Product</e2b:ProductName>
  </e2b:Body>
</e2b:Submission>
"""


@pytest.fixture
def sample_input():
    """Return sample workflow input data."""
    return {"xml_content": SAMPLE_XML}
