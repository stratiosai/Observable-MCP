import unittest,base64,json,time
from scripts.pkce_codex import challenge,precheck_claims
class PkceTests(unittest.TestCase):
 def test_rfc7636_challenge_vector(self):self.assertEqual(challenge('dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk'),'E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM')
 def test_wrong_identity_or_role_rejected_without_claiming_signature_validation(self):
  claims={'oid':'synthetic-reader','tid':'synthetic-tenant','aud':'synthetic-api','roles':['Mcp.Reader'],'scp':'Mcp.Invoke','exp':time.time()+600}
  def token(c):return 'header.'+base64.urlsafe_b64encode(json.dumps(c).encode()).rstrip(b'=').decode()+'.synthetic-signature'
  self.assertEqual(precheck_claims(token(claims),'synthetic-reader','synthetic-api','synthetic-tenant','Mcp.Reader')['oid'],'synthetic-reader')
  for change in [{'oid':'owner'},{'aud':'graph'},{'tid':'other'},{'roles':['Mcp.Analyst']},{'scp':'NotMcp.Invoke'},{'exp':0}]:
   with self.subTest(change=change):
    with self.assertRaises(ValueError):precheck_claims(token(dict(claims,**change)),'synthetic-reader','synthetic-api','synthetic-tenant','Mcp.Reader')
