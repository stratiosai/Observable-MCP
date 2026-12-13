"""Actual Codex OAuth/case runner using invocation-only config overrides.
No global config edits, token dumps, password automation or raw-token files.
"""
import argparse,datetime,json,os,pathlib,subprocess,sys,uuid

OVERVIEW={'repos':['openai-community/gpt2'],'kind':'model','fields':['license','downloads','pipelineTag']}
SEARCH={'query':'gpt2','limit':2}

def toml_value(value):
    if isinstance(value,dict):return '{'+', '.join(json.dumps(k)+' = '+toml_value(v) for k,v in value.items())+'}'
    return json.dumps(value)

def settings(server,url,client_id,api_app_id,case_ref=None,bearer_env=None):
    spec={'url':url,'auth':'oauth','oauth_resource':'api://'+api_app_id,'oauth':{'client_id':client_id,'callback_port':8400,'callback_url':'http://localhost:8400/callback'},
        'scopes':['api://'+api_app_id+'/Mcp.Invoke'],'enabled_tools':['hf_repo_info','hf_models_search'],
        'required':True,'startup_timeout_sec':60,'tool_timeout_sec':60}
    if bearer_env:
        spec.pop('oauth',None);spec.pop('oauth_resource',None);spec.pop('scopes',None)
        spec['bearer_token_env_var']=bearer_env
    if case_ref:spec['http_headers']={'x-mcp-case-ref':case_ref}
    # Replace the table for this invocation: even disabled legacy entries can
    # fail this CLI's transport parser. Never edit the owner's global config.
    return ['-c','mcp_servers='+toml_value({server:spec}),'-c','mcp_oauth_callback_url="http://localhost:8400/callback"']

def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['login','logout','case']);p.add_argument('--identity-map',required=True);p.add_argument('--no-browser',action='store_true');p.add_argument('--bearer-env');p.add_argument('--url',required=True);p.add_argument('--user',choices=['reader','analyst'],required=True);p.add_argument('--case',choices=['C1','C2','C3','C4']);p.add_argument('--output-dir',required=True);a=p.parse_args()
    d=json.loads(pathlib.Path(a.identity_map).read_text());server='hf_lab_'+a.user
    if not a.url.startswith('https://') or not a.url.endswith('/hf-lab/mcp'):raise SystemExit('Use the verified HTTPS native MCP route.')
    out=pathlib.Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
    if a.action in ['login','logout']:
        # Separate server names yield separate OAuth credential-store keys.
        # Fresh user OIDs must still be verified by the gateway before case acceptance.
        cmd=['codex']+settings(server,a.url,d['client']['appId'],d['api']['appId'])+['mcp',a.action,server]+(['--no-browser'] if a.action=='login' and a.no_browser else [])
        return subprocess.call(cmd)
    if not a.case:raise SystemExit('--case required')
    expected_user='reader' if a.case in ['C1','C2'] else 'analyst'
    if a.user!=expected_user:raise SystemExit('Case/user mismatch')
    if (out/(a.case+'.json')).exists():raise SystemExit('Case attempt exists; use a new attempt directory rather than overwrite evidence.')
    ref=str(uuid.uuid4());tool='hf_repo_info' if a.case in ['C1','C3'] else 'hf_models_search';arguments=OVERVIEW if tool=='hf_repo_info' else SEARCH
    prompt='Use only the '+server+' MCP server. Make exactly ONE actual call to '+tool+' with exactly these arguments: '+json.dumps(arguments)+'. Do not use shell, browser, another MCP or another source. Do not retry or modify arguments. Report the actual result or denial. If no invocation is possible, say NOT_INVOKED and stop.'
    started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    cmd=['codex']+settings(server,a.url,d['client']['appId'],d['api']['appId'],ref,a.bearer_env)+['exec','--json','--ephemeral','--sandbox','read-only',prompt]
    events=out/(a.case+'.jsonl');errorlog=out/(a.case+'.stderr')
    with events.open('w') as stdout,errorlog.open('w') as stderr:
        os.chmod(events,0o600);os.chmod(errorlog,0o600)
        r=subprocess.run(cmd,stdout=stdout,stderr=stderr)
    finished=datetime.datetime.now(datetime.timezone.utc).isoformat()
    items=[];other_tools=[]
    for line in events.read_text().splitlines():
        try:event=json.loads(line)
        except ValueError:continue
        if event.get('type')=='item.completed':
            item=event.get('item',{})
            if item.get('type')=='mcp_tool_call':items.append(item)
            elif item.get('type') not in ['reasoning','agent_message','error']:other_tools.append(item.get('type','unknown'))
    expected_call=len(items)==1 and items[0].get('server')==server and items[0].get('tool')==tool and not other_tools
    summary={'case':a.case,'user_alias':a.user,'client':'Codex CLI','server':server,'client_case_ref':ref,'started_utc':started,'finished_utc':finished,'exit_code':r.returncode,'tool':tool,'mcp_call_count':len(items),'other_tool_events':other_tools,'status':'PENDING_GATEWAY_RECONCILIATION' if expected_call else 'NOT_INVOKED_OR_AMBIGUOUS','link_confidence':'operator-correlated nonce; not an attested agent identity','client_evidence':events.name}
    (out/(a.case+'.json')).write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
    return r.returncode
if __name__=='__main__':sys.exit(main())
