import asyncio
from typing import Any

from azure.ai.projects.aio import AIProjectClient

from app.config import get_settings
from app.services.credentials import get_credential

# The deployment list is fetched once and kept in memory until the Function App restarts.
_client: AIProjectClient | None = None
_cache: list[dict[str, Any]] | None = None
_lock = asyncio.Lock()


def _get_client() -> AIProjectClient:
    """One client for the life of the worker, so its HTTP connection is reused."""
    global _client
    if _client is None:
        endpoint = get_settings().ai_project_endpoint
        if not endpoint:
            raise RuntimeError("AZURE_AI_PROJECT_ENDPOINT is not configured")
        _client = AIProjectClient(endpoint=endpoint, credential=get_credential())
    return _client


async def _fetch_deployments() -> list[dict[str, Any]]:
    api_version = get_settings().model_api_version
    return [
        {
            "model_name": getattr(dep, "model_name", None),
            "deployment": dep.name,
            "api_version": api_version,
        }
        async for dep in _get_client().deployments.list()
    ]


async def list_model_deployments() -> list[dict[str, Any]]:
    """List model deployments in the Azure AI Foundry project: model name, deployment, API version."""
    global _cache
    if _cache is not None:
        return _cache

    async with _lock:
        # Another request may have filled the cache while this one waited.
        if _cache is None:
            _cache = await _fetch_deployments()
        return _cache
