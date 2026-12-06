# Managed identities

A managed identity gives a workload running on an Azure resource an Entra service principal whose credentials Azure manages, so the code holds no secret. It can be system-assigned or user-assigned. [Managed identities overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)

## System-assigned or user-assigned

Azure creates the service principal for a system-assigned identity when you enable it, at resource creation or later on an existing supported resource, and deletes it when the resource is deleted. That fits an agent that needs its own permissions and an audit trail naming the specific resource. Its role assignment needs the identity's principal ID, which exists only after the resource is created, and any principal allowed to assign roles can grant it afterwards.

A user-assigned identity is a standalone resource. Create it and its role assignments ahead of time, then attach it to several resources that need the same access. This suits replicas of one agent. Independent agents that happen to need the same permissions still get their own identity, per [Workload identity principles](01-principles.md). Microsoft recommends it for rapidly created resources, because many system-assigned identities created in a short time can hit Entra object-creation rate limits. The cost is a wider blast radius: every resource that carries the identity gets all its permissions, and deleting the identity is a manual step. [Best practice recommendations](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/managed-identity-best-practice-recommendations)

Role assignments are not removed when either kind of identity is deleted, so clean up orphaned assignments (shown as `Identity not found` in the portal) before they count against the subscription limit.

## Requesting a token

On an Azure VM, code asks the Instance Metadata Service for a token at `http://169.254.169.254/metadata/identity/oauth2/token`. The request carries `api-version`, the target in `resource`, and the header `Metadata: true`. The `resource` parameter selects the target API, by App ID URI or client ID. The `aud` claim in the returned token depends on the API's token version: for v2.0 access tokens it is the API's client ID, and for v1.0 access tokens it is usually the App ID URI, so the API validates the audience values it expects for its own token version. Request one resource per token, one per downstream service, matching the single-audience rule in [Workload identity principles](01-principles.md). A resource with several user-assigned identities must also pass `client_id`, `object_id` or `msi_res_id`. App Service and Azure Functions expose `IDENTITY_ENDPOINT` and `IDENTITY_HEADER` instead ([Managed identities in App Service and Azure Functions](https://learn.microsoft.com/azure/app-service/overview-managed-identity)). For code that runs on several hosts, use the Azure Identity library rather than hand-written calls, since it handles the differences between hosts. [Acquire an access token on a virtual machine](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/how-to-use-vm-token)

The boundary is the resource, not the process. Any code on a virtual machine can obtain tokens for every identity attached to it, so keep an untrusted tool runner on a separate resource from the agent's own identity. The managed identity back end also caches tokens for roughly 24 hours per resource URI. Group or app-role changes can therefore take hours to appear in a token, and Microsoft suggests assigning permissions directly to a user-assigned identity when that delay is a problem. [Limitations of authorization with managed identities](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/managed-identity-best-practice-recommendations#limitation-of-using-managed-identities-for-authorization)

## Trusting a managed identity from an app registration

An app registration can accept a user-assigned managed identity token in place of a secret or certificate by holding a federated identity credential. Set the issuer to `https://login.microsoftonline.com/{tenant}/v2.0`, the subject to the managed identity's object (principal) ID, and the audience to `api://AzureADTokenExchange` in the public cloud. The identity and the app must share a tenant, and only user-assigned identities qualify. The workload requests a managed identity token for the audience `api://AzureADTokenExchange` and presents it as the client assertion. With Azure Identity libraries that is the scope `api://AzureADTokenExchange/.default`; a raw IMDS request uses `resource=api://AzureADTokenExchange`, with no `/.default`. An application or user-assigned identity can hold at most 20 federated credentials. [Configure an application to trust a managed identity](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-config-app-trust-managed-identity)

[Microsoft Entra Agent ID](04-entra-agent-id.md) describes this as the production pattern for blueprints.

## Ownership

Whichever type you choose, record a sponsor for the identity, grant only what the workload needs, and note which resources can act under it.
