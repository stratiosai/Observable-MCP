"""Offline control contract. This is NOT a token validator or production gateway.

The caller supplies synthetic already-validated claims. The APIM implementation
must independently validate JWT signature, issuer, audience, lifetime and claims.
Search remains a proposed shape until a live server advertises its schema.
"""
import json
from dataclasses import dataclass

@dataclass(frozen=True)
class Decision:
    allow: bool
    reason: str
    action: str = 'unknown'

def strict_json(raw):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError('duplicate field')
            obj[key] = value
        return obj
    if len(raw.encode()) > 16384:
        raise ValueError('oversized')
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))

def decide(raw, claims):
    # Synthetic fixture namespace: never pass raw decoded JWTs into this model.
    if claims.get('signature_valid') is not True or claims.get('expired') is not False:
        return Decision(False, 'invalid_authentication')
    if claims.get('tid') != 'synthetic-tenant' or claims.get('aud') != 'synthetic-api':
        return Decision(False, 'invalid_authentication')
    if not claims.get('oid') or claims.get('azp') != 'synthetic-codex':
        return Decision(False, 'invalid_client_or_person')
    if 'Mcp.Invoke' not in claims.get('scp', '').split():
        return Decision(False, 'missing_scope')
    if claims.get('roles') not in [['Mcp.Reader'], ['Mcp.Analyst']]:
        return Decision(False, 'unknown_or_conflicting_roles')
    try:
        obj = strict_json(raw)
    except (ValueError, TypeError, UnicodeError):
        return Decision(False, 'malformed')
    if not isinstance(obj, dict) or set(obj) != {'jsonrpc', 'id', 'method', 'params'}:
        return Decision(False, 'invalid_envelope')
    if obj['jsonrpc'] != '2.0' or type(obj['id']) not in (str, int) or obj['method'] != 'tools/call':
        return Decision(False, 'invalid_envelope')
    p = obj['params']
    if not isinstance(p, dict) or set(p) != {'name', 'arguments'}:
        return Decision(False, 'invalid_params')
    a = p['arguments']
    if not isinstance(a, dict):
        return Decision(False, 'invalid_arguments')
    if p['name'] == 'hub_repo_details':
        if a != {'repo_ids': ['openai-community/gpt2'], 'repo_type': 'model', 'operations': ['overview']}:
            return Decision(False, 'invalid_arguments', 'repo.overview')
        return Decision(True, 'allowed', 'repo.overview')
    if p['name'] == 'hub_repo_search':
        if set(a) != {'query', 'repo_type', 'limit'} or a['query'] != 'gpt2' or a['repo_type'] != 'model' or type(a['limit']) is not int or not 1 <= a['limit'] <= 2:
            return Decision(False, 'invalid_arguments', 'repo.search')
        if claims['roles'] != ['Mcp.Analyst']:
            return Decision(False, 'missing_analyst', 'repo.search')
        return Decision(True, 'allowed', 'repo.search')
    return Decision(False, 'unapproved_tool')

def dispatch(raw, claims, incoming_headers, backend):
    """Mock forwarding boundary: denies never call the injected fake backend."""
    decision = decide(raw, claims)
    if not decision.allow:
        return decision, None
    # Construct a fresh header map; do not forward arbitrary inbound fields.
    headers = {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream',
               'MCP-Protocol-Version': '2025-06-18'}
    return decision, backend(raw, headers)
