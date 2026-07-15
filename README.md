# DevIQ LangGraph Workflow Cookiecutter Template

Cookiecutter template for scaffolding DevIQ LangGraph workflows with the **plan-execute-review** topology.

## Usage

Generate a new workflow project interactively:

```bash
cookiecutter .
```

Generate with defaults (E2B XML Parser):

```bash
cookiecutter . --no-input
```

Generate to a specific output directory:

```bash
cookiecutter . --no-input --output-dir .
```

## Variables

| Variable | Description | Default |
|---|---|---|
| `workflow_name` | Kebab-case directory name used for project scaffolding | `e2b-xml-parser` |
| `workflow_class_name` | PascalCase name used for AWS CDK stack provisioning | `E2BXmlParser` |
| `pattern_category` | Domain categorization on the DevIQ platform | `document-processing` |
| `primary_pattern` | Core LangGraph topology pattern | `plan-execute-review` |
| `include_hitl` | Enables `interrupt()` node for Intake Portal reviews | `y` |
| `include_guardrails` | Scaffolds `guardrails.py` for rule-based validations | `y` |
| `use_langgraph_server` | Deploys to licensed LangGraph server (prod standard) | `y` |
| `llm_provider` | Forces usage of LiteLLM proxy per DevIQ IVP standards | `litellm` |
| `bedrock_llm_model` | Target model version (Haiku for parsing, Sonnet for reasoning) | `anthropic.claude-3-5-haiku-20241022-v1:0` |
| `use_shared_database` | Utilizes `deviq-shared-ecs-cluster` shared PostgreSQL for state checkpoints | `y` |

### Derived Variables

| Variable | Description |
|---|---|
| `module_name` | Snake_case Python module name (derived from `workflow_name`) |
| `workflow_title` | Human-readable title for README headers |
| `stack_module_name` | CDK stack module filename |

## LangGraph Workflow Pattern

The core graph is a plan-execute-review loop with optional human escalation:

```
Start → Planner Agent → Executor Agent
                    ↑            |
                    |     (more steps — loop)
                    |            |
                    |     (all steps done)
                    |            v
                    |      Reviewer Agent
                    |       /   |     \
                    |  complete iterate human_review
                    |     |      |         |
                    |     v      |    Human Review (interrupt)
                    |   End OK   |      /         \
                    +-----------+   approved   rejected
Executor (on error) → End Error
```

### WorkflowState Fields

- `execution_id`, `tenant_id`, `input_data`
- `messages` (LangChain message history)
- `plan`, `current_step`, `enriched_data`
- `decisions` (audit trail)
- `needs_human_review`, `error`, `final_output`

## Template Structure

```
cookiecutter.json
hooks/
  pre_gen_project.py    # Validates kebab-case / PascalCase naming
  post_gen_project.py   # Removes disabled optional files
{{cookiecutter.workflow_name}}/
  samples/e2b_demo_submission.xml   # Demo input XML
  src/{{cookiecutter.module_name}}/   # LangGraph workflow code (incl. demo.py)
  infrastructure/cdk/                  # AWS CDK stack
  tests/                               # Pytest suite
```

Generated projects support three CLI modes:

```bash
python -m <module_name>.main --dry-run   # compile graph + print topology
python -m <module_name>.main --demo      # live trace + HTML report
python -m <module_name>.main --xml-file samples/e2b_demo_submission.xml
```

## DevIQ Deployment Notes

- **LiteLLM Proxy:** All LLM calls route through the DevIQ IVP LiteLLM proxy (`LITELLM_PROXY_URL`).
- **Shared ECS Cluster:** CDK stack targets `deviq-shared-ecs-cluster` for Fargate deployment.
- **Shared PostgreSQL:** When enabled, LangGraph checkpoints use `PostgresSaver` against the shared database.
- **LangGraph Server:** When enabled, includes `langgraph.json` and `Dockerfile` for licensed server deployment.

## Requirements

- Python 3.11+
- [Cookiecutter](https://cookiecutter.readthedocs.io/) 2.x

```bash
pip install cookiecutter
```

## Regenerating for Other Workflows

This template is reusable for any DevIQ workflow. Change the variables at generation time to scaffold different workflows while keeping the same plan-execute-review topology.
