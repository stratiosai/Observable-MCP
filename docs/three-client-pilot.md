# Foundry, Copilot Studio and Codex desktop pilot

Use an isolated Azure subscription or dedicated pilot groups. The gateway accepts two fixed Hugging Face operations. A Reader can retrieve the public GPT-2 overview. An Analyst can also run the fixed GPT-2 search. Enable delegated user authentication independently in each client.

## Deploy

1. Complete the foundation and gateway deployment in the root README. The Foundry pilot used APIM Developer (one unit), workspace-based Application Insights, Log Analytics and workspace-scoped Sentinel. Dedicated gateway resource logs and Application Insights are separate data paths.
2. Deploy the Foundry project with the inputs in `infra/envs/foundry`. Supply the project operator object ID, Foundry User role definition ID, model name, model version and an available region. The personal test used GPT-4.1-mini version 2025-04-14 on Global Standard. The observed resources were created with Azure CLI and ARM. The Terraform equivalent was syntax and provider validated.
3. Give the resource API a v2 access-token audience, delegated `Mcp.Invoke` scope, and user app roles. Assign the intended caller exactly one business role. Create separate single-tenant client registrations. Grant each pilot user delegated consent only to their own pilot client and resource. Foundry and Studio use confidential Web clients with a Microsoft-generated callback. Desktop uses a public client with loopback redirect `http://localhost`.
4. For Foundry, configure `infra/envs/route-a` with the Foundry client ID and `client_surface = "Foundry OAuth connection"`. Create a RemoteTool OAuth2 connection to the APIM MCP URL, configure the tenant v2 authorization and token endpoints, the API scope and offline_access, and register Microsoft's generated callback on the client. Create a tracked agent version with `python3 scripts/foundry_agent.py --help`. This generates a new case reference for each version.
5. Add the Studio and desktop routes with the dedicated registration IDs. The helper uses the existing named HF backend. It starts a newly created route with a subscription-key requirement, installs the JWT and role policy, then enables delegated access without a subscription key.

```sh
python3 scripts/client_route.py studio --tenant "$PILOT_TENANT" \
  --subscription "$PILOT_SUBSCRIPTION" --api-app-id "$PILOT_API_APP" \
  --client-id "$STUDIO_CLIENT" --group "$GATEWAY_GROUP" \
  --gateway "$GATEWAY_NAME" --run-id studio-pilot

python3 scripts/client_route.py desktop --tenant "$PILOT_TENANT" \
  --subscription "$PILOT_SUBSCRIPTION" --api-app-id "$PILOT_API_APP" \
  --client-id "$DESKTOP_CLIENT" --group "$GATEWAY_GROUP" \
  --gateway "$GATEWAY_NAME" --run-id desktop-pilot
```

6. In Studio select a Dataverse-backed trial environment. Assign maker and bot-author privileges to the test maker inside that environment. Save the agent and record its Dataverse bot ID and creator. Add a Model Context Protocol tool with manual OAuth, a server URL ending in /hf-studio/mcp, the Studio client ID, its short-lived credential, tenant-specific authorization and token endpoints, and the API scope. Use the redirect URI returned by Studio. Verify the connection owner in the test conversation.
7. For desktop, install `msal>=1.31,<2` and `mcp-proxy==0.15.2` in a local Python virtual environment. The desktop bridge receives stdio from Codex and authenticates with interactive Entra PKCE. It passes a memory-only bearer to the protocol proxy for the /hf-codex/mcp route. Prepare a private JSON file with `tenant`, `api`, `client`, `actor` (GUIDs), `gateway`, `role`, and `login_hint`. Configure the project-scoped Codex MCP server to launch the virtual environment's Python with `scripts/desktop_pilot.py --configuration <absolute-file>`. Set the startup timeout to 200 seconds to allow human sign-in. Load the configuration in a new native session. Configuration and discovery are separate from an actual tool invocation.

## Collect evidence

Start each walkthrough with the user’s two prompts, the client-specific Azure diagram, and an inventory of the exact subscription, tenant, resource groups, gateway, Application Insights component, Log Analytics workspace and client environment. Show the selected client agent or MCP server. Use the Entra user profile and application-role assignment to distinguish the actor, the OAuth client and the agent or chat being attributed.

For each observed call, place runnable KQL next to actual query output or a keyed result page. Walk through the fields that connect the Entra account, role, agent or chat context, tool, permission decision, UTC time and APIM request ID. Show the deployed Sentinel detection query, its returned row, and the emitted alert's account and custom details. Open the same event in Defender and document the independent Purview check. For an unsigned control or unavailable event, show the actual result and the missing link. Pair each executed client walkthrough with its genuine OBS recording.

