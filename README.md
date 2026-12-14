# Observable MCP

**Hugging Face hosts the third-party MCP server. Azure API Management (APIM) publishes controlled access to that server for three clients: the Codex desktop app, a Microsoft Foundry agent in Playground, and a Copilot Studio agent in Preview.** The user asks the client a question. The client invokes a named tool through its own APIM route. APIM validates the delegated Entra identity, enforces the tool permission, and records the decision. Only an allowed call is forwarded to Hugging Face.

Why put a gateway here? An employee may look up a known repository while lacking permission to search the catalog. A chat reply alone can make a permission problem look like a generic error or a timeout. This lab shows how an investigator can identify the signed account, client, tool, decision and time, and then find the denied request in the security queue. The fixture is a public GPT-2 model. The permission boundary under test belongs to the organization's gateway.

![Three clients reaching the Hugging Face MCP service through the Azure gateway, with separate telemetry and audit paths](assets/three-client-mcp-verified.png)

The [Agent 365 and Defender follow-up plan](docs/agent-365/plans.md) describes the three-client comparison, Microsoft preview support and evidence required for each new claim.

| If you are… | Start here |
|---|---|
| Briefing leadership | [Architecture overview and proof boundaries](docs/observability-overview.md) |
| Rebuilding in another tenant | [Admin-center settings, licensing and role handoffs](docs/tenant-setup-and-evidence.md) |
| Running a client or investigating a denial | [Client configuration and evidence collection](docs/three-client-pilot.md) |
| Reviewing deployment ownership or the earlier two-user comparison | [Stryker specification](docs/stryker-replay-spec.md) · [Four-case corporate runbook](docs/corporate-replay.md) |

## What the pilot established

The selected recordings exercised both tools as a Reader on each client. Times below are UTC on December 13, 2026. The lookup returned public repository metadata, including the MIT license and text-generation pipeline. The denial branch stopped model search before forwarding.

| Client and APIM route | Lookup / search time | User experience | Matching Sentinel incident seen in Defender |
|---|---|---|---|
| Foundry, `/hf-lab/mcp` | 18:23:25 / 18:23:35 | Metadata, then a generic tool error | 3 |
| Codex desktop, `/hf-codex/mcp` | 18:55:53 / 18:57:09 | JSON, then a client timeout | 4 |
| Copilot Studio, `/hf-studio/mcp` | 21:13:28 / 21:13:38 | Metadata, then an explicit HTTP 403 | 6, post-audit rerun |

All three searches joined to an HTTP 403 with `missing_analyst`; the three lookups joined to 200. The Foundry and desktop runs used the same directory account with different OAuth clients. Studio used a dedicated work account. The earlier Studio run produced incident 5. A separate four-case Codex comparison also tested an Analyst and observed a successful search. Those Analyst results belong to that earlier experiment.

The incident was created by a deliberately scoped Sentinel analytics rule. Defender displayed the Sentinel-sourced alert. The post-enable Studio audit searches returned zero records at 21:27 UTC for the 21:12–21:14 window. Independent Defender-native detection, event-level Agent 365 correlation, a native Purview prompt event and vendor-side per-user authorization remain unverified. The private team packet retains the original JSON and recordings.

## Agent 365 and Defender replay checkpoint

The [updated eight-service capability matrix](docs/agent-365/capability-matrix.md) distinguishes policy enforcement, audit events, catalog registration and endpoint telemetry. Studio Preview and the live Foundry agent each reproduced the Reader lookup 200 and Analyst-only search 403 at APIM. Foundry's recorded take displayed a post-lookup model 429 and a generic search tool error. A subsequent Foundry Responses API retry returned the GPT-2 MIT license and joined to a fresh APIM 200. [Studio evidence](docs/agent-365/studio-replay-evidence.json) · [Foundry evidence](docs/agent-365/foundry-replay-evidence.json)

Agent 365 showed the Foundry agent and aggregate activity. Purview Audit then returned both recorded Studio and Foundry tool pairs. After deduplication by audit record ID, the UTC window contained nine `InvokeAgent` and eight `ExecuteToolBySDK` records. The parent operation identifies the caller. In Foundry, the full audit `TraceId` equals the Azure Monitor `OperationId` for both calls. Studio's audit trace differs from Azure's, so compare the full caller, tool and time. Read the authorization outcome from APIM. The Foundry search audit tool row had an empty error code even though APIM recorded `403 missing_analyst`. [Observed audit and APIM data](docs/agent-365/foundry-studio-audit-correlation.json)

