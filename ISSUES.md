# Draft issues

## Test unknown key IDs

**Labels** `good first issue`, `tests`

Mint a token signed by the fixture key with a key ID absent from the JWKS. This covers failure during key selection.

**Acceptance criteria**

- The authenticated tool call returns 401 and an `invalid_token` Bearer challenge.
- The test uses the existing server fixture and adds no dependencies.

## Test audience matching with a trailing slash

**Labels** `good first issue`, `tests`

Cover a token minted for the configured resource URI with an extra trailing slash.

**Acceptance criteria**

- The tool returns 401 with `invalid_token`.
- The existing token for the exact resource URI still succeeds.

## Test metadata responses with a hostile Host header

**Labels** `good first issue`, `tests`

Send an authorization request with a Host header for a different origin and verify discovery still uses the configured resource.

**Acceptance criteria**

- The 401 challenge contains the configured resource's metadata URL.
- The supplied host never appears in the challenge.

## Document the Google Cloud Terraform inputs

**Labels** `good first issue`, `documentation`

Add a placeholder configuration example and match its names to the Terraform variables.

**Acceptance criteria**

- The example lists the required inputs and explains the optional branch input.
- The example uses placeholders, and product statements cite URLs from the approved facts.
