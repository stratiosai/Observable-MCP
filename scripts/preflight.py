"""Read-only target verification. Refuses tenant-only and cross-tenant targets."""
import argparse, json, subprocess, sys, uuid

def guid(value):
    result=str(uuid.UUID(value))
    if result=='00000000-0000-0000-0000-000000000000': raise ValueError('placeholder GUID')
    return result

def validate_target(account,tenant,subscription):
    if guid(tenant)==guid(subscription): raise ValueError('Tenant-only account is not a deployable subscription')
    if account.get('tenantId','').lower()!=tenant.lower(): raise ValueError('Wrong tenant')
    if account.get('id','').lower()!=subscription.lower(): raise ValueError('Wrong subscription')
    if account.get('state')!='Enabled': raise ValueError('Subscription must be Enabled')
    return True

def main():
    p=argparse.ArgumentParser(); p.add_argument('--tenant',required=True); p.add_argument('--subscription',required=True); a=p.parse_args()
    try:
        guid(a.tenant); guid(a.subscription)
        r=subprocess.run(['az','account','show','--subscription',a.subscription,'-o','json'],capture_output=True,text=True,check=True)
        validate_target(json.loads(r.stdout),a.tenant,a.subscription)
        print('PASS: selected subscription is Enabled under the expected tenant. No changes made.')
    except (ValueError,subprocess.CalledProcessError) as e:
        print('FAIL: target validation failed; deployment must not proceed.',file=sys.stderr); return 1
    return 0
if __name__=='__main__': sys.exit(main())
