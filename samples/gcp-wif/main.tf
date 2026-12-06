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

variable "github_owner_id" {
  type        = string
  description = "Numeric ID of the GitHub organization or user that owns the trusted repository (the repository_owner_id claim)."

  validation {
    condition     = can(regex("^[0-9]+$", var.github_owner_id))
    error_message = "github_owner_id must be a numeric GitHub account ID."
  }
}

variable "github_repository_id" {
  type        = string
  description = "Numeric ID of the trusted repository (the repository_id claim)."

  validation {
    condition     = can(regex("^[0-9]+$", var.github_repository_id))
    error_message = "github_repository_id must be a numeric GitHub repository ID."
  }
}

variable "workload_identity_pool_id" {
  type        = string
  description = "Pool ID, 4 to 32 lowercase letters, digits or hyphens, not starting with gcp-. A deleted pool keeps its ID for 30 days, so change this value when re-creating a pool."
  default     = "github-actions"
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
  ref = "refs/heads/${var.github_branch}"
}

resource "google_iam_workload_identity_pool" "github" {
  project                   = var.project_id
  workload_identity_pool_id = var.workload_identity_pool_id
}

# https://cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines
resource "google_iam_workload_identity_pool_provider" "github" {
  project                            = var.project_id
  workload_identity_pool_id          = google_iam_workload_identity_pool.github.workload_identity_pool_id
  workload_identity_pool_provider_id = "github"

  attribute_mapping = {
    "google.subject"                = "assertion.sub"
    "attribute.repository_id"       = "assertion.repository_id"
    "attribute.repository_owner_id" = "assertion.repository_owner_id"
  }
  attribute_condition = join(" && ", [
    "assertion.repository_owner_id == ${jsonencode(var.github_owner_id)}",
    "assertion.repository_id == ${jsonencode(var.github_repository_id)}",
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
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.repository_id/${var.github_repository_id}"
}

output "workload_identity_provider" {
  description = "Provider resource name to use in the authentication workflow."
  value       = google_iam_workload_identity_pool_provider.github.name
}
