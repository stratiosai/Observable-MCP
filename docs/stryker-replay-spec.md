# Stryker replay specification

Start with the [tenant setup and evidence guide](tenant-setup-and-evidence.md) for the admin-center paths, license settings, delegated responsibilities and worked acceptance query. The [architecture overview](observability-overview.md) introduces the business problem and the evidence each team can provide.

## Outcome and handoffs

Hugging Face operates the upstream third-party MCP server. The company's APIM gateway publishes three authenticated routes to that service for Codex desktop, Foundry and Copilot Studio. Configure each client with its gateway URL. APIM checks the signed human identity and per-tool permission, forwards an allowed call to the Hugging Face PTC endpoint and records the outcome in the company workspace. Resolve a specific call with its gateway request ID and resolve its user with the issuing tenant and user object ID.


Reproduce the Stratios proof in a Stryker-owned test boundary. A person uses a named tool through Foundry, Copilot Studio or the local Codex app. For each client the team should be able to follow one signed Reader from the interaction to an allowed repository lookup, a denied model search and the underlying security record. Stryker configuration and licensing require verification by its owners.

**Accountability.** The Azure platform owner supplies resource identifiers. Identity engineering supplies the application and user mappings. Each client owner supplies its agent or session evidence. Security operations verifies the Azure joins independently. Compliance verifies any workload audit record. The person running the prompts needs only client access and a delegated MCP role.

**Work products.** Keep the filled target bindings, Terraform state, consent receipts, role assignment exports, recordings and audit JSON in Stryker's approved private store. GitHub contains the portable configuration contract, policies, scripts, queries and diagrams. The companion PDF adds a named inventory of the personal pilot.

## Azure platform and network state

**Gateway.** Stratios ran one APIM Developer unit in East US, public HTTPS, public network enabled, no VNet integration. Three client-specific routes used the same Hugging Face backend. No Front Door was in this path. Stryker supplies an approved region, ingress design, DNS/TLS, service connectivity and egress policy. If private networking is required, verify reachability from each SaaS client before the role tests.

**Telemetry.** The workspace-backed Application Insights component and Log Analytics workspace were colocated with the gateway. APIM diagnostics used W3C correlation, 100% sampling, no captured request/response bodies or header lists, and resource-specific GatewayLogs and GatewayMCPLogs. Verify ingestion separately for each table. The observed workspace used PerGB2018, 30 days retention and a 0.1 GB/day ingestion cap. These are pilot settings. Security sets retention, capacity and access in Stryker. A daily cap can interrupt evidence ingestion and does not cap the total Azure bill.

**Compute.** A separate East US 2 Foundry S0 account hosted the project, model deployment and agent. The model was gpt-4.1-mini, deployment mini, GlobalStandard capacity 10. Validate allowed model, region and quota in the target. GitHub Terraform roots are infra/envs/personal-a, route-a and foundry. Each root needs its own backend key. For precreated groups import or adapt Terraform ownership before applying.

**Handoff.** Supply target tenant and subscription IDs, resource group IDs, gateway and endpoint URLs, workspace ARM and customer IDs, Insights resource ID, Foundry project endpoint, model deployment and approved state location. Review the plan for every root. Verify the Azure account context and the matching resource reads before deploying a route.

## Entra and gateway contract

**Registrations.** Use a single-tenant resource API with v2 access tokens, delegated Mcp.Invoke and two user app roles, Mcp.Reader and Mcp.Analyst. Create separate client registrations for Foundry, Studio and desktop. Register exact Microsoft-generated callbacks for the two confidential clients. Desktop uses public-client PKCE with loopback. Give each test user one business role. Record tenant ID, API audience, each client ID, service principal ID, actor object ID and granted scope.

**Enforcement.** The gateway checks the bearer, audience, issuer tenant, delegated client and scope, actor object ID and role before evaluating tool name and arguments. Reader and Analyst can retrieve the public GPT-2 fixture. Only Analyst can search it within the allowed argument limits. The gateway removes the Azure bearer and selected connector metadata before forwarding. Identity is derived from signed claims. The allowlist and upstream backend are in policy/mcp.xml.tftpl and the route Terraform.

**Independent checks.** Confirm an unauthenticated call gets HTTP 401. Sign in as the Reader, verify initialize and tools/list, then submit both prompts. Validate tools/call, tool name, role, reason, HTTP and actor for each result. Repeat under a separately assigned Analyst if Stryker also needs positive proof of the search entitlement. Record the exact vendor profile and inputs to distinguish a role denial from a schema or transport rejection.

## Power Platform, agents and desktop

**Studio environment.** The personal test used a US Dataverse Trial, environment MCP observability pilot. A dedicated work identity authored MCP Permission Lab. The agent used an end-user OAuth connection to /hf-studio/mcp. Both tool operations were enabled and showed Connected in Manage connections. Publish to the approved test audience. The personal pilot had no distribution channel. Capture the environment ID, Dataverse bot ID, connection owner, client ID and signed actor separately.

