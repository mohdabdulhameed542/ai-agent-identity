# Workload identity principles

## Credential order

1. Federation or a managed identity comes first. The trust names one specific workload, and the runtime holds no static credential.
2. A workload that can do neither can use a certificate. Its private key stays out of model context and application configuration, and it carries an expiry that gets exercised through rotation.
3. A shared password is the last resort. It lives in a secret store with restricted retrieval, plus a rotation and removal date.

## Token policy

- Each access token is bound to one resource. The resource validates issuer, signature, audience, and expiry before it looks at permissions.
- Scopes come from the tools the approved task needs, and every tool call is checked against them, down to the specific object and action where that applies.
- Lifetimes should be as short as the operation allows. A later operation gets a fresh token, and the old one is dropped when the task ends.
- Prompts, tool results, model memory, and logs never contain credentials or tokens.

## Ownership and delegation

Every agent gets its own identity, and development, test, and production use different ones. A human sponsor owns each identity: that person approves access, reviews grants and usage, and retires it.

For work on behalf of a person, record which principal delegated, which agent acted, and which policy authorized the action. Where the agent acts as itself, record its workload identity. Log the target resource, tool, scope, decision, timestamp, outcome, and correlation ID. Fields are sanitized before logging, and raw tokens and sensitive tool input never reach the audit trail.
