"""Read-only anonymous MCP discovery; session identifier remains in memory."""
import json, subprocess, tempfile, pathlib, hashlib, argparse
ENDPOINT='https://huggingface.co/mcp?bouquet=openai'
def call(message, session=None):
    with tempfile.TemporaryDirectory() as d:
        h=pathlib.Path(d)/'headers'; b=pathlib.Path(d)/'body'
        cmd=['curl','--fail-with-body','--silent','--show-error','--max-time','30',ENDPOINT,'-D',str(h),'-o',str(b),'-H','Content-Type: application/json','-H','Accept: application/json, text/event-stream','-H','MCP-Protocol-Version: 2025-06-18','--data',json.dumps(message)]
        if session: cmd += ['-H','Mcp-Session-Id: '+session]
        r=subprocess.run(cmd,capture_output=True,text=True)
        headers=h.read_text() if h.exists() else ''
        sid=next((line.split(':',1)[1].strip() for line in headers.splitlines() if line.lower().startswith('mcp-session-id:')),session)
        body=b.read_text() if b.exists() else ''
        if r.returncode: raise RuntimeError('MCP HTTP failure: '+body[:500])
        return (json.loads(body) if body else {}),sid
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--profile',choices=['default','openai','search','all','ptc'],default='openai'); args=parser.parse_args()
    ENDPOINT='https://huggingface.co/mcp'+('' if args.profile=='default' else '?bouquet='+args.profile)
    init,sid=call({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'archytum-schema-discovery','version':'0.1'}}})
    call({'jsonrpc':'2.0','method':'notifications/initialized'},sid)
    tools,sid=call({'jsonrpc':'2.0','id':2,'method':'tools/list'},sid)
    selected=[t for t in tools.get('result',{}).get('tools',[]) if t['name'] in ['hub_repo_details','hub_repo_search','hf_repo_search','hf_repo_details','hf_fs','hf_models_search','hf_repo_info']]
    print('Available:',[t['name'] for t in tools.get('result',{}).get('tools',[])])
    snapshot={'endpoint':ENDPOINT,'protocolVersion':init['result']['protocolVersion'],'serverInfo':init['result']['serverInfo'],'tools':selected,'availableTools':[t['name'] for t in tools.get('result',{}).get('tools',[])],'searchAvailable':any(t['name'] in ['hub_repo_search','hf_models_search'] for t in selected)}
    p=pathlib.Path('fixtures/hf-schema-'+args.profile+'.json'); p.write_text(json.dumps(snapshot,indent=2)+'\n')
    print(p,hashlib.sha256(p.read_bytes()).hexdigest()); print(json.dumps(selected,indent=2))
