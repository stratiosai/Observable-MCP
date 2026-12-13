"""Delegated Entra PKCE sign-in and actual Codex cases, with RAM-only tokens.

Workaround for the installed Codex client's incompatible resource indicator.
Not a replacement for the actual Codex calls or gateway evidence reconciliation.
"""
import argparse,base64,datetime,hashlib,hmac,http.server,json,os,pathlib,re,secrets,subprocess,sys,time,urllib.parse,uuid,select

TOKEN_ENV='MCP_PILOT_ACCESS_TOKEN'
def challenge(verifier):return base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()
def guid(value):return str(uuid.UUID(value))
def precheck_claims(token,expected_user,api_id,tenant,role):
    # Sanity check only. The gateway is responsible for signature/issuer/lifetime
    # verification. Never grant access from a locally decoded unvalidated JWT.
    parts=token.split('.')
    if len(parts)!=3:raise ValueError('Invalid token shape')
    claims=json.loads(base64.urlsafe_b64decode(parts[1]+'='*(-len(parts[1])%4)))
    if claims.get('oid')!=expected_user or claims.get('tid')!=tenant or claims.get('aud')!=api_id:raise ValueError('Wrong test identity, tenant or API audience')
    if claims.get('roles')!=[role] or 'Mcp.Invoke' not in claims.get('scp','').split():raise ValueError('Wrong role or delegated scope')
    if claims.get('exp',0)<=time.time():raise ValueError('Expired token')
    return claims

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--identity-map',required=True);parser.add_argument('--user',choices=['reader','analyst'],required=True);parser.add_argument('--gateway-url',required=True);parser.add_argument('--output-dir',required=True);parser.add_argument('--login-only',action='store_true');parser.add_argument('--reuse-session',action='store_true',help='Reuse an existing approved browser session; expected OID/role checks remain mandatory');parser.add_argument('--interactive',action='store_true',help='Keep token only in RAM for explicit case retries until exit/expiry');args=parser.parse_args()
    mapping=json.loads(pathlib.Path(args.identity_map).read_text());tenant=guid(mapping['tenant']);client=guid(mapping['client']['appId']);api=guid(mapping['api']['appId']);user=next(u for u in mapping['users'] if u['alias']==args.user)
    target=urllib.parse.urlsplit(args.gateway_url)
    expected_host=mapping['prefix']+'-apim.azure-api.net'
    if target.scheme!='https' or target.hostname!=expected_host or target.path!='/hf-lab/mcp' or target.query or target.fragment or target.username:raise SystemExit('Gateway must match the verified disposable lab prefix and native route.')
    out=pathlib.Path(args.output_dir);out.mkdir(parents=True,exist_ok=True);os.chmod(out,0o700)
    if (out/'pkce-status.json').exists():raise SystemExit('Attempt output already exists; use a new attempt directory.')
    verifier=secrets.token_urlsafe(48);state=secrets.token_urlsafe(32);redirect='http://localhost:8400/callback';result={}
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def do_GET(self):
            uri=urllib.parse.urlsplit(self.path);query=urllib.parse.parse_qs(uri.query)
            valid=uri.path=='/callback' and len(query.get('state',[]))==1 and hmac.compare_digest(query['state'][0],state)
            if not valid:self.send_response(400);self.end_headers();self.wfile.write(b'Callback rejected.');return
            if query.get('error'):result['error']='authorization_declined'
            elif len(query.get('code',[]))==1:result['code']=query['code'][0]
            else:result['error']='missing_authorization_code'
            self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b'<h2>Sign-in received.</h2><p>Return to the assistant. Do not copy the callback URL.</p>')
    server=http.server.HTTPServer(('127.0.0.1',8400),Handler);server.timeout=1
    params={'client_id':client,'response_type':'code','redirect_uri':redirect,'response_mode':'query','scope':'api://'+api+'/Mcp.Invoke','code_challenge':challenge(verifier),'code_challenge_method':'S256','state':state,'prompt':'none' if args.reuse_session else 'login','login_hint':user['upn']}
    url='https://login.microsoftonline.com/'+tenant+'/oauth2/v2.0/authorize?'+urllib.parse.urlencode(params)
    authfile=out/'authorization-url.txt';authfile.write_text(url);os.chmod(authfile,0o600)
    print('Private authorization URL saved. Waiting for the designated '+args.user+' sign-in; no password or callback code is logged.',flush=True)
    deadline=time.monotonic()+600
    try:
        while not result and time.monotonic()<deadline:server.handle_request()
    finally:server.server_close()
    status={'user_alias':args.user,'auth_method':'delegated Entra authorization code + PKCE helper','native_codex_oauth':'BLOCKED_RESOURCE_INDICATOR_INTEROPERABILITY','token_storage':'RAM only; child environment; never written to evidence','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    if 'code' not in result:
        status['status']=result.get('error','AUTH_TIMEOUT');(out/'pkce-status.json').write_text(json.dumps(status,indent=2));print(status['status']);return 1
    body=urllib.parse.urlencode({'client_id':client,'grant_type':'authorization_code','code':result.pop('code'),'redirect_uri':redirect,'code_verifier':verifier,'scope':'api://'+api+'/Mcp.Invoke'})
    # Secret values travel over stdin, not process arguments or stdout.
    request=subprocess.run(['curl','--silent','--show-error','--fail-with-body','--max-time','30','https://login.microsoftonline.com/'+tenant+'/oauth2/v2.0/token','-H','Content-Type: application/x-www-form-urlencoded','--data-binary','@-'],input=body,capture_output=True,text=True)
    body='';verifier=''
    try:response=json.loads(request.stdout)
    except ValueError:response={}
    if request.returncode or 'access_token' not in response:
        status['status']='TOKEN_EXCHANGE_FAILED';status['error_class']=response.get('error','transport_or_invalid_response');(out/'pkce-status.json').write_text(json.dumps(status,indent=2));print(status['status']+' ('+status['error_class']+')');return 1
    token=response.pop('access_token');response.clear();request=None
    role='Mcp.Reader' if args.user=='reader' else 'Mcp.Analyst'
    try:claims=precheck_claims(token,user['id'],api,tenant,role)
    except ValueError as error:
        status['status']='TOKEN_SANITY_CHECK_FAILED';status['reason']=str(error);(out/'pkce-status.json').write_text(json.dumps(status,indent=2));token='';print(status['status']+': '+str(error));return 1
    status['status']='TOKEN_ACQUIRED_GATEWAY_VERIFICATION_PENDING';status['expected_user_match']=True;status['expected_role']=role;status['expires_utc']=datetime.datetime.fromtimestamp(claims['exp'],datetime.timezone.utc).isoformat();(out/'pkce-status.json').write_text(json.dumps(status,indent=2)+'\n')
    print('Designated user token acquired. Signature, effective gateway identity and business outcomes still require gateway evidence.',flush=True)
    if args.login_only:token='';return 0
    environment=os.environ.copy();environment[TOKEN_ENV]=token
    cases=['C1','C2'] if args.user=='reader' else ['C3','C4'];script=pathlib.Path(__file__).with_name('codex_pilot.py')
    attempt=0
    while True:
      for case in cases:
          print('Running actual Codex case '+case,flush=True)
          command=[sys.executable,str(script),'case','--user',args.user,'--case',case,'--identity-map',args.identity_map,'--url',args.gateway_url,'--output-dir',str(out/('cases' if attempt==0 else 'cases-retry-'+str(attempt))),'--bearer-env',TOKEN_ENV]
          run=subprocess.run(command,env=environment,stdin=subprocess.DEVNULL)
          # A nonzero CLI exit may reflect a denial; retain it and reconcile rather
          # than silently count success or retry the business call.
          if run.returncode:print('Case '+case+' returned a nonzero CLI status; preserve and inspect the evidence.',flush=True)
      if not args.interactive or time.time() >= claims['exp']-60:break
      print('Token held in RAM. Enter retry for another recorded two-case attempt, or exit. No automatic retries.',flush=True)
      remaining=max(0,claims['exp']-time.time()-60)
      if not select.select([sys.stdin],[],[],remaining)[0]:break
      if sys.stdin.readline().strip() != 'retry':break
      attempt+=1
    environment.pop(TOKEN_ENV,None);token=''
    print('User case attempts finished. No case is accepted until gateway/client reconciliation.',flush=True);return 0
if __name__=='__main__':sys.exit(main())
