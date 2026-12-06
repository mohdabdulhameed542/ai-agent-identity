# Workload identity federation

A workflow presents an external token to a cloud trust boundary. The trust admits specific issuers, subjects, and audiences, and the resulting identity should hold only what the task needs.

## GitHub Actions

A job must request `id-token: write`. The issuer is `https://token.actions.githubusercontent.com`. The default audience is the URL of the repository owner. Available claims include `sub`, `aud`, `repository`, `ref`, `environment`, and `job_workflow_ref`. [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)

Repositories created after July 15, 2026 default to an immutable subject format, for example `repo:OWNER@OWNER-ID/REPO@REPO-ID:ref:refs/heads/BRANCH` for a branch. Trust the exact `sub` of the intended job.

## Entra

Use issuer `https://token.actions.githubusercontent.com` and the recommended audience `api://AzureADTokenExchange`. The issuer, subject, and audience must match the external token case-sensitively. An application or user-assigned managed identity can have up to 20 federated identity credentials. Entra-issued tokens cannot be used for federated identity flows. [Entra federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation), [Entra trust setup](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust)

| Job context | Subject example | Source |
| --- | --- | --- |
| Environment | `repo:ORG/REPO:environment:NAME` | [Entra trust setup](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust) |
| Branch | `repo:ORG/REPO:ref:refs/heads/BRANCH` | same page |
| Tag | `repo:ORG/REPO:ref:refs/tags/TAG` | same page |
| Pull request | `repo:ORG/REPO:pull_request` | [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) |
| Branch, immutable identifiers | `repo:OWNER@OWNER-ID/REPO@REPO-ID:ref:refs/heads/BRANCH` | same page |

The two pages spell the pull request subject differently: GitHub documents `pull_request` and Microsoft Learn shows `pull-request`. Inspect the `sub` claim of a real job token in a trusted process before creating the credential, and keep the raw token out of logs. Branch and tag subjects must match exactly because Entra does not support patterns for them.

In the [Entra sample](../samples/github-actions-oidc/), the full subject is a Terraform input, and the example workflow runs only on `main`.

## Google Cloud

Workload identity federation exchanges external credentials using OAuth 2.0 token exchange and avoids service account keys. Set the GitHub issuer to `https://token.actions.githubusercontent.com/`, map `google.subject` to `assertion.sub`, and map the claims you will use in conditions and bindings. Google recommends the numeric `repository_owner_id` and `repository_id` claims over the name-based `repository_owner` and `repository` claims, because names can be reused or typosquatted and IDs cannot. [Google Cloud federation](https://cloud.google.com/iam/docs/workload-identity-federation), [Deployment pipeline setup](https://cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines)

The [Google Cloud sample](../samples/gcp-wif/) conditions on the numeric owner ID, the numeric repository ID and the branch ref, then binds the principal set for that repository ID to the target service account. Pool IDs stay reserved for 30 days after a pool is deleted, so the pool ID is a variable. See [pool management](https://cloud.google.com/iam/docs/manage-workload-identity-pools-providers).

## AWS

An IAM OIDC provider for GitHub uses the issuer `https://token.actions.githubusercontent.com`. AWS requires the provider URL to begin with `https://`, and the audience is the configured client ID. See [AWS OIDC provider setup](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html). This repository has no AWS sample.

A branch-scoped trust policy matches the subject exactly. For `main` the value is `repo:ORG/REPO:ref:refs/heads/main`, and a repository with immutable subjects uses the identifier-bearing form from its job token. Subject formats are listed in the [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc).
