"""Environment-driven application settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for {{ cookiecutter.workflow_title }}."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    workflow_name: str = "{{ cookiecutter.workflow_name }}"
    pattern_category: str = "{{ cookiecutter.pattern_category }}"
    primary_pattern: str = "{{ cookiecutter.primary_pattern }}"
    llm_provider: str = "{{ cookiecutter.llm_provider }}"
    bedrock_llm_model: str = "{{ cookiecutter.bedrock_llm_model }}"
    litellm_proxy_url: str = "http://localhost:4000"
    aws_region: str = "us-east-1"
    deviq_shared_db_uri: str = "postgresql://user:pass@localhost:5432/langgraph"
    use_shared_database: bool = {{ "True" if cookiecutter.use_shared_database == "y" else "False" }}


settings = Settings()
