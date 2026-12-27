#!/usr/bin/env python3
"""Verify materialized source snapshot; no Git metadata or credentials needed."""
import argparse, hashlib, json, os, re, sys, xml.etree.ElementTree as ET
from pathlib import Path

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def check(root,partial=False):
    m=json.loads((root/'SOURCE_MANIFEST.json').read_text()); android=root/'android'
    if m.get('format')!=2 or (m.get('versionName'),m.get('versionCode'),m.get('applicationId'),m.get('variant'),m.get('abi'),m.get('debuggable'),m.get('publicUpdaterEnabled'))!=('1.0.1',74270,'com.vodkagram.client','afatStandalone','arm64-v8a',False,True):raise SystemExit('Unexpected release metadata')
    if m['upstream']['commit']!='2b70c7430f31f9d02309187b533f4faa2fdd70b8':raise SystemExit('Wrong upstream revision')
    optional={'TMessagesProj/jni/twidget/nova-safe/tests/test262':'d53ebc8b1931d9f1541e43d59650776e4b766248','TMessagesProj/jni/twidget/widget-sandbox/packages/ios/Sources/CQuickJS/quickjs/test262':'5ef1e5723be95296f36afb0386676fed0205869c'}
    for item in m['submodules']:
        if item['optionalUpstreamTestOnly'] and (optional.get(item['path'])!=item['commit'] or item.get('configuredUpdate')!='none' or item['url']!=('https://github.com/tc39/test262.git' if '/nova-safe/' in item['path'] else 'https://github.com/tc39/test262')):raise SystemExit('Unexpected optional dependency')
    if not m['androidBuildInputsMaterialized'] and not partial:raise SystemExit('Incomplete Android build inputs: required source snapshot absent')
    if m['androidBuildInputsMaterialized']!=all(x['materialized'] or x['optionalUpstreamTestOnly'] for x in m['submodules']) or m['allRecursivePinsMaterialized']!=all(x['materialized'] for x in m['submodules']):raise SystemExit('Inconsistent dependency manifest')
    actual=set()
    for p in android.rglob('*'):
        if p.is_symlink():
            rel=p.relative_to(android).as_posix();actual.add(rel);record=m['files'].get(rel);link=os.readlink(p);b=os.fsencode(link)
            if record is None or record.get('mode')!='120000' or record.get('link')!=link or record.get('sha256')!=hashlib.sha256(b).hexdigest() or record.get('size')!=len(b) or not p.resolve(strict=False).is_relative_to(android) or os.path.isabs(link):raise SystemExit('Unexpected or unsafe symlink: '+rel)
            if record.get('dangling')!=(not p.exists()):raise SystemExit('Symlink target state mismatch: '+rel)
            continue
        if not p.is_file():continue
        rel=p.relative_to(android).as_posix(); actual.add(rel)
        n=p.name.lower()
        if rel in {'TMessagesProj/libs/libgsaverification-client.aar','TMessagesProj/src/main/assets/fonts/gilroy_extrabold.ttf'} or rel=='TMessagesProj/jni/wallet-engine/tests/ton-connect/dapp/fixtures/localhost-key.pem' or any(x in {'.git','.github','.gradle','.idea','__pycache__'} for x in p.relative_to(android).parts) or n in {'google-services.json','agconnect-services.json','secrets_for_ci.env','local.properties','key.properties','keystore.properties','.env'} or n.endswith(('.apk','.aab','.jks','.keystore','.p12','.pfx','.key','.env','.log')):
            raise SystemExit('Unexpected sensitive path: '+rel)
        record=m['files'].get(rel)
        if record is None or p.stat().st_size!=record['size'] or digest(p)!=record['sha256']:raise SystemExit('File manifest mismatch: '+rel)
        if p.suffix.lower() not in {'.a','.jar','.aar','.so','.png','.webp','.jpg','.jpeg','.gif','.webm','.mp4','.ogg','.ttf','.otf','.tgs','.zip'} and p.stat().st_size<8*1024*1024:
            b=p.read_bytes()
            if re.search(rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----',b):
                public=record.get('upstreamPublicFixture')
                owner=max((x for x in m['submodules'] if rel.startswith(x['path']+'/')),key=lambda x:len(x['path']),default=None)
                git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
                if not public or not owner or public.get('commit')!=owner['commit'] or public.get('blob')!=git_blob:raise SystemExit('Potential private key literal without public-pinned test provenance: '+rel)
    if actual!=set(m['files']):raise SystemExit('Missing manifest files')
    identity=hashlib.sha256(json.dumps(m['files'],sort_keys=True,separators=(',',':')).encode()).hexdigest()[:40]
    if m.get('sourceIdentity')!=identity:raise SystemExit('Source identity mismatch')
    docs={'README.md','THIRD_PARTY_NOTICES.md','PRIVACY.md','LICENSE','ADDITIONAL_TERMS.md','tools/verify_public_source.py'}
    if set(m.get('sourceDocs',{}))!=docs:raise SystemExit('Unexpected fixed source document set')
    for f in docs:
        p=root/f;record=m['sourceDocs'][f]
        if p.is_symlink() or not p.is_file() or p.stat().st_size!=record['size'] or digest(p)!=record['sha256']:raise SystemExit('Source document mismatch: '+f)
    assets=m.get('releaseAssets',{});added=assets.get('added',{});retired=assets.get('retired',{})
    expected_added={'TMessagesProj/src/main/assets/fonts/roboto_black.ttf','TMessagesProj/src/main/assets/fonts/roboto_black.LICENSE.txt','TMessagesProj/src/main/assets/fonts/roboto_black.NOTICE.txt','TMessagesProj/src/main/assets/licenses/Boost-LICENSE_1_0.txt','TMessagesProj/src/main/assets/licenses/TinyLID-LICENSE','TMessagesProj/src/main/assets/licenses/NATIVE-LICENSE-PROVENANCE.txt'}
    if set(added)!=expected_added or set(retired)!={'TMessagesProj/libs/libgsaverification-client.aar','TMessagesProj/src/main/assets/fonts/gilroy_extrabold.ttf'}:raise SystemExit('Unexpected release asset set')
    for f,h in added.items():
        if f not in m['files'] or m['files'][f]['sha256']!=h:raise SystemExit('Release asset digest mismatch: '+f)
    for f in retired:
        if f in actual or (android/f).exists():raise SystemExit('Retired release asset remains: '+f)
    for f in ('LICENSE','ADDITIONAL_TERMS.md'):
        if digest(root/f)!=digest(android/f):raise SystemExit('License mismatch')
    bv=(android/'TMessagesProj/src/main/java/org/telegram/messenger/BuildVars.java').read_text()
    for name,value in [('APP_ID','0'),('APP_HASH','""'),('HUAWEI_APP_ID','""'),('SAFETYNET_KEY','""'),('GOOGLE_AUTH_CLIENT_ID','""')]:
        if not re.search(r'public static (?:int|String) '+name+r'\s*=\s*'+re.escape(value)+r'\s*;',bv):raise SystemExit('Unsafe default: '+name)
    if m.get('vendorOAuthDefault')!='disabled':raise SystemExit('Unexpected vendor OAuth policy')
    ns='{http://schemas.android.com/apk/res/android}'
    for p in (android/'TMessagesProj/config').rglob('AndroidManifest*.xml'):
        for e in ET.parse(p).getroot().iter('meta-data'):
            if e.get(ns+'name','') in ('com.google.android.geo.API_KEY','com.google.android.maps.v2.API_KEY') and e.get(ns+'value','') not in ('','0'):raise SystemExit('Unsafe Maps default')
    for p in m['submodules']:
        if p['materialized'] and not any(f.startswith(p['path']+'/') for f in actual):raise SystemExit('Materialized dependency empty: '+p['path'])
    props=(android/'gradle.properties').read_text()
    if 'VG_PUBLIC_VERSION_NAME='+m['versionName'] not in props or 'VG_PUBLIC_VERSION_CODE='+str(m['versionCode']) not in props:raise SystemExit('Release version mismatch')
    print('PASS: source manifest, tracked files, known vendor-default checks; Android build inputs materialized='+str(m['androidBuildInputsMaterialized'])+'; all recursive pins='+str(m['allRecursivePinsMaterialized']))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('root',type=Path);a.add_argument('--partial',action='store_true');args=a.parse_args();check(args.root.resolve(),args.partial)
