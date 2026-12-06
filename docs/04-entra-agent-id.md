# Microsoft Entra Agent ID

Microsoft Entra Agent ID extends Entra identity and security capabilities to AI agents. It supports OAuth 2.0, MCP, and A2A. Agent ID is available to all Entra customers. **Extending Entra security features to agents requires Microsoft Agent 365**, included with Microsoft 365 E7 and available as an add-on for E5, A5, and Business Premium. [Agent ID overview](https://learn.microsoft.com/en-us/entra/agent-id/what-is-microsoft-entra-agent-id)

An agent identity is an account in Entra ID. An agent identity blueprint is a template for creating those accounts. Configure confidential-client credentials on the blueprint. Conditional Access targeting a blueprint applies to identities created from it. Disabling the blueprint prevents all those identities from authenticating. Instance modes are in preview. [Agent identities](https://learn.microsoft.com/en-us/entra/agent-id/what-are-agent-identities), [Agent identity blueprints](https://learn.microsoft.com/en-us/entra/agent-id/agent-blueprint)

An agent user is a subtype of user. An agent identity can have at most one agent user account, and that account cannot have passwords or passkeys. [Agent users](https://learn.microsoft.com/en-us/entra/agent-id/agent-users)

## OAuth flows

| Scenario | Flow | Source |
| --- | --- | --- |
| Local agent | Authorization code with PKCE, as a public client | [Agent OAuth protocols](https://learn.microsoft.com/en-us/entra/agent-id/agent-oauth-protocols) |
| Hosted agent acting for a user | On-Behalf-Of | [Agent OAuth protocols](https://learn.microsoft.com/en-us/entra/agent-id/agent-oauth-protocols) |
| Hosted agent acting as itself | Client credentials | [Agent OAuth protocols](https://learn.microsoft.com/en-us/entra/agent-id/agent-oauth-protocols) |

For production blueprints, use a managed identity with a federated identity credential or use a certificate. Shared client passwords are unsuitable for production blueprints. [Agent OAuth protocols](https://learn.microsoft.com/en-us/entra/agent-id/agent-oauth-protocols)

## Blocked roles and permissions

- Entra roles blocked for agent identities include Global Administrator, Privileged Role Administrator, and User Administrator. Agent identities cannot join role-assignable groups. [Agent ID authorization](https://learn.microsoft.com/en-us/entra/agent-id/authorization-agent-id)
- Blocked Microsoft Graph permissions include `Application.ReadWrite.All`, `RoleManagement.ReadWrite.All`, `User.ReadWrite.All`, and `Directory.AccessAsUser.All`. [Agent ID authorization](https://learn.microsoft.com/en-us/entra/agent-id/authorization-agent-id)
