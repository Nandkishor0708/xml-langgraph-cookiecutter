"""AWS CDK stack for {{ cookiecutter.workflow_title }}."""

from aws_cdk import (
    CfnOutput,
    Duration,
    RemovalPolicy,
    Stack,
    Tags,
    aws_ec2 as ec2,
    aws_ecs as ecs,
    aws_iam as iam,
    aws_logs as logs,
)
from constructs import Construct


class {{ cookiecutter.workflow_class_name }}Stack(Stack):
    """Provision ECS resources for the {{ cookiecutter.workflow_name }} workflow."""

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        workflow_name: str,
        pattern_category: str,
        use_shared_database: bool = {{ "True" if cookiecutter.use_shared_database == "y" else "False" }},
        use_langgraph_server: bool = {{ "True" if cookiecutter.use_langgraph_server == "y" else "False" }},
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        Tags.of(self).add("workflow_name", workflow_name)
        Tags.of(self).add("pattern_category", pattern_category)
        Tags.of(self).add("primary_pattern", "{{ cookiecutter.primary_pattern }}")

        vpc = ec2.Vpc.from_lookup(self, "Vpc", is_default=True)

        cluster = ecs.Cluster.from_cluster_attributes(
            self,
            "SharedCluster",
            cluster_name="deviq-shared-ecs-cluster",
            vpc=vpc,
            security_groups=[],
        )

        log_group = logs.LogGroup(
            self,
            "WorkflowLogGroup",
            log_group_name=f"/deviq/{workflow_name}",
            retention=logs.RetentionDays.ONE_MONTH,
            removal_policy=RemovalPolicy.DESTROY,
        )

        task_role = iam.Role(
            self,
            "TaskRole",
            assumed_by=iam.ServicePrincipal("ecs-tasks.amazonaws.com"),
            description=f"Task role for {workflow_name}",
        )
        task_role.add_managed_policy(
            iam.ManagedPolicy.from_aws_managed_policy_name("AmazonBedrockFullAccess")
        )

        task_definition = ecs.FargateTaskDefinition(
            self,
            "TaskDefinition",
            memory_limit_mib=1024,
            cpu=512,
            task_role=task_role,
        )

        container_env = {
            "WORKFLOW_NAME": workflow_name,
            "PATTERN_CATEGORY": pattern_category,
            "LLM_PROVIDER": "{{ cookiecutter.llm_provider }}",
            "BEDROCK_LLM_MODEL": "{{ cookiecutter.bedrock_llm_model }}",
            "LITELLM_PROXY_URL": "https://litellm-proxy.deviq.internal",
        }

        if use_shared_database:
            container_env["DEVIQ_SHARED_DB_URI"] = (
                "postgresql://user:pass@deviq-shared-ecs-cluster:5432/langgraph"
            )
            container_env["USE_SHARED_DATABASE"] = "true"

        container = task_definition.add_container(
            "WorkflowContainer",
            image=ecs.ContainerImage.from_registry("public.ecr.aws/docker/library/python:3.11-slim"),
            logging=ecs.LogDrivers.aws_logs(stream_prefix=workflow_name, log_group=log_group),
            environment=container_env,
        )

        if use_langgraph_server:
            container.add_port_mappings(ecs.PortMapping(container_port=8123))

        service = ecs.FargateService(
            self,
            "WorkflowService",
            cluster=cluster,
            task_definition=task_definition,
            desired_count=1,
            assign_public_ip=False,
        )

        CfnOutput(self, "ServiceName", value=service.service_name)
        CfnOutput(self, "LogGroupName", value=log_group.log_group_name)
