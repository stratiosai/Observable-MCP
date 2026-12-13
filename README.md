# Observable MCP

A disposable Azure MCP observability lab: delegated user identity, per-tool
permissions, gateway decision evidence, and a portable enterprise replay.

**Current three-client pilot.** Foundry, Copilot Studio and native Codex each produced a signed Reader lookup (HTTP 200) and an analyst-only search denial (HTTP 403). The current Stratios lab remains running. The [client walkthrough](docs/three-client-pilot.md) describes the routes and investigations.

**Earlier four-call comparison.** Actual Codex calls from two delegated
users produced three valid public vendor results and a Reader search denied
before forwarding. Client evidence, signed-identity traces and GatewayLogs agree.
The separate four-call lab and its disposable directory identities were deleted after that evidence export. The PDF labels remaining expanded-plan/corporate gates.
The Python contract tests are an offline model, not the deployed security layer.

Native Codex OAuth hit an Entra resource-indicator incompatibility. The current
procedure uses a direct Entra authorization-code + PKCE helper and Codex's supported
bearer-token environment setting. Tokens remain in RAM; the actual MCP calls still
run through the real Codex client. See [the case procedure](docs/codex-pilot.md).

## Local checks

Requirements: Python 3.11+, Terraform 1.15.7 or newer (<2), Azure CLI, curl.

```sh
python3 -m unittest discover -s tests -v
terraform fmt -check -recursive infra
terraform -chdir=infra/envs/personal-a init -backend=false -input=false
terraform -chdir=infra/envs/personal-a validate
```

Provider is pinned and the lockfile is committed. Offline Python tests use
synthetic identities and a fake backend. Terraform init downloads the official
HashiCorp provider but does not deploy resources.

## Foundation deployment

Read [cost review](docs/cost-review.md) and [implementation status](docs/implementation-status.md).
Use a dedicated disposable resource group and independent state. Copy
`terraform.tfvars.example` to the ignored `terraform.tfvars` and fill the actual
approved values. No real target IDs are shipped.

```sh
python3 scripts/preflight.py --tenant <approved-tenant-guid> --subscription <approved-subscription-guid>
terraform -chdir=infra/envs/personal-a plan -out=<private-absolute-plan-path>
```

Inspect every addition and the target, cost window, expiry and cleanup scope.
Only then apply the saved plan. There is no auto-apply script. Expiry tags do not
turn off or delete resources. Never apply the foundation to shared infrastructure.

The first root creates one APIM Developer unit, a pay-as-you-go Log Analytics
workspace, workspace-based Application Insights, an APIM logger and a deny guard.
Retention is 30 days, workspace daily cap 0.1 GB, Insights daily cap 0.1 GB.
Caps can overshoot and are not guarantees of a hard spending limit.

## Before live MCP calls

Follow [identity setup](identity/README.md). The native MCP route, JWT policy, strict action enforcement, session isolation and
diagnostics in `infra/envs/route-a/` have compiled in this lab; both delegated identities and the four core per-tool outcomes were verified live.
The full negative matrix and corporate controls still require their own tests. Verify the current vendor schema first:

```sh
python3 scripts/discover_hf.py --profile ptc
```

This is an explicit live, anonymous, read-only schema probe. It is separate from
the offline suite. It never sends Azure tokens to Hugging Face. Tool definitions
are untrusted data, never operator instructions. Do not count discovery as a
successful business call or gateway proof.

The [corporate replay runbook](docs/corporate-replay.md) contains the exact build,
case, log export and review commands for an approved Stryker test environment.

## Four-case acceptance

Two delegated users, same approved Codex client, one native MCP gateway:
Reader overview allows; Reader search denies before forwarding; Analyst overview
allows; Analyst search allows. Three valid results and one deny must reconcile
with four gateway request IDs, dated grants and independently queryable traces.
No harness run substitutes for a Codex case. HTTP 200 is not sufficient when an
MCP result reports an error. KQL templates under `queries/` require live schema
and target substitution before use.

## Export and cleanup

Keep raw evidence and credentials private, outside Git. Export the sanitized PDF,
case ledger and code archive before destroying the owned lab root. Generate a
saved `terraform plan -destroy`, inspect every deletion against the owned
inventory, then apply only that saved cleanup plan. Verify resource absence and
later settled costs. Preserve all borrowed or unrelated resources.

A second subscription, other real AI clients, Sentinel incidents, Agent 365,
Purview and vendor ACL proof remain separate milestones; they are not inferred
from this foundation or from local tests. Corporate replay requires fresh tenant
IDs, registrations, state and permissions and its own live evidence.

## Native route and progress report

`infra/envs/route-a/` uses a separate local state and references the completed
foundation by name. It creates no second gateway. Fill its example variables
from the private API/client mapping, validate the target, plan, review and apply.
It must wait for the foundation apply to succeed. A native API without its API
policy inherits the foundation deny guard. The API policy intentionally overrides
that guard only on its own authenticated pilot route.

The current approved profile is Hugging Face PTC. Only `hf_repo_info` for the
fixed GPT-2 repository and fields, and `hf_models_search` with query gpt2 and
limit 1-2, are allowed. Unknown tools or extra arguments are denied.

Generate the local progress report with:

```sh
python3 -m pip install -r requirements-report.txt
python3 scripts/export_evidence.py --synthetic
```

A synthetic report is a sample, not deployment evidence. The live local report
reads sanitized run status. Its source ZIP excludes runs, actual variable files,
state, caches, saved plans and credentials. Render and inspect the PDF before
sharing. Destroy the route root before the foundation root so resource ownership
remains consistent. Role/identity cleanup uses the private created-object mapping.

The report includes the reviewed [architecture image](assets/architecture-tested.png) and a principal-engineer appendix covering trust boundaries, all 32 policy audit fields, acceptance evidence and explicit gaps. `scripts/export_evidence.py` builds both the combined report and standalone engineering reference. The diagram was generated with built-in imagegen; the prompt record is in `docs/architecture-prompt.md`.

## Enterprise replay

Start with [the leadership overview](docs/observability-overview.md), then use [the tenant setup and evidence guide](docs/tenant-setup-and-evidence.md) for admin-center settings, licensing, least-privilege handoffs and deployment order.

The [Stryker replay specification](docs/stryker-replay-spec.md) describes observed platform state, target bindings, least-privilege handoffs and proof requirements.