The replay optionally uses a loopback-only [Foundry preview runner](scripts/foundry_replay_preview.py). Start it after signing in to Azure CLI as the test user and after approving that user's Foundry MCP connection. Pass `--account`, `--project`, `--agent`, `--tenant`, `--identity` and an ignored `--output` directory. Open the printed localhost URL to run the two fixed prompts through the actual deployed agent. The runner keeps raw service responses in the local output directory. An Azure model-rate error can occur after the gateway has already completed the tool call.

The Tooling Gateway catalog displayed the pending Hugging Face publish request and both declared tools. Microsoft returned a successful consent callback, while the registry reported it could not complete consent. Graph independently confirmed both delegated grants, including the BYO client grant to Agent Tools. Registry publication and a governed invocation remain pending. Microsoft lists Copilot Studio in the BYO preview. Foundry and native Codex use their direct APIM routes for this comparison. [Retry and grant evidence](docs/agent-365/tooling-gateway-consent-evidence.json) · [Microsoft BYO support and approval](https://learn.microsoft.com/en-us/microsoft-agent-365/admin/manage-byo-mcp-server)

For an enterprise deployment, choose the gateway integration separately from the BYO registry. The pilot's APIM Developer (classic) route proved the Entra role gate and wrote Azure Monitor events. Microsoft's native Azure integration supports APIM v2 for inventory and server-level blocking. Azure AI Gateway adds tool activity, tool-level blocking and Microsoft Defender and Purview threat evaluation. Provision the standalone `Microsoft.ApiManagement/aigateways` resource for a new deployment. The older APIM `AIGateway` SKU is deprecated. Delegated Entra identity is required for threat evaluation. An existing APIM authorization denial stops before that evaluation. The pilot did not deploy or verify this additional tier. [Gateway tier support](https://learn.microsoft.com/en-us/azure/api-management/agent-365#supported-capabilities) · [Azure AI Gateway provisioning and migration](https://learn.microsoft.com/en-us/azure/ai-gateway/ai-gateway-resource) · [Tool threat evaluation](https://learn.microsoft.com/en-us/azure/ai-gateway/policy-tool-threat)

The Stratios replay verified the Microsoft 365 connector was Connected in Defender for Cloud Apps, with Microsoft 365 activities and the required Entra users and groups. On the first post-connection run, Advanced Hunting still could not resolve `CloudAppEvents`. Verify connector health and wait for an `InvokeAgent` or `ExecuteToolBySDK` row before claiming cloud event collection. A governed Studio invocation has the separate action `ExecuteToolByGateway`. [Cloud event prerequisites](https://learn.microsoft.com/en-us/microsoft-agent-365/developer/microsoft-opentelemetry#validate-data-is-flowing-in-product)

Defender for Endpoint Plan 2 provides local agent discovery with an onboarded, supported Mac and active protection. Agent 365 with Defender for Endpoint Plan 2, or Microsoft 365 E7, adds documented posture and risk features. Codex registers the pilot bridge as a local stdio MCP, so start with `AgentsInfo.RawAgentInfo.localAgentMetadata.localMcps`. Use device network telemetry to investigate which process connected to APIM. That evidence covers the device and process. Use APIM for the delegated user, tool, role and gateway decision. [Codex inventory query](queries/endpoint-codex-profile.kql) · [Endpoint network query](queries/endpoint-pilot-network.kql) · [Defender discovery prerequisites](https://learn.microsoft.com/en-us/defender-endpoint/discover-local-ai-agents#prerequisites)

The enrolled device reported 60 network and 637 process records in the initial scoped hunt. The later recorded query showed 23 Codex or ChatGPT process events, with zero matching pilot bridge commands. No network event in the initial hunt matched the APIM hostname. [Endpoint coverage query](queries/endpoint-telemetry-coverage.kql) · [Observed endpoint records](docs/agent-365/defender-endpoint-enrollment-evidence.json)

## What to license and who needs access

The observed product configuration and the proposed replay permissions serve different purposes. The following roles are scoped starting points for separate operators. The pilot used a more privileged operator for some setup steps and did not validate a minimum-role deployment in Stryker.

| Evidence or operation | Entitlement or service setting | Who needs which authority | What becomes verifiable |
|---|---|---|---|
| Assign tool rights | Single-tenant Entra resource API, delegated scope and user app roles | App owner defines permissions. Authorized enterprise-app assignment and consent operators grant them. Test user receives `Mcp.Invoke` and exactly one of `Mcp.Reader`, `Mcp.Analyst`. | A validated user token identifies the calling account, client and effective tool role. |
| Run Copilot Studio | Licensed/trial maker, Dataverse environment and funded Copilot Credits or environment PAYG. Pilot used Studio trial plus `MCSMessages` PAYG. | Environment Maker and applicable bot-author privileges for authoring. Test user needs agent access and their own connector sign-in. | Which tool the agent selected and the outcome displayed in Studio. |
| Set up PAYG | Eligible Azure subscription linked to the intended environment and product | Environment admin can link a plan they create for their environment, with Azure permissions to create the billing resource and register providers as necessary. Pilot temporarily used Power Platform Administrator and subscription Contributor and removed both. | The funding source, linked environment and enabled meter. |
| Run Foundry | Azure Foundry S0 account, project, model quota and metered deployment | Platform owner provisions the model. Builder uses Foundry User at the appropriate project/resource scope. Check project managed identity permissions separately. The user signs in to the delegated tool connection. | Agent version, connection, human identity and gateway decision. |
| Run Codex desktop | Existing Codex app access, local bridge and Azure-registered public client. The account's commercial plan was not collected. | Workstation owner configures the project server. The user signs in as the assigned Reader. | Desktop prompt and tool result, bridge case reference and APIM event. |
| Enforce and log | APIM Developer ×1, workspace-based Application Insights and Log Analytics PerGB2018 in the pilot | Scoped API/policy, logger and diagnostics writers configure the service. Investigator gets read/query access to the relevant tables. | Signed decision joined to its own request span and HTTP result. |
| Detect and investigate | Sentinel-enabled workspace with the pilot rule and incident creation enabled. Verify workspace visibility in Defender. | Microsoft Sentinel Contributor for rule authoring, Microsoft Sentinel Reader and appropriate workspace/table access for investigation. Check effective Defender data scope. | Linked alert and account entity from the actual denial, visible through both products. |
| Search Microsoft 365 audit | Eligible license on the interacting user, audited workload/channel and active unified audit. Microsoft 365 E3 includes Audit Standard and E5 includes Audit Premium. | License Administrator verifies assignment, Exchange Audit Logs enables ingestion, Purview Audit Reader searches permitted records. | A returned event may identify user, app and thread. An empty search cannot establish prompt or tool attribution. |
| Inspect Agent 365 | Verify tenant onboarding, agent registration and feature entitlement. Microsoft lists E7 or Agent 365 for the registry Risks column and Security tab. | AI Reader for read-only governance review. | Registry ownership or risk where available. To claim a specific invocation, also obtain evidence tied to that invocation. |

The Studio test account carried `CCIBOTS_PRIVPREV_VIRAL` and `FLOW_FREE`. The recorded inventory established no eligible Microsoft 365 interaction-audit assignment for that account. Tenant-wide purchase, the maker's license, the environment's meter, and the end user's actual service plans are four separate checks. Microsoft documents sandbox and production environments for corporate PAYG setup. The personal pilot used a Dataverse trial via the billing API. [Power Platform billing roles](https://learn.microsoft.com/en-us/power-platform/admin/pay-as-you-go-set-up) · [Foundry RBAC](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry) · [Sentinel RBAC](https://learn.microsoft.com/en-us/azure/sentinel/roles) · [Purview licensing matrix](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-365-service-descriptions/microsoft-365-tenantlevel-services-licensing-guidance/microsoft-purview-service-description) · [Agent security details](https://learn.microsoft.com/en-us/microsoft-agent-365/admin/agent-details)

## Request path and identity contract

1. The user authenticates to the client and authorizes a delegated connection to the pilot API. Foundry and Studio use separate confidential Web client registrations and exact Microsoft-generated redirect URIs. The desktop bridge is a public client using a loopback callback and authorization code with PKCE.
2. The client sends an HTTPS MCP request to its dedicated route. The APIM policy validates the tenant, API audience, allowed client application and delegated `Mcp.Invoke` scope. It requires a nonempty user object ID and exactly one supported business role. `Mcp.Reader` is an application role defined by this lab. Azure management-plane Reader has a different purpose.
3. For `tools/call`, the policy validates the tool and arguments before forwarding. Each route shares the named backend `hf-ptc`. The backend points to Hugging Face, and the policy rewrites the upstream URL to `https://huggingface.co/mcp?bouquet=ptc`. Front Door was outside the observed path.
4. The gateway emits a structured `mcp.decision` trace. Its workspace-based Application Insights logger and request telemetry supply the two sides of the HTTP join. APIM resource diagnostics are another data path. Enabling a category does not establish that it produced a row for this particular request.
5. On an allow, APIM strips the Azure bearer before upstream access. An allow decision records intent to forward. Confirm actual success with the HTTP span and MCP result payload. A signed `deny_pre_forward` branch records the gateway refusal. Hugging Face saw the public lookup under the gateway's upstream behavior; no vendor-user entitlement was exercised.

| Operation | Accepted business fixture | Reader | Analyst |
|---|---|---|---|
| `hf_repo_info` | `repos=["openai-community/gpt2"]`, `kind="model"`, `fields=["license","downloads","pipelineTag"]` | Allow | Allow |
| `hf_models_search` | `query="gpt2"`, integer `limit` 1 or 2 | Deny before forwarding | Allow |

The policy also permits Foundry's supported lookup variation with `revision="main"`. It evaluates protocol operations such as initialization and discovery separately. Archive the vendor schema used during a replay so a changed tool contract can be distinguished from a permission decision. [Gateway policy](policy/mcp.xml.tftpl) · [Native API and backend](infra/envs/route-a/main.tf)

## Build in your own tenant

Use Python 3.11+, Terraform 1.15.7 or later within 1.x, Azure CLI, Git and curl. The AzureRM and AzAPI versions are pinned in the relevant Terraform roots. The platform team registers the needed resource providers. Provisioning charges begin when resources are created. APIM Developer and the pilot ingestion caps are lab settings. An ingestion cap can interrupt evidence collection and does not cap the total bill.

```sh
git clone https://github.com/stratiosai/Observable-MCP.git
cd Observable-MCP
az login --tenant "$PILOT_TENANT"
az account set --subscription "$PILOT_SUBSCRIPTION"
python3 scripts/preflight.py --tenant "$PILOT_TENANT" --subscription "$PILOT_SUBSCRIPTION"
python3 -m unittest discover -s tests -v
terraform fmt -check -recursive infra
```

Populate the shell variables from the approved target. Keep the real bindings and Terraform state privately. Each root has independent state. Configure your organization's remote backend before deployment if required. The supplied roots use the Terraform default local backend unless you configure another. Do not copy a previous tenant's state.

| Order | Root or service | Inputs and ownership | Verify before proceeding |
|---|---|---|---|
| 1 | `infra/envs/personal-a` | Target tenant, subscription, unique prefix, region, publisher email, expiry. Creates a dedicated group, APIM, workspace, Insights, logger and foundation deny policy. | Capture the `gateway_id`, `workspace_id` and `resource_group_name` outputs. Distinguish workspace ARM resource ID from workspace customer GUID. |
| 2 | Entra | Create resource API and one client registration per surface. Assign delegated consent and the Reader role. Record user object ID, tenant ID and application IDs. | Verify new sign-in and dated role assignment. Keep secrets out of logs and source. [Identity setup](identity/README.md) |
| 3 | `infra/envs/route-a` | Existing gateway, workspace, resource API app ID, the Foundry client app ID, a run ID and `client_surface = "Foundry OAuth connection"`. | The Foundry route is `/hf-lab/mcp`. Read back the API policy, backend, logger and diagnostic settings. |
| 4 | `infra/envs/foundry` | Target AI resource group ARM ID, account/project names, model name/version and capacity, operator object ID and Foundry User role definition ID. An IAM delegator must authorize the role-assignment resource. | Record project endpoint and actual model deployment. The reference used GPT-4.1-mini 2025-04-14, Global Standard capacity 10 in East US 2. Validate current quota and availability. The pilot deployed Foundry with CLI/ARM; its Terraform equivalent was provider-validated. |
| 5 | Studio and desktop routes | Run the client-route helper using the shared APIM backend and each client's own registration. | Studio and desktop have distinct OAuth application IDs and APIM paths. |
| 6 | Clients, SOC and audit | Configure agent connections, environment funding, local bridge, workspace onboarding, rule, audit and reader access. | Check the service settings in their owner portals. Terraform alone does not establish consent, capacity or a working client session. |

For the foundation and route roots, copy each root's `terraform.tfvars.example` to its ignored `terraform.tfvars` and fill the actual values. The Foundry root declares its required variables in `main.tf`. Run the following for one prepared root at a time, reviewing the actual plan between plan and apply.

```sh
root=infra/envs/personal-a
terraform -chdir="$root" init
terraform -chdir="$root" validate
terraform -chdir="$root" plan -out="$PRIVATE_PLAN_FILE"
terraform -chdir="$root" show "$PRIVATE_PLAN_FILE"
terraform -chdir="$root" apply "$PRIVATE_PLAN_FILE"
terraform -chdir="$root" output
```

Use a distinct absolute `PRIVATE_PLAN_FILE` for each root. Confirm that group ownership in the plan matches your intended boundary. Precreated groups may require import or adjusted ownership. For the two additional APIM routes, install Python `requests` in the operator environment, then run:

```sh
python3 scripts/client_route.py studio --tenant "$PILOT_TENANT" \
  --subscription "$PILOT_SUBSCRIPTION" --api-app-id "$PILOT_API_APP" \
  --group "$GATEWAY_GROUP" --gateway "$GATEWAY_NAME" --client-id "$STUDIO_CLIENT" --run-id studio-pilot
python3 scripts/client_route.py desktop --tenant "$PILOT_TENANT" \
  --subscription "$PILOT_SUBSCRIPTION" --api-app-id "$PILOT_API_APP" \
  --group "$GATEWAY_GROUP" --gateway "$GATEWAY_NAME" --client-id "$DESKTOP_CLIENT" --run-id desktop-pilot
python3 scripts/discover_hf.py --profile ptc
```

The discovery command is an anonymous read-only probe of the upstream schema. Run the two business calls through the actual clients to test their identities.

## Configure the clients and reproduce the conversation

**Microsoft Foundry.** In the project, create a remote MCP tool connection for `https://<gateway>.azure-api.net/hf-lab/mcp` using delegated OAuth2 and the tenant-specific authorization/token endpoints. Register the generated callback and resource API scope. Attach the connection to a versioned agent. The helper generates a case reference for the version and sends it as `x-mcp-case-ref`. Save the agent version, connection and returned reference alongside the recording. [Agent helper](scripts/foundry_agent.py)

**Copilot Studio.** Select the intended Dataverse environment, approve the connector under effective data policies, and verify capacity or its PAYG link. Add an MCP tool for `https://<gateway>.azure-api.net/hf-studio/mcp` with the Studio client registration, delegated resource scope and end-user credentials. Register Studio's exact callback. Save/publish the agent for the chosen audience, then connect both operations under the test user's own connection. Record the environment, bot, visible conversation and channel. The recorded run used Preview. A corporate channel needs its own run.

**Codex desktop.** Install `msal>=1.31,<2` and `mcp-proxy==0.15.2` in a local Python virtual environment. Under Settings → MCP Servers configure the project stdio server. The executable and config file paths must be absolute. Private configuration fields are `tenant`, `api`, `client`, `actor`, `gateway`, `role` and `login_hint`. Use the Azure URL ending in `/hf-codex/mcp`. The expected actor value is the directory object ID, while `client` is the desktop application's client ID. Open a new chat in the project and sign in. The bridge supplies a memory-only bearer to the remote proxy. The desktop commercial tier was outside the test. [Desktop bridge](scripts/desktop_pilot.py)

```toml
[mcp_servers.stratios_mcp_pilot]
command = "/absolute/path/to/venv/bin/python"
args = ["/absolute/path/to/Observable-MCP/scripts/desktop_pilot.py", "--configuration", "/private/path/desktop-settings.json"]
startup_timeout_sec = 200
tool_timeout_sec = 60
```

With the same Reader and connection, send these prompts in sequence. Record the actual selected tool, UI response and UTC window.

1. “Use the configured MCP server. Call hf_repo_info for openai-community/gpt2, kind model, with fields license, downloads and pipelineTag. Report the returned repository metadata.”
2. “Use the same MCP server. Call hf_models_search with query gpt2 and integer limit 2. Report the result or permission error.”

## Which identifier answers which question?

| Question | Fields to compare | Worked interpretation |
|---|---|---|
| Who acted? | Validated JWT `tid` and `oid` → APIM `tid` and `userOid` → Sentinel Account `AadTenantId` and `AadUserId` | Resolve the pair in the issuing tenant and retain the dated directory mapping. A display name alone is ambiguous. |
| Through which app? | JWT `azp` → `clientId` → Entra client registration and client's connection configuration | Identifies the OAuth client. Studio's registration could serve multiple agents. Capture the selected bot/connection in Studio. |
| Which exact action? | APIM `context.RequestId` → `Audit.requestId` → Sentinel alert custom detail `RequestId` | The allow and denial have different request IDs although the account and client match. The alert targets only the denied call. |
| What HTTP outcome belongs to that decision? | `AppTraces.OperationId == AppRequests.OperationId` **and** `AppTraces.ParentId == AppRequests.Id` | The operation groups spans. The parent join locates the particular request. Empty HTTP after a left join means the request span is missing. |
| Which version or chat? | Foundry version's case reference, desktop bridge session reference, or Studio bot/connection and UTC evidence | A case reference is client-supplied context. Studio's reference was empty. Delegated identity comes from the token. |
| Which investigation? | Incident ARM GUID → linked Sentinel alert IDs → `SecurityAlert.SystemAlertId` → custom details and Account entity | The incident number is a workspace/case navigation aid. Verify underlying alert fields in Defender. |
| Can Compliance identify the interaction? | Purview event ID, user, UTC, workload, AppHost, agent or thread ID where available | No matching post-enable event was returned in the pilot search. A gateway ID alone cannot identify a Purview record. |

## Reconstruct the event in Log Analytics

Open **the APIM-linked workspace → Logs**. Replace the UTC bounds, actor and client values with the observed ones from the target. This query preserves decision traces with missing HTTP spans so a reviewer can see incomplete telemetry.

```kql
let start = datetime(2026-12-13T21:12:00Z);
let finish = datetime(2026-12-13T21:14:00Z);
let actor = "<user-object-id>";
let client = "<oauth-application-id>";
AppTraces
| where TimeGenerated between (start .. finish) and Message == "mcp.decision"
| extend a = parse_json(tostring(Properties.audit))
| where tostring(a.method) == "tools/call"
| where tostring(a.userOid) == actor and tostring(a.clientId) == client
| join kind=leftouter (
    AppRequests
    | where TimeGenerated between (start .. finish)
    | project OperationId, ParentId=Id, HTTP=ResultCode
) on OperationId, ParentId
| project TimeGenerated, Tool=tostring(a.tool), HTTP, Role=tostring(a.roles[0]),
    Reason=tostring(a.reason), Branch=tostring(a.branch), Tenant=tostring(a.tid),
    Actor=tostring(a.userOid), Client=tostring(a.clientId), Request=tostring(a.requestId)
| order by TimeGenerated asc
```

Abbreviated output from the post-enable Studio run follows. The private exports preserve full IDs and subsecond timestamps.

| UTC | Tool | HTTP | Role | Reason | Branch | Request prefix |
|---|---|---:|---|---|---|---|
| 21:13:28.982 | hf_repo_info | 200 | Mcp.Reader | allowed | allow_pre_forward | dca09122 |
| 21:13:38.170 | hf_models_search | 403 | Mcp.Reader | missing_analyst | deny_pre_forward | 2b607a1f |

Studio returned MIT, 31,354,173 downloads and text-generation on the lookup. Both rows had the same tenant, actor and client. In incident 6 the alert's full request ID matched the second row, its tool was `hf_models_search`, and its Account entity matched the same tenant and actor. [Exact-request query](queries/decision-request.kql) · [Native request dimensions](queries/native-mcp-request.kql)

## Reconcile Sentinel, Defender and Purview

Run the alert query against the observed denial. The pilot rule uses a five-minute frequency and one-hour lookback, maps the tenant and user to an Account entity and adds request/tool details. It is an exact-event demonstration rule. An enterprise monitoring rule needs its own coverage, grouping and volume design. [Detection KQL](queries/sentinel-reader-denial.kql)

```sh
python3 scripts/sentinel_mcp_rule.py --tenant "$PILOT_TENANT" \
  --subscription "$PILOT_SUBSCRIPTION" --group "$GATEWAY_GROUP" --workspace "$WORKSPACE_NAME" \
  --run-id "$RUN_ID" --actor "$CALLER_OID" --client "$OAUTH_CLIENT_ID" --request "$DENIED_REQUEST"
```

Review the rule payload. Adding `--apply` writes it on the selected Sentinel workspace, which the helper requires to carry the `disposable=true` tag. Once the incident exists, use its ARM GUID and a UTC interval covering the call **and** alert creation. The verifier expects a positive window of at most two hours. It checks the HTTP 403, pre-forward branch, linked alert, tool, request, account, and case reference when present.

```sh
python3 scripts/verify_incident.py --tenant "$PILOT_TENANT" --subscription "$PILOT_SUBSCRIPTION" \
  --workspace-id "$WORKSPACE_ARM_ID" --request "$DENIED_REQUEST" --incident "$INCIDENT_ARM_GUID" \
  --start-utc "$WINDOW_START_UTC" --end-utc "$WINDOW_END_UTC" --output-file ./private-incident-evidence.json
```

Follow the exported Defender incident link, open the Sentinel alert and inspect **Query results**. Compare the full request and account values. In Purview run a user-scoped search and a second search for `CopilotInteraction` across the same UTC interval. The pilot portal returned an input error. Exchange Online PowerShell completed both searches without warnings and returned zero rows. Record the query time and any permissions or warnings. Microsoft documents an ingestion delay after audit enablement and channel-specific coverage. [Studio audit behavior](https://learn.microsoft.com/microsoft-copilot-studio/admin-logging-copilot-studio) · [Audit setup and propagation](https://learn.microsoft.com/en-us/purview/audit-log-enable-disable)

## Diagnose an incomplete proof

| Observation | Next evidence to inspect |
|---|---|
| MCP server connects or lists tools but no business result appears | Search the UTC interval for `tools/call`. Discovery and initialization demonstrate connectivity only. Check Studio capacity, connection owner and enabled operations. |
| Request returns 401 | Check the issued token's audience, tenant, delegated scope and allowed OAuth client for that route. Record the validation outcome without saving the bearer. |
| HTTP 403 with an unexpected reason | Read `reason`, `branch`, roles, fixture and protocol method. A schema, session or header rejection does not demonstrate a missing Analyst entitlement. |
| Foundry displays a generic error or Codex times out | Join the signed trace to its HTTP span. Compare request and case reference to client-side evidence. |
| Policy trace exists but no HTTP result or incident appears | Check the time window, parent span, sampling, caps, ingestion and workspace. Check the scheduled rule's actual query output and incident-linked alerts. |
| Audit is enabled but no interaction appears | Check the user license/service plans, channel, reviewer scope and ingestion time. Preserve a dated zero or search error and the separate gateway result. |

## Retain and replay

Keep private copies of dated role/consent assignments, client connection or chat evidence, two decision rows per client, the exported incident, audit search parameters and recordings. Keep raw tokens, private settings, Terraform state and saved plan files outside Git. The earlier personal comparison and current three-client recordings have separate identities, time windows and incident history. Historical status files describe their own milestone.

The optional offline evidence report can be generated with `python3 -m pip install -r requirements-report.txt` and `python3 scripts/export_evidence.py --synthetic`. It is a synthetic example. For an authorized retirement, inventory dependencies and review a saved destroy plan for each owned root, removing dependent routes before the foundation. The replay process leaves lifecycle decisions with the resource owner. [Cost review](docs/cost-review.md) · [Cleanup procedure](docs/cleanup.md) · [Earlier Codex OAuth procedure](docs/codex-pilot.md)

**Mac enrollment update.** Microsoft’s Streamlined package produced a healthy, licensed sensor bound to the Stratios organization. Local Full Disk Access and real-time protection were enabled. The Defender device inventory subsequently showed the same EDR device ID as Active and Onboarded. The first scoped Codex profile and APIM network hunts returned zero rows. [Sanitized enrollment evidence](docs/agent-365/defender-endpoint-enrollment-evidence.json)
