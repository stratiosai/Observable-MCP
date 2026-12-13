# Who used the agent's tool?
## One employee, two questions
An employee asks an agent for the license of a known public AI model. Moments later, the same employee asks it to search the model catalog. The first request is within the employee's Reader role. The second requires Analyst. If both actions appear in the same chat, how can a reviewer tell which permission the system actually enforced?

The test used the same two Hugging Face operations through three clients. Copilot Studio returned GPT-2 details and then a visible permission error. Foundry returned details and then a generic tool error. The Codex desktop app returned details and then timed out. Behind those different experiences, Azure recorded the same distinction each time: the Reader lookup succeeded and the search stopped at the gateway.

### The business decision
For a gateway-controlled tool, require a verified human identity, a named client and a policy decision for each action. Keep the chat or agent evidence with the gateway records. This lets a reviewer explain a failed action even when the app only reports a timeout.

### How to read the packet
The three scenario guides show what the employee saw and what the SOC could verify. The Stryker replay specification names the owners, licenses and admin-center settings for a new tenant. Each guide can be used offline. The source and deployment commands are in [stratiosai/Observable-MCP](https://github.com/stratiosai/Observable-MCP).

## How the request and evidence travel
![Verified request and evidence paths](../assets/three-client-mcp-verified.png)
Foundry and Studio use a delegated OAuth connection. Codex uses a local stdio bridge. Each reaches its own HTTPS route on Azure API Management (APIM), the AI gateway. Entra issues the user token. APIM checks the client, role, tool and arguments. An allowed request reaches the public Hugging Face MCP server after the Azure bearer is removed. A denied request stops at APIM. Front Door was outside the pilot design.

Application Insights carries the policy decision and HTTP request into Log Analytics. Sentinel can turn a matching denial into an incident visible in Microsoft Defender. Purview receives eligible Microsoft workload events through its own audit pipeline. It does not consume these APIM decision traces as Studio audit events.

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
