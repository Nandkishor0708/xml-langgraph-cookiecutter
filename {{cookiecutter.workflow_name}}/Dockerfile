{% if cookiecutter.use_langgraph_server == "y" %}
FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src/ ./src/

RUN pip install --no-cache-dir -e .

ENV WORKFLOW_NAME={{ cookiecutter.workflow_name }}
ENV PATTERN_CATEGORY={{ cookiecutter.pattern_category }}
ENV LLM_PROVIDER={{ cookiecutter.llm_provider }}
ENV BEDROCK_LLM_MODEL={{ cookiecutter.bedrock_llm_model }}

EXPOSE 8123

CMD ["langgraph", "dev", "--host", "0.0.0.0", "--port", "8123"]
{% endif %}
