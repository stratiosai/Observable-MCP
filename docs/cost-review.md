# Cost review - provisional until subscription and live plan exist

User direction (13 December 2026): lowest tiers capable of proving the point;
export evidence and delete lab services after completion. New seat budget: $0.

Azure Retail Prices API, East US, USD, checked 13 December 2026:

- APIM Developer Unit: $0.0658 per hour, one unit. About $0.3948/6h,
  $1.5792/24h, $48.034/730h. Charges continue while idle until deletion.
- Log Analytics Analytics Logs ingestion: $2.30/GB before applicable included
  quantities, credits or contract rates. Use 0.1 GB/day workspace cap and tiny
  public fixtures. Caps are not guaranteed spending cutoffs and can overshoot.
- Application Insights is workspace-based; do not double-count its data as an
  independent second ingestion meter. Verify applicable workspace billing.
- 30-day workspace retention. No commitment tier, VM, paid model, public IP,
  private endpoint, NAT gateway, new seat, Sentinel onboarding or extra gateway
  in the foundation. Azure-created managed dependencies must be inventoried.
- Proposed first run: one gateway for at most 24 hours including provisioning,
  plus a small telemetry allowance. Final live price, availability, exact plan
  and deletion deadline must be recorded before apply. The owner subsequently selected an existing personal subscription. A six-addition
  foundation plan is being applied. Treat created services as potentially billable
  immediately; final charges are not yet known.

Developer supports the documented remote MCP capability; Consumption is not in
Microsoft's applicable-tier list. This is an evaluation tier without an SLA.
Do not upgrade automatically if capacity or regional availability fails.

Deletion is authorized for this lab after evidence export. Use only its owned
Terraform state and reviewed saved destroy plan. Never destroy borrowed resources.
Expiry tags document intent; they do not schedule or execute deletion. Do not leave
a gateway running because a goal is waiting for another platform or subscription.

Private price responses: runs/20261213-archytum/evidence/apim-prices.json and
log-prices.json. Retail list estimates exclude taxes and may differ by agreement.
