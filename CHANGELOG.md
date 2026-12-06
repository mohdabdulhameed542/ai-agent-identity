# Changelog

## [0.1.0] - 2026-12-06

### Added

- Guides on workload identity principles, federation, managed identities, Entra Agent ID, MCP authorization, and a threat model.
- A scope-protected HTTP resource server, a task-to-scope helper, and `mint.py`, which writes a test JWKS and prints a matching token for local requests.
- Terraform for GitHub Actions federation to Entra ID, and to Google Cloud with numeric owner and repository ID conditions.
- Python and Terraform checks in CI.

### Security

- Tokens whose `roles` contain a value with a space are rejected rather than filtered.
