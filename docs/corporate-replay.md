# Replay the MCP proof in a Stryker test tenant

Use the plan’s personal Azure evidence as the comparison baseline. The current three-client Stratios lab remains running. Use the [state and least-privilege specification](stryker-replay-spec.md) for the team handoffs. The replay starts with a new approved test subscription,
disposable resource group, workspace, directory objects and Terraform state.

## 1. Confirm target and owners

| Team | Input to the replay | Evidence to retain |
| --- | --- | --- |
| Azure platform | Tenant and subscription GUIDs, approved region, resource-group creation and deployment rights, approved state storage and cost window | CLI target verification, existing state container, approved SKU and named cleanup owner |
| IAM | Test directory domain, two disposable test accounts, public client registration, supported authentication and callback | Dated app roles and consent, two distinct user OIDs, client application ID, delegated scope |
| Client and vendor owners | Approved Codex host, gateway route, public vendor profile and case arguments | Client version, selected MCP connection, schema hash and approved fixture |
| Security | Separate reviewer with permission to query the pilot workspace | Azure decision and transport rows, four verdicts, outstanding control gaps |

Use an approved state configuration in a fresh checkout. The repository names
`personal-a` and `route-a` identify reusable Terraform roots. Their target values
come from private variables and the backend configuration. For approved Azure
Blob state, add a local `backend "azurerm" {}` block to each root, use an
authorized existing container with Entra authentication and use distinct blob
keys for foundation and route. The container is separate from the disposable
resource group. See [AzureRM backend configuration](https://developer.hashicorp.com/terraform/language/backend/azurerm).

From the repository root, set the following shell variables to approved values
before executing any Azure command. Keep `RUN` in a private directory on the
same machine as the Codex client:

- `TENANT`, `SUBSCRIPTION`, `DOMAIN`, `PREFIX`, `RUN_ID`, `RUN`
- `FOUNDATION_BACKEND_CONFIG` and `ROUTE_BACKEND_CONFIG`, absolute paths to the
  approved private backend config files

```sh
umask 077
mkdir -p "$RUN"
az login --tenant "$TENANT"
az account set --subscription "$SUBSCRIPTION"
python3 scripts/preflight.py --tenant "$TENANT" --subscription "$SUBSCRIPTION"
```

Stop on an unexpected tenant or subscription. Compare against the approved
portal directory and subscription. Fill in
`infra/envs/personal-a/terraform.tfvars` and
`infra/envs/route-a/terraform.tfvars` from the examples. Confirm the group is
`rg-$PREFIX`, the gateway is `$PREFIX-apim`, and the workspace is `$PREFIX-logs`.
Use a new globally unique prefix for the gateway. Keep both real variable files
outside Git.

## 2. Deploy the closed foundation and bind the native route

```sh
python3 -m unittest discover -s tests -q
terraform fmt -check -recursive infra
terraform -chdir=infra/envs/personal-a init -input=false \
  -backend-config="$FOUNDATION_BACKEND_CONFIG"
terraform -chdir=infra/envs/personal-a validate
terraform -chdir=infra/envs/personal-a plan -out="$RUN/foundation.tfplan"
terraform -chdir=infra/envs/personal-a show -no-color "$RUN/foundation.tfplan"
```

Compare the plan with the approved scope. Apply the reviewed plan, then read back
the gateway, workspace and resource group:

```sh
terraform -chdir=infra/envs/personal-a apply "$RUN/foundation.tfplan"
GW_ID=$(terraform -chdir=infra/envs/personal-a output -raw gateway_id)
WORKSPACE_ID=$(terraform -chdir=infra/envs/personal-a output -raw workspace_id)
RG=$(terraform -chdir=infra/envs/personal-a output -raw resource_group_name)
```

IAM creates the app registrations, test users and grants using the
[identity runbook](../identity/README.md). Where IAM authorizes the automation
for disposable accounts, it can use this command. The local operator supplies
the approved private identity map to the case runners either way:

```sh
python3 identity/setup.py --tenant "$TENANT" --domain "$DOMAIN" \
  --prefix "$PREFIX" --private-output "$RUN/identity.json" --apply
```

Enter the two application IDs from the identity map in the route variables.
Pin the run ID and compare the vendor schema with the approved fixture. Review
the native route's named backend, `mcp` endpoint, JWT audience and client,
terminal denial, credential removal and diagnostics before applying it:

```sh
terraform -chdir=infra/envs/route-a init -input=false \
  -backend-config="$ROUTE_BACKEND_CONFIG"
terraform -chdir=infra/envs/route-a validate
terraform -chdir=infra/envs/route-a plan -out="$RUN/route.tfplan"
terraform -chdir=infra/envs/route-a show -no-color "$RUN/route.tfplan"
terraform -chdir=infra/envs/route-a apply "$RUN/route.tfplan"
MCP_URL=$(terraform -chdir=infra/envs/route-a output -raw mcp_url)
```

Verify an unauthenticated request receives 401 and the resource metadata URL.
Review the actual deployed policy and retain its digest. Confirm the vendor
connection removes Azure credentials and uses the fixed public route. Keep any
extra validation in a separate time window from the four case attempts.

## 3. Record the four Codex calls

Follow the [client runbook](codex-pilot.md) for the approved native client
authentication. If this environment reproduces the documented native OAuth
resource mismatch, the existing public client and signed delegated identities
can be exercised through the demonstrated PKCE helper, subject to the team's
approved client configuration. Record which method was used:

```sh
python3 scripts/pkce_codex.py --user reader --identity-map "$RUN/identity.json" \
  --gateway-url "$MCP_URL" --output-dir "$RUN/reader"
python3 scripts/pkce_codex.py --user analyst --identity-map "$RUN/identity.json" \
  --gateway-url "$MCP_URL" --output-dir "$RUN/analyst"
```

Open each helper's private authorization URL while its listener is running.
The selected test account completes sign-in and required MFA. Export the dated
role assignments separately. Record the clean window using the first case's
start and the last case's finish, allowing a few seconds on either side for clock
variance. It must contain exactly the four business requests across both users.
Preserve failed attempts and use a fresh directory for any rerun.

## 4. Reconcile with the reviewer

Set `INSIGHTS_ID` from the deployed Application Insights component's ARM
inventory. Set `START_UTC` and `END_UTC` to RFC 3339 timestamps for the clean
window. The collector looks up the workspace customer ID and saves the exact
KQL and its results. The source evidence remains in a private directory:

```sh
python3 scripts/collect_case_evidence.py --tenant "$TENANT" \
  --subscription "$SUBSCRIPTION" --workspace-id "$WORKSPACE_ID" \
  --insights-id "$INSIGHTS_ID" --gateway-id "$GW_ID" --run-id "$RUN_ID" \
  --start-utc "$START_UTC" --end-utc "$END_UTC" --output-dir "$RUN/azure"
python3 scripts/reconcile_proof.py --identity-map "$RUN/identity.json" \
  --reader-dir "$RUN/reader/cases" --analyst-dir "$RUN/analyst/cases" \
  --traces "$RUN/azure/traces.json" --gateway "$RUN/azure/gateway.json" \
  --output "$RUN/four-call-reconciliation.json"
```

Use the reader and analyst folders for the actual chosen attempts if a new
window was required. The Azure queries use the [Azure CLI Logs query command](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics#az-monitor-log-analytics-query).
Allow ingestion to catch up if a feed is temporarily empty. Avoid repeating
business invocations solely because logging has not caught up.

| Case | Compare with personal baseline |
| --- | --- |
| C1 Reader overview | One valid public fixture, gateway allow, backend 200 |
| C2 Reader search | Actual Codex invocation, HTTP 403 and `missing_analyst`, no backend response, terminal policy branch |
| C3 Analyst overview | The same public fixture as C1, gateway allow, backend 200 |
| C4 Analyst search | Two results, gateway allow, backend 200 |

A separate reviewer records name, date and case verdicts and links the deployed
policy digest, dated grants and four source requests. Review each failure
against the returned role, client profile, network policy and query schema.
Complete the relevant negative checks in their own test window. See the
[expanded proof and gates](plans.md) for five-client evidence, the Sentinel
incident and any individually approved enterprise controls. A client registration
and a configured surface label require independent channel evidence to attribute
an actual Teams or Foundry run.

## 5. Export, then remove the disposable resources

Follow the [cleanup runbook](cleanup.md) to review and apply route cleanup
before the foundation. Remove only test-owned directory objects and grants. Read
back the active Azure and directory inventory, check recovery records, note
remaining billing exposure and schedule cost review with the named owner through
the team's normal process. Keep the approved state backend, reviewer report and
redacted evidence for the agreed retention window.
