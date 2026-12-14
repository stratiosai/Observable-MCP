# Three-client Agent 365 and Defender pilot

## Decision to test

Can a reviewer start with a denied third-party Hugging Face MCP search and identify the same tool attempt in another Microsoft service? Compare Copilot Studio, a published Microsoft Foundry agent and the native Codex desktop app. A registry entry identifies an agent. An endpoint record identifies a device or process. An individual tool call requires an identifier or a demonstrated mapping that distinguishes concurrent attempts.

[Capability matrix for the original pilot and the replay](capability-matrix.png)

## Completion criteria

For each client, replay the same two prompts and export the gateway decision for each attempt. Compare each decision with Agent 365 activity, Defender for Endpoint and the Agent 365 Tooling Gateway wherever supported. Record the common identifier and its source, or the precise reason a reviewer cannot make that link. Deliver a before-and-after PDF and reproducible queries, publish sanitized results here, then verify removal of billable replay resources.

## Execution status · 13 December 2026

- [x] Read the original gateway exports. Six business calls across three clients recorded a Reader lookup returning HTTP 200 and an Analyst-only search returning HTTP 403.
- [x] Verify tenant subscriptions and local endpoint prerequisites. Before E5 activation, Graph returned only Copilot Studio preview and Power Automate Free. The selected personal Mac had no Defender app or mdatp CLI at the checked paths. The retired Azure demo groups were absent.
- [x] Activate the $0, one-month Microsoft 365 E5 evaluation and assign one pilot seat. Graph returned SPE_E5 Enabled, 25 seats, 1 assigned. The pilot user’s WINDEFATP service plan returned Success.
- [x] Activate a separate Agent 365 evaluation and verify the pilot user’s service plans. Microsoft Graph reported AGENT_365 and AUDIT_FOR_AGENTS both provisioned successfully. Azure PAYG remains a separate meter for Azure resources and, when linked, Copilot Credits.
- [ ] Activate Agent 365 for the pilot users and obtain readback of license assignments and agent visibility. The licensed pilot user has a verified Agent 365 assignment. Confirm tenant-wide activation and Defender tenant provisioning. Onboard the authorized Mac using Microsoft's tenant-specific package. Verify the tenant, sensor health and current inventory before instrumenting the clients.
- [x] Provision the isolated Foundry account, project and usage-based GPT-4.1-mini deployment at capacity 1. Create the delegated OAuth MCP connection and prompt agent. Agent creation alone does not verify a tool call or publication.
- [x] Deploy APIM Developer, Log Analytics and Application Insights in the isolated replay group. Verify resource diagnostics enable GatewayLogs and GatewayMCPLogs.
- [x] Deploy the three direct APIM routes and verify each rejects an unauthenticated tools/list with HTTP 401.
- [ ] Finish and verify the lowest-cost compatible gateway, workspace and Foundry deployment from the existing Terraform and private replay inputs. Verify each client route requires delegated OAuth. Restore the Studio connector before the agent, then bind a delegated test-user connection. Restore the desktop bridge. Check the gateway denies unauthenticated requests and strips the Azure bearer before forwarding.
- [ ] Execute the runs below using public GPT-2 data. Record the policy decision, upstream-forwarding decision, UTC times, delegated user and client for each business call. Keep billing, enrollment and audit exports in private storage.
- [ ] Render a new comparison PDF with actual observed rows and query windows, record unsupported or unmatched paths, and publish the sanitized results and replay instructions to this repository.
- [ ] After evidence export, remove newly billable lab resources and the pilot PAYG link. Track evaluation expiry, offboard the dedicated pilot endpoint sensor with the owner, remove temporary permissions and verify the resulting state.

## Rebuild checks before starting an hourly gateway

The 13 December readiness check found the original Dataverse trial environment in Succeeded state with an advertised expiry of 12 January 2027. Use the saved agent and connector solution exports if the environment has expired. The Codex project configuration still resolved to a local bridge executable, script and settings file; the bridge environment reported MSAL 1.40.0 and mcp-proxy 0.15.2. Bind its gateway URL to the verified new deployment.

All three Terraform roots passed local validation. The Azure model catalog listed GPT-4.1-mini version 2025-04-14 on Global Standard in East US 2. Recheck quota and availability during deployment. The sole password credentials on both the Foundry and Studio client registrations had already expired. Issue new short-lived credentials when the OAuth connections are ready to configure, store each value privately, update the matching connection and verify a fresh delegated token. The public desktop client uses PKCE.

