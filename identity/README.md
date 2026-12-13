# Identity setup and verification runbook

The personal lab verified two distinct delegated users, API/client registrations
and direct role assignments in real gateway decisions. The disposable identities
were then removed after the captured proof. Repeat these steps with new identities for a corporate replay. Always
work in the verified target tenant, not a cached CLI default.

1. Entra admin center > Identity > Applications > App registrations > New
   registration. Name mcp-lab-api; single tenant. Record application and object
   IDs privately. Set requested access token version to 2.
2. Expose an API > Application ID URI: api://<api-app-id>. Add delegated scope
   Mcp.Invoke for this pilot. Define user app roles Mcp.Reader and Mcp.Analyst
   using distinct stable GUIDs. These roles are not Azure RBAC Reader/Contributor.
3. IAM designates two disposable member users, Maya and Leo, with no Azure
   management roles. Assign Reader only to Maya and Analyst only to Leo on the
   resource enterprise application. Record dated assignment IDs and role IDs.
4. Register the approved desktop public client. Use its actual supported
   loopback callback, authorization code + PKCE, no client secret. Add the API's
   delegated permission. Confirm installed Codex can use a preregistered client;
   do not guess configuration keys or assume Entra supports dynamic registration.
5. Have the authorized owner handle any required consent. Do not request Graph
   permissions for the tool invocation or broad Agent 365 consent for P1.
6. Verify fresh access tokens locally: signature, lifetime, issuer, expected API
   audience, tid, oid, azp, complete Mcp.Invoke scope and exactly one lab role.
   Keep raw tokens out of recordings, reports, command arguments and Git.
7. Test protected-resource metadata, tenant authorization-server metadata, 401
   challenge, actual callback and scope acquisition in separate user profiles.
8. Record different user OIDs for the two profiles before running C1-C4.

Rollback: remove only lab role assignments and disposable client consent, revoke
lab connections, then remove owned app registrations and test users according to
the tenant owner's process. Preserve assignment evidence first. Existing tokens
can survive role removal; retest with newly acquired tokens.