Ask each client to use hf_repo_info for the license, downloads and pipeline tag on openai-community/gpt2. Then ask it to use hf_models_search for gpt2, limit two. Record the native client, UTC, signed user and OAuth client, tool, required role, decision, HTTP response and case reference. Run `queries/decision-request.kql` for each request ID. The operation ID alone may cover more than one HTTP request. Check the parent span.

The personal Foundry and native Codex desktop runs each produced an HTTP 200 overview and a pre-forward HTTP 403 search denial under the same Reader identity. Codex displayed a timeout for the denied call. Sentinel created an incident for each denial, and both matching records were visible in the Defender portal. Studio completed signed MCP initialization and tool discovery using its delegated Reader connection. APIM recorded HTTP 200 for tools/list. Studio displayed both GPT-2 tools. After environment-scoped pay-as-you-go was enabled and both operations were connected, the Studio Reader retrieved the repository overview (HTTP 200) and received HTTP 403 on model search. The alert for the denied request was visible in Sentinel and Defender. The privileged billing roles were removed after linking.

Open the Sentinel incident's Defender link, select its Sentinel-sourced alert, and inspect the query record for the same request ID. The continuous Foundry recording was matched to the same UTC timestamp, Entra user, case reference and tool in both portals. Defender-native detections and Purview Audit are separate checks. Verify licensing, onboarding and roles in the target tenant and record an exact matching event or the observed portal limitation.

For a controlled Sentinel replay, run `queries/sentinel-reader-denial.kql` with the one request ID. Use a scheduled analytics rule on the same workspace, with a five-minute frequency and a one-hour lookback. Create an incident on any result. Map `AadTenantId` and `AadUserId` to the Account entity and expose the request ID, case reference and tool as alert custom details. Confirm the emitted incident links to the alert, the alert contains the exact request ID, and its account entity matches Entra. Record the gateway request time separately from alert creation time.

Prepare the exact-match rule from the gateway JSON using this command. Append `--apply` to create it on the selected Sentinel-enabled workspace tagged `disposable=true`.

```sh
python3 scripts/sentinel_mcp_rule.py --tenant "$PILOT_TENANT" \
  --subscription "$PILOT_SUBSCRIPTION" --group "$GATEWAY_GROUP" \
  --workspace "$WORKSPACE_NAME" --run-id "$RUN_ID" \
  --actor "$CALLER_OID" --client "$OAUTH_CLIENT_ID" --request "$APIM_REQUEST_ID"
```

Use the incident's ARM object GUID and a UTC window that covers the tool attempt and alert creation to export correlated evidence. The verifier matches the original APIM request span and the alert's actual incident association, request, tool and Entra account. When the client supplies a case reference it must also match. Studio can omit it on both sides. Open the returned Defender link to verify visibility in the product.

```sh
python3 scripts/verify_incident.py --tenant "$PILOT_TENANT" \
  --subscription "$PILOT_SUBSCRIPTION" --workspace-id "$WORKSPACE_ARM_ID" \
  --request "$APIM_REQUEST_ID" --incident "$INCIDENT_ARM_GUID" \
  --start-utc "$WINDOW_START_UTC" --end-utc "$WINDOW_END_UTC" \
  --output-file ./private-incident-evidence.json
```

Run `queries/native-mcp-request.kql` for the same Application Insights span to read MCP dimensions generated by APIM. The live gateway emitted `api.type=pass-through-mcp`. The resource diagnostic categories `GatewayLogs` and `GatewayMCPLogs` populate separate tables. Check the latter for newly ingested rows when testing a fresh call. [APIM MCP telemetry](https://learn.microsoft.com/en-us/azure/api-management/monitor-mcp-servers) · [Native MCP resource log schema](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/apimanagementgatewaymcplog)

[Studio audit requirements](https://learn.microsoft.com/en-us/microsoft-copilot-studio/admin-logging-copilot-studio) · [Agent security licensing](https://learn.microsoft.com/en-us/defender-xdr/security-for-ai/transition-agent-security-to-agent-365) · [Foundry MCP authentication](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/mcp-authentication) · [Power Platform trial environments](https://learn.microsoft.com/en-us/power-platform/admin/trial-environments)

The revised walkthroughs use built-in ImageGen diagrams for the [shared Azure trust boundaries, enforcement and evidence flow](../assets/three-client-mcp-verified.png), [Foundry OAuth path](../assets/foundry-mcp-evidence-flow.png), [Codex desktop bridge](../assets/codex-mcp-architecture.png), and [Studio permission proof](../assets/studio-mcp-permission-proof.png). The prompts use separate request and evidence paths, identify the Azure gateway as the permission decision point, and show the signed Studio lookup and denied model search. Microsoft service symbols are based on the [official Azure architecture icon set](https://learn.microsoft.com/en-us/azure/architecture/icons/).