## Baseline and runtime acceptance

| Client | Archived gateway request prefixes (allow / deny) | Agent 365 observability | Defender for Endpoint | Agent 365 Tooling Gateway |
|---|---|---|---|---|
| Copilot Studio | dca09122 / 2b607a1f | Use an authenticated, published pilot agent. Test two agents that share the connector and user. Export agent, conversation and individual tool-call identity. | Check the browser and device around the session. Cloud tool execution requires separate evidence. | Supported preview client. Register the external pilot endpoint, approve only the test audience, select it from the registry, and export a gateway invocation from Defender hunting. |
| Microsoft Foundry | 988328bb / 3d01bde7 | Publish the agent, verify registry sync and telemetry configuration for its runtime. Capture its version and match runtime activity to a fresh APIM request. | Capture browser-origin context for the same user. The cloud agent makes the tool request. | Microsoft currently excludes Foundry from the BYO preview. Run the direct APIM path for comparison. |
| Codex desktop | e48a34f2 / 62ea87ec | Determine whether this installed client exposes a supported agent telemetry integration. A custom instrumented bridge is a distinct source and must be labeled separately. | On the onboarded Mac, verify Codex and its configured MCP server appear in inventory. Hunt local process/network records in the run window and determine whether the bridge owns the network connection. | Codex desktop is outside the published BYO preview client list. Preserve native desktop identity in the APIM comparison. |

## Prompts and evidence

1. Ask each client to use the configured MCP tool to retrieve the license of openai-community/gpt2. Then ask it to search the Hugging Face model catalog for GPT-2 with a limit of two. Record the client output and both distinct gateway request IDs.
2. In Log Analytics, find business calls for the replay run with the [bounded replay query](../../queries/replay-decisions.kql), then use the [exact request query](../../queries/decision-request.kql) for individual attempts. Preserve tenant and actor, delegated client, role, tool, decision, reason, request ID and HTTP span. Compare the deny ID and actor with the Sentinel alert in Defender.
3. For Agent 365, inspect the agent identity, conversation ID, tool name and tool-call ID. Record the source fields and any trace propagation or explicit mapping to APIM. Overlap two requests to check for ambiguous joins. For BYO, inspect the identities arriving at APIM; preserve the user authorization boundary if the gateway changes the OAuth principal. Do not silently switch to shared service credentials.
4. In Defender advanced hunting, scope the UTC interval to the test. For BYO, filter CloudAppEvents for ActionType equal to ExecuteToolByGateway and inspect RawEventData for the tested tool, server and agent. A separate Studio server-block test can establish a BYO denial. A denial emitted by APIM alone establishes the APIM policy outcome.
5. In Defender for Endpoint use the approved device ID and UTC bounds to narrow DeviceNetworkEvents; inspect process, user, destination and timestamp. Inventory establishes configuration. Endpoint context for a cloud session and an exact match to a cloud tool call are separate findings.
6. Preserve the query, bounded interval, actual rows, product entitlement, capture time and correlation method. Include Purview results where available. Distinguish an empty successful search from a permission error or unsupported client. Redact personal and tenant identifiers in GitHub.
7. The final PDF pairs the same client/operation before and after. State whether each match is exact, supported only by context, a zero-result query, unavailable, or unsupported. Record actual costs when available and any costs still settling.

## Microsoft references

