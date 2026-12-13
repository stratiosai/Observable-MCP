"""Generate and inspect a destroy plan for an isolated owned Terraform root.
Never applies. The operator applies only a reviewed saved plan after evidence export.
"""
import argparse,hashlib,json,pathlib,subprocess,sys

def validate_deletes(plan,subscription,resource_group):
    prefix=('/subscriptions/'+subscription+'/resourceGroups/'+resource_group).lower()
    deletes=[]
    for item in plan.get('resource_changes',[]):
        if item.get('mode')=='data':continue
        change=item['change'];actions=change['actions']
        if actions==['no-op']:continue
        if actions!=['delete']:raise ValueError('Cleanup contains a non-delete change: '+item['address'])
        resource_id=(change.get('before') or {}).get('id','').lower()
        if resource_id!=prefix and not resource_id.startswith(prefix+'/'):
            raise ValueError('Deletion is outside the owned resource group: '+item['address'])
        deletes.append(item['address'])
    return deletes

def main():
 p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--subscription',required=True);p.add_argument('--resource-group',required=True);p.add_argument('--plan',required=True);a=p.parse_args()
 path=pathlib.Path(a.plan).resolve()
 if path.exists():raise SystemExit('Saved plan already exists; do not overwrite a reviewed plan.')
 r=subprocess.run(['terraform','-chdir='+a.root,'plan','-destroy','-input=false','-out='+str(path)],capture_output=True,text=True)
 if r.returncode:
  print('Destroy planning failed; no deletion performed.',file=sys.stderr);return 1
 raw=subprocess.check_output(['terraform','-chdir='+a.root,'show','-json',str(path)],text=True)
 try:deletes=validate_deletes(json.loads(raw),a.subscription,a.resource_group)
 except ValueError as e:
  print(str(e),file=sys.stderr);print('REJECTED: do not apply this saved plan.',file=sys.stderr);return 1
 print('Reviewed scope: '+str(len(deletes))+' owned resource deletions; no apply performed.')
 print('\n'.join(deletes));print('Plan SHA256: '+hashlib.sha256(path.read_bytes()).hexdigest())
 print('Export evidence first. Apply route cleanup before foundation cleanup. Verify the saved hash again immediately before apply.')
 return 0
if __name__=='__main__':sys.exit(main())
