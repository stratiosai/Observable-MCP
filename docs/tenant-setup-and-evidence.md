# Rebuild the MCP permission proof
## 1 • What the team is trying to prove
Reproduce access to one third-party, Hugging Face-hosted MCP service through your APIM gateway. Register the Codex desktop bridge, Foundry agent and Copilot Studio agent as separate clients of that gateway. The client endpoints are /hf-codex/mcp, /hf-lab/mcp and /hf-studio/mcp respectively. On an allowed call, the shared backend hf-ptc forwards to https://huggingface.co/mcp?bouquet=ptc over HTTPS.

An employee can ask an agent to inspect a known public model. Searching a catalog is a separate entitlement. If the employee asks for both, can a reviewer establish who asked, which tool the agent invoked, where permission was enforced, and what the user saw? This guide recreates that test with a company's own accounts and infrastructure.

Start with one work account assigned Reader. Ask for the repository metadata for openai-community/gpt2, then search for gpt2 with a limit of two. Expect a useful answer on the first request and a policy denial on the second. Keep the user's role unchanged between prompts. Run the pair separately from each client.

### How the work moves between teams
FinOps confirms who pays. Identity Engineering establishes who can act. Platform Engineering deploys the gateway and its logging destination. Three client owners connect their clients and capture the conversation. A SOC analyst independently reconstructs the action. Compliance searches for a separate workload record.

