"""Start a stdio MCP bridge for a user-driven Codex desktop pilot.

Install msal and mcp-proxy in the same virtual environment as this script's
Python interpreter. The bridge runs locally and forwards actual tool calls to
the fixed Azure APIM route. Each server start performs a fresh delegated login.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID, uuid4

import msal

from pkce_codex import precheck_claims


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--configuration", type=Path, required=True)
    args = parser.parse_args()
    config = json.loads(args.configuration.read_text())
    tenant, api, client, actor = (
        str(UUID(config[key])) for key in ("tenant", "api", "client", "actor")
    )
    gateway = urlsplit(config["gateway"])
    if not re.fullmatch(r"[a-z0-9-]+\.azure-api\.net", gateway.netloc):
        raise SystemExit("Expected a named Azure public cloud APIM gateway.")
    if gateway.scheme != "https" or gateway.path != "/hf-codex/mcp" or gateway.query or gateway.fragment:
        raise SystemExit("Unexpected pilot gateway URL.")
    proxy = Path(sys.executable).with_name("mcp-proxy")
    if not proxy.is_file():
        raise SystemExit("Install mcp-proxy in the pilot virtual environment.")
    app = msal.PublicClientApplication(client, authority=f"https://login.microsoftonline.com/{tenant}")
    result = app.acquire_token_interactive(
        scopes=[f"api://{api}/Mcp.Invoke"], login_hint=config["login_hint"], timeout=180,
    )
    if "access_token" not in result:
        raise SystemExit("Pilot Entra sign-in did not complete.")
    token = result["access_token"]
    claims = precheck_claims(token, actor, api, tenant, config["role"])
    if claims.get("azp") != client:
        raise SystemExit("Unexpected OAuth client.")
    ref = str(uuid4())
    # Only the non-secret case reference is sent to the local diagnostic stream.
    print(f"Desktop MCP bridge case reference {ref}", file=sys.stderr, flush=True)
    environment = os.environ.copy()
    environment["API_ACCESS_TOKEN"] = token
    os.execve(proxy, [str(proxy), "--transport", "streamablehttp", "--headers",
                      "x-mcp-case-ref", ref, "--log-level", "WARNING", config["gateway"]], environment)


if __name__ == "__main__":
    main()
