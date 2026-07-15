"""Demo visualization helpers for client presentations."""

from __future__ import annotations

import json
import webbrowser
from pathlib import Path
from typing import Any

NODE_COLORS = {
    "planner": "#4f46e5",
    "executor": "#0891b2",
    "reviewer": "#059669",
{% if cookiecutter.include_hitl == "y" %}
    "human_review": "#d97706",
{% endif %}
}


def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def default_sample_xml_path() -> Path:
    return _project_root() / "samples" / "e2b_demo_submission.xml"


def load_xml_file(path: Path) -> str:
    """Read XML content from a file."""
    return path.read_text(encoding="utf-8")


def print_graph_terminal(app: Any) -> None:
    """Print the workflow graph in the terminal when grandalf is available."""
    graph = app.get_graph()
    try:
        graph.print_ascii()
        return
    except (ImportError, ValueError):
        pass

    print("  __start__")
    print("      |")
    print("   planner")
    print("      |")
    print("   executor <--+")
    print("    |  |       |")
    print("    |  +-- continue")
    print("    |")
    print(" reviewer ----+--> __end__ (complete)")
    print("    |          +--> planner (iterate)")
{% if cookiecutter.include_hitl == "y" %}
    print("    +---------> human_review --> executor / __end__")
{% endif %}


def _mermaid_with_highlights(mermaid: str, executed_nodes: list[str]) -> str:
    if not executed_nodes:
        return mermaid

    unique_nodes = list(dict.fromkeys(executed_nodes))
    style_lines = [
        f"    classDef executed fill:{NODE_COLORS.get(node, '#6366f1')},color:#fff,stroke-width:2px;"
        for node in unique_nodes
    ]
    class_assignments = [f"    class {node} executed;" for node in unique_nodes]
    return mermaid.rstrip() + "\n" + "\n".join(style_lines + class_assignments) + "\n"


def _execution_timeline_html(events: list[dict[str, Any]]) -> str:
    rows: list[str] = []
    for index, event in enumerate(events, start=1):
        color = NODE_COLORS.get(event["node"], "#64748b")
        message = event.get("message", "")
        detail = event.get("detail", "")
        rows.append(
            f"""
            <div class="step">
              <div class="step-index">{index}</div>
              <div class="step-body">
                <div class="step-node" style="background:{color}">{event["node"]}</div>
                <div class="step-message">{message}</div>
                {f'<div class="step-detail">{detail}</div>' if detail else ""}
              </div>
            </div>
            """
        )
    return "\n".join(rows)


