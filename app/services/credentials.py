"""One shared async credential so tokens are cached across requests.

In Azure, the Function App's managed identity is used directly (ManagedIdentityCredential).
DefaultAzureCredential walks a chain of credential types first, and each one that fails
adds latency to the first request on every new instance.

Locally, set AZURE_CLI_TENANT_ID to make the Azure CLI login target the tenant that owns
your resources. Set AZURE_CLIENT_ID in Azure only if you use a user-assigned identity.
"""
import os

from azure.core.credentials_async import AsyncTokenCredential
from azure.identity.aio import AzureCliCredential, DefaultAzureCredential, ManagedIdentityCredential

_credential: AsyncTokenCredential | None = None


def _running_in_azure() -> bool:
    # Both are set by App Service / Azure Functions when a managed identity is available.
    return bool(os.getenv("IDENTITY_ENDPOINT") or os.getenv("MSI_ENDPOINT"))


def get_credential() -> AsyncTokenCredential:
    global _credential
    if _credential is None:
        cli_tenant = os.getenv("AZURE_CLI_TENANT_ID")
        if _running_in_azure():
            _credential = ManagedIdentityCredential(client_id=os.getenv("AZURE_CLIENT_ID"))
        elif cli_tenant:
            _credential = AzureCliCredential(tenant_id=cli_tenant)
        else:
            _credential = DefaultAzureCredential()
    return _credential
