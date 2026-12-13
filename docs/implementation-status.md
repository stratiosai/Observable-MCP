# Execution status - partial, no live gateway

Verified: local Mac access, Azure Portal Archytum identity, standard browser CLI
login, organization/domain lookup, subscribed-SKU lookup, and zero accessible
subscriptions returned by ARM. Existing cached non-Archytum subscriptions were
not used. The CLI device-code path failed with error 530035; standard interactive
browser login succeeded. No tenant security policy was changed.

Read-only vendor discovery: Hugging Face protocol 2025-06-18, server 0.5.7;
anonymous default and openai profiles both advertised hf_whoami,
hub_repo_details and hf_fs. hub_repo_search was absent in both snapshots.
The details schema uses repo_ids, repo_type and operations. Search is not silently
substituted. A session ID must accompany subsequent requests; it is held only in
memory by scripts/discover_hf.py. The initial Python urllib attempt failed local
CA validation; curl succeeded with certificate checking enabled.

Implemented locally: Terraform closed foundation (one Developer APIM, workspace,
workspace-based Insights, logger, service-level deny guard); backend-free init
and validate; synthetic strict request/role contract with no-forward tests;
target preflight; KQL templates extracted from the plan; evidence export.

Missing: deployable native MCP API and final enforcement policy, validated
session ownership, live diagnostics/read-back, Entra registrations/two users,
Codex OAuth integration, business calls, telemetry reconciliation, Sentinel
incident, other client integrations, cross-subscription deployment and vendor ACL
proof. The foundation root intentionally creates no vendor forwarding route.

M0 partial (subscription IAM/resources cannot be inspected); M1 waiting on user
subscription enrollment and target cost window; M2 partial (foundation validated,
final native policy not implemented); M3-M6 pending dependencies; M7-M9 pending;
M10 partial evidence packaging only. P1-P4 have not passed.

Browser takeover remains with the user for GoDaddy sign-in and Azure subscription
billing agreement. Do not inspect that browser until the user returns control.

After the user finishes: refresh Archytum login, list subscriptions, verify target
and permissions/providers/policies. Resolve the search schema before billing
starts where possible. Review the actual foundation+route plan, then deploy the
lowest supported tier, test, export evidence and delete owned services.
