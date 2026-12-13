import copy, json, unittest
from policy.contract import decide, dispatch, strict_json

CLAIMS = dict(signature_valid=True, expired=False, tid='synthetic-tenant', aud='synthetic-api', oid='synthetic-reader', azp='synthetic-codex', scp='Mcp.Invoke', roles=['Mcp.Reader'])
OVERVIEW = dict(repo_ids=['openai-community/gpt2'],repo_type='model',operations=['overview'])
SEARCH = dict(query='gpt2',repo_type='model',limit=2)
def request(tool='hub_repo_details',args=None):
    return json.dumps(dict(jsonrpc='2.0',id=1,method='tools/call',params=dict(name=tool,arguments=OVERVIEW if args is None else args)))

class ContractTests(unittest.TestCase):
    def test_four_synthetic_business_cases(self):
        for role,tool,args,allowed,reason in [('Mcp.Reader','hub_repo_details',OVERVIEW,True,'allowed'),('Mcp.Reader','hub_repo_search',SEARCH,False,'missing_analyst'),('Mcp.Analyst','hub_repo_details',OVERVIEW,True,'allowed'),('Mcp.Analyst','hub_repo_search',SEARCH,True,'allowed')]:
            with self.subTest(role=role,tool=tool):
                c=dict(CLAIMS,roles=[role]); calls=[]
                d,_=dispatch(request(tool,args),c,{},lambda *a:calls.append(a))
                self.assertEqual((d.allow,d.reason),(allowed,reason)); self.assertEqual(len(calls),int(allowed))
    def test_invalid_authentication_and_claims_never_forward(self):
        bad=[{'signature_valid':False},{'expired':True},{'tid':'other'},{'aud':'graph'},{'oid':''},{'azp':'other'},{'scp':'NotMcp.Invoke'},{'roles':[]},{'roles':['Mcp.Reader','Mcp.Analyst']},{'roles':['Admin']}]
        for change in bad:
            with self.subTest(change=change):
                calls=[]; d,_=dispatch(request(),dict(CLAIMS,**change),{},lambda *a:calls.append(a)); self.assertFalse(d.allow); self.assertFalse(calls)
    def test_unapproved_arguments_never_forward(self):
        bad=[dict(OVERVIEW,repo_ids=['private/repo']),dict(OVERVIEW,repo_ids=['openai-community/gpt2','other/repo']),dict(OVERVIEW,operations=['overview','dataset_preview']),dict(OVERVIEW,url='https://attacker.invalid'),{},[],None]
        for args in bad:
            raw=request(args={} if args is None else args); calls=[]
            d,_=dispatch(raw,CLAIMS,{},lambda *a:calls.append(a)); self.assertFalse(d.allow); self.assertFalse(calls)
    def test_malformed_and_duplicate_fields(self):
        bad=['{','[]','null',request().replace('"jsonrpc": "2.0"','"jsonrpc":"2.0","jsonrpc":"2.0"'),request().replace('"id": 1','"id": true'),' ' * 16385]
        for raw in bad:
            with self.subTest(raw=raw[:40]): self.assertFalse(decide(raw,CLAIMS).allow)
    def test_unsupported_tool_and_method(self):
        self.assertFalse(decide(request('execute'),CLAIMS).allow)
        self.assertFalse(decide(request().replace('tools/call','resources/read'),CLAIMS).allow)
    def test_search_boundaries(self):
        for value in [0,3,True,'2',2.0]:
            self.assertFalse(decide(request('hub_repo_search',dict(SEARCH,limit=value)),dict(CLAIMS,roles=['Mcp.Analyst'])).allow)
    def test_no_credentials_or_override_headers_forwarded(self):
        received=[]
        dispatch(request(),CLAIMS,{'Authorization':'Bearer synthetic-secret','Cookie':'private','X-Backend':'evil','Mcp-Session-Id':'cross-user'},lambda raw,headers:received.append(headers))
        self.assertEqual(set(received[0]),{'Content-Type','Accept','MCP-Protocol-Version'})
        self.assertNotIn('synthetic-secret',json.dumps(received))
    def test_transport_outcomes_are_not_decision_outcomes(self):
        for result in [{'status':200,'isError':False},{'status':200,'isError':True},{'status':503},iter([b'event: message\n',b'data: synthetic\n'])]:
            d,actual=dispatch(request(),CLAIMS,{},lambda *a:result)
            self.assertTrue(d.allow); self.assertIs(actual,result)
        def timeout(*a): raise TimeoutError('mock timeout')
        with self.assertRaises(TimeoutError): dispatch(request(),CLAIMS,{},timeout)

if __name__=='__main__': unittest.main()
