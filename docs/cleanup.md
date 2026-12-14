# Owned-scope cleanup runbook

The owner authorized deletion of the disposable lab services after evidence
export. Do not delete existing project groups or the owner's recovery identity.

1. Finish/export all available case evidence and query rows. Verify the PDF,
   source ZIP and checksums. Preserve a checkpoint even for an incomplete phase.
2. Read the current dedicated resource-group inventory. Compare it with both
   Terraform states and the private created-object mapping. Keep unknown objects
   for investigation; do not treat a name prefix as sufficient proof of ownership.
3. Generate route cleanup first with the scope checker:

   ```sh
   python3 scripts/cleanup_plan.py --root infra/envs/route-a \
     --subscription <approved-subscription> --resource-group <owned-pilot-rg> \
     --plan <private-absolute-route-cleanup-plan>
   ```

   This generates/inspects a plan and never applies. Review the exact delete IDs,
   check the saved SHA-256, then apply only that plan. Confirm child APIs, policy,
   metadata endpoint and API diagnostics are gone before foundation deletion.
4. Check Azure-created dependencies outside Terraform state. In this run,
   Application Insights automatically created a notification action group inside
   the new lab RG. Its attempted Failure Anomalies alert-rule deployment failed
   because Microsoft.AlertsManagement was not registered. That optional rule is
   not required for the MCP proof; do not enable paid features merely to repair it.
   Inventory and remove only confirmed lab-owned managed dependencies after
   exporting evidence. Check their exact IDs and receivers before removal.
5. Generate and review the foundation destroy plan using the same checker and
   owned subscription/RG. The AzureRM resource-group deletion guard can refuse a
   delete while untracked auto-created resources remain; resolve that inventory
   explicitly rather than disabling the guard. Apply the reviewed saved plan.
6. Read Azure inventory again. Confirm the gateway, logger, diagnostics, Insights,
   workspace and any auto-created lab dependencies are absent. A submitted delete
   or empty Terraform diff does not by itself prove absence of unmanaged objects.
7. Remove disposable user/app-role assignments and principal-specific consent,
   revoke MCP OAuth connections, then delete only the lab-created registrations,
   service principals and test users listed in the private mapping. Preserve
   assignment snapshots first. Do not remove the personal owner/admin account.
8. Record UTC removal times, any retained soft-deleted resources, actual billing
   exposure and the next cost review after billing data settles. Retain approved
   evidence separately from private credentials and state. A subscription is
   not part of the disposable teardown unless the owner separately requests it.

Directory cleanup is reproducible with `identity/cleanup.py`. Review first using `--identity-map <private-map> --output <new-private-review.json>`, then use a different evidence output with `--apply`. The script validates the tenant, six created object IDs, names/app IDs and the lab-only scope/resource of every consent grant. It revokes those grants, removes only the two lab service principals, two apps and two testers, and verifies active-directory absence. It does not purge Entra recovery records.

## Agent 365 replay cleanup

The replay adds a dedicated Studio billing link, a Foundry Terraform root and separately managed Microsoft 365 and endpoint settings. The default Terraform cleanup checker covers only the resources tracked in the specified root.

1. Export the cases and verify the handoff packet. Inventory the replay resource group and record Entra grants, the exact Studio billing link, Tooling Gateway entry, trials and Defender connection before cleanup.
2. In Power Platform admin center, unlink the replay environment from its pilot billing policy. Verify the environment is absent from that policy. Remove the pilot-only policy and verify the matching `Microsoft.PowerPlatform/accounts` Azure resource separately. Microsoft documents that deleting the policy leaves that Azure resource behind. [Turn off pay-as-you-go](https://learn.microsoft.com/en-us/power-platform/admin/pay-as-you-go-set-up#turn-off-pay-as-you-go)
3. Review saved destroy plans for the APIM routes and Foundry. Remove those before the shared Azure foundation. Reconcile separately configured APIM routes, the automatically added Application Insights action group and the Power Platform account before deleting the foundation. Refresh each plan after its dependencies change. Verify resource group absence and absence of the named services in the approved subscription.
4. Remove the pilot MCP listing and consent grants. Verify the Microsoft 365 trials have recurring billing disabled. Disconnect the pilot-created Cloud Apps connector after export. If the Mac enrolled, verify offboarding using the approved endpoint procedure and confirm local and tenant status independently.
5. Preserve the approved records and document the timestamps for the meter unlink and resource removal. Azure can post usage incurred before removal after the teardown is complete.
