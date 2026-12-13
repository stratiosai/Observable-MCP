"""Export bounded Azure telemetry for the four-call reviewer.

Reads the exact approved workspace and resource IDs via the existing Azure CLI
session. The output is private and uses the input shape of reconcile_proof.py.
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import subprocess

from preflight import guid, validate_target


def utc(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None:
        raise ValueError("Use explicit UTC timestamps, such as 2026-12-13T15:46:15Z")
    return result.astimezone(timezone.utc)


def resource_id(value, subscription, provider, resource_type):
    pattern = (
        rf"/subscriptions/{re.escape(subscription)}/resourceGroups/[A-Za-z0-9_.()-]+"
        rf"/providers/{re.escape(provider)}/{resource_type}/[A-Za-z0-9_.()-]+"
    )
    if not re.fullmatch(pattern, value, re.IGNORECASE):
        raise ValueError(f"Expected an exact {provider}/{resource_type} ARM ID in the selected subscription")
    return value


def queries(start, end, insights, gateway, tenant, run_id):
    period = f"TimeGenerated between(datetime({start.isoformat()})..datetime({end.isoformat()}))"
    return {
        "traces": f"""AppTraces
| where {period}
| where _ResourceId =~ "{insights}"
| where Message in ("mcp.decision", "mcp.transport", "mcp.error")
| extend a = parse_json(tostring(Properties["audit"]))
| where tostring(a.schema) == "mcp.lab.v1" and tostring(a.runId) == "{run_id}"
| where tostring(a.gatewayResourceId) =~ "{gateway}"
| where tostring(a.tid) =~ "{tenant}"
| project TimeGenerated, Message, a
| order by TimeGenerated asc""",
        "gateway": f"""ApiManagementGatewayLogs
| where {period}
| where _ResourceId =~ "{gateway}" and ApiId == "hf-lab"
| project TimeGenerated, CorrelationId, ApiId, Method, ResponseCode, BackendResponseCode,
    BackendTime, TotalTime, LastErrorReason
| order by TimeGenerated asc""",
    }


def azure(*arguments):
    result = subprocess.run(
        ["az", *arguments, "--output", "json"], check=True, capture_output=True, text=True
    )
    return json.loads(result.stdout)


def private_write(path, content):
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as output:
        output.write(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in (
        "tenant", "subscription", "workspace-id", "insights-id", "gateway-id",
        "run-id", "start-utc", "end-utc", "output-dir",
    ):
        parser.add_argument("--" + option, required=True)
    args = parser.parse_args()

    try:
        tenant, subscription = guid(args.tenant), guid(args.subscription)
        workspace = resource_id(args.workspace_id, subscription, "Microsoft.OperationalInsights", "workspaces")
        insights = resource_id(args.insights_id, subscription, "Microsoft.Insights", "components")
        gateway = resource_id(args.gateway_id, subscription, "Microsoft.ApiManagement", "service")
        start, end = utc(args.start_utc), utc(args.end_utc)
        if not timedelta(0) < end - start <= timedelta(hours=2):
            raise ValueError("Choose a positive window of at most two hours around the clean test run")
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", args.run_id):
            raise ValueError("The run ID must contain only letters, numbers, periods, underscores or hyphens")
        validate_target(azure("account", "show", "--subscription", subscription), tenant, subscription)
        workspace_info = azure("monitor", "log-analytics", "workspace", "show", "--ids", workspace)
        if workspace_info["id"].lower() != workspace.lower():
            raise ValueError("Workspace read-back did not match the approved ARM ID")
        customer_id = guid(workspace_info["customerId"])
        kql = queries(start, end, insights, gateway, tenant, args.run_id)
        rows = {}
        for name, query in kql.items():
            data = azure(
                "monitor", "log-analytics", "query", "--subscription", subscription,
                "--workspace", customer_id, "--analytics-query", query,
            )
            if not isinstance(data, list) or not data:
                raise ValueError(f"No {name} rows. Confirm the time window and allow time for ingestion")
            rows[name] = data

        output_dir = Path(args.output_dir)
        output_dir.mkdir(mode=0o700, parents=False, exist_ok=False)
        for name, query in kql.items():
            private_write(output_dir / f"{name}.kql", query + "\n")
            private_write(output_dir / f"{name}.json", json.dumps(rows[name], indent=2) + "\n")
        private_write(output_dir / "collection.json", json.dumps({
            "collected_utc": datetime.now(timezone.utc).isoformat(),
            "start_utc": start.isoformat(),
            "end_utc": end.isoformat(),
            "workspace_id": workspace,
            "run_id": args.run_id,
            "rows": {name: len(records) for name, records in rows.items()},
        }, indent=2) + "\n")
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as error:
        if isinstance(error, subprocess.CalledProcessError):
            raise SystemExit("Azure CLI read failed. Check the selected tenant and Log Analytics access.") from None
        raise SystemExit(f"Collection failed: {error}") from None
    print("Azure rows exported to a new private directory. Run the proof reconciler against the client attempts.")


if __name__ == "__main__":
    main()
