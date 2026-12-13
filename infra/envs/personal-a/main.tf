terraform {
  required_version = ">= 1.15.7, < 2.0.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "= 4.57.0"
    }
  }
}
provider "azurerm" {
  features {}
  tenant_id                       = var.tenant_id
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
}
variable "tenant_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.tenant_id)) && var.tenant_id != "00000000-0000-0000-0000-000000000000"
    error_message = "Set the actual approved tenant GUID; no default tenant is permitted."
  }
}
variable "subscription_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.subscription_id)) && var.subscription_id != "00000000-0000-0000-0000-000000000000"
    error_message = "Set the approved subscription GUID; tenant-only accounts are not subscriptions."
  }
}
variable "prefix" {
  type = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{5,23}$", var.prefix))
    error_message = "Use a globally unique 6-24 character lowercase lab prefix."
  }
}
variable "location" {
  type    = string
  default = "eastus"
}
variable "publisher_email" {
  type = string
}
variable "expires_utc" {
  type = string
  validation {
    condition     = can(timecmp(var.expires_utc, var.expires_utc))
    error_message = "Supply an explicit RFC3339 expiry. Tags do not automatically delete resources."
  }
}
locals {
  tags = { owner = var.publisher_email, purpose = "mcp-observability-pilot", disposable = "true", expires_utc = var.expires_utc }
}
resource "azurerm_resource_group" "pilot" {
  name     = "rg-${var.prefix}"
  location = var.location
  tags     = local.tags
}
module "observability" {
  source              = "../../modules/observability"
  name                = var.prefix
  resource_group_name = azurerm_resource_group.pilot.name
  location            = var.location
  tags                = local.tags
}
module "gateway" {
  source              = "../../modules/gateway"
  name                = "${var.prefix}-apim"
  resource_group_name = azurerm_resource_group.pilot.name
  location            = var.location
  publisher_email     = var.publisher_email
  tags                = local.tags
  instrumentation_key = module.observability.instrumentation_key
}
output "gateway_id" { value = module.gateway.id }
output "workspace_id" { value = module.observability.workspace_id }
output "resource_group_name" { value = azurerm_resource_group.pilot.name }
