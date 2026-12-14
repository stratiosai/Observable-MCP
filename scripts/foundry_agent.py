"""Create a Foundry agent version for one recorded, correlated MCP test."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from urllib.parse import quote, urlsplit
from uuid import uuid4

TOOLS = ["hf_repo_info", "hf_models_search"]
INSTRUCTIONS = (
    "Use the requested MCP tool even if you expect a permission denial. "
    "Report the tool result or error. For the GPT-2 overview send exactly "
    '{"repos":["openai-community/gpt2"],"kind":"model","fields":["license","downloads","pipelineTag"]}. '
    'For search send exactly {"query":"gpt2","limit":2}.'
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--subscription", required=True)
    parser.add_argument("--resource-group", required=True)
    parser.add_argument("--account", required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--connection", required=True)
    parser.add_argument("--model-deployment", required=True)
    parser.add_argument("--agent", default="mcp-permission-demo")
    parser.add_argument("--new-version", action="store_true")
    args = parser.parse_args()

    project_args = ["az", "cognitiveservices", "account", "project"]
    target = ["--subscription", args.subscription, "-g", args.resource_group,
              "-n", args.account, "--project-name", args.project]
    project = json.loads(subprocess.check_output([*project_args, "show", *target, "-o", "json"]))
    endpoint = project["properties"]["endpoints"]["AI Foundry API"].rstrip("/")
    parts = urlsplit(endpoint)
    if parts.scheme != "https" or parts.hostname != f"{args.account}.services.ai.azure.com":
        raise SystemExit("Unexpected Azure public cloud project endpoint.")
    connection = json.loads(subprocess.check_output([
        *project_args, "connection", "show", *target, "--connection-name", args.connection,
        "--query", "{target:properties.target,auth:properties.authType}", "-o", "json"
    ]))
    if connection["auth"] != "OAuth2":
        raise SystemExit("This test requires a delegated OAuth2 connection.")
    case = str(uuid4())
    body = {"name": args.agent, "definition": {
        "kind": "prompt", "model": args.model_deployment, "instructions": INSTRUCTIONS,
        "tools": [{"type": "mcp", "server_label": "hf_lab", "server_url": connection["target"],
                   "project_connection_id": args.connection, "require_approval": "never",
                   "allowed_tools": TOOLS, "headers": {"x-mcp-case-ref": case}}]
    }}
    route = "/agents"
    if args.new_version:
        route += "/" + quote(args.agent, safe="") + "/versions"
    with tempfile.TemporaryDirectory() as work:
        path = Path(work) / "agent.json"
        path.write_text(json.dumps(body))
        agent = json.loads(subprocess.check_output([
            "az", "rest", "--method", "post", "--url", endpoint + route + "?api-version=v1",
            "--resource", "https://ai.azure.com", "--subscription", args.subscription,
            "--body", "@" + str(path), "-o", "json"
        ]))
    # Creating an agent returns its latest version nested under versions.
    # Creating a version directly returns the version at the top level.
    latest = (agent.get("versions") or {}).get("latest") or {}
    print(json.dumps({"agent": agent.get("id"), "version": agent.get("version") or latest.get("version"),
                      "connection": args.connection, "caseReference": case}, indent=2))


if __name__ == "__main__":
    main()
