terraform {
  required_version = ">= 1.5"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "8.12.0"
    }
  }
}

variable "project_id" {
  type        = string
  description = "Project that will contain the workload identity pool."
}

variable "github_owner" {
  type        = string
  description = "GitHub organization that owns the trusted repository."
}

variable "github_repository" {
  type        = string
  description = "Short name of the trusted repository."
}

variable "github_branch" {
  type        = string
  description = "Branch permitted to use the pool."
  default     = "main"
}

variable "service_account_id" {
  type        = string
  description = "Full resource name of the existing target service account."
}

locals {
  repository = "${var.github_owner}/${var.github_repository}"
  ref        = "refs/heads/${var.github_branch}"
}

resource "google_iam_workload_identity_pool" "github" {
  project                   = var.project_id
  workload_identity_pool_id = "github-actions"
}

# https://cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines
resource "google_iam_workload_identity_pool_provider" "github" {
  project                            = var.project_id
  workload_identity_pool_id          = google_iam_workload_identity_pool.github.workload_identity_pool_id
  workload_identity_pool_provider_id = "github"

  attribute_mapping = {
    "google.subject"       = "assertion.sub"
    "attribute.repository" = "assertion.repository"
  }
  attribute_condition = join(" && ", [
    "assertion.repository_owner == ${jsonencode(var.github_owner)}",
    "assertion.repository == ${jsonencode(local.repository)}",
    "assertion.ref == ${jsonencode(local.ref)}",
  ])

  oidc {
    issuer_uri = "https://token.actions.githubusercontent.com/"
  }
}

# https://cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines
resource "google_service_account_iam_member" "github" {
  service_account_id = var.service_account_id
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.repository/${local.repository}"
}

output "workload_identity_provider" {
  description = "Provider resource name to use in the authentication workflow."
  value       = google_iam_workload_identity_pool_provider.github.name
}
