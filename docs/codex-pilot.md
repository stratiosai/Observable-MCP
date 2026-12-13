# Actual Codex proof procedure

Use the installed CLI's actual OAuth support and the protected native route. The
runner does not edit global config or export tokens. It uses two distinct MCP
server aliases with the same URL/client registration and invocation-only config
overrides. Credential-store keys include server name and URL; still verify two
different signed OIDs at the gateway before accepting attribution.

1. Finish native route compilation and read back the deployed policy hash.
2. Run `scripts/codex_pilot.py login --user reader` with the private identity map,
   verified URL and private output directory. Read the exact callback requested
   by this installed CLI. If it differs from the initially registered callback,
   add that exact URI to the owned public-client registration and retry login.
   Do not broaden the app to another tenant or add a client secret.
3. Let the owner sign into the disposable Reader account privately. Repeat for
   Analyst under the other alias. Never enter passwords or callback codes into
   chat, public logs, recordings or Git. Preserve private original failure logs.
4. Verify two fresh delegated token identities by gateway evidence, including
   issuer/audience/scope/client and exactly one correct role each. A successful
   browser page alone cannot establish the returned user's identity.
5. Invoke cases individually, with a new output directory per repeated attempt:

   ```sh
   python3 scripts/codex_pilot.py case --user reader --case C1 \
     --identity-map <private-identity-map> --url <verified-mcp-url> \
     --output-dir <private-attempt-directory>
   ```

   Repeat C2 for Reader and C3/C4 for Analyst. The helper instructs one actual MCP
   call with exact approved arguments. It records JSONL, UTC boundaries and an
   operator-generated random `clientCaseRef` header. It never passes that value
   in business tool arguments.
6. The gateway validates the correlation reference as a UUID, records it only
   for linking, and strips it before forwarding to the public vendor. It must
   never use this header as identity, grant, client attestation or authorization.
   The true user/client still come from the validated Entra token.
7. Join each reference to an actual gateway-generated request ID and independently
   queryable decision. Retain the operator launch record and actual Codex tool
   event. This is an operator-correlated experiment, not cryptographic proof of a
   desktop executable or agent identity. Investigate concurrent or unexplained
   calls and repeat a clean window if needed.
8. Require exactly one matching MCP call and no other tool invocations. A final
   model statement or a NOT_INVOKED result is not a pass. The runner intentionally
   leaves every invoked result pending gateway/transport/client reconciliation.
9. Verify allow results (including MCP error indicators), terminal Reader deny,
   no-forward evidence and the dated role snapshots. Then obtain reviewer verdict.
10. Export evidence, log out the two disposable MCP aliases and perform the
    owned-scope cleanup. Restore no unrelated client setting because the helper
    only supplied invocation-time overrides.

## Verified Entra interoperability details

The first completed browser flow failed token exchange with AADSTS9010010 because
Codex used the gateway HTTPS resource indicator while the delegated scope belonged
to the registered API identifier URI. The runner now sets `oauth_resource` to
`api://<api-app-id>`; the gateway still validates the v2 API application audience.
The protected-resource metadata continues to identify the actual HTTPS MCP route.

For a controlled test identity, use `login --no-browser` in a local interactive
terminal. This mode still accepts the loopback HTTP callback while optionally
waiting for hidden callback input. Open the actual printed authorization URL with
`prompt=login` and the disposable user's `login_hint` so a cached owner session
cannot silently substitute for the tester. Preserve all original security, state,
PKCE, callback, scope, client and resource parameters. Let the owner enter the
private temporary credential and complete MFA; never paste a callback code into
chat. Confirm CLI completion and then the signed gateway OID before claiming
identity success.

## Supported transport workaround used for the proof

The installed CLI appends the explicit resource indicator alongside the gateway
resource and does not repair the token-exchange resource. Keep the native Codex
OAuth path marked blocked; do not describe that path as interoperable with Entra.

`scripts/pkce_codex.py` performs the same delegated authorization-code + PKCE
flow directly with Entra, using the existing public client and the exact scope.
It forces the designated disposable identity and checks that identity/role/scope
as an early rejection check. The gateway remains the authority for JWT signature,
issuer, audience, lifetime, user, client and permission validation.

The helper keeps access tokens in RAM and passes them only in a child-process
environment variable named by Codex's documented `bearer_token_env_var` option.
It writes no token file, prints no password/code/token, and disables HTTP callback
URL logging. The actual C1-C4 attempts still execute through the real Codex MCP
client and must reconcile against gateway/transport/client evidence. This is a
client-authentication configuration variance, not a protocol-harness substitute.

Run one user at a time, with fresh private attempt directories:

```sh
python3 scripts/pkce_codex.py --user reader \
  --identity-map <private-identity-map> --gateway-url <verified-native-url> \
  --output-dir <private-reader-attempt>
```

Open the privately generated authorization URL and let the owner complete the
Reader sign-in/MFA. The helper then executes C1 and C2 once each. Repeat with
Analyst for C3/C4. Preserve all failed attempts; no case is automatically accepted.

For transport debugging, `pkce_codex.py --interactive` retains the token only in RAM until exit or expiry. An explicit `retry` records a fresh numbered case attempt; it never overwrites previous evidence. `exit` ends the helper. Business attempts still require independent reconciliation.

Verified live compatibility: set `required = true` so Codex waits for the server. The native APIM server needs a named backend and an endpoint keyed `mcp`; `message` created an empty API-backed server on the tested stamp. Protocol `_meta` is stripped separately from exact business arguments. `--reuse-session` uses existing browser approval but rejects any token with the wrong OID, role, tenant, scope or audience. No case is accepted from sign-in alone.
