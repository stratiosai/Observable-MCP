# Execution status - partial live deployment, no business proof yet

The owner changed the lab target to an existing personal Azure subscription.
Portal/CLI identity, Enabled subscription, Owner access and tenant administration
were verified. Only a new disposable lab resource group has been used.

Deployed: one APIM Developer unit, workspace-based Application Insights, a
pay-as-you-go Log Analytics workspace, APIM logger, terminal global deny guard,
native remote MCP API, protected-resource metadata API, JWT/action/session policy,
API diagnostics and GatewayLogs export. Both Terraform roots returned zero drift.
Native policy was first accepted through ARM, then reconciled into its own
Terraform state; a subsequent Terraform update/read-back verified repeatability.

Actual deployment corrections are preserved privately: global policies cannot
use base elements; this live preview requires an endpoints object keyed by
message rather than the array in the documentation; rawxml C# quote and line
ending serialization must match the service. Code reflects the working shapes.

Live N01 check: missing credential returned HTTP 401 with the expected OAuth
metadata challenge and a gateway-generated request ID. Metadata resolves to the
correct resource. This proves that authentication failure path, not per-user
roles, successful forwarding or the four Codex business cases. AppTraces and AppRequests have been independently queried; the error trace
request ID matches the live HTTP response. Gateway resource logs are now independently observed and 12 Reader startup decisions join by gateway request ID. Allowed/denied business-call reconciliation remains pending. Native initialize rows show HTTP 200 with no backend response fields; this does not prove vendor forwarding.

Two distinct disposable member users have direct Reader/Analyst assignments;
read-back confirms zero assigned licenses. Principal-specific delegated consent
is restricted to the pilot API/client. The Reader delegated sign-in succeeded. Gateway traces independently show the expected Reader OID/role on allowed initialize requests. Analyst sign-in is pending. Both first Reader case attempts stopped before a business tool call: initialized notifications were denied as missing_session. Direct vendor initialization returns a session header; new gateway diagnostics record header presence and requested protocol, never the session identifier. Session transport interoperability is under investigation. No C1/C2 pass is claimed. Native Codex OAuth
token exchange hit an Entra resource-indicator incompatibility; the direct PKCE
helper uses the same public client and RAM-only bearer environment transport for
actual Codex calls. Native OAuth interoperability stays explicitly blocked. Private credentials/mappings remain outside Git.

The owner approved the current public Hugging Face PTC equivalents hf_repo_info
and hf_models_search for GPT-2 and a search limit of two. Both direct vendor
smoke checks passed, independently of Azure. Those are not C1/C4 passes.

Local checks: 18 contract, structural, target and cleanup-guard tests; both roots
validate; a clean-directory backend-free replay passed. Structural/model tests
are not native policy runtime tests. The case runner replaces the MCP map only
for its invocation, avoiding a legacy transport setting without editing global
configuration, and records actual calls for subsequent gateway reconciliation.

M0/M1 complete for this personal phase; M2 source built and native compilation
verified; M3 assignments/callback and Reader gateway identity verified; Analyst session pending;
M4 resources and authentication-error trace/request feeds verified; M5 runtime user and
session checks pending; M6 C1-C4 pending; M7-M9 pending; M10 progress report and
replay exist. P1-P4 have not passed. Cleanup remains pending after evidence export.

Azure auto-created a lab notification group beside Insights. An optional Failure
Anomalies alert-rule deployment failed because AlertsManagement was unregistered;
that unused feature was not enabled. Include owned auto-created dependencies in
cleanup and preserve unrelated subscription resources and the owner account.
