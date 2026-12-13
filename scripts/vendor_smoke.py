"""Explicit live anonymous vendor checks, separate from gateway/Codex cases."""
import json,hashlib,pathlib
import discover_hf as hf
hf.ENDPOINT='https://huggingface.co/mcp?bouquet=ptc'
init,sid=hf.call({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'observable-mcp-vendor-preflight','version':'0.1'}}})
hf.call({'jsonrpc':'2.0','method':'notifications/initialized'},sid)
checks=[]
for n,(name,args) in enumerate([('hf_repo_info',{'repos':['openai-community/gpt2'],'kind':'model','fields':['license','downloads','pipelineTag']}),('hf_models_search',{'query':'gpt2','limit':2})],10):
 d,sid=hf.call({'jsonrpc':'2.0','id':n,'method':'tools/call','params':{'name':name,'arguments':args}},sid)
 r=d.get('result',{}); structured=r.get('structuredContent',{})
 ok='error' not in d and not r.get('isError',False)
 if not structured:
  for item in r.get('content',[]):
   if item.get('type')=='text':
    try:structured=json.loads(item['text']);break
    except ValueError:pass
 count=structured.get('returnedCount') if isinstance(structured,dict) else None
 if name=='hf_repo_info': ok=ok and count==1 and structured.get('errorCount')==0
 else: ok=ok and isinstance(count,int) and 0<count<=2
 checks.append({'case':'V'+str(n-9),'route':'DIRECT_VENDOR_NOT_AZURE','tool':name,'pass':ok,'returnedCount':count,'isError':r.get('isError',False),'response_sha256':hashlib.sha256(json.dumps(d,sort_keys=True).encode()).hexdigest()})
p=pathlib.Path('runs/20261213-archytum/evidence/vendor-smoke.json');p.write_text(json.dumps(checks,indent=2)+'\n');print(json.dumps(checks,indent=2))
if not all(c['pass'] for c in checks):raise SystemExit('Vendor smoke check failed; do not count a successful business proof.')
