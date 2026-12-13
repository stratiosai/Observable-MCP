"""Prepare a Sentinel scheduled rule for one observed pilot MCP denial."""

import argparse
import json
import re
import subprocess
from pathlib import Path
from uuid import NAMESPACE_URL, UUID, uuid5


def azure_json(*args):
    return json.loads(subprocess.check_output(["az", *args, "--output", "json"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("tenant", "subscription", "actor", "client", "request"):
        parser.add_argument("--" + option, required=True, type=UUID)
    for option in ("group", "workspace", "run-id"):
        parser.add_argument("--" + option, required=True)
    parser.add_argument("--apply", action="store_true",
                        help="Enable the rule on the verified disposable workspace.")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", args.run_id):
        parser.error("Use a simple pilot run ID.")

    template = Path(__file__).resolve().parents[1] / "queries/sentinel-reader-denial.kql"
    query = template.read_text()
    for marker, value in {
        "<pilot-run-id>": args.run_id,
        "<entra-user-object-id>": args.actor,
        "<oauth-client-application-id>": args.client,
        "<apim-request-id>": args.request,
    }.items():
        query = query.replace(marker, str(value))

    body = {
        "kind": "Scheduled",
        "properties": {
            "displayName": f"Pilot | Reader model search denied | {str(args.request)[:8]}",
            "description": "One observed Reader denial on the isolated MCP pilot.",
            "severity": "Low",
            "enabled": True,
            "query": query,
            "queryFrequency": "PT5M",
            "queryPeriod": "PT1H",
            "triggerOperator": "GreaterThan",
            "triggerThreshold": 0,
            "suppressionDuration": "PT1H",
            "suppressionEnabled": True,
            "incidentConfiguration": {"createIncident": True},
            "customDetails": {key: key for key in ("RequestId", "CaseRef", "ToolName")},
            "entityMappings": [{
                "entityType": "Account",
                "fieldMappings": [
                    {"identifier": key, "columnName": key} for key in ("AadTenantId", "AadUserId")
                ],
            }],
        },
    }
    if not args.apply:
        print(json.dumps(body, indent=2))
        return

    account = azure_json("account", "show", "--subscription", str(args.subscription))
    if account["tenantId"] != str(args.tenant):
        raise SystemExit("The selected subscription belongs to a different tenant.")
    workspace = azure_json(
        "monitor", "log-analytics", "workspace", "show", "--subscription",
        str(args.subscription), "-g", args.group, "-n", args.workspace,
    )
    if (workspace.get("tags") or {}).get("disposable") != "true":
        raise SystemExit("The selected workspace is missing the disposable=true tag.")
    base = f"https://management.azure.com{workspace['id']}/providers/Microsoft.SecurityInsights"
    rule_id = uuid5(NAMESPACE_URL, f"{workspace['id'].casefold()}|mcp-reader-denial|{args.request}")
    result = azure_json(
        "rest", "--method", "put", "--url", f"{base}/alertRules/{rule_id}?api-version=2024-03-01",
        "--body", json.dumps(body),
    )
    print(json.dumps({"id": result["id"], "request": str(args.request)}, indent=2))


if __name__ == "__main__":
    main()
