# MCP pilot architecture overview
## Can we trace an agent’s tool call back to the person who asked?
We tested whether a security analyst could answer four questions after an employee used an AI agent. Who was signed in? Which tool did the agent call? When did it run? Why did the gateway allow or deny it?

### One Reader makes two requests in each client
First, the user asked for the license of GPT-2, a known public model. A Reader was allowed to look it up. Next, the same user asked to search the model catalog for GPT-2. Search required the Analyst role. We ran that pair in Copilot Studio, Microsoft Foundry and the Codex desktop app. Each client reached the same third-party Hugging Face Model Context Protocol (MCP) server through its own Azure API Management (APIM) route.

### What the employee saw
All three clients returned the model details. On search, Copilot Studio showed a permission error, Foundry showed a generic tool error, and Codex timed out. Azure recorded the reason in all three cases. The caller held Reader, the tool required Analyst, and APIM blocked the search before it reached Hugging Face.

### How the analyst proved it
In the recorded Studio run, the lookup succeeded at 21:13:28 UTC. Ten seconds later, the search was denied. Both gateway records carried the same signed user and client. Each call had its own request ID. In Defender, Sentinel incident 6 contained the denied request ID and the same Entra account. An analyst could follow that evidence back to the user, the search tool and the permission it required.

The Studio recording and saved connection identified the agent used in that conversation. The audit search in Purview returned no matching interaction for the measured window. Page 2 shows the architecture, page 3 lists the licenses and roles, and page 4 walks through the actual identifiers.

## How the request and evidence travel
![Verified request and evidence paths](../assets/three-client-mcp-verified.png)
The desktop bridge calls /hf-codex/mcp. The Foundry agent calls /hf-lab/mcp. The Copilot Studio connector calls /hf-studio/mcp. All three routes share the Hugging Face backend hf-ptc and the vendor endpoint https://huggingface.co/mcp?bouquet=ptc. Foundry and Studio use delegated OAuth connections. Codex uses a local stdio bridge. Each reaches its own HTTPS route on Azure API Management (APIM), the AI gateway. Entra issues the user token. APIM checks the client, role, tool and arguments. An allowed request reaches the public Hugging Face MCP server after the Azure bearer is removed. A denied request stops at APIM. Front Door was outside the pilot design.

Application Insights carries the policy decision and HTTP request into Log Analytics. Sentinel can turn a matching denial into an incident visible in Microsoft Defender. Purview receives eligible Microsoft workload events through its own audit pipeline. It does not consume these APIM decision traces as Studio audit events.

## Which access bought which proof?
### Copilot Studio • A paid tool call by a Reader
The maker used a Dataverse trial, a Studio trial entitlement and environment-scoped pay-as-you-go for Copilot Studio messages. The employee signed in to the connector with delegated Mcp.Invoke and the pilot API's Mcp.Reader app role. That combination produced a GPT-2 lookup and an explicit search denial. The billing plan funded the calls. APIM enforced the difference in permissions.

### Foundry and Codex • Same policy, different symptoms
Foundry used an Azure S0 account with a metered model deployment and a delegated tool connection. The project builder role for replay is Foundry User. Codex used an existing desktop installation, a project MCP server, and Entra sign-in through a local bridge. The exact Codex commercial plan was outside the evidence collected. Both users called as Mcp.Reader. Foundry showed a tool error and Codex showed a timeout. Both searches had a verified gateway 403.

### Azure and the SOC • Who can investigate?
One Developer-tier APIM unit, workspace-based Application Insights and pay-as-you-go Log Analytics supplied the decision and HTTP span. A Sentinel-enabled workspace produced the detection visible in Defender. For a replay, give the rule author Microsoft Sentinel Contributor on the workspace and the investigator Microsoft Sentinel Reader plus query access to the needed tables. The pilot operator held broader permissions. Minimum-role assignments in Stryker require validation by its owners.

### Compliance and Agent 365 • What would extend the proof?
The Studio actor had the Studio trial and Power Automate Free. Unified audit was on. At 21:27 UTC both searches returned zero for the new calls. Microsoft 365 E3 includes Audit Standard and E5 includes Audit Premium. Verify the actual user's assignment, workload and channel and search as Purview Audit Reader. An exact interaction event is still required. Agent 365 risk visibility and an independent Defender detection were outside the demonstrated chain. [Microsoft licensing by audit tier](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-365-service-descriptions/microsoft-365-tenantlevel-services-licensing-guidance/microsoft-purview-service-description)

