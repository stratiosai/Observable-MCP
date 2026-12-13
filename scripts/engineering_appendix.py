"""Print-focused technical architecture, trust model, metadata and gaps.
The generated diagram is a reviewed raster asset; tables remain selectable text.
"""
import json,pathlib,re
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A3,landscape
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,PageBreak,Image,Spacer
from pypdf import PdfReader,PdfWriter
ROOT=pathlib.Path(__file__).resolve().parents[1]
FIELDS=[
('schema','Configured','Audit schema version mcp.lab.v1; this is a custom schema, not a standard agent attestation.'),
('stage','Policy execution','decision, transport or error. Error events can omit fields that were not established.'),
('runId','Configured','Logical execution/run label; operational correlation, not a signed caller claim.'),
('gatewayResourceId','Configured','Exact Azure resource path assembled from deployment bindings; compare with control-plane read-back.'),
('gatewaySub','Configured','Subscription hosting the gateway; separate from the Entra tenant and client identity.'),
('serverKey','Configured','Logical managed route key hf-lab.'),
('requestId','Gateway context','Gateway-generated request GUID. Join to ApiManagementGatewayLogs.CorrelationId.'),
('tid','Validated JWT','Entra issuer tenant. Match the approved deployment tenant.'),
('userOid','Validated JWT','Tenant-local object ID of the delegated account. Not an email, human identity proof or agent identifier.'),
('clientId','Validated JWT azp','Approved OAuth public-client registration. Does not attest the executing binary/device.'),
('roles','Validated JWT','Complete role array; this pilot requires exactly one of Mcp.Reader or Mcp.Analyst.'),
('scope','Configured after scope validation','Mcp.Invoke is required by validate-azure-ad-token. This field is not a dump of all token scopes.'),
('principalType','Configured','Literal user label for this delegated-scope design; do not treat it as an independently attested claim.'),
('surface','Configured','Literal Codex label. Actual Codex JSONL corroborates these tests; the field alone cannot establish the client.'),
('policyVersion','Source-derived','ptc-p1- plus the first 12 characters of the policy-template SHA-256. Full artifact hashes remain separate.'),
('clientCaseRef','Caller header, format checked','Operator UUID from x-mcp-case-ref; links client attempt to gateway trace. Not trusted identity; stripped outbound.'),
('method','Parsed request, bounded labels','initialize, notifications/initialized, tools/list, tools/call, ping or unsupported/unknown.'),
('tool','Parsed request, bounded labels','Only the two approved tool names receive specific labels; other names are unapproved/unknown.'),
('action','Policy mapping','repo.overview or repo.search; not an arbitrary caller-defined business operation.'),
('fixture','Policy mapping, conditional','Fixed public fixture label for a recognized action; no raw argument or result body.'),
('requiredRole','Policy mapping, conditional','Role requirement for a recognized business action; may be absent on initialization or malformed requests.'),
('matchedRole','Policy precheck, conditional','Role that matched the action precheck. A later session check can still deny the request.'),
('decision','Policy result','allow or deny. An allow alone does not prove backend delivery or a successful MCP result.'),
('reason','Policy result','Bounded decision reason, for example allowed, missing_analyst, invalid_arguments or session_mismatch.'),
('branch','Policy result','allow_pre_forward or deny_pre_forward. Compare with the actual terminal return branch and transport evidence.'),
('transportStatus','Outbound stage only','Gateway response HTTP status. HTTP 200 can still contain an MCP error; inspect the client result too.'),
('errorClass','On-error stage only','APIM LastError.Source, without raw error bodies or credential-bearing details.'),
('sessionHeaderPresent','Presence diagnostic','Boolean only; no session ID is logged. Any supplied session is checked against the internal owner cache.'),
('responseSessionHeaderPresent','Outbound diagnostic','Boolean only. Session ownership is cached internally as tenant plus user OID, for 600 seconds.'),
('paramsType','Envelope diagnostic','JSON parameter type or absent; no raw parameter values are captured.'),
('protocolMetaPresent','Envelope diagnostic','Whether protocol _meta was present. It is excluded from authorization and stripped before forwarding.'),
('requestedProtocol','Initialize diagnostic','Date-shaped requested protocol version or other. It can render as an ISO date in exported query JSON.')]

