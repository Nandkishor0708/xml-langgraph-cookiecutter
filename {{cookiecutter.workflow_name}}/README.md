# {{ cookiecutter.workflow_title }}

LangGraph **plan-execute-review** workflow for E2B XML parsing, generated from the DevIQ cookiecutter template.

## Pattern

- **Category:** `{{ cookiecutter.pattern_category }}`
- **Topology:** `{{ cookiecutter.primary_pattern }}`
- **LLM:** `{{ cookiecutter.llm_provider }}` proxy → `{{ cookiecutter.bedrock_llm_model }}`

## Workflow Topology

```
Start → Planner → Executor → (loop) → Reviewer
                         ↓ error → End Error
                         ↓ done  → Reviewer
Reviewer → complete → End OK
         → iterate → Planner
{% if cookiecutter.include_hitl == "y" %}
         → human_review → Human Review (interrupt)
              → approved → Executor
              → rejected → End Error
{% endif %}
```

## Quick Start

```bash
pip install -e ".[dev]"
cp .env.example .env
pytest
python -m {{ cookiecutter.module_name }}.main --dry-run
python -m {{ cookiecutter.module_name }}.main --demo
```

### CLI Modes

| Flag | Description |
|---|---|
| `--dry-run` | Compile the graph and print the workflow topology |
| `--demo` | Run live execution with terminal trace and HTML report |
| `--xml-file PATH` | Use a custom E2B XML file (defaults to `samples/e2b_demo_submission.xml` in demo mode) |

## Configuration

| Variable | Description |
|---|---|
| `LITELLM_PROXY_URL` | LiteLLM proxy endpoint (DevIQ IVP standard) |
| `BEDROCK_LLM_MODEL` | Target Bedrock model ID |
| `AWS_REGION` | AWS region for Bedrock |
{% if cookiecutter.use_shared_database == "y" %}
| `DEVIQ_SHARED_DB_URI` | Shared PostgreSQL for LangGraph checkpoints |
{% endif %}

## Features

| Feature | Enabled |
|---|---|
| HITL (`interrupt()`) | {{ cookiecutter.include_hitl }} |
| Guardrails | {{ cookiecutter.include_guardrails }} |
| LangGraph Server | {{ cookiecutter.use_langgraph_server }} |
| Shared Database | {{ cookiecutter.use_shared_database }} |

## Deployment

{% if cookiecutter.use_langgraph_server == "y" %}
### LangGraph Server

```bash
langgraph dev
```

Or build the Docker image:

```bash
docker build -t {{ cookiecutter.workflow_name }} .
```
{% endif %}

### AWS CDK

```bash
cd infrastructure/cdk
pip install -r requirements.txt
cdk synth
```

## Project Structure

```
samples/
└── e2b_demo_submission.xml   # Demo input XML

src/{{ cookiecutter.module_name }}/
├── agents/          # Planner, Executor, Reviewer
├── nodes/           # Routing and HITL nodes
├── tools/           # E2B XML parsing tools
├── demo.py          # Client demo visualization (HTML report)
├── graph.py         # LangGraph definition
├── state.py         # WorkflowState
└── main.py          # CLI entrypoint
```
