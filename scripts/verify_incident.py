"""Correlate one APIM tool denial to the linked Sentinel alert."""

import argparse
from datetime import timedelta
import json
from pathlib import Path
import subprocess

from collect_case_evidence import azure, private_write, resource_id, utc
from preflight import guid, validate_target


def verify(args):
    tenant, subscription, request = map(guid, (args.tenant, args.subscription, args.request))
    incident_id = guid(args.incident)
    workspace_id = resource_id(args.workspace_id, subscription, "Microsoft.OperationalInsights", "workspaces")
    start, end = utc(args.start_utc), utc(args.end_utc)
    if not timedelta(0) < end - start <= timedelta(hours=2):
        raise ValueError("Choose a positive evidence window of at most two hours.")
    validate_target(azure("account", "show", "--subscription", subscription), tenant, subscription)
    workspace = azure("monitor", "log-analytics", "workspace", "show", "--ids", workspace_id)
    if workspace["id"].casefold() != workspace_id.casefold():
        raise ValueError("The workspace read-back did not match the requested resource.")
    customer_id = guid(workspace["customerId"])

    def query(kql):
        return azure("monitor", "log-analytics", "query", "--subscription", subscription,
                     "--workspace", customer_id, "--analytics-query", kql)

    kql = (Path(__file__).resolve().parents[1] / "queries/decision-request.kql").read_text()
    kql = kql.replace('dynamic(["<denied-request-id>", "<allowed-request-id>"])',
                      f'dynamic(["{request}"])')
    kql = kql.replace("let since = ago(6h);", f"let since = datetime({start.isoformat()});")
    kql = kql.replace("TimeGenerated > since", f"TimeGenerated between (since .. datetime({end.isoformat()}))")
    calls = query(kql)
    if len(calls) != 1 or str(calls[0]["HTTP"]) != "403":
        raise ValueError("Expected one tool decision joined to its own HTTP 403 request span.")
    call = calls[0]
    call.pop("TableName", None)
    audit = json.loads(call["Audit"])
    call["Audit"] = audit
    if (audit["requestId"] != request or audit["tid"] != tenant or audit["decision"] != "deny"
            or audit["branch"] != "deny_pre_forward"):
        raise ValueError("The signed-tenant decision did not match the requested pre-forward denial.")

    base = f"https://management.azure.com{workspace_id}/providers/Microsoft.SecurityInsights/incidents/{incident_id}"
    api = "?api-version=2024-03-01"
    incident = azure("rest", "--method", "get", "--url", base + api)["properties"]
    links = azure("rest", "--method", "post", "--url", base + "/alerts" + api)["value"]
    if not links:
        raise ValueError("The selected incident has no linked alerts.")
    ids = json.dumps([guid(alert["name"]) for alert in links])
    alerts = query(f"""SecurityAlert
| where TimeGenerated between (datetime({start.isoformat()}) .. datetime({end.isoformat()}))
| where SystemAlertId in (dynamic({ids}))
| project SystemAlertId, TimeGenerated, AlertName, ProductName, ExtendedProperties, Entities""")
    matches = []
    for alert in alerts:
        details = json.loads(json.loads(alert["ExtendedProperties"]).get("Custom Details", "{}"))
        # Sentinel omits empty custom details. Studio can send a signed call
        # without a case reference, while the other clients may supply one.
        gateway_case = audit.get("clientCaseRef") or ""
        alert_cases = [value for value in details.get("CaseRef", []) if value]
        case_matches = gateway_case in alert_cases if gateway_case else not alert_cases
        if (request in details.get("RequestId", [])
                and case_matches
                and audit["tool"] in details.get("ToolName", [])):
            accounts = json.loads(alert["Entities"])
            if any(e.get("AadTenantId") == tenant and e.get("AadUserId") == audit["userOid"] for e in accounts):
                matches.append({
                    "id": alert["SystemAlertId"], "createdUtc": alert["TimeGenerated"],
                    "name": alert["AlertName"], "product": alert["ProductName"],
                    "customDetails": details,
                    "actor": {"tenantId": tenant, "objectId": audit["userOid"]},
                })
    if len(matches) != 1:
        raise ValueError("Expected one incident-linked alert with the exact request, case, tool and account.")
    return {
        "gateway": call,
        "sentinel": {
            "id": incident_id,
            "number": incident["incidentNumber"],
            "portalUrl": incident["incidentUrl"],
            "alert": matches[0],
        },
        "defenderIncidentLink": incident.get("additionalData", {}).get("providerIncidentUrl"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("tenant", "subscription", "workspace-id", "request", "incident", "start-utc", "end-utc"):
        parser.add_argument("--" + option, required=True)
    parser.add_argument("--output-file", required=True, type=Path,
                        help="New private file for the correlated evidence.")
    args = parser.parse_args()
    try:
        evidence = verify(args)
        private_write(args.output_file, json.dumps(evidence, indent=2) + "\n")
    except subprocess.CalledProcessError:
        raise SystemExit("Azure read failed. Verify the subscription, workspace and read permissions.") from None
    except (KeyError, OSError, ValueError) as error:
        raise SystemExit(f"Verification failed: {error}") from None
    print(f"Verified gateway and Sentinel evidence written to {args.output_file}.")


if __name__ == "__main__":
    main()