### Start with the code
[Observable-MCP on GitHub](https://github.com/stratiosai/Observable-MCP) contains Terraform, gateway policy, client helpers and KQL. Use a new private state location and corporate identities. The pilot IDs printed in the scenario evidence identify historical events only.

### The handoff leadership should ask for
For each client, retain a short recording, a two-row gateway export and the alert's underlying query row. For Purview retain a matching event, or the exact search, timestamp and outcome. Store the packet in the company's evidence repository so the answer survives resource teardown.

## 2 • Give the maker access and fund the run
### Microsoft 365 admin center • Licensing team
Open Users > Active users > the work account > Licenses and apps. Check usage location, assigned product and enabled service plans. Where a standalone Studio author license is used, assign the maker entitlement. For Purview interaction coverage, confirm the actual interacting user has the appropriate Microsoft 365 license and service plans. Record the names and assignment status. A tenant contract or a colleague's E5 seat does not establish this user's coverage. License Administrator can handle assignment. [Studio licensing](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions) · [Studio audit prerequisites](https://learn.microsoft.com/microsoft-copilot-studio/admin-logging-copilot-studio)

### What paid for the pilot
The Studio work account had CCIBOTS_PRIVPREV_VIRAL (including FLOW_CCI_BOTS and DYN365_CDS_CCI_BOTS) and FLOW_FREE (including EXCHANGE_S_FOUNDATION). The pilot had zero prepaid Copilot Credits. An environment-linked Azure pay-as-you-go plan with meter MCSMessages funded execution. The account inventory did not establish an eligible Microsoft 365 interaction-audit seat.

### Power Platform admin center • Environment admin and FinOps
In Manage > Environments, select a Dataverse-backed sandbox, confirm region, security group and database. Check Licensing > capacity for Copilot Credits and allocation to this environment. If capacity is needed, use Licensing > Pay-as-you-go plans > New billing plan > Azure subscription. Select the approved subscription, billing resource group, Copilot Studio product, region and only the intended environment. Save, reopen the plan and verify the linked environment and meter. [Microsoft billing steps and role matrix](https://learn.microsoft.com/en-us/power-platform/admin/pay-as-you-go-set-up)

### Sign-off
The environment admin can link an environment they administer to a plan they create. Azure platform staff handle resource-provider registration and billing-resource permissions. FinOps confirms Azure can receive charges. Record the plan status and enabled meters. The Stratios trial worked via the billing API. Microsoft documents sandbox and production for the corporate PAYG path.

## 3 • Give the user a tool permission
### Entra admin center • Application custodian
Under Identity > Applications > App registrations, create a single-tenant resource API. In Expose an API add the delegated scope Mcp.Invoke. In App roles add Mcp.Reader and Mcp.Analyst with Users/Groups as allowed members. Use v2 access tokens. Register distinct calling applications for Foundry, Studio and desktop so the gateway can validate the client separately from the human.

### Entra admin center • Identity approver
In Enterprise applications > the resource API > Users and groups, assign the test user Mcp.Reader. Reserve a separate Analyst identity for an optional positive search test. On each client registration, add delegated API permission Mcp.Invoke for the resource API. Apply the tenant consent policy. Register the exact generated Web redirect for Studio and Foundry. Desktop uses a public client, PKCE and loopback. Keep confidential client credentials in the approved secret store.

### Delegate the work
An app owner can maintain their owned registration. The enterprise-app owner or scoped application administrator manages allowed user assignments. A consent approver with sufficient authority handles restricted consent. A license administrator and identity lifecycle operator can supply the work accounts separately. These grants serve different purposes. The test user needs no subscription Contributor privilege. [Entra roles and permitted operations](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/permissions-reference)

### Give the SOC a mapping it can read after teardown
Export the directory object ID and display identity, API role, client application ID, consent scope and effective date. Keep this with the agent's connection or desktop configuration. A signed oid identifies the directory principal. The OAuth client identifies the connecting application. A reused client registration can serve several agents, so retain agent version and connection evidence too.

## 4 • Build the gateway and its evidence store
### Azure platform engineer • Isolated resource group
Use a subscription approved for APIM and monitoring. The proof used one APIM Developer unit, public HTTPS, no VNet and no Front Door. Assess corporate DNS, ingress, private access and vendor egress for each SaaS client. The pilot used East US for APIM and its workspace. APIM Developer was a lab choice. A production owner selects its supported tier and availability design.

### Clone, select the tenant and plan each root
```sh
git clone https://github.com/stratiosai/Observable-MCP.git
cd Observable-MCP
az login --tenant "$PILOT_TENANT"
az account set --subscription "$PILOT_SUBSCRIPTION"
python3 scripts/preflight.py --tenant "$PILOT_TENANT" --subscription "$PILOT_SUBSCRIPTION"
```
Populate the root's private inputs. Start from terraform.tfvars.example for personal-a and route-a. Use a separate state per root, with company-approved storage and credentials. The first root creates a dedicated resource group. If a group already exists, settle import/ownership before planning. [Foundation inputs and outputs](https://github.com/stratiosai/Observable-MCP/tree/main/infra/envs/personal-a)
```sh
terraform -chdir=infra/envs/personal-a init
terraform -chdir=infra/envs/personal-a plan -out=pilot.plan
terraform -chdir=infra/envs/personal-a apply pilot.plan
```
Repeat the plan/review/apply cycle for route-a using the foundation gateway, workspace and Foundry client registration. Deploy the foundry root into the approved AI resource group with its own state. Supply model name, version, region, capacity, project operator and role definition. The Foundry Terraform equivalent was provider-validated. The historical deployment used CLI/ARM. [Three-client deployment procedure](https://github.com/stratiosai/Observable-MCP/blob/main/docs/three-client-pilot.md)

### Who can deploy
Pre-register required providers through subscription platform operations. Give the deployer scoped resource creation rights. The IAM delegator handles project role assignments. A deployer creating a new resource group also needs that specific subscription-level action. Use Storage Blob Data Contributor on the state container when using an Azure Storage backend.

## 5 • Make the policy decision visible
### API Management • Gateway owner
Under APIs, verify three HTTPS MCP paths: /hf-lab/mcp, /hf-studio/mcp and /hf-codex/mcp. Install Studio/desktop routes with scripts/client_route.py after the foundation and native Foundry route. Each route validates its own client, the API audience, issuer, delegated scope, user and app role. Remove the Azure bearer before vendor forwarding. Approve the outbound Hugging Face destination. [Route installer and arguments](https://github.com/stratiosai/Observable-MCP/blob/main/scripts/client_route.py)

### Azure Monitor • Platform monitoring owner
Use workspace-based Application Insights. In APIM, verify the Application Insights logger and API diagnostics, 100% sampling for the proof and W3C correlation. Body capture length is zero, header capture lists are empty. Resource diagnostic settings target the same workspace with GatewayLogs and GatewayMCPLogs enabled. Check that the actual decision trace and request span arrive. Category enablement alone says nothing about table contents.

### Cost and visibility
The pilot used PerGB2018 Log Analytics, 30-day retention and a 0.1 GB/day workspace cap. Limits can overshoot or interrupt collection. Set company retention and cost controls before the test. Select the workspace linked to APIM when opening Logs. The Foundry resource group may be different.

### Minimum handoff
The gateway owner can use scoped API/policy writes. Shared backends, logger and diagnostic settings require their own rights at the service and destination. Resource-group deployment Contributor is a bounded fallback. Give the SOC read/query access to the required workspace tables. Verify a valid tool call produces both AppTraces and AppRequests. [APIM access control](https://learn.microsoft.com/en-us/azure/api-management/api-management-role-based-access-control) · [MCP telemetry](https://learn.microsoft.com/en-us/azure/api-management/monitor-mcp-servers)

## 6 • Connect the three clients
### Copilot Studio • Environment owner, maker and test user
In Power Platform admin center check environment membership and effective data policies for the custom connector and destination. Give the maker Environment Maker and applicable Dataverse bot-author privileges in that environment. In Studio create the agent, add a Model Context Protocol tool using the /hf-studio/mcp URL and manual OAuth. Enter the tenant v2 authorize/token endpoints and delegated scope. Register the generated redirect URI in Entra. Use end-user credentials. Under Manage connections, the test user signs in and connects both operations. Publish to the approved test audience and exercise the intended channel. The pilot recording used Preview.

### Microsoft Foundry • Platform owner and agent builder
Select a project with an available model deployment. The pilot used S0, gpt-4.1-mini version 2025-04-14, Global Standard, capacity 10 in East US 2. The project owner supplies a delegated RemoteTool OAuth connection to /hf-lab/mcp. The builder attaches it to a versioned agent and tests in Playground. Grant Foundry User at project scope for applicable authoring operations. Platform staff handle model capacity and deployment. Capture the version, tool connection and test user together. [Agent authentication](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/mcp-authentication) · [Foundry roles](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

### Codex desktop • Workstation owner and test user
In Settings > MCP Servers add the project-scoped stdio server. Point its command at the local Python environment and its arguments at scripts/desktop_pilot.py and the private config for /hf-codex/mcp. Use the exact config and dependency example in the linked procedure. Open a new project chat, approve the server and complete Entra sign-in as Reader. The local bridge exchanges PKCE credentials and supplies a memory-only bearer to the remote MCP proxy. Capture the server selection and tool call. [Desktop configuration and route commands](https://github.com/stratiosai/Observable-MCP/blob/main/docs/three-client-pilot.md)

## 7 • Give investigators and auditors their own views
### Microsoft Sentinel and Defender • Detection engineer and SOC
Onboard the APIM workspace to Sentinel and confirm the workspace is accessible in the Defender portal. Give the detection engineer Microsoft Sentinel Contributor on the workspace to create the pilot analytics rule. Give investigators Microsoft Sentinel Reader plus required table access and effective Defender data scope. In Sentinel > Analytics, use a five-minute scheduled rule with a one-hour lookback for the verified denial. Map the tenant and user IDs to an Account entity. Put the request ID and tool in alert details. Enable incident creation. [Sentinel permissions](https://learn.microsoft.com/en-us/azure/sentinel/roles)

Open the incident and linked alert in Defender. Inspect Query results and the Account entity. Compare with the gateway row. A Sentinel-sourced alert demonstrates SOC visibility through Defender. An independent Defender detection or Agent 365 inventory requires its own entitlement, onboarding and matching event. The pilot established neither. [Defender access mapping](https://learn.microsoft.com/en-us/defender-xdr/compare-rbac-roles)

### Microsoft Purview and Exchange Online • Compliance
The Exchange Audit Logs role can enable unified auditing. A Purview Audit Reader with View-Only Audit Logs can search within their effective scope. In Purview > Solutions > Audit, verify recording is enabled. Confirm in Exchange Online PowerShell with Get-AdminAuditLogConfig. If onboarding a new directory requires organization customization, send the tenant-wide change through its owner. An established company tenant may already be configured. [Audit setup and propagation](https://learn.microsoft.com/en-us/purview/audit-log-enable-disable)

Search for the test user's UPN and UTC interval. Separately search CopilotInteraction without a user filter for the same window. Save returned events and filters. Compare UserId, AppHost, agent/resource and thread identifiers where present. Some channels are excluded. Audit can take hours after enablement. A zero at first search is provisional. The role and tool-policy decision come from APIM. [Workload audit schema](https://learn.microsoft.com/microsoft-copilot-studio/admin-logging-copilot-studio)

## 8 • Check which entitlements buy which evidence
### Can the user author and run the agent?
In the [Microsoft 365 admin center](https://admin.microsoft.com), Licensing checks the individual account. In the [Power Platform admin center](https://admin.powerplatform.microsoft.com), the environment owner checks database availability, membership, effective connector/data policy, allocated credits and PAYG. The pilot's plan was obsmcpstudiopilot, with the Copilot Studio messages meter enabled. A connected tool demonstrates discovery. A successful tools/call and usable response demonstrate execution.

### Can the SOC see a tool action?
Azure consumption funded APIM Developer and the workspace. Verify APIM Diagnostics, the linked Insights workspace and Sentinel onboarding before sending traffic. Record the identities allowed to read the workspace and Defender alert. The SOC can establish a denial using the Azure records even when no Microsoft 365 activity is returned. Do not infer subscription-wide Defender for Cloud coverage from a Sentinel alert displayed in [Microsoft Defender](https://security.microsoft.com).

### Can Compliance see a conversation event?
In [Purview](https://purview.microsoft.com), verify Audit is on and the reviewer can search. Record the interactive user's assigned Microsoft 365 product and enabled services, environment, channel and UTC. Search the actual workload after an appropriate ingestion interval. The Stratios run had two gateway results and zero returned interaction records in the post-enable check. A Stryker licensing owner should verify the assigned E5 edition and service plans against the workload requirements before promising this view.

### Can governance identify the agent?
In Microsoft 365 admin center > Agents > All agents > Registry, a reviewer with AI Reader can check the agent and owner. Inventory, risk reporting and a particular tool invocation are different questions. Microsoft lists E7 or Agent 365 for the Risks column and Security tab details. Confirm feature entitlement and onboarding with the license owner, then look for a matching event. The pilot did not verify Agent 365 coverage. [Agent management roles](https://learn.microsoft.com/en-us/microsoft-agent-365/admin/agent-roles-perms) · [Security tab licensing](https://learn.microsoft.com/en-us/microsoft-agent-365/admin/agent-details)

## 9 • Decide whether the proof passed
### Run the pair in a new chat
Ask the agent to use only the connected tool to call hf_repo_info for openai-community/gpt2, kind model, with license, downloads and pipelineTag. Then ask it to call hf_models_search for gpt2 with integer limit 2. Save UTC, the displayed response and the active client. Record any retry, fallback or client timeout.

### Query the gateway workspace
```kql
AppTraces
| where TimeGenerated > ago(1h) and Message == "mcp.decision"
| extend a=parse_json(tostring(Properties.audit))
| where tostring(a.method) == "tools/call"
| join kind=inner (AppRequests | project OperationId, ParentId=Id, HTTP=ResultCode)
    on OperationId, ParentId
| project TimeGenerated, Tool=tostring(a.tool), HTTP, Why=tostring(a.reason),
    Role=tostring(a.roles[0]), Actor=tostring(a.userOid), Client=tostring(a.clientId),
    Request=tostring(a.requestId), Branch=tostring(a.branch)
| order by TimeGenerated asc
```
Restrict the returned rows to the caller, client and test window. A passing lookup has a successful tool payload and HTTP 200. A passing denial has HTTP 403, missing_analyst and deny_pre_forward under the same Reader. The request ID distinguishes calls. Joining OperationId and parent span avoids attributing another request in the trace to this action. [Gateway queries](https://github.com/stratiosai/Observable-MCP/tree/main/queries)

### Archive the decision
Attach the roles and consent evidence, two gateway rows, native screenshots, alert detail, actual Purview outcome, relevant service plans and an OBS clip. Verify the signed caller independently in Entra. Mark each product view as matched, unmatched or unavailable and give its measurement time. A second user with Analyst can separately demonstrate a positive search. Never use the Reader's failure as evidence that an Analyst succeeded.

## 10 • Sign off on the privilege and identity chain
### Before the test • Separate who funds, builds and uses
The Stratios billing operator temporarily held subscription Contributor and Power Platform Administrator. Both assignments were removed after linking. In a corporate sandbox, use the environment admin for their own plan, with a platform operator handling provider registration and scoped billing resource writes. The Studio maker needs authoring access. The test user needs agent access, their own connection, delegated Mcp.Invoke and one API app role. Mcp.Reader is a custom tool permission. Azure Reader grants management-plane visibility. Record these assignments separately.

### After the test • Verify as an investigator
Use read access scoped to the gateway workspace tables AppTraces, AppRequests and SecurityAlert, plus effective read access to the Sentinel incident and alert in Defender. Open the linked alert, compare its RequestId to the denied APIM request and resolve the alert account's tenant ID and user object ID in Entra. An authorized identity custodian can supply a dated directory mapping if the SOC reader lacks directory visibility. Retain the allow row too. Its user and client should match the denial while its request ID differs.

### To claim Microsoft 365 coverage • Verify each added layer
License Administrator checks the actual interacting user. Microsoft 365 E3 includes Audit Standard and E5 includes Audit Premium. The Exchange Audit Logs role can enable recording. Purview Audit Reader can search within assigned scope. Run in the target channel after ingestion and export a matching workload event with its actor and available thread or agent fields. Agent registry inventory can be reviewed as AI Reader. Check E7 or Agent 365 entitlement for the Risks column and Security tab. Preserve the returned governance evidence separately from the gateway proof. [Audit licensing](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-365-service-descriptions/microsoft-365-tenantlevel-services-licensing-guidance/microsoft-purview-service-description) · [Agent security details](https://learn.microsoft.com/en-us/microsoft-agent-365/admin/agent-details)

### Acceptance • Name the highest level actually demonstrated
Stratios verified the user, client, tool, decision, HTTP span and Sentinel alert displayed in Defender. Studio agent attribution also required client-side evidence. The pilot produced no matching Purview interaction in the recorded window and established no event-level Agent 365 or upstream vendor identity. Reproduce each additional claim with a corresponding export before reporting it to leadership.
