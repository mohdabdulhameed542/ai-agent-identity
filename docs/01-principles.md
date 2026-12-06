# Workload identity principles

## Credential order

1. Federation or a managed identity comes first. The trust names one specific workload, and the runtime holds no static credential.
2. A workload that can do neither can use a certificate. Its private key stays out of model context and application configuration, and it carries an expiry that gets exercised through rotation.
3. A shared password is the last resort. It lives in a secret store with restricted retrieval, plus a rotation and removal date.

## Token policy

- Bind each access token to one resource. Have the resource validate issuer, signature, audience, and expiry before it looks at permissions. For an opaque reference token, which has no signature the resource can check, the resource calls the authorization server's introspection endpoint instead and applies the result.
- Derive scopes from the tools the approved task needs, and check every tool call against them, down to the specific object and action where that applies.
- Keep lifetimes as short as the operation allows. Request a fresh token for a later operation and drop the old one when the task ends.
- Keep credentials and tokens out of prompts, tool results, model memory, and logs.

## Ownership and delegation

Give every agent its own identity, and keep development, test, and production identities separate. Name a human sponsor for each one, who approves access, reviews grants and usage, and retires the identity.

For work on behalf of a person, record which principal delegated, which agent acted, and which policy authorized the action. Where the agent acts as itself, record its workload identity. Log the target resource, tool, scope, decision, timestamp, outcome, and correlation ID. Sanitize fields before logging so that raw tokens and sensitive tool input stay out of the audit trail.
