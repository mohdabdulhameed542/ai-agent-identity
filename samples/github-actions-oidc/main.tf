terraform {
  required_version = ">= 1.5"

  required_providers {
    azuread = {
      source  = "hashicorp/azuread"
      version = "3.10.0"
    }
  }
}

variable "application_object_id" {
  type        = string
  description = "Object ID of the existing Entra app registration."
}

variable "github_subject" {
  type        = string
  description = "Exact sub claim for the trusted GitHub Actions job."
}

# https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust
resource "azuread_application_federated_identity_credential" "github" {
  application_id = "/applications/${var.application_object_id}"
  display_name   = "github-actions"
  issuer         = "https://token.actions.githubusercontent.com"
  subject        = var.github_subject
  audiences      = ["api://AzureADTokenExchange"]
}
