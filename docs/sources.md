# Sources

Product facts used in this repository, each with the official page it came from. Pages were read on 2026-12-06; recheck them before relying on a detail.

## MCP authorization (<https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization> ; "latest" currently links to 2026-07-28)
- Built on OAuth 2.1 IETF draft (draft-ietf-oauth-v2-1-13) plus RFC 6750, 8414, 7591, 8707, 9728, 9207, Client ID Metadata Documents draft, OIDC Discovery 1.0.
- "A protected MCP server acts as an OAuth 2.1 resource server."
- MCP servers MUST implement OAuth 2.0 Protected Resource Metadata (RFC 9728). Example 401 response carries a WWW-Authenticate Bearer challenge with a resource_metadata parameter pointing at the metadata URL.
- Authorization servers MUST provide RFC 8414 metadata or OIDC Discovery; clients MUST support both.
- Clients MUST implement Resource Indicators (RFC 8707); the `resource` parameter MUST be included in authorization and token requests.
- PKCE comes from the OAuth 2.1 base (spec flow shows code_challenge).
- MCP servers MUST validate that access tokens were issued specifically for them as the intended audience. Servers MUST NOT accept or transit any other tokens. Clients MUST NOT send tokens other than ones issued by the MCP server's authorization server.
- Client registration: Client ID Metadata Documents (SHOULD), pre-registration, or Dynamic Client Registration (MAY, deprecated, kept for backwards compatibility).
- Insufficient scope at runtime: server SHOULD respond 403 with a WWW-Authenticate challenge whose error parameter is insufficient_scope, plus scope and resource_metadata parameters; clients SHOULD step up.

## Entra workload identity federation
- <https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation> : scenarios include Kubernetes, GitHub Actions, Google Cloud, AWS, SPIFFE/SPIRE, Azure Pipelines. Issuer, subject and audiences must case-sensitively match the external token. Entra-issued tokens may not be used for federated identity flows.
- <https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust> : recommended audience `api://AzureADTokenExchange`; max 20 federated identity credentials per application or user-assigned managed identity; GitHub issuer `https://token.actions.githubusercontent.com`; subjects: `repo:ORG/REPO:environment:NAME`, `repo:ORG/REPO:ref:refs/heads/BRANCH`, `repo:ORG/REPO:ref:refs/tags/TAG`, pull request `repo:ORG/REPO:pull_request` (GitHub's documented value; Learn shows `pull-request`, so tell readers to check the sub claim of a real token). Pattern matching isn't supported for branches and tags.
- GitHub OIDC (<https://docs.github.com/en/actions/reference/security/oidc>): the job must grant the id-token permission at write level; issuer <https://token.actions.githubusercontent.com>; default audience is the URL of the repository owner; claims include sub, aud, repository, ref, environment, job_workflow_ref. Repositories created after July 15, 2026 use an immutable default subject format `repo:OWNER@OWNER-ID/REPO@REPO-ID:ref:refs/heads/BRANCH`.

## Google Cloud WIF (<https://cloud.google.com/iam/docs/workload-identity-federation> and <https://cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines>)
- Grants external workloads access "by using federated identities instead of service account keys"; follows OAuth 2.0 token exchange.
- GitHub: map at minimum the google.subject attribute to the assertion sub claim; you must use an attribute condition restricting tokens to your GitHub organization, for example a CEL expression comparing the assertion repository_owner claim with your organization name; issuer `https://token.actions.githubusercontent.com/`.

## AWS
- <https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html> : OIDC provider URL must begin with <https://>; audience is the client ID. Do NOT state the GitHub audience value or condition keys unless you also cite GitHub's AWS guide; prefer a trust-policy example whose sub condition matches `repo:octo-org/octo-repo:ref:refs/heads/main` style, citing <https://docs.github.com/en/actions/reference/security/oidc>.

## Microsoft Entra Agent ID (all under <https://learn.microsoft.com/en-us/entra/agent-id/>)
- what-is-microsoft-entra-agent-id: "an identity and security framework that extends Microsoft Entra capabilities to AI agents"; supports OAuth 2.0, MCP and A2A; "Agent ID is available for all Microsoft Entra customers"; extending Entra security features to agents requires Microsoft Agent 365 (included with Microsoft 365 E7, add-on for E5/A5/Business Premium).
- what-are-agent-identities: agent identities are identity accounts in Entra ID.
- agent-blueprint: an agent identity blueprint is a template for creating agent identities; credentials for confidential clients are configured on the blueprint; Conditional Access can target a blueprint (applies to all agent identities created from it); disabling a blueprint stops all its agent identities authenticating; instance modes are in preview.
- agent-oauth-protocols: local agent: auth code + PKCE (public client); hosted agent for a user: On-Behalf-Of; hosted agent as itself: client credentials; shared client credentials (passwords) should not be used in production for blueprints; prefer managed identity + federated identity credential or certificates.
- agent-users: an agent's user account is a subtype of user, at most one per agent identity, can't have passwords or passkeys.
- authorization-agent-id: roles such as Global Administrator, Privileged Role Administrator, User Administrator can't be assigned to agent identities; agent identities can't be members of role-assignable groups; high-risk Graph permissions such as Application.ReadWrite.All, RoleManagement.ReadWrite.All, User.ReadWrite.All, Directory.AccessAsUser.All are blocked for agents.

## Managed identities (cite <https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview>)
- Only make general statements: no credentials to manage; system-assigned vs user-assigned. Keep to what that overview page says.
