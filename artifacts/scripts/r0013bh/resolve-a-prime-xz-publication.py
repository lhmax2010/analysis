"""Read A′’s exact ordered GBS repos, bind unique RPMs, then call the approved collector."""
import argparse
import configparser
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET

PRODUCT='http://repos.vd.sec.samsung.net/priv/168.219.236.63:81/PRV/builds/b630/19558630/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261207.1/'
BASE='http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261113.1/'
APPROVED='ba16993d2953c52c9ff273c3a04edfa321521a1e4d00bc4cfacfe24d345b5712'
C_PIN=(
 '37992127|xz|0|5.8.1|1.67|armv7l|xz-5.8.1-1.67.src.rpm',
 '37992127|liblzma|0|5.8.1|1.67|armv7l|xz-5.8.1-1.67.src.rpm',
)
XZ={'xz','xz-utils'}
LZ=re.compile(r'^(?:xz-libs|liblzma(?:[0-9]+)?)$')

def digest(b):return hashlib.sha256(b).hexdigest()

def resolve(helper,groups):
    admitted=[row for g in groups for row in g if row['name'] in XZ or LZ.fullmatch(row['name'])]
    distinct={}
    for row in admitted:
        key=helper['identity'](row)
        distinct.setdefault(key,[]).append(row)
    by_role={role:[key for key in distinct if helper['role'](key[0])==role] for role in ('xz','liblzma')}
    candidates=[]
    for key,rows in distinct.items():
        candidates.append(dict(nevra=list(key),checksums=sorted({str(row['binary_sha256']) for row in rows}),
                               repos=list(dict.fromkeys(row['repository'] for row in rows))))
    if any(len(values)!=1 for values in by_role.values()):
        return None,candidates,'expected exactly one distinct CLI and one distinct liblzma publication candidate'
    keys=[rows[0] for rows in by_role.values()]
    for key in keys:
        checks={row.get('binary_sha256') for row in distinct[key]}
        if len(checks)!=1 or not re.fullmatch(r'[0-9a-f]{64}',next(iter(checks)) or ''):
            return None,candidates,'same exact candidate has missing or conflicting binary SHA-256'
    # Metadata groups are ordered Product, Base. An identical duplicate retains both sources.
    return [dict(distinct[key][0]) for key in keys],candidates,None

def repo_order(xml_bytes):
    xml=ET.fromstring(xml_bytes)
    if (xml.findtext('id'),xml.findtext('quickbuild'),xml.findtext('base_repo'))!=(
            'TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261207.1','19558630',BASE):
        raise ValueError('A′ builddata identity or Base repo differs')
    # Generate the ordered GBS repo list from A′ PRODUCT_URL and that publication’s Base.
    c=configparser.ConfigParser(interpolation=None)
    c.read_dict({'general':{'profile':'profile.a-prime'},'profile.a-prime':{'repos':'repo.Product,repo.Base'},
      'repo.Product':{'url':PRODUCT},'repo.Base':{'url':xml.findtext('base_repo')}})
    order=[r.strip() for r in c[c['general']['profile']]['repos'].split(',')]
    return [(n.removeprefix('repo.'),c[n]['url']+'repos/'+n.removeprefix('repo.').lower()+'/armv7l/packages/') for n in order]

def load_helper(source):
    b=source.encode()
    if digest(b)!=APPROVED:
        raise ValueError('approved xz collector digest differs')
    compiled=compile(source,'native-xz-nevra-receipt.py','exec')
    h={'__name__':'approved_xz_collector','__file__':'native-xz-nevra-receipt.py'}
    exec(compiled,h)
    return h,compiled

def main():
    p=argparse.ArgumentParser()
    p.add_argument('approved_collector_source')
    p.add_argument('--resolve-only',action='store_true')
    a=p.parse_args()
    helper,compiled=load_helper(a.approved_collector_source)
    out=dict(qb='37992109',provenance='publication-bound (gbs.conf repos), not installed-verified',
             product=PRODUCT,control='Product then Base; any ambiguous alias/version/checksum holds',
             installed_g_default=[list(x) for x in helper['G_INSTALLED']],installed_c_prime=list(C_PIN))
    groups=[]
    try:
        xml=helper['fetch'](PRODUCT+'builddata/build.xml',2<<20)
        out['build_xml_sha256']=digest(xml)
        repos=repo_order(xml)
        meta=[]
        for label,url in repos:
            e=dict(role=label,url=url)
            try:
                rows,h=helper['package_index'](url)
                groups.append(rows)
                e.update(primary_sha256=h,matching_name_rows=len(rows))
            except (OSError,ValueError,ET.ParseError,AttributeError,KeyError) as err:
                e['hold']=str(err)[:250]
            meta.append(e)
        out['ordered_repos']=meta
        selected,candidates,reason=resolve(helper,groups)
        out['candidates']=candidates
        if any('hold' in x for x in meta):
            selected=None
            reason='both Primary lists must be readable; no version selected'
        if selected:
            out['status']='BOUND'
            values=['37992109|'+'|'.join(helper['identity'](row)) for row in selected]
            out['a_prime_publication_args']=values
        else:
            out.update(status='HOLD',reason=reason)
        print('A_PRIME_XZ_BINDING',json.dumps(out,ensure_ascii=False,separators=(',',':')),flush=True)
        if not selected:return 2
    except (OSError,ValueError,ET.ParseError,AttributeError,KeyError) as err:
        out.update(status='HOLD',reason=str(err)[:300])
        print('A_PRIME_XZ_BINDING',json.dumps(out,ensure_ascii=False,separators=(',',':')),flush=True)
        return 2
    if a.resolve_only:return 0
    args=[x for row in [*values,*C_PIN] for x in ('--installed',row)]
    helper['installed']([*values,*C_PIN])
    sys.argv=['native-xz-nevra-receipt.py',*args]
    # Run the exact hash-approved collector. Its G pins are built in.
    exec(compiled,{'__name__':'__main__','__file__':'native-xz-nevra-receipt.py'})
    return 0

if __name__=='__main__':
    raise SystemExit(main())
