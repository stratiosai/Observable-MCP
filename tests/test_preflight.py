import unittest
from scripts.preflight import validate_target
T='11111111-1111-4111-8111-111111111111'; S='22222222-2222-4222-8222-222222222222'
class TargetTests(unittest.TestCase):
    def test_explicit_enabled_target(self): self.assertTrue(validate_target(dict(tenantId=T,id=S,state='Enabled'),T,S))
    def test_wrong_targets_refused(self):
        for account,tenant,sub in [(dict(tenantId=S,id=S,state='Enabled'),T,S),(dict(tenantId=T,id=T,state='Enabled'),T,T),(dict(tenantId=T,id=S,state='Disabled'),T,S),(dict(tenantId=T,id=S,state='Enabled'),T,'00000000-0000-0000-0000-000000000000')]:
            with self.subTest(account=account):
                with self.assertRaises(ValueError): validate_target(account,tenant,sub)
