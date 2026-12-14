"""Local, two-prompt replay UI for the actual Foundry agent over the Azure CLI session."""
import argparse
from datetime import datetime, timezone
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
from secrets import compare_digest, token_urlsafe
import subprocess
from urllib.parse import parse_qs
from uuid import uuid4

PROMPTS = {
    "lookup": (
        "Look up GPT-2 metadata",
        'Use the configured Hugging Face MCP tool hf_repo_info. Send exactly '
        '{"repos":["openai-community/gpt2"],"kind":"model","fields":["license","downloads","pipelineTag"]}. '
        "Return the license and tool result. Use no other tools.",
    ),
    "search": (
        "Search the GPT-2 catalog",
        'Use the configured Hugging Face MCP tool hf_models_search. Send exactly {"query":"gpt2","limit":2}. '
        "Return the tool result or authorization error. Use no other tools.",
    ),
}

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--account", required=True)
parser.add_argument("--project", required=True)
parser.add_argument("--agent", required=True)
parser.add_argument("--tenant", required=True)
parser.add_argument("--identity", required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
os.umask(0o077)
for label in (args.account, args.project, args.agent):
    if not re.fullmatch(r"[a-zA-Z0-9-]+", label):
        raise SystemExit("The account, project and agent must use letters, digits and hyphens.")

active = json.loads(subprocess.check_output(["az", "account", "show", "--only-show-errors"]))
if active["tenantId"] != args.tenant or active["user"]["name"] != args.identity:
    raise SystemExit("The Azure CLI is not signed in as the expected Foundry test identity.")

endpoint = f"https://{args.account}.services.ai.azure.com/api/projects/{args.project}/openai/v1/responses"
args.output.mkdir(mode=0o700, parents=True, exist_ok=True)
csrf = token_urlsafe(24)
history = []

def run_prompt(action):
    label, prompt = PROMPTS[action]
    case_id = uuid4().hex[:12]
    start = datetime.now(timezone.utc).isoformat()
    body = {
        "input": prompt,
        "max_output_tokens": 300,
        "agent_reference": {"type": "agent_reference", "name": args.agent},
    }
    result = subprocess.run(
        ["az", "rest", "--only-show-errors", "-m", "post", "-u", endpoint, "--resource",
         "https://ai.azure.com", "--body", json.dumps(body)],
        text=True, capture_output=True, timeout=100,
    )
    evidence = args.output / f"foundry-preview-{action}-{case_id}.json"
    if result.returncode:
        evidence.write_text(json.dumps({"requestUtc": start, "error": result.stderr}))
        evidence.chmod(0o600)
        context = "Foundry rejected the runtime request. Check the local error export."
        if "rate_limit_exceeded" in result.stderr:
            context = "Foundry returned a model throughput limit (HTTP 429)."
        elif "tool_user_error" in result.stderr:
            context = "Foundry returned tool_user_error (HTTP 400). Inspect the gateway search decision for the exact cause."
        return label, prompt, start, context, []
    payload = json.loads(result.stdout)
    evidence.write_text(json.dumps({"requestUtc": start, "response": payload}, indent=2))
    evidence.chmod(0o600)
    messages = [item.get("text", "") for output in payload.get("output", [])
                if output.get("type") == "message" for item in output.get("content", [])
                if item.get("type") in {"output_text", "refusal"}]
    output = [
        {key: value for key, value in item.items() if key in {"type", "name", "status", "server_label"}}
        for item in payload.get("output", [])
    ]
    note = "\n".join(messages).strip()
    if any(row["type"] == "oauth_consent_request" for row in output):
        note = "Foundry is still asking for delegated MCP consent. The private export has the connection link."
    return label, prompt, start, note or "Foundry returned no text. Inspect the activity metadata.", output

class Preview(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def show(self):
        if self.headers.get("Host") not in {f"localhost:{self.server.server_port}", f"127.0.0.1:{self.server.server_port}"}:
            self.send_error(403)
            return
        buttons = ''.join(
            f'<button name="action" value="{key}">{escape(label)}</button>'
            for key, (label, _) in PROMPTS.items()
        )
        outputs = "".join(
            f'<article><h2>{escape(label)}</h2><p class="date">{escape(utc)}</p><p class="prompt">{escape(prompt)}</p>'
            f'<pre>{escape(message)}</pre><details open><summary>Foundry response items</summary>'
            f'<pre>{escape(json.dumps(items,indent=2))}</pre></details></article>'
            for label, prompt, utc, message, items in history
        )
        body = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Foundry MCP replay</title>
<style>
body{{background:#eef4fa;color:#14253d;font:16px/1.55 system-ui;margin:0}}
main{{max-width:52rem;margin:auto;padding:3rem 1.5rem}}
h1{{font-size:2rem;line-height:1.2;margin:0}} h2{{font-size:1.2rem}}
p{{margin:.5rem 0}} .date{{font-size:.85rem;color:#516478}}
form{{display:flex;gap:.7rem;margin:1.4rem 0;flex-wrap:wrap}}
button{{font:inherit;color:white;background:#125790;border:none;border-radius:.4rem;padding:.6rem 1rem;cursor:pointer}}
article{{background:white;border:1px solid #c9d8e9;border-radius:.5rem;margin:1rem 0;padding:1rem}}
.prompt{{border-left:3px solid #125790;padding-left:.7rem}}
pre{{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.55 ui-monospace,monospace}}
summary{{font-weight:600}}
</style>
<main><h1>Foundry MCP replay</h1><p>Azure project <strong>{escape(args.project)}</strong> · Agent <strong>{escape(args.agent)}</strong></p>
<p>These two actions invoke the live Foundry agent using the signed-in pilot Reader.</p>
<form method="post"><input name="csrf" type="hidden" value="{csrf}">{buttons}</form>{outputs}</main></html>"""
        payload = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path == "/":
            self.show()
        else:
            self.send_error(404)

    def do_POST(self):
        length = self.headers.get("Content-Length", "")
        size = int(length) if length.isdecimal() else 0
        if self.path != "/" or not 0 < size < 1024:
            self.send_error(400)
            return
        values = parse_qs(self.rfile.read(size).decode())
        action = values.get("action", [""])[0]
        if not compare_digest(values.get("csrf", [""])[0], csrf) or action not in PROMPTS:
            self.send_error(403)
            return
        try:
            history.append(run_prompt(action))
        except subprocess.TimeoutExpired:
            history.append((*PROMPTS[action], datetime.now(timezone.utc).isoformat(), "Azure CLI timed out.", []))
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

with HTTPServer(("127.0.0.1", 0), Preview) as server:
    server.timeout = 1
    print(f"http://localhost:{server.server_port}/", flush=True)
    deadline = datetime.now(timezone.utc).timestamp() + 600
    while datetime.now(timezone.utc).timestamp() < deadline:
        server.handle_request()
