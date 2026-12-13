"""Review/delete only directory objects recorded by this disposable lab's setup.
Defaults to read-only review. No purge; Entra recovery retention still applies.
"""
import argparse,json,pathlib,subprocess,uuid
GRAPH='https://graph.microsoft.com/v1.0/'
def call(method,path):
    r=subprocess.run(['az','rest','--method',method,'--url',GRAPH+path,'-o','json'],capture_output=True,text=True)
    if r.returncode:
        if 'Request_ResourceNotFound' in r.stderr or 'ResourceNotFound' in r.stderr:return None
        raise RuntimeError('Graph operation failed: '+method+' '+path.split('?')[0])
    return json.loads(r.stdout) if r.stdout.strip() else {}
def main():
    p=argparse.ArgumentParser();p.add_argument('--identity-map',required=True);p.add_argument('--output',required=True);p.add_argument('--apply',action='store_true');a=p.parse_args()
    out=pathlib.Path(a.output)
    if out.exists():raise SystemExit('Output exists; use a new evidence path.')
    m=json.loads(pathlib.Path(a.identity_map).read_text());tenant=str(uuid.UUID(m['tenant']))
    account=json.loads(subprocess.check_output(['az','account','show','-o','json'],text=True))
    if account['tenantId'].lower()!=tenant:raise SystemExit('Wrong tenant; no deletion.')
    prefix=m['prefix'];expected=[]
    for key,suffix,kind in [('api','-api','applications'),('client','-codex','applications'),('api_sp','-api','servicePrincipals'),('client_sp','-codex','servicePrincipals')]:
        old=m[key];oid=str(uuid.UUID(old['id']));live=call('get',kind+'/'+oid+'?$select=id,appId,displayName')
        if live and (live['appId']!=old['appId'] or live['displayName']!=prefix+suffix):raise SystemExit('Directory object identity drift; no deletion.')
        expected.append((kind,oid,live is not None))
    if {u['alias'] for u in m['users']}!={'reader','analyst'}:raise SystemExit('Unexpected tester inventory.')
    for u in m['users']:
        oid=str(uuid.UUID(u['id']));live=call('get','users/'+oid+'?$select=id,userPrincipalName')
        if live and (live['userPrincipalName'].lower()!=u['upn'].lower() or not u['upn'].startswith(prefix+'-'+u['alias']+'@')):raise SystemExit('Tester identity drift; no deletion.')
        expected.append(('users',oid,live is not None))
    recorded={(x['type'],x['id']) for x in m['created_objects']};types={'applications':'application','servicePrincipals':'servicePrincipal','users':'user'}
    if recorded!={(types[k],oid) for k,oid,_ in expected}:raise SystemExit('Created-object inventory mismatch; no deletion.')
    grants=call('get',"oauth2PermissionGrants?$filter=clientId eq '"+m['client_sp']['id']+"'") or {'value':[]}
    if grants.get('@odata.nextLink'):raise SystemExit('Paginated grants require explicit reconciliation.')
    for g in grants['value']:
        if g['resourceId']!=m['api_sp']['id'] or set(g['scope'].split())!={'Mcp.Invoke'}:raise SystemExit('Unexpected client grant; no deletion.')
    report={'mode':'apply' if a.apply else 'review','tenant':tenant,'objects':[{'kind':k,'id':i,'present_before':b} for k,i,b in expected],'grants':len(grants['value']),'purge':False}
    if a.apply:
        for g in grants['value']:call('delete','oauth2PermissionGrants/'+g['id'])
        # Removing service principals revokes their app-role assignments and client access.
        for kind in ['servicePrincipals','applications','users']:
            for k,oid,present in expected:
                if k==kind and present:call('delete',k+'/'+oid)
        report['all_absent_from_active_directory']=all(call('get',k+'/'+oid+'?$select=id') is None for k,oid,_ in expected)
        if not report['all_absent_from_active_directory']:raise SystemExit('Directory deletion incomplete; inspect before reporting cleanup.')
    out.write_text(json.dumps(report,indent=2)+'\n');out.chmod(0o600)
    print('Reviewed '+str(len(expected))+' lab objects and '+str(len(grants['value']))+' lab-only grants. '+('Active-directory absence verified; no purge.' if a.apply else 'No deletion performed.'))
if __name__=='__main__':main()
