terraform {
  required_version = ">= 1.15.7, < 2.0.0"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "= 4.57.0" }
    azapi   = { source = "Azure/azapi", version = "= 2.8.0" }
  }
}
provider "azurerm" {
  features {}
  tenant_id                       = var.tenant_id
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
}
provider "azapi" {
  tenant_id                  = var.tenant_id
  subscription_id            = var.subscription_id
  skip_provider_registration = true
}
variable "tenant_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.tenant_id)) && var.tenant_id != "00000000-0000-0000-0000-000000000000"
    error_message = "Supply the actual approved tenant_id GUID; placeholders are not deployable."
  }
}
variable "subscription_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.subscription_id)) && var.subscription_id != "00000000-0000-0000-0000-000000000000"
    error_message = "Supply the actual approved subscription_id GUID; placeholders are not deployable."
  }
}
variable "resource_group_name" { type = string }
variable "gateway_name" { type = string }
variable "api_app_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.api_app_id)) && var.api_app_id != "00000000-0000-0000-0000-000000000000"
    error_message = "Supply the actual approved api_app_id GUID; placeholders are not deployable."
  }
}
variable "client_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.client_id)) && var.client_id != "00000000-0000-0000-0000-000000000000"
    error_message = "Supply the actual approved client_id GUID; placeholders are not deployable."
  }
}
variable "run_id" { type = string }
variable "client_surface" {
  description = "Configured client label. Match to a client-side event to establish the origin of an individual call."
  type        = string
  default     = "Codex"
  validation {
    condition     = contains(["Codex", "Foundry OAuth connection"], var.client_surface)
    error_message = "Choose a supported pilot client label."
  }
}
data "azurerm_api_management" "pilot" {
  name                = var.gateway_name
  resource_group_name = var.resource_group_name
}
locals {
  gateway_url = trimsuffix(data.azurerm_api_management.pilot.gateway_url, "/")
  bindings = {
    tenant_id           = var.tenant_id
    subscription_id     = var.subscription_id
    api_app_id          = var.api_app_id
    client_id           = var.client_id
    client_surface      = var.client_surface
    run_id              = var.run_id
    gateway_id          = data.azurerm_api_management.pilot.id
    gateway_url         = local.gateway_url
    resource_group_name = var.resource_group_name
    gateway_name        = var.gateway_name
    policy_version      = "ptc-p1-${substr(filesha256("${path.module}/../../../policy/mcp.xml.tftpl"), 0, 12)}"
  }
}
resource "azurerm_api_management_backend" "hf" {
  name                = "hf-ptc"
  resource_group_name = var.resource_group_name
  api_management_name = var.gateway_name
  protocol            = "http"
  url                 = "https://huggingface.co"
}
resource "azapi_resource" "mcp" {
  type      = "Microsoft.ApiManagement/service/apis@2025-09-01-preview"
  name      = "hf-lab"
  parent_id = data.azurerm_api_management.pilot.id
  body = {
    properties = {
      type                 = "mcp"
      path                 = "hf-lab"
      displayName          = "Public Hugging Face PTC pilot"
      protocols            = ["https"]
      backendId            = azurerm_api_management_backend.hf.name
      subscriptionRequired = false
      mcpProperties = {
        endpoints = { mcp = { uriTemplate = "/mcp" } }
      }
    }
  }
  schema_validation_enabled = false
}
resource "azurerm_api_management_api_policy" "mcp" {
  api_name            = azapi_resource.mcp.name
  api_management_name = var.gateway_name
  resource_group_name = var.resource_group_name
  xml_content         = templatefile("${path.module}/../../../policy/mcp.xml.tftpl", local.bindings)
}
resource "azurerm_api_management_api_diagnostic" "mcp" {
  identifier                = "applicationinsights"
  resource_group_name       = var.resource_group_name
  api_management_name       = var.gateway_name
  api_name                  = azapi_resource.mcp.name
  api_management_logger_id  = "${data.azurerm_api_management.pilot.id}/loggers/mcp-pilot-insights"
  sampling_percentage       = 100
  always_log_errors         = true
  log_client_ip             = false
  verbosity                 = "information"
  http_correlation_protocol = "W3C"
  frontend_request { body_bytes = 0 }
  frontend_response { body_bytes = 0 }
  backend_request { body_bytes = 0 }
  backend_response { body_bytes = 0 }
}
resource "azurerm_api_management_api" "metadata" {
  name                  = "mcp-auth"
  resource_group_name   = var.resource_group_name
  api_management_name   = var.gateway_name
  revision              = "1"
  display_name          = "Pilot protected-resource metadata"
  path                  = "mcp-auth"
  protocols             = ["https"]
  subscription_required = false
}
resource "azurerm_api_management_api_operation" "metadata" {
  operation_id        = "protected-resource"
  api_name            = azurerm_api_management_api.metadata.name
  api_management_name = var.gateway_name
  resource_group_name = var.resource_group_name
  display_name        = "Protected resource metadata"
  method              = "GET"
  url_template        = "/.well-known/oauth-protected-resource"
  response { status_code = 200 }
}
resource "azurerm_api_management_api_policy" "metadata" {
  api_name            = azurerm_api_management_api.metadata.name
  api_management_name = var.gateway_name
  resource_group_name = var.resource_group_name
  xml_content         = <<-XML
  <policies><inbound><return-response>
    <set-status code="200" reason="OK" />
    <set-header name="Content-Type" exists-action="override"><value>application/json</value></set-header>
    <set-body>${jsonencode({ resource = "${local.gateway_url}/hf-lab/mcp", authorization_servers = ["https://login.microsoftonline.com/${var.tenant_id}/v2.0"], scopes_supported = ["api://${var.api_app_id}/Mcp.Invoke"], bearer_methods_supported = ["header"] })}</set-body>
  </return-response></inbound><backend><base /></backend><outbound><base /></outbound><on-error><base /></on-error></policies>
  XML
}
output "mcp_url" { value = "${local.gateway_url}/hf-lab/mcp" }

variable "workspace_name" { type = string }
data "azurerm_log_analytics_workspace" "pilot" {
  name                = var.workspace_name
  resource_group_name = var.resource_group_name
}
resource "azurerm_monitor_diagnostic_setting" "gateway" {
  name                           = "mcp-pilot-gateway-resource-logs"
  target_resource_id             = data.azurerm_api_management.pilot.id
  log_analytics_workspace_id     = data.azurerm_log_analytics_workspace.pilot.id
  log_analytics_destination_type = "Dedicated"
  enabled_log { category = "GatewayLogs" }
  enabled_log { category = "GatewayMCPLogs" }
}
