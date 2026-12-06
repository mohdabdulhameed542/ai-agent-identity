# Draft issues

## Test the JWKS URL path

**Labels** `good first issue`, `tests`

The tests only exercise a local JWKS file. Cover `TokenVerifier` with an HTTPS JWKS URL by serving the key document from a stub client, and check that a plain HTTP URL is rejected.

**Acceptance criteria**

- A token signed by the served key verifies.
- An `http://` JWKS URL raises `ValueError`.
- The test adds no dependencies.

## Test the metadata route with a query string

**Labels** `good first issue`, `tests`

The metadata route matches the exact path. Decide whether a query string should be accepted, implement the choice, and cover it.

**Acceptance criteria**

- The tests state the behavior for `?x=1` and a trailing slash.
- The existing metadata test still passes.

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
- The example uses placeholders, and each product statement links to the vendor's documentation.
