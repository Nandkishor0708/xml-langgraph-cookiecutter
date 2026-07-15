#!/usr/bin/env python3
"""AWS CDK application entrypoint for {{ cookiecutter.workflow_title }}."""

import aws_cdk as cdk

from stacks.{{ cookiecutter.stack_module_name }} import {{ cookiecutter.workflow_class_name }}Stack

app = cdk.App()

{{ cookiecutter.workflow_class_name }}Stack(
    app,
    "{{ cookiecutter.workflow_class_name }}Stack",
    workflow_name="{{ cookiecutter.workflow_name }}",
    pattern_category="{{ cookiecutter.pattern_category }}",
    use_shared_database={{ "True" if cookiecutter.use_shared_database == "y" else "False" }},
    use_langgraph_server={{ "True" if cookiecutter.use_langgraph_server == "y" else "False" }},
    env=cdk.Environment(
        account=app.node.try_get_context("account"),
        region=app.node.try_get_context("region") or "us-east-1",
    ),
)

app.synth()
