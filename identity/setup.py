"""Create isolated P1 lab identities. Requires explicit --apply and private output.
No Graph application permissions, Azure RBAC grants or tenant-wide consent.
"""
import argparse,json,os,pathlib,secrets,subprocess,tempfile,uuid,re
GRAPH='https://graph.microsoft.com/v1.0/'
READER=str(uuid.uuid5(uuid.NAMESPACE_URL,'https://example.invalid/observable-mcp/reader'))
ANALYST=str(uuid.uuid5(uuid.NAMESPACE_URL,'https://example.invalid/observable-mcp/analyst'))
SCOPE=str(uuid.uuid5(uuid.NAMESPACE_URL,'https://example.invalid/observable-mcp/invoke'))
def graph(method,path,body=None):
    with tempfile.TemporaryDirectory() as directory:
        cmd=['az','rest','--method',method,'--url',GRAPH+path,'-o','json']
        if body is not None:
            file=pathlib.Path(directory)/'body.json'; file.write_text(json.dumps(body));file.chmod(0o600)
            cmd+=['--headers','Content-Type=application/json','--body','@'+str(file)]
        r=subprocess.run(cmd,capture_output=True,text=True)
        if r.returncode: raise RuntimeError('Graph operation failed on '+path.split('?')[0]+': '+r.stderr[:500])
        return json.loads(r.stdout) if r.stdout.strip() else {}
def save(path,data):
    # Never overwrite an existing output file containing credentials.
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as out: json.dump(data,out,indent=2)
def main():
    p=argparse.ArgumentParser(); p.add_argument('--tenant',required=True);p.add_argument('--domain',required=True);p.add_argument('--prefix',required=True);p.add_argument('--private-output',required=True);p.add_argument('--apply',action='store_true');a=p.parse_args()
    if not re.fullmatch(r'[a-z][a-z0-9-]{5,40}',a.prefix): raise SystemExit('Use a lowercase lab prefix (6-41 characters).')
    if not a.apply: print('DRY RUN: resource API + desktop public client + 2 members with app roles. No changes.');return
    path=pathlib.Path(a.private_output)
    if path.exists(): raise SystemExit('Output exists; reconcile existing identities before rerunning.')
    current=json.loads(subprocess.check_output(['az','account','show','-o','json'],text=True))
    if current['tenantId'].lower()!=a.tenant.lower(): raise SystemExit('Wrong tenant')
    existing=graph('get',"applications?$filter=displayName eq '"+a.prefix+"-api'&$select=id")
    if existing.get('value'): raise SystemExit('App already exists; reconcile rather than duplicate.')
    # Save progress after every creation so partial runs can be cleaned up.
    state={'tenant':a.tenant,'prefix':a.prefix,'users':[],'created_objects':[]}
    save(path,state)
    def checkpoint():
        path.write_text(json.dumps(state,indent=2));path.chmod(0o600)
    roles=[{'allowedMemberTypes':['User'],'description':value,'displayName':value,'id':role,'isEnabled':True,'value':value} for value,role in [('Mcp.Reader',READER),('Mcp.Analyst',ANALYST)]]
    api=graph('post','applications',{'displayName':a.prefix+'-api','signInAudience':'AzureADMyOrg','api':{'requestedAccessTokenVersion':2,'oauth2PermissionScopes':[{'id':SCOPE,'type':'User','isEnabled':True,'value':'Mcp.Invoke','adminConsentDisplayName':'Invoke MCP lab','adminConsentDescription':'Invoke this disposable MCP lab','userConsentDisplayName':'Invoke MCP lab','userConsentDescription':'Invoke this disposable MCP lab'}]},'appRoles':roles})
    state['api']=api;state['created_objects'].append({'type':'application','id':api['id']});checkpoint()
    graph('patch','applications/'+api['id'],{'identifierUris':['api://'+api['appId']]})
    sp=graph('post','servicePrincipals',{'appId':api['appId'],'appRoleAssignmentRequired':True});state['api_sp']=sp;state['created_objects'].append({'type':'servicePrincipal','id':sp['id']});checkpoint()
    client=graph('post','applications',{'displayName':a.prefix+'-codex','signInAudience':'AzureADMyOrg','isFallbackPublicClient':True,'publicClient':{'redirectUris':['http://localhost:8400/callback']},'requiredResourceAccess':[{'resourceAppId':api['appId'],'resourceAccess':[{'id':SCOPE,'type':'Scope'}]}]})
    state['client']=client;state['created_objects'].append({'type':'application','id':client['id']});checkpoint()
    csp=graph('post','servicePrincipals',{'appId':client['appId']});state['client_sp']=csp;state['created_objects'].append({'type':'servicePrincipal','id':csp['id']});checkpoint()
    for alias,role in [('reader',READER),('analyst',ANALYST)]:
        password=secrets.token_urlsafe(24)+'aA9!'; upn=a.prefix+'-'+alias+'@'+a.domain
        user=graph('post','users',{'accountEnabled':True,'displayName':'MCP pilot '+alias,'mailNickname':a.prefix+'-'+alias,'userPrincipalName':upn,'passwordProfile':{'forceChangePasswordNextSignIn':False,'password':password}})
        item={'alias':alias,'id':user['id'],'upn':upn,'temporary_password':password,'role_id':role};state['users'].append(item);state['created_objects'].append({'type':'user','id':user['id']});checkpoint()
        grant=graph('post','servicePrincipals/'+sp['id']+'/appRoleAssignedTo',{'principalId':user['id'],'resourceId':sp['id'],'appRoleId':role});item['assignment_id']=grant['id'];checkpoint()
        consent=graph('post','oauth2PermissionGrants',{'clientId':csp['id'],'consentType':'Principal','principalId':user['id'],'resourceId':sp['id'],'scope':'Mcp.Invoke'});item['consent_id']=consent['id'];checkpoint()
    print('Created isolated resource API, public client and two member users. Mapping and temporary passwords are in the private output only.')
if __name__=='__main__':main()
