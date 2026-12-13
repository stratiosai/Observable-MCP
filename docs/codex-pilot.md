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
