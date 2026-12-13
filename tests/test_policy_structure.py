"""Structural gates only; these do not compile or execute APIM C# expressions."""
import pathlib,unittest,xml.etree.ElementTree as E
from policy.xml_utils import normalize_apim_xml
ROOT=pathlib.Path(__file__).resolve().parents[1]
class PolicyStructureTests(unittest.TestCase):
    def test_authentication_precedes_decision_and_forwarding(self):
        p=E.fromstring(normalize_apim_xml((ROOT/'policy/mcp.xml.tftpl').read_text()));i=p.find('inbound')
        self.assertEqual(i[0].tag,'validate-azure-ad-token')
        self.assertEqual([x.tag for x in i[0]],['client-application-ids','audiences','required-claims'])
        self.assertEqual(i[0].get('tenant-id'),'${tenant_id}')
        self.assertEqual(i[0].find('audiences/audience').text,'${api_app_id}')
        decision=[n for n in i if n.tag=='trace' and n.find('message').text=='mcp.decision'][0]
        deny=[n for n in i.findall('choose') if n.find('.//return-response/set-status') is not None and n.find('.//return-response/set-status').get('code')=='403'][0]
        strip=[n for n in i.findall('set-header') if n.get('name')=='Authorization'][0]
        self.assertLess(list(i).index(decision),list(i).index(deny))
        self.assertLess(list(i).index(deny),list(i).index(strip))
        self.assertEqual(strip.get('exists-action'),'delete')
        self.assertEqual(p.find('backend/forward-request').get('buffer-response'),'false')
    def test_only_approved_vendor_profile_and_no_response_buffering(self):
        text=(ROOT/'policy/mcp.xml.tftpl').read_text();p=E.fromstring(normalize_apim_xml(text))
        self.assertNotIn('context.Response.Body',text)
        self.assertEqual(p.find('inbound/set-backend-service').get('backend-id'),'hf-ptc')
        route=(ROOT/'infra/envs/route-a/main.tf').read_text()
        self.assertIn('url                 = "https://huggingface.co"',route)
        self.assertIn('backendId            = azurerm_api_management_backend.hf.name',route)
        self.assertEqual(p.find('inbound/rewrite-uri').get('copy-unmatched-params'),'false')
        self.assertEqual(p.find('inbound/set-query-parameter/value').text,'ptc')
        for claim in ['missing_analyst','invalid_arguments','duplicate_field','session_mismatch','missing_session']:self.assertIn(claim,text)
    def test_default_guard_has_no_vendor_forward(self):
        p=E.parse(ROOT/'policy/foundation-deny.xml').getroot()
        self.assertEqual(p.find('inbound/return-response/set-status').get('code'),'403')
        self.assertIsNone(p.find('.//forward-request'))
