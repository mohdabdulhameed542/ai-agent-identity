# Workload identity federation

A workflow presents an external token to a cloud trust boundary. Specify which issuer, subject, and audience the trust admits. Keep the permissions of the resulting identity scoped to the task.

## GitHub Actions

The job needs `id-token: write`. The issuer is `https://token.actions.githubusercontent.com`. The default audience is the URL of the repository owner. Available claims include `sub`, `aud`, `repository`, `ref`, `environment`, and `job_workflow_ref`. [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)

Repositories created after July 15, 2026 use the immutable default subject format. The branch example is `repo:OWNER@OWNER-ID/REPO@REPO-ID:ref:refs/heads/BRANCH`. Use the exact `sub` for the trusted job. [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)

## Entra

Use issuer `https://token.actions.githubusercontent.com` and the recommended audience `api://AzureADTokenExchange`. The issuer, subject, and audience must match the external token case-sensitively. An application or user-assigned managed identity can have up to 20 federated identity credentials. Entra-issued tokens cannot be used for federated identity flows. [Entra federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation), [Entra trust setup](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust)

| Job context | Subject example | Source |
| --- | --- | --- |
| Environment | `repo:ORG/REPO:environment:NAME` | [Entra trust setup](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust) |
| Branch | `repo:ORG/REPO:ref:refs/heads/BRANCH` | [Entra trust setup](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust) |
| Tag | `repo:ORG/REPO:ref:refs/tags/TAG` | [Entra trust setup](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust) |
| Pull request | `repo:ORG/REPO:pull_request` | [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) |
| Branch with immutable repository identifiers | `repo:OWNER@OWNER-ID/REPO@REPO-ID:ref:refs/heads/BRANCH` | [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) |

GitHub documents `pull_request` and Microsoft Learn shows `pull-request`. Check the `sub` claim on a real job token in a trusted process before setting the credential. Keep the raw token out of logs. Branch and tag subjects require exact matching because pattern matching is unsupported. [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [Entra trust setup](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust)

The [Entra sample](../samples/github-actions-oidc/) takes the full subject as an input. Its example workflow runs on `main`.

## Google Cloud

Workload identity federation exchanges external credentials using OAuth 2.0 token exchange and avoids service account keys. Set the GitHub issuer to `https://token.actions.githubusercontent.com/`, map `google.subject` to `assertion.sub`, and require a condition on `assertion.repository_owner` for the trusted organization. [Google Cloud federation](https://cloud.google.com/iam/docs/workload-identity-federation), [Deployment pipeline setup](https://cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines)

The [Google Cloud sample](../samples/gcp-wif/) also checks the repository and branch ref. It binds the selected repository principal set to the target service account.

## AWS

In the OIDC provider configuration, use the GitHub issuer `https://token.actions.githubusercontent.com`. The OIDC provider URL begins with `https://` and the audience is the configured client ID. [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [AWS OIDC provider setup](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html)

For a branch-scoped trust policy, match the subject exactly to the intended job. A subject value for a `main` branch is `repo:ORG/REPO:ref:refs/heads/main`. For a repository using immutable subjects, use its identifier-bearing subject from the job. [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)
