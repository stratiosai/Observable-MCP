# Architecture image generation record

Generated with the built-in imagegen tool. Selected version corrects network and telemetry trust boundaries. Technical field definitions in the engineering appendix are authoritative; this image depicts the tested design before deletion.

## Initial specification

```text
Use case: infographic-diagram.
Create a precise enterprise engineering architecture diagram for a PDF read by principal networking, software architecture, and security engineers. Wide landscape, 16:9, very high resolution, white background, restrained navy/teal/amber/gray palette, crisp typography, thin orthogonal arrows, generous spacing. No marketing illustrations. Use concise large labels and correct arrow directions. Exact title: "Observable MCP — Tested Path, Evidence, and Limits". Subtitle: "Personal Azure lab • observed 13 Dec 2026 • design-time view before teardown". Do not imply the infrastructure remains deployed.

Main central path, left to right, separated by clear trust-boundary boxes:
1. "Operator workstation" containing "Codex CLI", "Reader test identity", "Analyst test identity", and "PKCE helper — token in RAM only".
2. Above the path a separate "Microsoft Entra ID" box. Show a two-way blue sign-in/token exchange arrow from PKCE helper to Entra labeled "Authorization code + PKCE". Show a small amber callout "Native Codex OAuth: resource mismatch; helper workaround tested".
3. "Azure API Management — Developer" containing stacked ordered controls: "Validate JWT: tenant, audience, client, scope"; "Enforce exactly one app role"; "Validate JSON and fixed tool arguments"; "Bind supplied session to caller"; "ALLOW → forward / DENY → terminal 403". Arrow from Codex to APIM labeled "HTTPS + Bearer JWT + case reference".
4. Right box "Public Hugging Face MCP — PTC" containing two labels "hf_repo_info" and "hf_models_search". APIM-to-vendor arrow labeled "HTTPS • fixed public GPT-2 fixtures". Put a clear small security label on this outbound arrow "Azure token and case reference stripped". Reverse arrow labeled "MCP result". Do not show an Entra token sent to Hugging Face. Vendor is anonymous public access; no vendor user identity propagation.

Evidence plane below, within the Azure boundary:
"Workspace-based Application Insights" → "Log Analytics".
Three concise record labels: "AppTraces: decision / transport audit"; "AppRequests: request telemetry"; "GatewayLogs: status / backend status".
Dashed teal arrows from APIM to telemetry. Next an "Offline reconciliation" box receiving arrows from "Codex JSONL" and "Exported Azure rows". Label join "gateway requestId + case reference". Note "Case reference is operator correlation, NOT attested agent identity".

Bottom three panels, legible:
Panel "TESTED — four actual Codex calls" with exact lines:
"C1 Reader overview: valid result"
"C2 Reader search: 403 before forwarding"
"C3 Analyst overview: same public fixture"
"C4 Analyst search: 2 results"
"One operator • two test accounts • one subscription"
Panel "AUDIT METADATA" with these grouped lines:
"Who: tid, userOid, clientId, roles, scope"
"Where: gatewaySub, gatewayResourceId, serverKey"
"Link: runId, requestId, clientCaseRef"
"Decision: action, method, tool, reason, branch"
"Version/result: policyVersion, stage, transportStatus"
"No tokens, raw prompts, session IDs or body capture"
Panel "NOT PROVEN / FUTURE" in amber:
"Full negative + role-revocation matrix"
"Five clients across two subscriptions"
"Sentinel rule, alert and incident"
"Corporate tenant and vendor per-user ACLs"
"Caller account ≠ independent human/agent attestation"

Legend: solid teal = live tested path; dashed teal = telemetry; dashed gray = future scope. If future systems are shown, keep them as one dashed gray side box "Corporate replay: Teams / Foundry / other clients" with no solid tested arrows. Keep text exact and readable. No private emails, tenant GUIDs, passwords, or fabricated claims. Ensure no arrow suggests the vendor received Azure credentials.
```

## Trust-boundary review