def write_demo_report(
    app: Any,
    *,
    events: list[dict[str, Any]],
    result: dict[str, Any],
    xml_source: str,
    output_dir: Path | None = None,
    open_browser: bool = True,
) -> Path:
    """Write an HTML demo report with the LangGraph diagram and execution trace."""
    output_root = output_dir or (_project_root() / "demo_output")
    output_root.mkdir(parents=True, exist_ok=True)

    executed_nodes = [event["node"] for event in events]
    mermaid = _mermaid_with_highlights(app.get_graph().draw_mermaid(), executed_nodes)
    timeline_html = _execution_timeline_html(events)
    final_output = json.dumps(result.get("final_output"), indent=2, default=str)
    decisions = json.dumps(result.get("decisions", []), indent=2, default=str)

    report_path = output_root / "workflow_demo.html"
    report_path.write_text(
        f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{{ cookiecutter.workflow_title }} — LangGraph Demo</title>
  <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
  <style>
    :root {{
      color-scheme: light;
      font-family: "Segoe UI", Tahoma, sans-serif;
      background: #f8fafc;
      color: #0f172a;
    }}
    body {{ margin: 0; }}
    .hero {{
      background: linear-gradient(135deg, #312e81, #1e3a8a);
      color: white;
      padding: 28px 40px;
    }}
    .hero h1 {{ margin: 0 0 8px; font-size: 28px; }}
    .hero p {{ margin: 0; opacity: 0.9; }}
    .container {{ max-width: 1200px; margin: 0 auto; padding: 24px 40px 48px; }}
    .card {{
      background: white;
      border: 1px solid #e2e8f0;
      border-radius: 14px;
      padding: 24px;
      margin-bottom: 24px;
      box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
    }}
    .card h2 {{ margin-top: 0; font-size: 20px; }}
    .legend {{
      display: flex;
      gap: 16px;
      flex-wrap: wrap;
      margin-top: 16px;
    }}
    .legend-item {{
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 14px;
    }}
    .legend-swatch {{
      width: 14px;
      height: 14px;
      border-radius: 4px;
    }}
    .mermaid {{ display: flex; justify-content: center; }}
    .step {{
      display: flex;
      gap: 16px;
      padding: 14px 0;
      border-bottom: 1px solid #e2e8f0;
    }}
    .step:last-child {{ border-bottom: none; }}
    .step-index {{
      width: 28px;
      height: 28px;
      border-radius: 50%;
      background: #e2e8f0;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      flex-shrink: 0;
    }}
    .step-node {{
      display: inline-block;
      color: white;
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      margin-bottom: 6px;
    }}
    .step-message {{ font-size: 15px; font-weight: 600; }}
    .step-detail {{ color: #475569; font-size: 13px; margin-top: 4px; }}
    pre {{
      background: #0f172a;
      color: #e2e8f0;
      padding: 16px;
      border-radius: 10px;
      overflow-x: auto;
      font-size: 13px;
      line-height: 1.5;
    }}
    .source {{ color: #475569; font-size: 14px; }}
  </style>
</head>
<body>
  <div class="hero">
    <h1>{{ cookiecutter.workflow_title }}</h1>
    <p>LangGraph plan-execute-review workflow demo</p>
  </div>
  <div class="container">
    <div class="card">
      <h2>Workflow Topology</h2>
      <p class="source">Input file: <strong>{xml_source}</strong></p>
      <div class="mermaid">
{mermaid}
      </div>
      <div class="legend">
        <div class="legend-item"><span class="legend-swatch" style="background:#4f46e5"></span>Planner</div>
        <div class="legend-item"><span class="legend-swatch" style="background:#0891b2"></span>Executor</div>
        <div class="legend-item"><span class="legend-swatch" style="background:#059669"></span>Reviewer</div>
{% if cookiecutter.include_hitl == "y" %}
        <div class="legend-item"><span class="legend-swatch" style="background:#d97706"></span>Human Review</div>
{% endif %}
      </div>
    </div>

    <div class="card">
      <h2>Execution Trace</h2>
      {timeline_html}
    </div>

    <div class="card">
      <h2>Agent Decisions</h2>
      <pre>{decisions}</pre>
    </div>

    <div class="card">
      <h2>Final Output</h2>
      <pre>{final_output}</pre>
    </div>
  </div>
  <script>mermaid.initialize({{ startOnLoad: true, theme: "neutral" }});</script>
</body>
</html>
""",
        encoding="utf-8",
    )

    if open_browser:
        webbrowser.open(report_path.resolve().as_uri())

    return report_path


def collect_stream_event(node: str, update: dict[str, Any]) -> dict[str, Any]:
    """Normalize a LangGraph stream update for demo display."""
    message = ""
    messages = update.get("messages") or []
    if messages:
        message = getattr(messages[-1], "content", str(messages[-1]))

    detail = ""
    decisions = update.get("decisions") or []
    if decisions:
        detail = json.dumps(decisions[-1], default=str)

    return {
        "node": node,
        "message": message,
        "detail": detail,
        "update": update,
    }


def print_demo_banner(xml_path: Path) -> None:
    print()
    print("=" * 60)
    print("  {{ cookiecutter.workflow_title }} - LangGraph Demo")
    print("=" * 60)
    print(f"  Input XML : {xml_path}")
    print()


def print_demo_step(index: int, event: dict[str, Any]) -> None:
    node = event["node"].upper()
    print(f"[{index:02d}] {node:<14} {event['message']}")
    if event.get("detail"):
        print(f"      detail: {event['detail']}")
