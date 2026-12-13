"""Reconcile four actual Codex calls with identity, decision and gateway exports.
Fails closed on missing rows or conflicts. Never turns initialization into a case.
"""
import argparse,json,pathlib,hashlib
from codex_pilot import OVERVIEW,SEARCH

def main():
 p=argparse.ArgumentParser();p.add_argument('--identity-map',required=True);p.add_argument('--reader-dir',required=True);p.add_argument('--analyst-dir',required=True);p.add_argument('--traces',required=True);p.add_argument('--gateway',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 mapping=json.loads(pathlib.Path(a.identity_map).read_text());traces=json.loads(pathlib.Path(a.traces).read_text());gateways=json.loads(pathlib.Path(a.gateway).read_text());audits=[]
 for r in traces:
  v=r['a'];v=json.loads(v) if isinstance(v,str) else v;audits.append((r['Message'],v))
 rows=[];versions=set();overviews=[];chosen_refs=set()
 for case in ['C1','C2','C3','C4']:
  alias='reader' if case in ['C1','C2'] else 'analyst';root=pathlib.Path(a.reader_dir if alias=='reader' else a.analyst_dir);summary=json.loads((root/(case+'.json')).read_text());ref=summary['client_case_ref'];chosen_refs.add(ref)
  assert summary['mcp_call_count']==1 and not summary['other_tool_events'],case+': client invocation ambiguous'
  calls=[x['item'] for l in (root/(case+'.jsonl')).read_text().splitlines() if (x:=json.loads(l)).get('type')=='item.completed' and x.get('item',{}).get('type')=='mcp_tool_call'];assert len(calls)==1
  call=calls[0];tool='hf_repo_info' if case in ['C1','C3'] else 'hf_models_search';assert call['tool']==tool and call['arguments']==(OVERVIEW if tool=='hf_repo_info' else SEARCH)
  decisions=[v for msg,v in audits if msg=='mcp.decision' and v.get('method')=='tools/call' and v.get('clientCaseRef')==ref];assert len(decisions)==1,case+': decision missing or conflicting'
  d=decisions[0];user=next(u for u in mapping['users'] if u['alias']==alias);assert d['userOid']==user['id'] and d['tid']==mapping['tenant'] and d['clientId']==mapping['client']['appId']
  assert d['roles']==['Mcp.Reader' if alias=='reader' else 'Mcp.Analyst'];versions.add(d['policyVersion'])
  g=[v for v in gateways if v['CorrelationId'].lower()==d['requestId'].lower()];assert len(g)==1,case+': gateway transport missing or conflicting';g=g[0]
  transport=[v for msg,v in audits if msg=='mcp.transport' and v.get('requestId')==d['requestId']]
  if case=='C2':
   assert d['decision']=='deny' and d['reason']=='missing_analyst' and d['branch']=='deny_pre_forward'
   assert int(g['ResponseCode'])==403 and str(g['BackendResponseCode']) in ['None','0','', 'null'] and not transport
   assert call['error'] and 'HTTP 403' in call['error']['message'];category='DENIED_BEFORE_FORWARD'
  else:
   assert d['decision']=='allow' and d['reason']=='allowed';assert int(g['ResponseCode'])==200 and int(g['BackendResponseCode'])==200
   assert len(transport)==1 and transport[0]['transportStatus']==200
   assert call['status']=='completed' and call.get('error') is None
   result=call['result'];assert not result.get('isError',False);data=result.get('structured_content')
   if not data:data=json.loads(next(c['text'] for c in result['content'] if c['type']=='text'))
   if case in ['C1','C3']:
    assert data['returnedCount']==1 and data['errorCount']==0 and data['items'][0]['id']=='openai-community/gpt2';overviews.append(data['items'])
   else:assert data['returnedCount']==2 and len(data['items'])==2
   category='ALLOWED_VALID_VENDOR_RESULT'
  rows.append({'case':case,'user_alias':alias,'tool':tool,'request_id':d['requestId'],'client_case_ref':ref,'policy_version':d['policyVersion'],'result':category,'client_jsonl_sha256':hashlib.sha256((root/(case+'.jsonl')).read_bytes()).hexdigest()})
 assert len(versions)==1 and overviews[0]==overviews[1]
 business=[v for msg,v in audits if msg=='mcp.decision' and v.get('method')=='tools/call'];assert len(business)==4 and {v['clientCaseRef'] for v in business}==chosen_refs
 out={'status':'FOUR_CALL_PROOF_PASSED','scope':'One personal subscription, actual Codex CLI, two delegated users; three valid vendor results and one gateway denial. Expanded plan gates and corporate deployment are separate.','cases':rows,'policy_version':next(iter(versions)),'role_identity_verified':True,'clean_window_exact_business_calls':4}
 target=pathlib.Path(a.output)
 if target.exists():raise SystemExit('Output exists; preserve previous reconciliation.')
 target.write_text(json.dumps(out,indent=2)+'\n');print(out['status']);print('\n'.join(r['case']+': '+r['result'] for r in rows))
if __name__=='__main__':main()
