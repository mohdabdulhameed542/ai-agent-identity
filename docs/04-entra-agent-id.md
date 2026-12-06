# Microsoft Entra Agent ID

Microsoft Entra Agent ID extends Entra identity and security capabilities to AI agents. It supports OAuth 2.0, MCP, and A2A. [Agent ID overview](https://learn.microsoft.com/en-us/entra/agent-id/what-is-microsoft-entra-agent-id)

An agent identity is an account in Entra ID. An agent identity blueprint is a template for creating those accounts. Configure confidential-client credentials on the blueprint. Conditional Access targeting a blueprint applies to identities created from it. Disabling the blueprint prevents all those identities from authenticating. Instance modes are in preview. [Agent identities](https://learn.microsoft.com/en-us/entra/agent-id/what-are-agent-identities), [Agent identity blueprints](https://learn.microsoft.com/en-us/entra/agent-id/agent-blueprint)

An agent user is a subtype of user. An agent identity can have at most one agent user account, and that account cannot have passwords or passkeys. [Agent users](https://learn.microsoft.com/en-us/entra/agent-id/agent-users)

## OAuth flows

[Agent OAuth protocols](https://learn.microsoft.com/en-us/entra/agent-id/agent-oauth-protocols) describes these flows.

| Scenario | Flow |
| --- | --- |
| Local agent | Authorization code with PKCE, as a public client |
| Hosted agent acting for a user | On-Behalf-Of |
| Hosted agent acting as itself | Client credentials (app-only) |

Production blueprints should authenticate with a managed identity plus a federated identity credential, or with a certificate. Shared client passwords are not suitable there. [Agent OAuth protocols](https://learn.microsoft.com/en-us/entra/agent-id/agent-oauth-protocols)

The two token types carry grants in different claims. Delegated tokens, such as those from the On-Behalf-Of flow, carry scopes in `scp`. App-only tokens from client credentials have no `scp`. Their `roles` claim lists the granted app roles when any are granted, so an app-only token can lack it, and a role-protected endpoint must reject tokens without the required role. To tell app-only tokens from delegated ones, check `idtyp` or whether `scp` is present. The sample verifier in `src/agentid/tokens.py` reads `scp` first, then `roles`, then `scope`. Lookup order is not authorization policy: an endpoint meant only for app-only callers first rejects any token that has `scp`, even if its `roles` contains the required role, and then requires that role in `roles`. See the [access token claims reference](https://learn.microsoft.com/en-us/entra/identity-platform/access-token-claims-reference).

## Blocked roles and permissions

- Entra roles blocked for agent identities include Global Administrator, Privileged Role Administrator, and User Administrator. Agent identities cannot join role-assignable groups. [Agent ID authorization](https://learn.microsoft.com/en-us/entra/agent-id/authorization-agent-id)
- Blocked Microsoft Graph permissions include `Application.ReadWrite.All`, `RoleManagement.ReadWrite.All`, `User.ReadWrite.All`, and `Directory.AccessAsUser.All`. [Agent ID authorization](https://learn.microsoft.com/en-us/entra/agent-id/authorization-agent-id)
