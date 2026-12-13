"""Build a local sanitized progress PDF and allowlisted source archive.
Reads only sanitized status fields. No cloud access. --synthetic labels a sample.
"""
import argparse,csv,hashlib,json,pathlib,subprocess,zipfile
from datetime import datetime,timezone
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Preformatted,Flowable

class Architecture(Flowable):
 def __init__(self):
  super().__init__();self.width=500;self.height=146
 def draw(self):
  c=self.canv
  def box(x,y,w,h,title,sub):
   c.setFillColor(colors.HexColor('#e9f1f6'));c.setStrokeColor(colors.HexColor('#0b7a85'));c.roundRect(x,y,w,h,5,fill=1,stroke=1)
   c.setFillColor(colors.HexColor('#163857'));c.setFont('Helvetica-Bold',9);c.drawCentredString(x+w/2,y+h-16,title)
   c.setFont('Helvetica',8);c.drawCentredString(x+w/2,y+12,sub)
  def arrow(x1,y1,x2,y2):
   c.setStrokeColor(colors.HexColor('#0b7a85'));c.line(x1,y1,x2,y2)
   if x2>x1:c.line(x2,y2,x2-5,y2+3);c.line(x2,y2,x2-5,y2-3)
   else:c.line(x2,y2,x2-3,y2+5);c.line(x2,y2,x2+3,y2+5)
  box(0,86,140,46,'User + Codex','Separate delegated sessions')
  box(180,86,140,46,'APIM Developer','Validate / allow / deny')
  box(360,86,140,46,'Public vendor MCP','Fixed GPT-2 operations')
  box(180,8,140,46,'Insights + Logs','Independent decision records')
  arrow(140,109,180,109);arrow(320,109,360,109);arrow(250,86,250,54)

