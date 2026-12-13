terraform {
  required_providers {
    azurerm = { source = "hashicorp/azurerm" }
  }
}
variable "name" { type = string }
variable "resource_group_name" { type = string }
variable "location" { type = string }
variable "publisher_email" { type = string }
variable "tags" { type = map(string) }
variable "instrumentation_key" {
  type      = string
  sensitive = true
}
resource "azurerm_api_management" "pilot" {
  name                = var.name
  location            = var.location
  resource_group_name = var.resource_group_name
  publisher_name      = "MCP lab"
  publisher_email     = var.publisher_email
  sku_name            = "Developer_1"
  tags                = var.tags
}
# Foundation only: there is no vendor API or forwarding route in this root.
# Attach the reviewed API policy before enabling any live MCP route.
resource "azurerm_api_management_policy" "guard" {
  api_management_id = azurerm_api_management.pilot.id
  xml_content       = file("${path.module}/../../../policy/foundation-deny.xml")
}
resource "azurerm_api_management_logger" "pilot" {
  name                = "mcp-pilot-insights"
  api_management_name = azurerm_api_management.pilot.name
  resource_group_name = var.resource_group_name
  application_insights { instrumentation_key = var.instrumentation_key }
}
output "id" { value = azurerm_api_management.pilot.id }
