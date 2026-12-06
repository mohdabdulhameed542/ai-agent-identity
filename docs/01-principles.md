# Workload identity principles

## Credential order

1. Start with workload federation or a managed identity. Set the trust to the specific workload and remove static credentials from the runtime.
2. Use a certificate if the workload cannot federate or use a managed identity. Keep its private key outside model context and application configuration. Set an expiry and practice rotation.
3. Treat a shared password as a last resort. Keep it in a secret store, limit who can retrieve it, and set a rotation and removal date.

## Token policy

- Bind each access token to one resource. Validate the issuer, signature, audience, and expiry at the resource before checking permissions.
- Calculate scopes from the tools the approved task needs. Enforce the scope for every tool call and check the specific object and action where applicable.
- Set the shortest lifetime that covers the operation. Acquire a fresh token for a later operation and release it when the task ends.
- Keep credentials and tokens out of prompts, tool results, model memory, and logs.

## Ownership and delegation

Give each agent its own identity, including distinct identities across environments. Assign a human sponsor or owner who can approve access, review grants and usage, and retire the identity.

For work on behalf of a person, record which principal delegated, which agent acted, and which policy authorized the action. Where the agent acts as itself, record its workload identity. Log the target resource, tool, scope, decision, timestamp, outcome, and correlation ID. Sanitize fields before logging and keep raw tokens and sensitive tool input out of the audit trail.