**Capacity.** The pilot had zero prepaid credits. A billing policy linked just this environment to Azure and enabled the Copilot Studio MCSMessages meter. Verify the active billing instrument, linked environment and every enabled meter. Use an existing eligible entitlement or an approved sandbox/production PAYG link at Stryker. Microsoft documents sandbox and production for this flow; the personal trial API result does not establish support for another trial. [Microsoft billing setup](https://learn.microsoft.com/en-us/power-platform/admin/pay-as-you-go-set-up)

**Foundry.** Create a project agent, bind its tool to /hf-lab/mcp with delegated end-user OAuth, and capture agent name, version, project and connection. Separate the project managed identity from the user in the access token. The personal agent was mcp-permission-demo version 6 using film-mcp.

**Codex.** In the local app open Settings > MCP Servers. Configure the project stdio bridge to run scripts/desktop_pilot.py with a private configuration pointing at /hf-codex/mcp. Start a new chat and complete the delegated sign-in. Capture the selected server and tool invocation. The local bridge authenticates to Azure. The vendor is reached through APIM.

## Least privilege for deployment

**Azure platform engineer.** Precreate or approve the pilot resource groups and register required providers at subscription scope. Give the deployment identity only the create/update actions needed by each root, scoped to its resource group. If using Contributor, limit it to the isolated group and deployment window. For remote Terraform state use Storage Blob Data Contributor on the dedicated state container. The IAM delegator separately assigns required roles at the target scope.

**Gateway and network owner.** For existing APIM use a custom role scoped to the pilot APIs for API/policy writes and service read. Have the service owner configure the shared backend, logger and diagnostics. API Management Service Contributor is a broader service-level fallback. The network owner manages only the pilot network/DNS objects if the target design uses them. [APIM scoped access](https://learn.microsoft.com/en-us/azure/api-management/api-management-role-based-access-control)

**Identity engineer and approver.** Delegate ownership of the pilot app registrations to the app custodian for scope, role definitions, callbacks and credential rotation. Entra's enterprise-app assignment/consent operator grants the scoped user role and delegated consent subject to tenant policy. Use an application-scoped assignment or an eligible Cloud Application Administrator when required. If new test accounts are needed, the identity lifecycle team provisions them separately. [Entra role permissions](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/permissions-reference)

**Foundry platform and agent owner.** Platform provisions the account, model and quota. Assign Foundry User to the developer at the project for building and testing with prebuilt connections. A user who only invokes a published endpoint can use Foundry Agent Consumer at the agent scope where supported. Publish or model-deployment privileges belong with their respective owners. [Foundry roles](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

## Least privilege for operation and review

**Power Platform and FinOps.** Prefer an environment admin for a billing policy that person creates for their own environment. Azure platform preregisters the provider. Finance approves the subscription and product meter. If the linking operation needs Azure permissions for the same caller, delegate the required billing-resource creation and subscription read for that window. Stratios temporarily used subscription Contributor and Power Platform Administrator, then removed both. Stryker should validate the narrower route first. [Microsoft billing role matrix](https://learn.microsoft.com/en-us/power-platform/admin/pay-as-you-go-set-up)

**Studio maker and tester.** Grant the maker author entitlement, Environment Maker and the applicable Dataverse bot-author permissions in the pilot environment. Check the environment security group, connector policy and authorized publisher separately. The test user needs access to the agent, their own OAuth connection, delegated Mcp.Invoke and Mcp.Reader. Keep the Analyst fixture under a separate identity. An Azure subscription role is unnecessary to call the exposed MCP API.

**Detection engineering and SOC.** Give the detection engineer Microsoft Sentinel Contributor scoped to the workspace to author the rule. Give the investigator Microsoft Sentinel Reader and necessary workspace or table query access to AppTraces, AppRequests and SecurityAlert. In an onboarded Defender workspace, check the effective Sentinel or unified RBAC data source scope. Use read-only security data access for evidence review. [Sentinel roles](https://learn.microsoft.com/en-us/azure/sentinel/roles) · [Defender mapping](https://learn.microsoft.com/en-us/defender-xdr/compare-rbac-roles)

**Compliance and tenant services.** An Exchange administrator with the Audit Logs management role verifies or enables unified audit ingestion. A designated Purview Audit Reader with View-Only Audit Logs can search the permitted records. Validate the actual Studio user's Microsoft 365 workload license, audit state, retention and activity coverage. Check Agent 365 entitlement and onboarding separately if that evidence is required. [Audit configuration](https://learn.microsoft.com/en-us/purview/audit-log-enable-disable) · [Studio audit coverage](https://learn.microsoft.com/en-us/microsoft-copilot-studio/admin-logging-copilot-studio)

## Acceptance and evidence ownership

**1. Deployment receipt.** The platform lead signs off on approved target bindings, Terraform plans and resource read-backs. IAM supplies a dated mapping of user object IDs, client/application IDs, application-role assignments and delegated consent. FinOps supplies the enabled meter and environment association. Record effective assignments and expiry time for temporary elevation.

**2. Client recording.** The client owner records both prompts and the agent or MCP server selection. The same Reader uses hf_repo_info on openai-community/gpt2 and hf_models_search with query gpt2 and limit 2. For Studio retain its agent ID and interval. A shared OAuth client identifies an application; additional native client evidence establishes the agent association when the gateway lacks an agent ID.

**3. Gateway and security verification.** Run queries/decision-request.kql with the two request IDs. Join OperationId plus ParentId to the exact AppRequests Id. Expect 200 / allowed and 403 / missing_analyst. Verify the denial occurred before forwarding. Configure queries/sentinel-reader-denial.kql for the observed actor, client, request and run. Record the incident, linked alert, account entity, custom request and tool fields. In Defender open its alert query result and check those identifiers again.

**4. Independent audit verdict.** Search Purview by actor, time window and supported workload activities. Save the search filters, UTC and any returned event IDs. Check native correlation keys and record when only a time/actor match is possible. Report enablement, zero rows and event-level correlation as distinct outcomes. Scrutinize claims about an MCP tool name, gateway request ID or agent identifier against the actual returned fields.

**5. Acceptance packet.** Deliver one OBS recording and evidence PDF per client, the architecture guide, sanitized configuration spec and a private completed binding sheet. Reconcile elevated access at the end of the attempt. Stryker's resource owner decides the corporate lifecycle and budget separately from the retained personal pilot.
