# Good first issues

## Test the JWKS URL path

Labels: `good first issue`, `tests`

The tests only exercise a local JWKS file. Cover `TokenVerifier` with an HTTPS JWKS URL by serving the key document from a stub client, and check that a plain HTTP URL is rejected.

Done when a token signed by the served key verifies, an `http://` URL raises `ValueError`, and no dependency is added.

## Decide how the metadata route treats a query string

Labels: `good first issue`, `tests`

The metadata route matches the exact path. Choose whether `?x=1` and a trailing slash should be accepted, implement that choice, and pin it with tests.

- The tests state the behavior for both cases.
- The existing metadata test still passes.

## Hostile Host header

Labels: `good first issue`, `tests`, `security`

Send an unauthenticated request whose Host header names a different origin. The 401 challenge must still point at the configured resource's metadata URL and must not echo the supplied host.

## Document the Google Cloud Terraform inputs

Labels: `good first issue`, `documentation`

Add a `terraform.tfvars.example` in `samples/gcp-wif` with placeholder values for `project_id`, `github_owner_id`, `github_repository_id`, `service_account_id`, and the optional branch and pool ID. Show how to look up the two numeric IDs, and link each product statement to Google's documentation.
