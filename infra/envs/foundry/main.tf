terraform {
  required_providers {
    azapi = {
      source  = "Azure/azapi"
      version = "= 2.8.0"
    }
  }
}

variable "subscription_id" { type = string }
variable "tenant_id" { type = string }
variable "resource_group_id" { type = string }
variable "account_name" { type = string }
variable "project_name" { type = string }
variable "location" { type = string }
variable "model_name" { type = string }
variable "model_version" { type = string }
variable "model_capacity" {
  type        = number
  default     = 10
  description = "Global Standard capacity units for the model deployment."
}
variable "operator_oid" { type = string }
variable "foundry_user_role_id" { type = string }

provider "azapi" {
  tenant_id                  = var.tenant_id
  subscription_id            = var.subscription_id
  skip_provider_registration = true
}

resource "azapi_resource" "account" {
  type      = "Microsoft.CognitiveServices/accounts@2025-06-01"
  name      = var.account_name
  parent_id = var.resource_group_id
  location  = var.location
  identity { type = "SystemAssigned" }
  body = {
    kind = "AIServices"
    sku  = { name = "S0" }
    properties = {
      customSubDomainName    = var.account_name
      allowProjectManagement = true
      disableLocalAuth       = true
    }
  }
}

resource "azapi_resource" "project" {
  type      = "Microsoft.CognitiveServices/accounts/projects@2025-06-01"
  name      = var.project_name
  parent_id = azapi_resource.account.id
  location  = var.location
  identity { type = "SystemAssigned" }
  body = {
    properties = { displayName = var.project_name }
  }
}

resource "azapi_resource" "model" {
  type      = "Microsoft.CognitiveServices/accounts/deployments@2025-06-01"
  name      = "mini"
  parent_id = azapi_resource.account.id
  body = {
    sku = { name = "GlobalStandard", capacity = var.model_capacity }
    properties = {
      model = { format = "OpenAI", name = var.model_name, version = var.model_version }
    }
  }
  depends_on = [azapi_resource.project]
}

resource "azapi_resource" "operator" {
  type      = "Microsoft.Authorization/roleAssignments@2022-04-01"
  name      = uuidv5("url", "${azapi_resource.project.id}/${var.operator_oid}/${var.foundry_user_role_id}")
  parent_id = azapi_resource.project.id
  body = {
    properties = {
      principalId      = var.operator_oid
      principalType    = "User"
      roleDefinitionId = "/subscriptions/${var.subscription_id}/providers/Microsoft.Authorization/roleDefinitions/${var.foundry_user_role_id}"
    }
  }
}
output "project_endpoint" {
  value = "https://${var.account_name}.services.ai.azure.com/api/projects/${var.project_name}"
}