```text
Edit this engineering architecture diagram. Preserve its title, typography, palette, exact tested outcomes and metadata labels, but CORRECT the trust boundaries and telemetry topology with a clean complete redraw if necessary.
CRITICAL REQUIRED CORRECTIONS:
1. The Azure trust boundary MUST contain ONLY Azure API Management, its internal session-owner cache, workspace Application Insights and Log Analytics. Hugging Face is an EXTERNAL public vendor and MUST be OUTSIDE the Azure boundary, at the far right. Workstation, Codex JSONL, exported evidence files and offline reconciliation MUST all be OUTSIDE the Azure boundary, in a clearly labeled "Local evidence review" zone below the Azure zone.
2. Telemetry has TWO distinct paths. APIM custom decision/transport traces and request telemetry go via workspace-based Application Insights into Log Analytics (AppTraces and AppRequests). APIM resource diagnostic setting sends GatewayLogs DIRECTLY into Log Analytics, as table ApiManagementGatewayLogs. DO NOT put GatewayLogs in the Application Insights box. All telemetry arrows are dashed teal.
3. Connect exported rows FROM Log Analytics down and OUT of Azure to local evidence review. Local Codex JSONL and exported Azure rows both go into offline reconciliation. Its join is "gateway requestId + case reference". That reference is operator correlation, NOT attested agent identity.
4. Add a small APIM internal-cache sublabel "Session owner: tid | oid • 600 s". No extra purchased service.
5. Keep Entra ID in its own identity-provider boundary, outside the lab resource-group boundary. Draw TWO-WAY code+PKCE exchange with the workstation helper. Do NOT draw the OAuth incompatibility callout as a network arrow; it is just an amber note. Keep native OAuth gap clearly labeled.
6. Only the outbound APIM-to-Hugging Face HTTPS arrow crosses the Azure-to-vendor boundary; label "Fixed GPT-2 tools • Azure token and case reference stripped". The MCP result returns to APIM, then to Codex (can label the same two-way path). Vendor label "Anonymous public access; no vendor user attribution".
7. Keep three bottom panels exact and legible: tested C1 Reader overview valid, C2 Reader search 403 before forwarding, C3 Analyst overview same fixture, C4 Analyst search 2 results; audit metadata groups; future/unproven full negatives, five clients/two subscriptions, Sentinel, corporate and vendor ACLs. Keep statement "One operator • two test accounts • one subscription".
8. Add a concise note "surface=Codex is configured metadata, not client attestation". No private IDs. No new claims.
Make the image wide and large, highly legible for print. Generous spacing, no overlapping boundaries, no icons implying hidden resources or private networking. Public HTTPS, no VNet/private endpoint was tested. Include "Public HTTPS; no private network path tested" near the network path. This is a historical tested-state diagram, not a claim the lab remains deployed.
```

## Final edit prompt

Redraw as a SIMPLER, technically exact architecture. The current diagram's tool arrows incorrectly touch Application Insights. Fix this with a strict three-row grid, large whitespace, fewer labels. Engineering correctness has priority over preserving the old layout. White background, navy and teal, landscape 16:9, crisp professional print typography.

TITLE "Observable MCP — End-to-End Tested Path"
SUBTITLE "Historical personal Azure lab • 13 Dec 2026 • one operator, two test accounts"

MANDATORY GRID:
TOP ROW: Microsoft Entra ID above the workstation at far left. Show a two-way blue arrow ONLY between Entra and the workstation's PKCE helper. Amber callout beside it with NO arrow: "Native Codex OAuth resource mismatch; PKCE helper workaround tested".
MIDDLE ROW, all boxes on EXACTLY THE SAME horizontal centerline: workstation far LEFT; APIM CENTER; Hugging Face far RIGHT. There MUST be an unobstructed direct horizontal pair of arrows BETWEEN APIM's RIGHT EDGE and Hugging Face's LEFT EDGE. No telemetry box may touch, interrupt, or lie along these arrows.
LEFT box "Operator workstation": "Codex CLI", "Reader / Analyst test identities", "PKCE helper: token in RAM". Two-way teal horizontal arrow between this box and APIM labeled "HTTPS + Bearer JWT + case reference".
CENTER box "Azure API Management — Developer": "JWT: tenant, audience, client, scope"; "Exactly one app role"; "Fixed tool arguments"; "Session owner: tid | oid, 600 s"; "ALLOW forward / DENY terminal 403".
RIGHT box outside Azure "Public Hugging Face MCP — PTC": "hf_repo_info"; "hf_models_search"; "Anonymous public access". Upper direct APIM-to-HF arrow "HTTPS: fixed GPT-2 tools". Under that arrow a short note "Azure token and case reference stripped". Lower direct HF-to-APIM arrow "MCP result".
An Azure trust-boundary rectangle surrounds ONLY center APIM box and the telemetry row underneath it. It must NEVER enclose Hugging Face, Entra or the workstation.

TELEMETRY ROW: BELOW APIM, entirely below the network request arrows. Two boxes within Azure: "Workspace Application Insights" on center-left with "AppTraces / AppRequests"; "Log Analytics" on center-right with "AppTraces / AppRequests / ApiManagementGatewayLogs".
Three distinct dashed teal arrows: APIM DOWN to Application Insights; Application Insights RIGHT to Log Analytics; APIM DOWN then RIGHT along a separate unobstructed lane DIRECTLY to Log Analytics labeled "Resource diagnostic setting: GatewayLogs". The direct APIM-to-Log Analytics path must not pass through the Application Insights box.
Outside Azure at bottom LEFT, a box "Local evidence reconciliation" with "Codex JSONL + exported Azure rows" and "Join: gateway requestId + case reference". Dashed arrow from Log Analytics exits the Azure boundary to that local box labeled "Export".
Outside Azure at bottom RIGHT, dashed gray box "UNTESTED extensions" with "Corporate tenant; five clients / two subscriptions; Sentinel; vendor user ACLs". No solid arrows to this future box.

BOTTOM FOOTER has three short exact lines spanning page:
"TESTED: 3 valid vendor results + Reader search denied before forwarding"
"LIMITS: public HTTPS only; full negative/revocation matrix not completed"
"ATTRIBUTION: account and role verified; case reference and surface=Codex are not human/agent attestation"
Small final line: "Audit field dictionary and acceptance evidence: companion engineering PDF"

Do not include the old dense three-column bottom panels. Do not put any arrow from Application Insights to Hugging Face. Do not put any result arrow from Hugging Face to a telemetry box. No private emails or IDs. No paid extra resources. No private network icons. Exact clear boundaries and arrows.
