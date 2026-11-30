from typing import Any

from azure.ai.projects.aio import AIProjectClient

from app.config import get_settings
from app.services.credentials import get_credential


async def list_model_deployments() -> list[dict[str, Any]]:
    """List model deployments in the Azure AI Foundry project: model name, deployment, API version."""
    settings = get_settings()
    endpoint = settings.ai_project_endpoint
    if not endpoint:
        raise RuntimeError("AZURE_AI_PROJECT_ENDPOINT is not configured")

    results: list[dict[str, Any]] = []
    async with AIProjectClient(endpoint=endpoint, credential=get_credential()) as client:
        async for dep in client.deployments.list():
            results.append(
                {
                    "model_name": getattr(dep, "model_name", None),
                    "deployment": dep.name,
                    "api_version": settings.model_api_version,
                }
            )
    return results
