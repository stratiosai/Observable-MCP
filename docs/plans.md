# Observable MCP execution plan (sanitized code-facing edition)

Goal: independently reconstruct a permitted and a denied MCP action from the
person, client, gateway and vendor sides, then replay with fresh corporate bindings.
Use public fixtures, the lowest supporting Azure tiers, $0 new seats, continuous
evidence and owner-directed lifecycle management. Keep the current Stratios lab running with automatic cleanup disabled. Keep private state,
credentials, real identifiers and company data out of this repository.

The goal also includes a Stryker reproduction specification and companion PDF describing the observed Azure, Entra, Power Platform, clients and security state, team handoffs, least-privilege scopes and acceptance evidence. See [Stryker replay specification](stryker-replay-spec.md).

## Milestones

| ID | Work | Required exit evidence |
|---|---|---|
| M0 | Verify actual host, repo, account, tenant and subscription | Dated inventory; Portal/CLI match; effective access and restrictions |
| M1 | Select pilot boundary and cost window | Exact resources, region/SKU, prices, owner, expiry and cleanup scope |
| M2 | Build source and local checks | Pinned providers, formatted/validated roots, mock contract tests, no-forward and redaction checks |
| M3 | Register API/public client; assign two users | Distinct OIDs, fresh delegated tokens, correct grants and working PKCE callbacks |
| M4 | Deploy closed foundation and telemetry | Provisioning succeeded; safe route and actual queryable tagged trace |
| M5 | Enforce reviewed native MCP actions | Deployed policy digest; real authentication, argument, method and session checks |
| M6 | Four-call Codex proof | Four linked actual attempts; three valid results; one terminal pre-forward deny |
| M7 | Two subscriptions and five actual clients | 20 logical cases; 15 successful allows, five confirmed denied searches |
| M8 | Correlation and detection | Positive/negative controls, real scheduled rule, alert and incident with user mapping |
| M9 | Enterprise-specific claims | Separate live registry/block/bypass/vendor-ACL evidence per claimed capability |
| M10 | Export, review and cleanup | Verified PDF, sanitized replay, license/mapping tables, deletion read-back and cost follow-up |

M2 and progress packaging can continue while a dependent cloud or authentication
step waits. Never report an uninvoked call, local fixture, direct vendor check,
workload identity or KQL template as a live Codex, human-attribution or Sentinel pass.

## Approved public action shapes

The legacy vendor tools are no longer advertised. The owner approved the current
Hugging Face PTC equivalents after discovery of their actual schemas:

- `hf_repo_info`: exactly `repos: ["openai-community/gpt2"]`, `kind: "model"`,
  `fields: ["license", "downloads", "pipelineTag"]`; Reader and Analyst allowed.
- `hf_models_search`: exactly `query: "gpt2"`, integer `limit: 1` or `2`;
  Analyst allowed; Reader denied with `missing_analyst` before forwarding.
- Anything outside those shapes, unknown or conflicting roles, other tools,
  malformed envelopes, duplicate properties and cross-user sessions: deny.

## Four business cases

| Case | Identity | Action | Expected |
|---|---|---|---|
| C1 | Maya / Reader | GPT-2 overview | Allow and valid public result |
| C2 | Maya / Reader | GPT-2 search (2) | Deny before forwarding |
| C3 | Leo / Analyst | Same overview | Allow and same public fixture |
| C4 | Leo / Analyst | Same search | Allow and valid result |

Use actual Codex invocations, not a protocol harness as a substitute. Preserve
all retries and initialization separately. Review exact request IDs and dated
role assignments. A gateway allow is not proof of transport success, and HTTP 200
is not sufficient when the MCP result is an error. Confirm absence of forwarding
using the deployed terminal branch and a validated transport/dependency feed.

## Required negative checks

Wrong/expired/missing token; wrong issuer/audience/client/scope; unknown/conflicting
role; direct Reader search invocation; other repository or extra arguments;
unapproved method/tool; malformed or duplicate JSON; cross-user session;
fresh-token role revocation; vendor timeout/error; two testers sharing one OID;
chat success without gateway invocation; conflicting trace duplicates; drift;
private data in logs or exported artifacts. Keep negative attempts outside the
clean business-case window.

## Evidence and handoff

Maintain step IDs, UTC timestamps, exact replay commands, exit codes, configuration
read-back, failure/correction history, schema/policy/source digests and limitations.
Keep private case records outside Git. Produce a sanitized step-by-step PDF,
source ZIP, source manifest, checksums, license matrix and tenant mapping.
Extract into a new directory without original cloud credentials, initialize
backend-free, validate both roots, run mock tests and generate a clearly synthetic
sample PDF. Inspect the actual rendered PDF and archive before sharing.

New corporate deployment needs new directory/subscriptions, identities, callback
bindings, state, gateway/workspace IDs and independently approved data/routing.
Corporate acceptance remains pending until live corporate evidence exists. Do not
assume license parity or infer vendor per-user ACLs from anonymous public data.

## Cleanup

Export and retain evidence first. Generate an owned-scope saved destroy plan;
review and hash it; delete route resources before the foundation. Preserve all
borrowed services, unrelated project groups and the owner's recovery account.
Revoke disposable lab connections, assignments and consent, then remove owned
apps/test users. Verify absence with Azure inventory, inspect managed and
soft-deleted resources, and check settled costs later. Expiry tags and budgets
are notifications/metadata, never hard spending cutoffs or automatic deletion.