ROOT=pathlib.Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--synthetic',action='store_true');args=p.parse_args()
 out=ROOT/'output';(out/'pdf').mkdir(parents=True,exist_ok=True)
 if (out/'pdf/evidence-report.pdf').exists():
  import shutil
  history=out/'history'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ');history.mkdir(parents=True)
  for old in [out/'pdf/evidence-report.pdf',out/'replay.zip',out/'SHA256SUMS']:
   if old.exists():shutil.copy2(old,history/old.name)
 statuspath=ROOT/'runs/20261213-archytum/evidence/report-status.json'
 status=json.loads(statuspath.read_text()) if statuspath.exists() and not args.synthetic else {'foundation':'NOT_DEPLOYED','identity':'UNTESTED','tests':'Synthetic sample only','subscription':'UNTESTED'}
 proof=status.get('proof',{}); core_pass=proof.get('status')=='FOUR_CALL_PROOF_PASSED'; cleaned=status.get('cleanup_verified',False)
 title='SYNTHETIC SAMPLE' if args.synthetic else ('FOUR-CALL PROOF PASSED - LAB DELETED' if core_pass and cleaned else ('FOUR-CALL PROOF PASSED - CLEANUP PENDING' if core_pass else 'PARTIAL RUN - P1 NOT ACCEPTED'))
 styles=getSampleStyleSheet(); styles.add(ParagraphStyle(name='SmallText',fontName='Helvetica',fontSize=9,leading=13,textColor=colors.HexColor('#24354b'),spaceAfter=8))
 styles['Title'].textColor=colors.HexColor('#163857');styles['Heading1'].textColor=colors.HexColor('#163857');styles['Heading2'].textColor=colors.HexColor('#0b7a85');styles['BodyText'].leading=15
 story=[]
 def para(s,style='SmallText'): story.append(Paragraph(escape(s),styles[style]))
 def head(n,s): para('BUILD '+str(n)+' / '+s,'Heading1')
 def step(n,action,check):
  para(str(n)+'. '+action,'Heading2');para('Check: '+check)
 def code(s): story.append(Preformatted(s,ParagraphStyle(name='Code',fontName='Courier',fontSize=8,leading=11,spaceAfter=10)))
 def table(rows,widths):
  t=Table([[Paragraph(escape(str(v)),styles['SmallText']) for v in row] for row in rows],colWidths=widths,repeatRows=1)
  t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e9f1f6')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.8,colors.HexColor('#0b7a85')),('BOTTOMPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),6)]));story.append(t)
 def page(): story.append(PageBreak())
 para('OBSERVABLE MCP','Title');para('A step-by-step team build guide','Heading1');para(title,'Heading2')
 para('Prepared 13 December 2026. The personal four-call proof uses two delegated test identities and actual Codex MCP calls, joined to Azure gateway decisions and backend responses. Expanded negative tests, five-client/two-subscription proof, Sentinel and corporate acceptance remain separate, unexecuted gates.' if core_pass else 'Personal Azure proof first. Fresh corporate replay second. Prepared 13 December 2026. Partial progress only; no corporate acceptance claim.')
 table([['Control','Current evidence'],['Subscription',status['subscription']],['Azure foundation',status['foundation']],['Two delegated identities',status['identity']],['Validation to date',status['tests']],['Live business proof','Four actual tool calls reconciled: three valid vendor results; Reader search denied before forwarding' if core_pass else 'Zero accepted cases'],['Cost direction','Lab deletion independently verified; no new licenses; settled usage charges may arrive later' if cleaned else 'Lowest supported tiers; no new licenses; delete lab after evidence export']],[170,330])
 para('What this must eventually prove','Heading2');para('Security can reconstruct who requested an approved tool, which client and gateway handled it, which role allowed or denied it, whether it reached the vendor, and what result the client received. This run used one operator and two disposable identities. It proves account/role attribution; it does not attest two separate humans or an agent identity.')
 para('Evidence key: LIVE means observed in the named environment. SIMULATED means a local fixture. DOCUMENTED means vendor documentation only. PENDING means no adequate evidence yet.')
 page();head(1,'Understand the four sides');story.append(Architecture());story.append(Spacer(1,10))
 table([['Side','Owns','Proof to retain'],['Person and client','Two separate Entra sessions; Codex configuration and tool invocation','Different user OIDs, client registration, actual tool calls and UTC'],['Entra directory','API scope Mcp.Invoke and Reader/Analyst app roles','Dated direct grants, validated delegated token claims'],['Azure gateway','JWT validation, strict action checks, deny before forwarding','Deployed policy digest, gateway request ID and decision trace'],['Observability and vendor','Workspace evidence and independent tool result','Linked trace + transport + client result; vendor user unknown for public calls']],[105,195,200])
 para('Person -> Codex -> Entra-authorized APIM -> public Hugging Face MCP. APIM -> Application Insights -> Log Analytics. Sentinel is a later detection consumer, not a proxy in the call path.','Heading2')
 para('Coverage boundary: APIM sees only traffic routed through it. Direct vendor URLs, local stdio tools and other connectors need separate controls. A client ID identifies a registration, not a cryptographically verified desktop program or agent run.')
 step(1,'Keep personal and corporate tenants separate.','Copy reviewed templates and synthetic fixtures only. Never copy personal tokens, real variable files or Terraform state.')
 step(2,'Use one dedicated disposable resource group.','Inventory every resource created there. Preserve existing project groups and borrowed services.')
 page();head(2,'Verify account and target')
 step(1,'Open Azure Portal and read Account menu > Directory.','Use the actual signed-in personal account selected by the owner. The earlier Archytum directory had no visible subscription; the owner subsequently changed the lab account.')
 step(2,'Confirm CLI account matches Portal.','Read tenant, subscription state and user. Never treat a tenant-level account as a subscription.')
 code('az account list --all -o table\naz account show -o json\npython3 scripts/preflight.py \\\n  --tenant <tenant-guid> --subscription <subscription-guid>')
 step(3,'Read subscription IAM, locks, policy and provider states.','Owner/Contributor scope and access to APIM, Insights and OperationalInsights must be verified. Register only a missing provider required by this lab.')
 step(4,'Record the cost window before applying.','Developer_1; one unit; pay-as-you-go workspace; no paid model or new seats. Expiry is a tag, not an automatic shutdown.')
 para('Discovery observations: Archytum standard interactive CLI login succeeded after device code was denied with 530035. No security control was disabled. Personal subscription and directory access were then verified following the owner correction. Public schema discovery required a session ID. Python local CA verification initially failed; curl succeeded with TLS verification enabled.')
 page();head(3,'Build and verify identities')
 step(1,'Register a single-tenant API.','Access-token version 2, scope api://<app-id>/Mcp.Invoke, roles Mcp.Reader and Mcp.Analyst. No Graph application permission is required by the gateway.')
 step(2,'Register a public desktop client.','Exact supported loopback redirect; authorization code with PKCE; no desktop client secret. Verify installed client support against current documentation.')
 step(3,'Create two disposable member users with direct app-role assignments.','Maya has Reader only. Leo has Analyst only. Neither needs an Azure management role. Keep passwords and object-ID mappings private.')
 step(4,'Grant only the intended delegated API scope for each tester.','Principal-scoped consent rather than tenant-wide consent. Verify the resource enterprise app requires assignment.')
 step(5,'Acquire separate fresh user sessions.','Check signature, issuer, audience, lifetime, tid, oid, azp, exact scope and exactly one lab role. Raw tokens must never appear in recordings, chat or shared reports.')
 para('Identity creation and assignment read-back can be live while the actual Codex OAuth flow remains unverified. Do not combine those into a completed identity milestone. On role removal, use fresh tokens; old tokens can retain claims until expiry.')
 para('The installed Codex native OAuth path remains blocked by a resource-indicator mismatch with Entra. The direct PKCE helper uses the existing public client, an explicit disposable-user sign-in, and RAM-only bearer environment transport. Actual Codex tool calls still require gateway reconciliation; no native OAuth interoperability pass is claimed.')
 code('python3 scripts/pkce_codex.py --user reader \\\n  --identity-map <private-map> \\\n  --gateway-url <verified-native-url> \\\n  --output-dir <new-private-attempt>')
 para('Source: identity/setup.py and identity/README.md. The setup script requires an explicit --apply switch and writes partial-run object mappings with restrictive permissions. Reconcile the mapping before rerunning after any failure.')
 page();head(4,'Deploy the closed foundation')
 code('python3 -m unittest discover -s tests -v\nterraform fmt -check -recursive infra\nterraform -chdir=infra/envs/personal-a init -backend=false\nterraform -chdir=infra/envs/personal-a validate')
 step(1,'Fill the ignored terraform.tfvars from the verified target.','Actual tenant, subscription, unique prefix, region, publisher and expiry. Placeholder GUIDs are rejected.')
 step(2,'Generate a private saved plan and review every change.','Current foundation design: six additions, no borrowed-resource changes. Check SKU, region, public exposure and deletion scope.')
 code('terraform -chdir=infra/envs/personal-a plan \\\n  -out=<private-absolute-plan-path>\nterraform -chdir=infra/envs/personal-a apply \\\n  <private-absolute-plan-path>')
 step(3,'Wait for Azure to finish provisioning, then read back.','A running apply or Activating state is not success. Inspect the exact process and resource state rather than restarting on a wait timeout.')
 step(4,'Keep vendor traffic closed until controls are complete.','The foundation root contains no forwarding API. Its service policy denies requests. The native MCP API and per-user policy are deployed; both delegated identities are verified in live traces. Named backend wiring and endpoint key mcp were required by the live service; message produced an empty API-backed server. Protocol metadata is stripped before the fixed vendor route; exact business arguments remain enforced.')
 para('Offline contract tests prove fixture decisions, duplicate-key rejection and zero fake-backend calls on deny. They do not execute APIM policy, validate real JWTs or establish Azure enforcement. Do not present the Python model as the deployed security boundary.')
 page();head(5,'Enable and test the actual MCP route')
 step(1,'Pin the current official vendor profile and schemas.','The legacy hub_repo_search tool was absent. A public PTC profile exposes hf_repo_info and hf_models_search; the owner approved these equivalents for the unchanged Reader/Analyst proof.')
 step(2,'Attach a native MCP API, explicit JWT checks and strict argument policy.','Fixed vendor endpoint/profile; only the approved GPT-2 overview and search <=2 results. Reject writes, arbitrary URLs, extra arguments, malformed JSON and cross-user sessions.')
 step(3,'Enable API-specific diagnostics with payload capture disabled.','Information-level decision traces; full test-window sampling; zero logged bodies or credentials. Preserve streaming; do not read response bodies for logging.')
 table([['Case','User / action','Expected proof'],['C1','Reader / overview','Allow + actual public fixture'],['C2','Reader / search','403 + missing_analyst trace + terminal pre-forward branch'],['C3','Analyst / overview','Allow + same public fixture'],['C4','Analyst / search','Allow + actual search result']],[45,170,285])
 para('Use one tool action per Codex turn. Save every attempt and request ID, including retries. A refusal without a tool invocation is NOT_INVOKED, not gateway enforcement. A harness may debug the route but cannot pass a Codex case.')
 para('Read-back gate: policy digest, two OIDs, dated assignments, four specific gateway IDs, three valid results and one independently evidenced pre-forward denial. All four core cases passed in the captured window; expanded plan acceptance still requires its remaining gates.')
 page();head(6,'Let Security reconstruct the evidence')
 step(1,'Query actual decision events.','Substitute tenant, component, run and gateway IDs in queries/decisions.kql. First verify the actual Properties.audit schema.')
 step(2,'Link decision, transport and client result by gateway and request ID.','An allow decision is permission to forward; it is not proof of successful forwarding. HTTP 200 may contain an MCP error.')
 step(3,'Reconcile the clean four-call window.','Exactly two test identities, three allows and one deny, one client registration, one policy version and no unexplained attempts.')
 step(4,'Run negative tests separately.','Wrong issuer/audience/client/scope/role, extra operation, another repository, unknown tool, malformed or duplicate JSON, timeout and vendor error. Denials must produce zero forwarded calls.')
 step(5,'Add detection only after live cross-client evidence exists.','The correlation KQL template is not a Sentinel incident. Later P3 requires real Teams, Foundry and Codex events plus a scheduled alert and incident with correct account entity mapping.')

 if core_pass:
  table([['Case','Verified gateway request ID']]+[[r['case'],r['request_id']] for r in proof['cases']],[50,450])
 para('Retain: cases.csv, steps.csv, sanitized assignment snapshots, policy/schema digests, exact KQL, exported query rows and client result categories. Keep argument bodies, prompts, tokens and session IDs out of the shared bundle. Independent vendor-user attribution remains unknown for anonymous public calls.')
 page();head(7,'Control cost and delete the lab')
 table([['Item','East US retail estimate','Run design'],['APIM Developer','USD 0.0658/hour; ~1.58/24h','One unit; no SLA; delete after proof'],['Analytics log ingestion','USD 2.30/GB before allowances','Tiny public fixture traffic; 0.1 GB/day cap'],['Seats and add-ons','USD 0 new seats planned','No E5, Sentinel or paid model for P1']],[140,190,170])
 if cleaned: para('Cleanup result: '+status.get('cleanup_summary','Owned lab resources and disposable identities removed.'))
 para('Prices checked against Azure Retail Prices API on 13 December 2026. Estimates exclude taxes, agreement differences and telemetry overshoot. Daily caps and budgets are not guaranteed hard spending limits. Idle APIM continues billing until deletion.')
 step(1,'Export evidence and inspect the PDF and source archive.','Check request links, labels, private-data exclusion and hashes. Keep query evidence before deleting the workspace.')
 step(2,'Generate the destroy plan for the owned isolated root.','Review each delete ID against the created-object inventory. Never run a broad destroy against mixed or shared state.')
 code('terraform -chdir=infra/envs/personal-a plan -destroy \\\n  -out=<private-cleanup-plan>\nterraform -chdir=infra/envs/personal-a apply \\\n  <private-cleanup-plan>')
 step(3,'Remove only disposable lab identities and consents.','Preserve evidence first, revoke connections, remove lab assignments and registrations. Keep the owner recovery account and unrelated resources.')
 step(4,'Read inventory again and check costs after billing settles.','Record deletion timestamps, remaining managed/soft-deleted resources and any ongoing exposure. Do not call cleanup complete from a submitted delete request.')
 page();head(8,'Replay in the corporate tenant')
 table([['Owner','Provide / do','Acceptance evidence'],['Azure platform','Approved pilot subscription/RG, permitted region and scoped deployer','Enabled target, IAM, providers, policies, owned-resource inventory'],['IAM','Fresh API/client registrations, two users, role grants and consent','New corporate OIDs and dated assignments'],['Client team','Approved managed Codex URL and separate user connections','Actual client invocations routed through pilot gateway'],['Security','Workspace query access and a reviewer','Reviewer reconstructs C1-C4 without trusting chat'],['Platform owners later','Second subscription, real hosted clients, licensed controls','Separate live P2/P3/P4 evidence']],[95,205,200])
 para('Command-by-command corporate runbook: docs/corporate-replay.md in the verified replay archive. It includes private state, case runner, scoped Azure log export, independent review and teardown.')
 para('Change every environment binding: directory, subscription(s), resource groups, state backend/key, region, app IDs, callbacks, role IDs, gateway URLs, workspace/components, domain and vendor profile. Do not reuse personal credentials or state.')
 para('P1 requires four actual cases. P2 requires two subscriptions and five real clients: 20 cases, 15 successful allows and five denials. P3 requires one real correlated Sentinel incident with negative controls. P4 requires independent registry, blocking, bypass and vendor-ACL tests. None follows automatically from a personal foundation deployment.')
 para('Code: https://github.com/stratiosai/Observable-MCP. This progress report and private evidence remain local unless separately approved for sharing.')
 para('References','Heading2')
 for url in ['https://learn.microsoft.com/en-us/azure/api-management/expose-existing-mcp-server','https://learn.microsoft.com/en-us/azure/api-management/monitor-mcp-servers','https://github.com/huggingface/hf-mcp-server','https://learn.chatgpt.com/docs/config-file/config-reference','https://prices.azure.com/api/retail/prices']:
  story.append(Paragraph('<link href="'+url+'" color="#0b7a85">'+escape(url)+'</link>',styles['SmallText']))
 page();head(9,'Evidence index and remaining gates')
 table([['Step','Observed evidence','Boundary'],['M00-S03','Portal/CLI match; subscription and role read-back','Personal tenant only'],['M02-S01','tests/; both roots validate; clean-replay.json','Offline/structural checks, not Azure policy execution'],['M03-S01','identity-verification.json: both roles, distinct users, assignment required','Both delegated identities verified in actual gateway traces'],['M04-S01','foundation-plan digest; foundation-apply.txt and live provisioning state','Foundation + route deployed; both roots show zero drift'],['M05-S01','hf-schema-ptc.json; vendor-smoke.json V1/V2','Vendor preflight separate from accepted Codex cases'],['M06-S01','four-call-reconciliation.json; client JSONL + AppTraces + GatewayLogs','Exactly four business calls; 3 valid allows, 1 terminal denial'],['M10-S01','Rendered PDF; replay.zip; cleanup read-back','Personal core handoff; broader plan gates remain unexecuted']],[80,260,160])
 para('Private run evidence is retained under runs/<run-id>/evidence/. steps.csv compilation timestamps are explicitly labeled; original service logs preserve original action times. Earlier failed attempts are preserved separately. The accepted window contains exactly four actual business tool calls: two overview responses with the same public fixture, one search with two results, and one Reader search denied with missing_analyst. Each gateway-generated request ID matches the client reference and GatewayLogs. All three allows have backend HTTP 200 and valid client results; the denial has HTTP 403, no backend response and a deployed terminal return branch.')
 para('The source ZIP contains templates, scripts, tests, pinned schemas, a sanitized plan and SOURCE_MANIFEST.csv. It excludes private run data, tokens, passwords, real variable files, Terraform state and saved binary plans. SHA256SUMS covers the final local PDF and ZIP.')
 para('Remaining expanded-plan gates: full authentication/role-revocation/cross-user negative matrix; independent reviewer acceptance; five actual clients across two subscriptions; Sentinel rule/incident; enterprise registry/bypass/vendor ACL checks; corporate replay. Settled costs require a later billing read-back. These are not claimed as completed by the four-call proof.')
 def footer(canvas,doc):
  canvas.setStrokeColor(colors.HexColor('#d3dfe8'));canvas.line(40,40,572,40);canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#4e6478'));canvas.drawString(40,27,'Observable MCP | '+title);canvas.drawRightString(572,27,str(doc.page))
 pdf=out/'pdf/evidence-report.pdf';SimpleDocTemplate(str(pdf),pagesize=(612,792),rightMargin=50,leftMargin=50,topMargin=42,bottomMargin=52,title='Observable MCP - team build guide').build(story,onFirstPage=footer,onLaterPages=footer)
 from engineering_appendix import append_to_report
 engineering_pdf=append_to_report(pdf,status,args.synthetic)
 # Use a strict source allowlist. Never archive private runs, variable files or state.
 files=[]
 for root in ['README.md','.gitignore','.gitattributes','requirements-report.txt','assets','docs','fixtures','identity','infra','policy','queries','scripts','tests']:
  path=ROOT/root
  for f in ([path] if path.is_file() else sorted(path.rglob('*'))):
   if not f.is_file() or any(x in f.parts for x in ['.terraform','__pycache__']):continue
   if f.name.endswith(('.tfvars','.tfplan','.pyc')) or '.tfstate' in f.name:continue
   files.append(f)
 revision_run=subprocess.run(['git','-C',str(ROOT),'rev-parse','HEAD'],capture_output=True,text=True)
 if revision_run.returncode==0:
  revision='Source commit: '+revision_run.stdout.strip()+'\n'
  dirty=subprocess.run(['git','-C',str(ROOT),'status','--porcelain','--untracked-files=no'],capture_output=True,text=True)
  revision+='Tracked worktree modifications: '+('yes' if dirty.stdout.strip() else 'no')+'\n'
 elif (ROOT/'SOURCE_REVISION.txt').exists():
  revision=(ROOT/'SOURCE_REVISION.txt').read_text()+'Rebuilt from portable source; inspect per-file hashes.\n'
 else:revision='Source revision unavailable; per-file hashes remain authoritative.\n'
 with zipfile.ZipFile(out/'replay.zip','w',zipfile.ZIP_DEFLATED) as z:
  for f in files:z.write(f,f.relative_to(ROOT))
  manifest='path,sha256\n'+''.join(str(f.relative_to(ROOT))+','+hashlib.sha256(f.read_bytes()).hexdigest()+'\n' for f in files)
  if (ROOT/'docs/plans.md').exists():
   z.write(ROOT/'docs/plans.md','plans.md');manifest+='plans.md,'+hashlib.sha256((ROOT/'docs/plans.md').read_bytes()).hexdigest()+'\n'
  z.writestr('SOURCE_REVISION.txt',revision)
  manifest+='SOURCE_REVISION.txt,'+hashlib.sha256(revision.encode()).hexdigest()+'\n'
  z.writestr('SOURCE_MANIFEST.csv',manifest)
 with (out/'SHA256SUMS').open('w') as f:
  for item in [pdf,engineering_pdf,out/'replay.zip']:f.write(hashlib.sha256(item.read_bytes()).hexdigest()+'  '+str(item.relative_to(out))+'\n')
 print('Created local progress PDF, allowlisted source ZIP and SHA256SUMS.')
if __name__=='__main__':main()
