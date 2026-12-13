# Historical four-call proof

This report covers the earlier two-account lab. The subsequent three-client Stratios lab remains running. See the [three-client proof](three-client-pilot.md) and [Stryker deployment specification](stryker-replay-spec.md).

The personal Azure lab completed the four actual Codex business calls with two
separate delegated Entra users. The accepted window contains exactly three
allows and one denial under one policy digest. One operator used two test identities; this is account/role attribution, not proof of two physical people. Reader overview and Analyst
overview returned the same public GPT-2 fixture. Analyst search returned two
models. Reader search returned HTTP 403 with missing_analyst before forwarding.

Client JSONL, signed-identity decision traces, transport traces and resource
GatewayLogs join by gateway-generated request ID and an operator case reference.
All three allows have backend HTTP 200 plus valid MCP client results. The denial
has no backend response and follows the deployed terminal return branch. The
case reference is correlation metadata, not an attested agent identity. Vendor
calls are anonymous public-data calls; vendor-side per-user ACL attribution is
not proven. Private identity mappings and telemetry remain outside Git.

Actual compatibility corrections are in source. The live native MCP API requires
an APIM backend resource referenced by backendId and endpoints keyed mcp. The
documented serviceUrl/transportType shape produced an empty API-backed server.
The initially misconfigured frontend advertised no session ID; corrected passthrough business calls all carried sessions. every request
still validates JWT and any supplied session must match its recorded owner.
Protocol _meta is ignored for authorization and stripped before forwarding.
JSON comment checks exclude quoted strings, so metadata URLs work. Optional GET
stream listening and DELETE return 405. Business arguments remain exact and
only the two approved public GPT-2 tools can execute.

Native Codex OAuth token exchange encountered an Entra resource-indicator
mismatch. The demonstrated workaround uses delegated Entra authorization code
with PKCE, the same public client/scope, expected OID/role checks and RAM-only
bearer environment transport to actual Codex CLI calls. Native Codex OAuth
interoperability is not claimed. Existing Reader browser approval was reused;
Analyst completed the required Authenticator registration. No tenant protection
was disabled. Both RAM-only helper processes exited after the proof.

The API requires direct app-role assignment. Two principal-specific consent
grants and one app-wide Mcp.Invoke grant were observed at cleanup review; all
three belong solely to the disposable lab client/resource and were revoked during cleanup. No test user received Azure management RBAC or a paid license.

The foundation used one APIM Developer unit and tiny pay-as-you-go logs with
0.1 GB daily caps. No new seats, model deployment, Sentinel, network appliance,
or paid client was purchased. Retail estimates are documented separately;
settled Azure charges may arrive after resource deletion.

18 local structural/contract checks pass; live acceptance here is supported by
the independently joined four-call evidence, not those offline tests.
M7-M9, the full negative/revocation matrix, five-client/two-subscription proof,
Sentinel incidents and corporate replay remain unexecuted. Full P1-P4 acceptance
is not claimed. The PDF provides fresh-binding corporate build instructions.

Cleanup read-back confirmed: the lab resource group is absent, no active lab resources remain, both Terraform states have zero managed resources and the six lab directory objects are absent. APIM has no lab recovery record. A soft-deleted workspace recovery record and normal Entra recovery records remain; no active lab was retained. Historical charges can post later; the same-day cost API had no rows.
