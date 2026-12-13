import unittest
from scripts.cleanup_plan import validate_deletes
SUB='22222222-2222-4222-8222-222222222222'
def fixture(resource_id,actions=None):
 return {'resource_changes':[{'address':'synthetic.resource','mode':'managed','change':{'actions':actions or ['delete'],'before':{'id':resource_id}}}]}
class CleanupGuardTests(unittest.TestCase):
 def test_only_owned_group_and_children(self):
  for suffix in ['', '/providers/Microsoft.ApiManagement/service/test']:
   self.assertEqual(validate_deletes(fixture('/subscriptions/'+SUB+'/resourceGroups/rg-pilot'+suffix),SUB,'rg-pilot'),['synthetic.resource'])
 def test_other_subscription_group_or_prefix_is_refused(self):
  for rid in ['/subscriptions/'+SUB+'/resourceGroups/rg-other','/subscriptions/'+SUB+'/resourceGroups/rg-pilot-unrelated','/subscriptions/other/resourceGroups/rg-pilot','']:
   with self.assertRaises(ValueError):validate_deletes(fixture(rid),SUB,'rg-pilot')
 def test_replacement_or_update_is_refused(self):
  for actions in [['update'],['delete','create'],['create']]:
   with self.assertRaises(ValueError):validate_deletes(fixture('/subscriptions/'+SUB+'/resourceGroups/rg-pilot',actions),SUB,'rg-pilot')