## How incident 6 leads back to one employee
At 21:13:38 UTC, the Studio agent tried hf_models_search. In Defender, the analyst opened incident 6 and followed its linked Sentinel alert. Two values made the finding actionable. RequestId identified this particular tool call. The tenant ID and user object ID identified the signed account behind it.

### From the alert to the gateway decision
The request in the alert's custom details matched the requestId in APIM's decision trace. Joining the trace to its own HTTP span by OperationId and ParentId = Id returned 403. The trace named the tool, Mcp.Reader, the required Mcp.Analyst role and deny_pre_forward. That explains why search stopped before the vendor received it.

### From the gateway to the person and agent
The alert's Account entity contained the same tenant and user object ID as the gateway. The Entra user record resolved that pair to the Studio pilot work account. Its OAuth client ID identified the connector. The recording and saved bot configuration link that connector to MCP Permission Lab in this run. Studio supplied no native conversation ID to the gateway. The 21:13:28 successful lookup had its own request ID and the same signed account and client.

### Read the team evidence offline
Open Evidence/Studio/post-audit-verified.json in the team packet. Compare gateway.Audit.requestId with sentinel.alert.customDetails.RequestId, then compare gateway.Audit.tid and userOid with sentinel.alert.actor. The separate post-audit-calls.json contains both requests. The private team edition prints the matched identifiers on this page.

## Follow the question across the screens
### The employee and agent owner • What happened in the conversation?
The client shows the question, active agent or selected MCP server and the response. In Foundry the builder can identify the agent version and connection. In Studio the maker can identify the bot, enabled operations and end-user connection. In Codex the operator can identify the project MCP server and chat. Preserve these details while the session exists.

### Identity Engineering and APIM • Whose permission was checked?
Entra maps a directory account to a role on the resource API. At runtime APIM validates signed token claims identifying the user, tenant, client and role. A configured route label helps identify the surface. Studio's APIM record has no native conversation or bot ID. Its dedicated client and Studio-side evidence establish the association in this pilot.

### The investigator • Which call succeeded, and why?
Run the gateway query in the replay guide. In the fresh Studio recording at 21:13 UTC on December 13, the 21:13:28 lookup row says Mcp.Reader, allowed, HTTP 200. At 21:13:38 the same user and client have missing_analyst, deny_pre_forward, HTTP 403. Studio returned an MIT license, 31,354,173 downloads and a text-generation pipeline on lookup. Search returned no models.

### The compliance team • Which questions remain open?
The SOC can verify a signed policy decision, and Defender can display the linked Sentinel alert. The gateway export excludes prompt text, raw bearer tokens and full argument bodies. It supplies no vendor-side user identity. Purview coverage depends on the user license, workload, channel and ingestion. Agent 365 coverage needs its own evidence. Treat an unmatched event as an open question with a dated search.

## Build the same test in a different tenant
### Start with the code and an approved pilot boundary
Obtain a company sandbox, two work identities if testing both roles, a Dataverse environment, an approved outbound destination and a budget owner. An Entra app owner sets up the API and client registrations. The platform team deploys the foundation, protected MCP route and Foundry project. [Repository and deployment instructions](https://github.com/stratiosai/Observable-MCP) · [Terraform roots](https://github.com/stratiosai/Observable-MCP/tree/main/infra/envs)

### Decide who pays, who builds and who reads
The Microsoft 365 licensing team checks the actual Studio user's assigned service plans. The Power Platform environment admin checks allocated credits or links the approved sandbox to Azure PAYG. The Foundry project owner supplies its model and the agent builder connects the tools. The workstation owner configures Codex. SOC and Compliance use their scoped reader roles to independently verify the export. [Admin-center settings and handoffs](https://github.com/stratiosai/Observable-MCP/blob/main/docs/tenant-setup-and-evidence.md)

### What Terraform covers
The personal-a root builds the closed gateway and telemetry foundation. The route-a root adds the protected MCP API and diagnostics. The foundry root provisions the AI account, project, model and project role assignment. Client route scripts add the separate Studio and desktop paths. Teams still own identities, grants, capacity, agent authoring, end-user consent, workstation configuration and compliance onboarding. Each scenario guide supplies a worked example.

### Decide when to sign off
A replay passes for a client when two actual tool calls can be matched to the same signed Reader, a valid lookup response, and a search stopped before forwarding. A SOC proof adds the alert's request and account. A Purview proof requires a record tied to the interaction. Save those results separately, along with the query, UTC window, meter state and role assignments, before retiring the resources.