def build(status,synthetic=False):
 out=ROOT/'output/pdf';out.mkdir(parents=True,exist_ok=True);pdf=out/'engineering-reference.pdf';styles=getSampleStyleSheet()
 styles.add(ParagraphStyle(name='Tech',fontName='Helvetica',fontSize=11,leading=15,spaceAfter=8,textColor=colors.HexColor('#24354b')))
 styles.add(ParagraphStyle(name='Cell',fontName='Helvetica',fontSize=10,leading=13))
 styles['Title'].textColor=colors.HexColor('#163857');styles['Heading1'].textColor=colors.HexColor('#163857')
 story=[];width,height=landscape(A3);usable=width-80
 def para(s,style='Tech'):story.append(Paragraph(escape(s),styles[style]))
 def head(s):para(s,'Heading1')
 def table(rows,widths):
  t=Table([[Paragraph(escape(str(v)),styles['Cell']) for v in row] for row in rows],colWidths=widths,repeatRows=1,hAlign='LEFT')
  t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e9f1f6')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),1,colors.HexColor('#0b7a85')),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]));story.append(t)
 def page():story.append(PageBreak())
 para('Observable MCP | Engineering reference','Title')
 para('Historical tested-state architecture. One operator used two disposable delegated identities in one personal Azure subscription. This does not establish independent human or agent attestation. '+('SYNTHETIC REBUILD: no live proof is represented by this generated sample.' if synthetic else ('The four-call proof passed. Active lab services were deleted after evidence export.' if status.get('cleanup_verified') else 'Four-call evidence is recorded separately; consult the current cleanup status.')))
 asset=ROOT/'assets/architecture-tested.png'
 if not asset.exists():raise FileNotFoundError('Reviewed architecture asset missing from source package')
 image=Image(str(asset));image.drawHeight=usable*image.imageHeight/image.imageWidth;image.drawWidth=usable;story.append(image)
 para('Solid arrows are the tested public HTTPS request/result path; dashed arrows are telemetry/export. Gray extensions are untested. APIM resource logs go directly to Log Analytics, separately from workspace Application Insights telemetry. The diagram was generated with built-in imagegen and reviewed against deployed source and actual traces. Exact field definitions and limitations follow.')
 page();head('1. Network, identity and protocol boundaries')
 table([['Boundary / flow','Observed or configured behavior','What is not established'],
 ['Operator to Entra','Authorization code + PKCE using the approved public client and Mcp.Invoke scope. Reader reused existing browser approval; Analyst completed Authenticator setup. Returned tokens must match expected tid, oid, aud, role and scope.','The helper sanity check decodes claims; signature/issuer/lifetime enforcement occurs at the gateway. Native Codex OAuth failed resource-indicator interoperability.'],
 ['Loopback callback','HTTP on localhost:8400/callback, listener bound to 127.0.0.1. State and PKCE verifier bind the response to the local attempt. Access tokens remain in RAM and child environment; helper processes exited.','No private network, remote callback, device attestation or new credential vault was demonstrated. OS/process access remains a workstation trust boundary.'],
 ['Codex to APIM','Public DNS and HTTPS port 443. Authorization Bearer token plus operator x-mcp-case-ref. JWT validation precedes action enforcement. Required startup waits for a live MCP connection.','No packet capture, VNet, private endpoint, firewall allowlist, private DNS or TLS inspection validation was performed.'],
 ['APIM trust in Entra','Pinned tenant, token audience, allowed public-client ID and delegated scope. Exactly one permitted role; role assignments are independent of Azure management RBAC.','No broad corporate tenant parity, conditional-access rollout, continuous access evaluation or role-revocation/fresh-token negative matrix is proven.'],
 ['MCP session boundary','Correct native passthrough uses backendId plus endpoint key mcp. Each accepted business request carried a session header; supplied sessions are bound to tid|oid in an internal cache for 600 seconds. JWT is revalidated on every request.','Cross-user/session-expiry attack cases were not run to acceptance. Cache eviction should fail closed; positive sessions alone do not prove every isolation edge case.'],
 ['APIM to Hugging Face','Public HTTPS port 443 to fixed Hugging Face PTC endpoint. Authorization, Cookie and case-reference headers are removed; protocol _meta is stripped. Only fixed GPT-2 overview and search limit 1-2 may execute.','No Azure token or per-user vendor identity propagation. The public vendor can be contacted directly outside this gateway; corporate egress/bypass prevention was not implemented.'],
 ['Protocol envelope','initialize, initialized notification, tool discovery and actual calls were observed. GET stream listening and DELETE intentionally return 405. Response bodies are not read by logging policies.','This is a narrow public-fixture pilot, not a general MCP compatibility certification. Other schemas, escaping, streaming notifications, writes and pagination require separate tests.']],[180,465,usable-645])
 para('Control-plane access used the verified Azure owner to create and delete the isolated lab. The Reader/Analyst accounts had no Azure management roles. No tenant protection was disabled and no new paid seat/model was purchased.')
 page();head('2. Four kinds of metadata: do not conflate their trust')
 table([['Layer','Contents and source','Treatment'],
 ['Entra token claims','Signed issuer/lifetime, audience, tid, oid, azp, scp and roles. The gateway validates the trust boundary; the helper checks expected identity before launching Codex.','Bearer credential never sent to Hugging Face, never written to evidence and never captured as a body/header in telemetry. Only selected validated claims enter the audit object.'],
 ['MCP protocol metadata','JSON-RPC id/method/params plus optional params._meta and initialization clientInfo/capabilities. These values are caller-controlled protocol information.','Do not derive identity or privileges from _meta, clientInfo or a surface label. _meta is stripped before forwarding; business arguments remain strictly validated.'],
 ['Gateway audit metadata','Custom schema mcp.lab.v1, serialized JSON in AppTraces.Properties.audit. Messages mcp.decision, mcp.transport and mcp.error have different field availability.','Validated claims, configured deployment labels and caller correlation are explicitly distinguished in the dictionary. TimeGenerated is the Azure row timestamp, outside the audit JSON.'],
 ['Vendor result metadata','Overview returned one public model with license, downloads and pipelineTag; search returned two public model records and may include a nextCursor.','These are public business results, not proof of the caller identity or a vendor per-user ACL. Full public fixture output exists in private client JSONL; raw bodies are excluded from gateway telemetry.']],[170,500,usable-670])
 head('Evidence joins and acceptance logic')
 para('Codex case runner creates one UUID case reference per attempt, supplies it in a header, and saves actual mcp_tool_call JSONL. APIM generates requestId. AppTraces audit links requestId to the case reference, account OID, role, action, policy version and decision. GatewayLogs.CorrelationId matches that requestId. The client result completes the chain.')
 para('An allow requires: exactly one expected actual call; expected signed account and role; matching decision and transport; backend HTTP 200; a valid MCP result with expected fixture/count. The denial requires: actual Reader search; missing_analyst decision; terminal deployed return branch; HTTP 403; no outbound transport trace and no backend response in the validated gateway feed. Missing telemetry alone is not sufficient.')
 table([['Audit is intentionally missing','Reason / consequence'],['Raw JWTs, Authorization/Cookie headers, session IDs','Credential and session confidentiality; only presence booleans are stored.'],['Raw prompts and request/response bodies','Privacy and preservation of MCP streaming. This limits forensic payload reconstruction.'],['Email/UPN, independent agent identity and vendor user ID','OID lookup requires an authorized directory join. The public-client ID and configured surface label do not attest the running binary or human.'],['Immutable retention, trusted timestamping, live SIEM incidents','Local exported files and SHA-256 manifests aid review but are not a WORM audit store or third-party attestation.']],[330,usable-330])
 page();head('3. Audit field dictionary | identity and routing')
 table([['Field','Source / trust','Meaning and caveat']]+[list(row) for row in FIELDS[:16]],[190,245,usable-435])
 page();head('4. Audit field dictionary | policy and transport')
 table([['Field','Source / trust','Meaning and caveat']]+[list(row) for row in FIELDS[16:]],[190,245,usable-435])
 para('Fields are conditional, not a guaranteed identical record on every error. Authentication can fail before identity/action parsing. Initialization is protocol traffic, not a business tool case. A matched role can be followed by a session denial. Historical failed attempts and policy revisions remain distinct from the accepted window.')
 page();head('5. What passed, what falls short, and cleanup')
 proof=status.get('proof',{});case_rows=[]
 for r in proof.get('cases',[]):case_rows.append([r['case'],r['user_alias'],r['tool'],r['result'],r['request_id']])
 if case_rows:table([['Case','Account role','Actual tool','Verified outcome','Gateway request ID']]+case_rows,[55,110,170,330,usable-665])
 para('Accepted proof: 13 Dec 2026, approximately 15:46:19-15:46:41 UTC. Exactly four business requests under one policy version; two overview responses matched the same public fixture; search returned two models; Reader search stopped before forwarding. One operator drove both accounts. Earlier failed starts/calls were not counted as passes.')
 table([['Gate','Observed evidence','Remaining limitation'],
 ['Core personal demonstration','Four actual Codex calls reconciled across client, identity, decision and gateway transport. Missing-token 401 was also observed.','Full P1 security acceptance is broader than these four cases.'],
 ['Native OAuth','Direct delegated Entra PKCE helper plus supported RAM-only bearer environment transport worked with actual Codex.','Native Codex resource-indicator token exchange remains incompatible in this setup.'],
 ['Negative/security coverage','Configured argument restrictions, terminal denial, session-owner checks and local contract checks; live Reader denial.','Full wrong issuer/audience/client/scope, role conflict/revocation, cross-user session, timeout, vendor-error and bypass matrix not completed.'],
 ['Cross-client/corporate scope','Portable Terraform, bindings, role design, queries and replay guide.','No corporate deployment; five-client/two-subscription 20-case proof, real Sentinel alert/incident and vendor per-user ACL proof are unexecuted.'],
 ['Operations and logs','100% pilot sampling, 30-day configured retention, tiny daily data caps, exported evidence.','Developer tier has no production SLA. No WORM pipeline, production alerting or tested private network. Caps are not hard spend guarantees.'],
 ['Cleanup','Evidence exported before deletion. Owned route/backend, telemetry services, gateway, action group and resource group removed. Six directory objects and three lab grants removed.','Workspace recovery tombstone may remain for the provider recovery period; Entra recovery records were not purged. Settled historical Azure charges may post later.']],[170,460,usable-630])
 para('Cleanup read-back: '+status.get('cleanup_summary','Consult cleanup-readback.json for current deletion evidence.'))
 para('Engineering references','Heading2')
 for url in ['https://learn.microsoft.com/en-us/azure/api-management/monitor-mcp-servers','https://learn.microsoft.com/en-us/azure/api-management/expose-existing-mcp-server','https://modelcontextprotocol.io/specification/2025-06-18/basic/transports','https://blog.ndamulelo.co.za/blog/azure/one-front-door-for-mcp-servers','https://learn.microsoft.com/en-us/azure/azure-monitor/logs/delete-workspace']:
  story.append(Paragraph('<link href="'+url+'" color="#0b7a85">'+escape(url)+'</link>',styles['Tech']))
 def footer(c,d):
  c.setFont('Helvetica',9);c.setFillColor(colors.HexColor('#4e6478'));c.drawString(40,24,('SYNTHETIC REBUILD | ' if synthetic else '')+'Observable MCP | Engineering reference | Historical personal proof; expanded gates remain unexecuted');c.drawRightString(width-40,24,str(d.page))
 SimpleDocTemplate(str(pdf),pagesize=(width,height),leftMargin=40,rightMargin=40,topMargin=32,bottomMargin=44,title='Observable MCP - engineering architecture and evidence').build(story,onFirstPage=footer,onLaterPages=footer)
 # Ensure the documentation enumerates every field assigned by the actual policy builder.
 source=(ROOT/'scripts/build_policy.py').read_text();actual=set(re.findall(r'(?:result|e)\["([A-Za-z0-9]+)"\]\s*=',source));assert actual=={x[0] for x in FIELDS},'Audit dictionary/source drift'
 return pdf

def append_to_report(report,status,synthetic=False):
 appendix=build(status,synthetic);writer=PdfWriter();writer.append(str(report));writer.append(str(appendix));target=report.with_name('report-with-engineering.tmp.pdf')
 with target.open('wb') as f:writer.write(f)
 target.replace(report)
 return appendix
if __name__=='__main__':
 p=ROOT/'runs/20261213-archytum/evidence/report-status.json';status=json.loads(p.read_text()) if p.exists() else {};print(build(status))