[Foundry integration](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/agent-365-integration) · [Studio telemetry](https://learn.microsoft.com/en-us/microsoft-agent-365/builder/observability) · [BYO support matrix and hunting](https://learn.microsoft.com/en-us/microsoft-agent-365/admin/manage-byo-mcp-server) · [Endpoint requirements](https://learn.microsoft.com/en-us/defender-endpoint/discover-local-ai-agents) · [Agent 365 licensing](https://www.microsoft.com/licensing/faqs/122) · [Original setup and evidence](../tenant-setup-and-evidence.md)

## Queries prepared for the new run

[Agent and tool execution](../../queries/agent365-execution.kql) · [Codex endpoint inventory](../../queries/endpoint-codex-profile.kql) · [Device network context](../../queries/endpoint-pilot-network.kql). Supply values from the new run. A blank filtered result can mean an identifier was absent or projected differently. Check the bounded source window before assigning that outcome to the workload. For gateway discovery, first filter CloudAppEvents to ExecuteToolByGateway and search RawEventData for the pilot tool or server as described by Microsoft. These queries await live validation.

The Defender portal provided a macOS installer and a tenant-specific onboarding script using its Local Script option. Apple signature verification identified Microsoft Corporation (UBF8T346G9) and trusted notarization. The macOS Installer reported a successful installation. The initial mdatp health check returned licensed=false and full_disk_access_enabled=false. The temporary Billing Administrator assignment was removed and a Graph check returned zero matching assignments. Enrollment and telemetry verification remain pending.

In the Stratios Marketplace, the billing administrator opened Agent 365, created a billing account under the Microsoft Customer Agreement, and created a pilot billing profile. The tenant catalog then listed a 25-seat trial at USD 0.00 through January 13, 2027. The final order screen required separate recurring-payment consent. The lowest renewal offered was one seat on a monthly term at USD 18.00 per month starting January 14, with USD 0 estimated tax. The order was placed for USD 0. The administrator immediately selected Cancel on expiration. Microsoft confirmed cancellation was scheduled for January 13, 2027, with access continuing through the term. The subscription details showed Active and an expiry in the recurring billing field. The temporary directory Billing Administrator grant was then removed. [Microsoft trial guidance](https://learn.microsoft.com/en-us/defender-xdr/security-for-ai/transition-agent-security-to-agent-365) · [Microsoft billing accounts](https://learn.microsoft.com/en-us/microsoft-365/commerce/billing-experience-overview)

The pilot verified the Microsoft Agent Tools and Agent 365 CLI service principals in Entra. Agent 365 CLI 3.0.6 validated a registration for the governed APIM route with Entra OAuth and two public Hugging Face tools. Live registration reached Microsoft interactive authentication. A dry run or a registration request does not establish a governed invocation.

Entra sign-in logs recorded AADSTS530035 for the macOS CLI's device-code flow. The pilot kept Security Defaults enabled and used its existing Azure CLI session to authenticate Microsoft Agent Tools and Microsoft Graph in a local build of the vendor CLI. The adapter checked the user's object ID and tenant before using either token. The first request reached the service's publish step, which enforced an 80-character description limit. Failed attempts can leave backing applications in Entra even when the server reports rollback. Record the exact app IDs, remove only the failed pilot apps and verify the registry and Entra readbacks independently. [Agent 365 CLI and authentication](https://learn.microsoft.com/en-us/microsoft-agent-365/developer/agent-365-cli)

The CLI registered `ext_StratiosAPIM` and reported that it needs tenant administrator approval. Entra readback confirmed the registration's remote proxy has its redirect URI and declares the existing delegated `Mcp.Invoke` scope. The separate `/hf-governed/mcp` endpoint uses that remote proxy client ID and the same pilot role checks. An unsigned request returned HTTP 401. The three direct routes also returned HTTP 401. Diagnostic ingestion recorded HTTP 401 request spans in the workspace. Complete approval, make signed Studio calls, and look for `ExecuteToolByGateway` to verify actual governed execution.

## First live Foundry check

The replay account returned `a365LoggingEnabled=true` and `a365Status=Enabled` through the Azure Resource Manager API. Its agent readback showed version 1 and an enabled Responses endpoint, with publication status `not_published`. The authenticated Responses request returned an `oauth_consent_request` for the test connection before any business tool call. Record a fresh response after delegated consent and compare the result with the APIM trace. The live endpoint accepts `agent_reference` in the request body.

## Restoring the Studio connection

Power Platform reported the Dataverse trial environment enabled. The original pilot bot was present, and its existing maker still held Bot Author, Environment Maker and Basic User. Use the Power Platform CLI `pac connector update` to point the existing solution-aware connector at the new APIM hostname while retaining its MCP operation path. In the pilot, an ETag-based table update returned HTTP 412. PAC authenticated to the target environment through the approved Azure identity, updated the connector, and the Dataverse readback confirmed the new hostname and `/hf-studio/mcp`.

The Power Apps connector service accepted a one-day replacement OAuth credential for the same client and returned HTTP 204. Its readback retained the client binding and showed the new backend hostname. Finish the user connection and test after APIM is available. The Studio billing policy still needs to be linked to the replay resource group. The existing Azure CLI identity could read the environment but the Power Platform billing API rejected its token claims. [Power Platform CLI connector commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/connector) · [Power Platform connector credential update](https://learn.microsoft.com/en-us/connectors/custom-connectors/paconn-cli)

For Defender hunting of Agent 365 observability, connect Microsoft 365 to Defender for Cloud Apps and verify collection of Microsoft 365 activities. Run the [Tooling Gateway query](../../queries/agent365-tooling-gateway.kql) in the bounded Studio run window. Keep its `ReportId` and source payload. Check for a shared invocation or trace identifier before joining a Defender row to an APIM decision. Purview uses the `AIInvokeAgent`, `AIExecuteTool`, and `AIInferenceCall` record types for Agent 365 activity. [Foundry collection](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/configure-agent-365-data-collection) · [Defender and Purview prerequisites](https://learn.microsoft.com/en-us/microsoft-agent-365/developer/microsoft-opentelemetry#validate-data-is-flowing-in-product)

Microsoft Graph confirmed both the Studio Reader and the existing Foundry/Codex Reader hold seats from the two free trials. Two scoped Purview searches verified unified auditing was enabled. All three Agent 365 record types returned zero rows in the 00:34–00:37 UTC December 14 window, which contained the initial Foundry consent request. The repeat at 00:44 UTC returned the same result. Queries ran without warnings. The live tool-call audit test requires a new search window after delegated consent and invocation.

## Ownership and evidence access

| Task | Operator or service scope | Evidence to retain |
|---|---|---|
| Verify subscriptions and assign trial seats | Billing Administrator verifies commerce state. License Administrator assigns product seats to the pilot users who delegate access to the agents. | Expiration, renewal setting, SKU and relevant per-user service-plan status. |
| Submit and approve the gateway registration | The developer submits the remote server and approved tool list. A tenant AI Administrator reviews the request. The Entra approver grants the specific permissions shown for the pilot server. | Registration ID, approval, audience and actual app/scope values. |
| Verify Foundry collection and invoke an agent | Contributor on the dedicated Foundry resource can configure collection. Foundry User builds the agent at project scope. Foundry Agent Consumer covers an invoke-only operator on the applicable scope. | Resource collection status, agent version, invocation result and delegated connection. |
| Onboard the approved Mac and investigate endpoint signals | Endpoint operator stages the tenant-specific package. The Mac owner authorizes local permissions. Give the investigator read-only hunting access to the test device group and applicable data sources. | Sensor health, device ID, inventory and bounded process/network results. |
| Export the audit and gateway records | Purview Audit Reader searches the allowed audit records. Log Analytics Reader queries the isolated workspace. Defender hunting analysts query permitted Microsoft 365 activity sources. | Bounded query, returned fields, correlation method and any empty, unavailable or unsupported results. |

On an invocation record, `TargetAgentId` identifies the invoked agent and `AgentId` identifies a calling agent, when present. On tool execution records, `AgentId` identifies the executing agent. The meaning of `UserKey` also depends on operation type. On `InvokeAgent` it identifies the human caller. On tool records for agents with their own identity, it may identify the agent account. Review the source activity and conversation before treating a tool's `UserKey` as a person's object ID. [Agent 365 attributes](https://learn.microsoft.com/en-us/microsoft-agent-365/developer/observability-attribute-reference) · [Agent management roles](https://learn.microsoft.com/en-us/microsoft-365/admin/manage/agent-roles-perms)

## Delivery checklist

- [ ] Publish the sanitized queries and replay instructions to the repository.
- [ ] Build the before-and-after PDF around the actual tool-call records, exposure by client and the fields that support each conclusion. Include the licenses, roles and Azure meters used.
- [ ] Include an ImageGen capability matrix with the evidence each Microsoft service supplies and where individual-call attribution still has gaps.
- [ ] Capture three new live OBS walkthroughs, one each for Copilot Studio, Foundry and Codex desktop. In each video, show the prompts, outcomes and APIM decision rows, then inspect Agent 365 activity, Defender for Endpoint and Tooling Gateway coverage. Show logged fields and the join when one exists. For Foundry and Codex, show the direct APIM route and document the Tooling Gateway preview support boundary. Use captions to identify the screen, source and result.
- [ ] Verify removal of the billable replay resources and include the proof in the packet.
- [ ] Deliver the external-ready PDFs, matrix and available replay video to the two project recipients specified in the chat.
