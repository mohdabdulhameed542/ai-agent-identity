# AI Agent Identity

This repository shows security and identity engineers how to authenticate LLM agents and other workloads without long-lived credentials. The samples bind tokens to one audience and narrow access to the tools a task needs. The guides cover ownership and auditable delegation.

## Quickstart

From the repository root, use Python 3.12 or later.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt -e .
pytest
```

In PowerShell, activate the environment with `./.venv/Scripts/Activate.ps1`.

### MCP resource server

`mint.py` creates a throwaway RSA key in memory, writes the matching public JWKS, and prints a ten-minute access token for the loopback audience. The private key is never written to disk, and `jwks.json` and `token.txt` are ignored by Git.

```sh
python samples/mcp-resource-server/mint.py --issuer https://issuer.example.com --jwks-file jwks.json > token.txt
python samples/mcp-resource-server/serve.py --issuer https://issuer.example.com --jwks-file jwks.json
```

To verify against a real issuer instead, pass its public HTTPS JWKS URL to `serve.py` with `--jwks-url`.

From another terminal, fetch the metadata, request a tool without a token, and then request it with the minted token. The first two calls return the discovery document and a 401 challenge, and the last returns 200. On Windows, use `curl.exe` if `curl` resolves to a PowerShell alias, and read the token with `$(Get-Content token.txt)`.

```sh
curl -i http://127.0.0.1:8000/.well-known/oauth-protected-resource
curl -i -X POST http://127.0.0.1:8000/tools/status
curl -i -X POST -H "Authorization: Bearer $(cat token.txt)" http://127.0.0.1:8000/tools/status
```

The status tool requires `status:read` and the report tool requires `report:read`. Pass `--scp status:read` to `mint.py` to see a 403 from `/tools/report`. Run `pytest tests/test_resource_server.py` for the full set of rejection paths.

### Token narrowing

```sh
python samples/token-narrowing/example.py status report
```

Pass the tools needed for one task. The example prints the sorted scope set and exits with an error for an undeclared tool.

### GitHub Actions to Entra

1. In `samples/github-actions-oidc`, initialize Terraform with `terraform init -backend=false` and validate with `terraform validate`.
2. For a live run, supply `application_object_id` from the existing app registration and `github_subject` from the intended job. Review `terraform plan` and apply the configuration with an authorized deployment identity. See the [subject formats](docs/02-workload-identity-federation.md#entra).
3. Copy `entra-login.yml` to `.github/workflows/` in the target repository. Set `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, and `AZURE_SUBSCRIPTION_ID` as repository variables. Dispatch the workflow from `main`.

### GitHub Actions to Google Cloud

1. In `samples/gcp-wif`, run `terraform init -backend=false` and `terraform validate`.
2. For a live run, supply `project_id`, `github_owner_id` and `github_repository_id` (the numeric IDs shown by the GitHub API as `owner.id` and `id` for the repository), and `service_account_id` (full resource name of an existing service account). Set `github_branch` if the trusted branch differs from `main`, and `workload_identity_pool_id` if a pool with the default ID was deleted in the last 30 days. Review `terraform plan` and apply the configuration with an authorized deployment identity.
3. Use the `workload_identity_provider` output and target service account in the target repository's authentication workflow. Follow the [Google Cloud pipeline guide](https://cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines).

## Requirements and permissions

| Activity | Accounts and permissions |
| --- | --- |
| Python samples and tests | Python 3.12 or later. The tests generate their own RSA key pairs and tokens. Use the loopback interface. |
| Terraform and TFLint checks | Terraform and TFLint. Initialization downloads providers. The checks need no tenant, cloud project, or repository credentials. |
| Entra Terraform apply | Use a real Entra tenant and an existing app registration. The deployment identity needs permission to manage the federated credential on that application. [Entra trust setup](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust) |
| Entra login workflow | Use a real GitHub repository, Entra tenant, app registration, and Azure subscription. Use repository access to add the workflow, set its variables, and dispatch it. The job requests exactly `id-token: write` and `contents: read`. Grant the app access to the target subscription for the login. [GitHub OIDC](https://docs.github.com/en/actions/reference/security/oidc), [Entra trust setup](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust) |
| Google Cloud Terraform apply and exchange | Use a real Google Cloud project and an existing service account. The deployment identity needs access to manage the pool and provider in the project and read and update the service account's IAM policy. The sample grants `roles/iam.workloadIdentityUser` on that service account to its repository principal set. A live exchange needs a real GitHub repository and a job with `id-token: write`. [Google Cloud pipeline setup](https://cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines), [GitHub OIDC](https://docs.github.com/en/actions/reference/security/oidc) |

## Design

Identity issuance and authorization sit outside the model. Before requesting a token, the caller maps the task's tools to scopes. The resource server checks signature, issuer, audience, expiry, and tool scope before dispatching a call, and it never forwards the incoming token downstream. Each agent has its own identity with a named owner. For delegated calls, one correlation ID ties together the agent, the delegating principal, the authorization decision, and the outcome.

The verifier reads grants from `scp` for delegated tokens, from `roles` for app-only tokens such as client-credentials tokens from Entra, and from `scope` otherwise. The first claim present wins, so claims are never combined.

| Guide | Related sample |
| --- | --- |
| [Workload identity principles](docs/01-principles.md) | [Token narrowing](samples/token-narrowing/) |
| [Workload identity federation](docs/02-workload-identity-federation.md) | [Entra and GitHub Actions](samples/github-actions-oidc/), [Google Cloud](samples/gcp-wif/) |
| [Managed identities](docs/03-managed-identities.md) | [Entra login workflow](samples/github-actions-oidc/) for the federated credential pattern |
| [Microsoft Entra Agent ID](docs/04-entra-agent-id.md) | [Verifier claim handling](src/agentid/tokens.py) for `scp` and `roles` |
| [MCP authorization](docs/05-mcp-authorization.md) | [Resource server](samples/mcp-resource-server/) |
| [Threat model](docs/06-threat-model.md) | [Authorization and scope tests](tests/) |

## Limitations

The resource server is a loopback demonstration with fixed tool routes, and it speaks plain `http` on 127.0.0.1. [RFC 9728](https://www.rfc-editor.org/rfc/rfc9728) defines a resource identifier as an `https` URL, so a deployed resource should be served over TLS with an `https` resource URI. It covers authorization checks and discovery metadata, and leaves out the MCP protocol transport, the authorization server, token issuance, revocation, and persistent auditing. Restart after replacing a local JWKS file.

The scope helper computes a set from a static map. The caller still needs to authorize the task and request a token. Terraform validation checks the configuration locally. Live federation depends on the repository, trust policy, and cloud permissions you supply.
