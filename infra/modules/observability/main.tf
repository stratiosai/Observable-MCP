terraform {
  required_providers {
    azurerm = { source = "hashicorp/azurerm" }
  }
}
variable "name" { type = string }
variable "resource_group_name" { type = string }
variable "location" { type = string }
variable "tags" { type = map(string) }
resource "azurerm_log_analytics_workspace" "pilot" {
  name                = "${var.name}-logs"
  location            = var.location
  resource_group_name = var.resource_group_name
  sku                 = "PerGB2018"
  retention_in_days   = 30
  daily_quota_gb      = 0.1
  tags                = var.tags
}
resource "azurerm_application_insights" "pilot" {
  name                 = "${var.name}-insights"
  location             = var.location
  resource_group_name  = var.resource_group_name
  workspace_id         = azurerm_log_analytics_workspace.pilot.id
  application_type     = "web"
  sampling_percentage  = 100
  daily_data_cap_in_gb = 0.1
  tags                 = var.tags
}
output "workspace_id" { value = azurerm_log_analytics_workspace.pilot.id }
output "instrumentation_key" {
  value     = azurerm_application_insights.pilot.instrumentation_key
  sensitive = true
}
