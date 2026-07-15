"""CLI entrypoint for {{ cookiecutter.workflow_title }}."""

import argparse
import json
import uuid
from pathlib import Path
from typing import Any

from {{ cookiecutter.module_name }}.demo import (
    collect_stream_event,
    default_sample_xml_path,
    load_xml_file,
    print_demo_banner,
    print_demo_step,
    print_graph_terminal,
    write_demo_report,
)
from {{ cookiecutter.module_name }}.graph import build_graph, create_initial_state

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


def _resolve_input_data(args: argparse.Namespace) -> tuple[dict[str, Any], Path | None]:
    if args.input_json:
        return json.loads(args.input_json), None

    if args.xml_file:
        xml_path = Path(args.xml_file)
        return {"xml_content": load_xml_file(xml_path)}, xml_path

    if args.demo:
        xml_path = default_sample_xml_path()
        return {"xml_content": load_xml_file(xml_path)}, xml_path

    return {"xml_content": SAMPLE_XML}, None


def _run_demo(app: Any, initial_state: dict[str, Any], config: dict[str, Any], xml_path: Path) -> None:
    print_demo_banner(xml_path)
    print("Workflow Graph")
    print("-" * 60)
    print_graph_terminal(app)
    print("-" * 60)
    print()
    print("Live Execution")
    print("-" * 60)

    events: list[dict[str, Any]] = []
    final_state: dict[str, Any] = dict(initial_state)

    for stream_event in app.stream(initial_state, config=config):
        for node, update in stream_event.items():
            event = collect_stream_event(node, update)
            events.append(event)
            print_demo_step(len(events), event)
            final_state.update(update)

    print("-" * 60)
    report_path = write_demo_report(
        app,
        events=events,
        result=final_state,
        xml_source=str(xml_path),
    )
    print()
    print(f"Demo report opened in browser: {report_path}")
    print("Share this HTML file with your client for the visual workflow summary.")


def main() -> None:
    """Run the workflow from the command line."""
    parser = argparse.ArgumentParser(description="{{ cookiecutter.workflow_title }}")
    parser.add_argument("--dry-run", action="store_true", help="Compile graph without invoking")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run client demo with visual LangGraph report and live execution trace",
    )
    parser.add_argument(
        "--xml-file",
        default=None,
        help="Path to an E2B XML file to parse (default: samples/e2b_demo_submission.xml in demo mode)",
    )
    parser.add_argument("--execution-id", default=None, help="Execution identifier")
    parser.add_argument("--tenant-id", default="default-tenant", help="Tenant identifier")
    parser.add_argument("--input-json", default=None, help="JSON input payload")
    args = parser.parse_args()

    use_memory = args.dry_run or args.demo
    app = build_graph(use_memory_checkpointer=use_memory)

    if args.dry_run:
        print("Graph compiled successfully.")
        print(f"Nodes: {list(app.get_graph().nodes.keys())}")
        print()
        print("Workflow Graph")
        print("-" * 60)
        print_graph_terminal(app)
        return

    input_data, xml_path = _resolve_input_data(args)
    execution_id = args.execution_id or str(uuid.uuid4())
    initial_state = create_initial_state(execution_id, args.tenant_id, input_data)
    config = {"configurable": {"thread_id": execution_id}}

    if args.demo:
        if xml_path is None:
            xml_path = default_sample_xml_path()
        _run_demo(app, initial_state, config, xml_path)
        return

    result = app.invoke(initial_state, config=config)
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
