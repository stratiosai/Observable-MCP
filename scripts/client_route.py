"""Install a dedicated Studio, desktop or Agent 365 route on an existing pilot APIM gateway.

The original hf-lab backend, logger and resource diagnostics must already exist.
Requires requests and an authenticated Azure CLI working in the selected tenant.
"""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from uuid import UUID

import requests

CLIENTS = {
    "studio": ("hf-studio", "Studio pilot MCP", "Copilot Studio OAuth connection"),
    "desktop": ("hf-codex", "Codex desktop pilot MCP", "Codex"),
    "governed": ("hf-governed", "Agent 365 Tooling Gateway pilot MCP", "Agent 365 Tooling Gateway"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", choices=CLIENTS)
    for field in ("tenant", "subscription", "api-app-id", "client-id"):
        parser.add_argument("--" + field, required=True, type=UUID)
    for field in ("group", "gateway", "run-id"):
        parser.add_argument("--" + field, required=True)
    args = parser.parse_args()
    account = json.loads(subprocess.check_output(["az", "account", "show", "-o", "json"]))
    if account["id"] != str(args.subscription) or account["tenantId"] != str(args.tenant):
        raise SystemExit("Select the intended pilot subscription and tenant first.")
    service = json.loads(subprocess.check_output([
        "az", "apim", "show", "-g", args.group, "-n", args.gateway,
        "--subscription", str(args.subscription), "-o", "json",
    ]))
    api_name, title, surface = CLIENTS[args.client]
    gateway_id = service["id"]
    root = f"https://management.azure.com{gateway_id}/apis/{api_name}"
    session = requests.Session()
    session.params = {"api-version": "2025-09-01-preview"}
    token = json.loads(subprocess.check_output(["az", "account", "get-access-token",
                                                "--resource", "https://management.azure.com/"]))
    session.headers["Authorization"] = "Bearer " + token["accessToken"]
    props = {"type": "mcp", "path": api_name, "displayName": title, "protocols": ["https"],
             "backendId": "hf-ptc", "subscriptionRequired": True,
             "mcpProperties": {"endpoints": {"mcp": {"uriTemplate": "/mcp"}}}}
    # Render without interpolating free text into APIM policy expressions.
    import re
    for value in (args.run_id, args.group, args.gateway):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", value):
            raise SystemExit("Use simple resource names and run labels.")
    xml = (Path(__file__).resolve().parents[1] / "policy/mcp.xml.tftpl").read_text()
    bindings = {"tenant_id": args.tenant, "subscription_id": args.subscription,
                "api_app_id": args.api_app_id, "client_id": args.client_id,
                "client_surface": surface, "run_id": args.run_id,
                "resource_group_name": args.group, "gateway_name": args.gateway,
                "gateway_id": gateway_id, "gateway_url": service["gatewayUrl"].rstrip("/"),
                "policy_version": f"{args.client}-{hashlib.sha256(xml.encode()).hexdigest()[:12]}"}
    for key, value in bindings.items():
        xml = xml.replace("${" + key + "}", str(value))
    if "${" in xml:
        raise SystemExit("Unresolved policy binding.")
    exists = session.get(root, timeout=45)
    if exists.status_code == 404:
        session.put(root, json={"properties": props}, timeout=90).raise_for_status()
    else:
        exists.raise_for_status()
        if exists.json()["properties"]["displayName"] != title:
            raise SystemExit("Another API already uses the requested route name.")
    policy = root + "/policies/policy"
    session.put(policy, json={"properties": {"format": "rawxml", "value": xml}},
                timeout=90).raise_for_status()
    session.get(policy, timeout=45).raise_for_status()
    pilot_diagnostic = f"https://management.azure.com{gateway_id}/apis/hf-lab/diagnostics/applicationinsights"
    version = {"api-version": "2024-05-01"}
    source = session.get(pilot_diagnostic, params=version, timeout=45)
    source.raise_for_status()
    logger_id = source.json()["properties"]["loggerId"]
    if not logger_id.casefold().startswith((gateway_id + "/loggers/").casefold()):
        raise SystemExit("Expected an Application Insights logger on the pilot gateway.")
    metadata_only = {
        direction: {leg: {"body": {"bytes": 0}, "headers": []} for leg in ("request", "response")}
        for direction in ("frontend", "backend")
    }
    diagnostic = {
        "loggerId": logger_id,
        "alwaysLog": "allErrors",
        "httpCorrelationProtocol": "W3C",
        "logClientIp": False,
        "sampling": {"percentage": 100, "samplingType": "fixed"},
        "verbosity": "information",
        **metadata_only,
    }
    session.put(root + "/diagnostics/applicationinsights", params=version,
                json={"properties": diagnostic}, timeout=90).raise_for_status()
    props["subscriptionRequired"] = False
    session.put(root, json={"properties": props}, timeout=90).raise_for_status()
    print(f"{service['gatewayUrl'].rstrip('/')}/{api_name}/mcp")


if __name__ == "__main__":
    main()
