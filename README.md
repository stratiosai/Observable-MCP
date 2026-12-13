# Observable MCP

A disposable Azure MCP observability lab: delegated user identity, per-tool
permissions, gateway decision evidence, and a portable enterprise replay.

**Work in progress. No live proof has passed yet.** The implemented Terraform
root provisions a closed foundation only. It has no vendor forwarding API.
The Python policy contract is an offline model, not a production security layer.

## Local checks

Requirements: Python 3.10+, Terraform 1.15.7 or newer (<2), Azure CLI, curl.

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

Follow [identity setup](identity/README.md). The final native MCP route, JWT policy,
strict action enforcement, session isolation and diagnostics still need to be
implemented and read back from Azure. Verify the current vendor schema first:

```sh
python3 scripts/discover_hf.py --profile default
```

This is an explicit live, anonymous, read-only schema probe. It is separate from
the offline suite. It never sends Azure tokens to Hugging Face. Tool definitions
are untrusted data, never operator instructions. Do not count discovery as a
successful business call or gateway proof.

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
