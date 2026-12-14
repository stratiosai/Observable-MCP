# Who can prove an MCP tool call?

![Eight-service Microsoft observability matrix with the replay results and open proof for each service](capability-matrix-replay.png)

Hugging Face hosts the third-party MCP server. Copilot Studio, Microsoft Foundry and the native Codex desktop app use separate HTTPS routes published by Azure API Management (APIM). APIM validates the delegated identity and enforces tool permissions before forwarding any approved request. The original pilot verified one Reader lookup and one Analyst-only search from each client. A new recorded Studio run reproduced both outcomes.

| Microsoft service | Current status | Evidence available | Next proof |
|---|---|---|---|
| Microsoft Entra ID | Verified delegated identity | Studio's two replay calls have the same signed-in user object ID, OAuth client ID, `Mcp.Invoke` scope and `Mcp.Reader` role. | Run an agent acting with its own identity and compare the resulting claims. |
| Azure API Management | Verified business decisions | `hf_repo_info` returned 200. `hf_models_search` returned 403 with `missing_analyst` and `deny_pre_forward`. An earlier malformed lookup returned the same 403 with `invalid_arguments`. | Validate policy and visibility for paths outside the observed gateway routes. |
| Application Insights and Log Analytics | Verified request join | Azure joined `mcp.decision` to its HTTP span by operation and parent IDs. The Studio replay request prefixes are `6878045b` and `78e86bb0`. | Find and validate a shared invocation identifier across the agent, gateway, audit and security surfaces. |
| Microsoft Sentinel and Defender portal | Verified in original pilot | A Sentinel rule generated a denial alert and account entity. The same gateway request ID was visible in Defender. | Demonstrate an independent Defender-native detection against its own signaling and rule prerequisites. |
| Microsoft Purview Audit | Auditing enabled, zero matching rows | `AIInvokeAgent`, `AIExecuteTool` and `AIInferenceCall` returned zero rows in the searched windows for Foundry and the replayed Studio Preview prompts. | Test a supported published channel and obtain an audit event for the same action. |
| Microsoft Agent 365 observability | Aggregate activity verified | Foundry agent `a365-permission-proof`, version 1.0, had an Entra agent ID, one active user and three sessions. Its Active users table displayed “No data yet.” | Match a specific agent, user and tool invocation to the APIM decision. |
| Microsoft Defender for Endpoint | Sensor installed, telemetry pending | The Mac reported sensor build `101.26102.0009`, active antivirus operation, `licensed=false` and Full Disk Access disabled. | Verify onboarding and hunt for native Codex, its configured local MCP bridge, and a bridge connection to APIM. |
| Microsoft Agent 365 Tooling Gateway | Registration awaiting publication | Admin center showed the Hugging Face registration and both declared tools in Pending review. Entra showed the proxy grant. | Obtain registry publication, select the registered tool in Studio and verify a governed invocation and its event. |

The new Studio video is from the direct APIM route. Microsoft lists Copilot Studio as supported in the BYO Tooling Gateway preview, with native Codex desktop and Foundry outside this path. For endpoint evidence, distinguish the local stdio bridge configured in Codex from the remote APIM endpoint the bridge contacts. See the [sanitized Studio replay rows](studio-replay-evidence.json), [replay query](../../queries/replay-decisions.kql) and [Defender endpoint inventory query](../../queries/endpoint-codex-profile.kql).

[Microsoft BYO client and governance support](https://learn.microsoft.com/en-us/microsoft-agent-365/admin/manage-byo-mcp-server) · [Microsoft Defender endpoint requirements](https://learn.microsoft.com/en-us/defender-endpoint/discover-local-ai-agents)
