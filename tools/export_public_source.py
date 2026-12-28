#!/usr/bin/env python3
"""Private staging utility; export only reviewed, materialized Git-tracked source.
Never publishes, clones, reads credentials, or imports Git history.
"""
import argparse
import hashlib
import json
import os
import posixpath
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
import release_assets

KEY_MARKER=re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----')
OPTIONAL_TEST_PINS={
 'TMessagesProj/jni/twidget/nova-safe/tests/test262':'d53ebc8b1931d9f1541e43d59650776e4b766248',
 'TMessagesProj/jni/twidget/widget-sandbox/packages/ios/Sources/CQuickJS/quickjs/test262':'5ef1e5723be95296f36afb0386676fed0205869c',
}
KEY_CONTAINER=('.key','.p12','.pfx','.jks','.keystore')
BORING='TMessagesProj/jni/third_party/boringssl/'
TD='TMessagesProj/jni/td/'
WALLET_TEST_KEY='TMessagesProj/jni/wallet-engine/tests/ton-connect/dapp/fixtures/localhost-key.pem'

# These are exactly the upstream wallet-engine iOS/web UI regression snapshot
# fixtures, not Android production library/build inputs. Retain the pinned Git
# LFS pointer bytes for deterministic source identity, regardless of host LFS
# filter installation. Never hydrate or silently skip an unknown LFS path.
LFS_WALLET_ROOT = 'TMessagesProj/jni/wallet-engine'
LFS_WALLET_PIN = '5c65e47cb8d68727c20d89382d0bc51292486b9a'
OPTIONAL_LFS_TEST_PATHS = frozenset((
    'TMessagesProj/jni/wallet-engine/examples/swift/WalletEngineAppUITests/Snapshots/iphone-16-pro/localnet-activity.png',
    'TMessagesProj/jni/wallet-engine/examples/swift/WalletEngineAppUITests/Snapshots/iphone-16-pro/ton-connect-approval.png',
    'TMessagesProj/jni/wallet-engine/examples/swift/WalletEngineAppUITests/Snapshots/iphone-16-pro/ton-connect-connected.png',
    'TMessagesProj/jni/wallet-engine/examples/swift/WalletEngineAppUITests/Snapshots/iphone-16-pro/ton-connect-rejected.png',
    'TMessagesProj/jni/wallet-engine/examples/swift/WalletEngineAppUITests/Snapshots/iphone-16-pro/ton-connect-ten-message-review.png',
    'TMessagesProj/jni/wallet-engine/examples/swift/WalletEngineAppUITests/Snapshots/iphone-16-pro/ton-connect-two-message-review.png',
    'TMessagesProj/jni/wallet-engine/examples/swift/WalletEngineAppUITests/Snapshots/iphone-16-pro/wallet-dashboard.png',
    'TMessagesProj/jni/wallet-engine/examples/swift/WalletEngineAppUITests/Snapshots/iphone-16-pro/wallet-recovery.png',
    'TMessagesProj/jni/wallet-engine/examples/swift/WalletEngineAppUITests/Snapshots/iphone-16-pro/wallet-restored-dashboard.png',
    'TMessagesProj/jni/wallet-engine/examples/swift/WalletEngineAppUITests/Snapshots/iphone-16-pro/wallet-welcome.png',
    'TMessagesProj/jni/wallet-engine/examples/web/e2e/scenarios/snapshots/darwin/chromium/localnet-activity.spec.ts/localnet-activity.png',
    'TMessagesProj/jni/wallet-engine/examples/web/e2e/scenarios/snapshots/darwin/chromium/nft-navigation.spec.ts/nft-send-form.png',
    'TMessagesProj/jni/wallet-engine/examples/web/e2e/scenarios/snapshots/darwin/chromium/ton-connect.spec.ts/ton-connect-approval.png',
    'TMessagesProj/jni/wallet-engine/examples/web/e2e/scenarios/snapshots/darwin/chromium/ton-connect.spec.ts/ton-connect-connected.png',
    'TMessagesProj/jni/wallet-engine/examples/web/e2e/scenarios/snapshots/darwin/chromium/ton-connect.spec.ts/ton-connect-rejected.png',
    'TMessagesProj/jni/wallet-engine/examples/web/e2e/scenarios/snapshots/darwin/chromium/ton-connect.spec.ts/ton-connect-ten-message-review.png',
    'TMessagesProj/jni/wallet-engine/examples/web/e2e/scenarios/snapshots/darwin/chromium/ton-connect.spec.ts/ton-connect-two-message-review.png',
    'TMessagesProj/jni/wallet-engine/examples/web/e2e/scenarios/snapshots/darwin/chromium/wallet-lifecycle.spec.ts/wallet-dashboard.png',
    'TMessagesProj/jni/wallet-engine/examples/web/e2e/scenarios/snapshots/darwin/chromium/wallet-lifecycle.spec.ts/wallet-recovery.png',
    'TMessagesProj/jni/wallet-engine/examples/web/e2e/scenarios/snapshots/darwin/chromium/wallet-lifecycle.spec.ts/wallet-restored-dashboard.png',
    'TMessagesProj/jni/wallet-engine/examples/web/e2e/scenarios/snapshots/darwin/chromium/wallet-lifecycle.spec.ts/wallet-welcome.png',
))
LFS_POINTER = re.compile(rb'version https://git-lfs.github.com/spec/v1\noid sha256:[0-9a-f]{64}\nsize [0-9]+\n')

def known_public_test(path):
    if path==WALLET_TEST_KEY: return True
    if path==TD+'tdutils/test/crypto.cpp' or path==TD+'example/uwp/app/TdApp_TemporaryKey.pfx': return True
    if path=='TMessagesProj/jni/third_party/ffmpeg/libavformat/tls_openssl.c': return True # parser marker
    if path==BORING+'rust/bssl-tls/src/credentials/tests.rs': return True
    if not path.startswith(BORING): return False
    rel=path[len(BORING):]
    return bool(re.match(r'(?:crypto/[^/]+/(?:test/|[^/]*_test\.(?:cc|c)$)|pki/testdata/|rust/.*/(?:tests/|test-data/)|rust/test-data/|ssl/test/|ssl/ssl_test\.cc$|third_party/wycheproof_testvectors/)',rel))

def git_blob_sha(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
from pathlib import Path, PurePosixPath

PIN = '2b70c7430f31f9d02309187b533f4faa2fdd70b8'

def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args])

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def forbidden(path):
    parts = PurePosixPath(path).parts
    name = parts[-1].lower()
    return (path in release_assets.REMOVED or path==WALLET_TEST_KEY or any(p.lower() in {'.git', '.github', '.gradle', '.idea', '__pycache__'} for p in parts)
            or name in {'google-services.json','agconnect-services.json','secrets_for_ci.env','local.properties','key.properties','keystore.properties','.env'}
            or name.endswith(('.apk','.aab','.jks','.keystore','.p12','.pfx','.key','.log','.env')))

def rows(root):
    for row in git(root, 'ls-files', '--stage', '-z').split(b'\0'):
        if not row: continue
        meta, path = row.split(b'\t', 1)
        mode, oid, stage = meta.decode().split()
        path = path.decode('utf-8', errors='strict')
        if stage != '0': raise SystemExit('Unmerged file in source snapshot')
        yield mode, oid, path

def submodule_urls(root):
    result = {}
    if not (root / '.gitmodules').is_file(): return result
    for record in git(root, 'config', '-z', '--file', '.gitmodules', '--list').split(b'\0'):
        if not record: continue
        key, value = record.decode().split('\n', 1)
        m = re.fullmatch(r'submodule\.(.+)\.(path|url|update)', key)
        if m: result.setdefault(m[1], {})[m[2]] = value
    return {v['path']: v for v in result.values()}

def source_scan(root, prefix='', partial=False, extra=(), removed=()):
    files, submodules, excluded = [], [], []
    urls = submodule_urls(root)
    commit=git(root,'rev-parse','HEAD').decode().strip()
    entries = list(rows(root))
    present = {path for _, _, path in entries}
    for path in extra:
        if path in present: raise SystemExit('Extra path is already tracked')
        if path not in git(root, 'ls-files', '--others', '--exclude-standard', '-z').decode().split('\0'):
            raise SystemExit('Extra path must be an exact reviewed untracked path')
        entries.append(('100644', '', path))
    for mode, oid, rel in entries:
        p = PurePosixPath(rel)
        if p.is_absolute() or '..' in p.parts or '\\' in rel: raise SystemExit('Unsafe repository path')
        path = prefix + rel
        src = root / rel
        if mode == '160000':
            config=urls.get(rel,{})
            url = config.get('url','')
            if not re.fullmatch(r'https://(?:github\.com|chromium\.googlesource\.com)/[A-Za-z0-9._/-]+', url):
                raise SystemExit('Review non-allowlisted submodule URL before export: '+path)
            present = (src / '.git').exists()
            optional=OPTIONAL_TEST_PINS.get(path)==oid and config.get('update')=='none' and url==('https://github.com/tc39/test262.git' if '/nova-safe/' in path else 'https://github.com/tc39/test262')
            rec={'path':path,'url':url,'commit':oid,'materialized':present,'optionalUpstreamTestOnly':optional}
            if optional:
                rec.update({'configuredUpdate':'none','reason':'TC39 runtime conformance test suite, upstream skips; not an Android production build input','optionalFetchCommand':'git -C '+(prefix.rstrip('/') or '.')+' submodule update --init --depth=1 --checkout '+rel})
            submodules.append(rec)
            if not present:
                if not partial and not optional: raise SystemExit('Missing required submodule: '+path)
                continue
            if git(src, 'rev-parse', 'HEAD').decode().strip() != oid:
                raise SystemExit('Submodule revision mismatch: '+path)
            if git(src, 'status', '--porcelain', '--untracked-files=all').strip():
                raise SystemExit('Submodule is dirty: '+path)
            a,b,c = source_scan(src, path+'/', partial)
            files.extend(a); submodules.extend(b); excluded.extend(c)
            continue
        if forbidden(path):
            reason='verified retired opaque original asset' if path in release_assets.REMOVED else 'excluded vendor config, CI or non-source build output'
            if prefix and (path.lower().endswith(KEY_CONTAINER) or path==WALLET_TEST_KEY):
                if not known_public_test(path) or not src.is_file() or git_blob_sha(src.read_bytes())!=oid:
                    raise SystemExit('Unreviewed native key-container path: '+path)
                reason='pinned public unit-test/example key container, not needed by Android production library targets'
            excluded.append({'path':path,'commit':commit,'blob':oid,'reason':reason});continue
        if not src.exists() and not src.is_symlink():
            if prefix or rel not in removed:raise SystemExit('Unexpected missing tracked source path: '+path)
            continue
        if mode == '120000':
            if not src.is_symlink(): raise SystemExit('Expected tracked link: '+path)
            link=os.readlink(src)
            target=posixpath.normpath(posixpath.join(posixpath.dirname(path),link))
            if link.startswith('/') or '\\' in link or target=='..' or target.startswith('../'):
                raise SystemExit('Escaping/absolute symbolic link: '+path)
            files.append((src,path,mode)); continue
        if src.is_symlink(): raise SystemExit('Unexpected untracked symbolic link: '+path)
        if mode not in ('100644','100755') or not src.is_file(): raise SystemExit('Unsupported tracked path: '+path)
        files.append((src,path,mode))
    return files, submodules, excluded


def verify_optional_lfs_pointers(root, files):
    module = root/LFS_WALLET_ROOT
    if git(module, 'rev-parse', 'HEAD').decode().strip() != LFS_WALLET_PIN:
        raise SystemExit('Wallet-engine pointer provenance pin mismatch.')
    seen = set()
    for src, rel, mode in files:
        if mode == '120000': continue
        size = src.stat().st_size
        if rel not in OPTIONAL_LFS_TEST_PATHS and size >= 1024: continue
        data = src.read_bytes() if size < 1024 else b''
        if rel in OPTIONAL_LFS_TEST_PATHS:
            inside = rel[len(LFS_WALLET_ROOT)+1:]
            if (not LFS_POINTER.fullmatch(data) or data != git(module, 'show', LFS_WALLET_PIN+':'+inside)
                    or git(module, 'check-attr', 'filter', '--', inside).decode().strip() != inside+': filter: lfs'):
                raise SystemExit('Expected pinned optional UI-test LFS pointer; materialize with GIT_LFS_SKIP_SMUDGE=1: '+rel)
            seen.add(rel)
        elif data.startswith(b'version https://git-lfs.github.com/spec/v1'):
            raise SystemExit('Unreviewed potential LFS build input: '+rel)
    if seen != OPTIONAL_LFS_TEST_PATHS:
        raise SystemExit('Optional LFS test pointer set differs from reviewed pinned source.')
    print(f'Verified {len(seen)} exact pinned optional UI-test LFS pointers; no unreviewed source LFS pointers.')

def audit_vendor_defaults(root, files):
    # Known public upstream vendor literals are comparison needles in memory ONLY.
    # Never write them to source, report, or manifest.
    path='TMessagesProj/src/main/java/org/telegram/messenger/BuildVars.java'
    upstream=git(root,'show',PIN+':'+path)
    source=(root/path).read_bytes()
    needles={}
    for name,length in ((b'APP_HASH',32),(b'HUAWEI_APP_ID',9),(b'GOOGLE_AUTH_CLIENT_ID',72)):
        pattern=rb'public static String '+name+rb'\s*=\s*"([^"\r\n]*)"\s*;'
        hit=re.search(pattern,upstream); current=re.search(pattern,source)
        if hit is None or len(hit.group(1))!=length or current is None or current.group(1):
            raise SystemExit('Unexpected vendor declaration or non-neutral default: '+name.decode())
        needles[hit.group(1)]=name.decode()
    if not re.search(rb'public static int APP_ID\s*=\s*0\s*;',source):
        raise SystemExit('Legacy application ID default not neutralized')
    ns='{http://schemas.android.com/apk/res/android}'
    for p in (root/'TMessagesProj/config').rglob('AndroidManifest*.xml'):
        rel=p.relative_to(root).as_posix()
        def maps(tree):
            return [e.get(ns+'value','') for e in tree.iter('meta-data') if e.get(ns+'name','') in ('com.google.android.geo.API_KEY','com.google.android.maps.v2.API_KEY')]
        old=maps(ET.fromstring(git(root,'show',PIN+':'+rel)))
        current=maps(ET.parse(p).getroot())
        if len(old)!=1 or len(old[0])!=39 or current!=['']:
            raise SystemExit('Unexpected Maps declaration or non-neutral default: '+rel)
        needles[old[0].encode()]='MAPS'
    public_repo=b'makskorkishko1-dotcom/VodkaGram-Releases'
    unpublished_repo=public_repo.removesuffix(b'-Releases')
    private_pattern=re.compile(re.escape(unpublished_repo)+rb'(?!-Releases)')
    tail_len=max(max(map(len,needles)),len(public_repo))-1
    for src,rel,mode in files:
        if mode=='120000':
            for literal,label in needles.items():
                if literal in os.fsencode(os.readlink(src)):raise SystemExit('Legacy vendor identifier in symlink ('+label+'): '+rel)
            continue
        with src.open('rb') as f:
            tail=b''
            for block in iter(lambda:f.read(1024*1024),b''):
                data=tail+block
                for literal,label in needles.items():
                    if literal in data:
                        raise SystemExit('Legacy vendor identifier remains ('+label+'): '+rel)
                if any(m.end()+len(b'-Releases')<=len(data) for m in private_pattern.finditer(data)):
                    raise SystemExit('Private repository reference remains: '+rel)
                tail=data[-tail_len:]
            if private_pattern.search(tail):raise SystemExit('Private repository reference remains: '+rel)

def patch_paths(patch):
    added=set(); removed=set();text=patch.read_text(encoding='utf-8')
    if 'GIT binary patch' in text:raise SystemExit('Opaque binary delta is not a public source patch')
    for block in text.split('diff --git ')[1:]:
        if '\nnew file mode ' in block:
            q=re.search(r'^\+\+\+ b/(.+)$',block,re.M)
            if not q:raise SystemExit('Unrecognized reviewed new-file path')
            added.add(q[1])
        if '\ndeleted file mode ' in block:
            q=re.search(r'^--- a/(.+)$',block,re.M)
            if not q:raise SystemExit('Unrecognized reviewed removed-file path')
            removed.add(q[1])
    return added,removed

def verify_inputs(root,patch):
    release_assets.provision(root,verify=True)
    extra,removed=patch_paths(patch)
    if extra & set(release_assets.ADDED) or removed & set(release_assets.REMOVED):
        raise SystemExit('Asset changes must be provisioned separately, not encoded in patch')
    extra |= set(release_assets.ADDED)
    removed |= set(release_assets.REMOVED)
    actual=set(git(root,'ls-files','--others','--exclude-standard','-z').decode().strip('\0').split('\0'))
    if actual!=extra:raise SystemExit('Unexpected untracked file set in reviewed source')
    deleted=set(git(root,'ls-files','--deleted','-z').decode().strip('\0').split('\0'))
    if deleted!=removed:raise SystemExit('Unexpected deleted file set in reviewed source')
    return sorted(extra),sorted(removed)

def make_file_record(root,src,rel,mode,subs):
    if mode=='120000':
        link=os.readlink(src);b=os.fsencode(link)
        return {'sha256':hashlib.sha256(b).hexdigest(),'size':len(b),'mode':mode,'link':link}
    before=sha(src);record={'sha256':before,'size':src.stat().st_size,'mode':mode}
    if record['size']<8*1024*1024 and src.suffix.lower() not in {'.a','.jar','.aar','.so','.png','.webp','.jpg','.jpeg','.gif','.webm','.mp4','.ogg','.ttf','.otf','.tgs','.zip'}:
        data=src.read_bytes()
        if KEY_MARKER.search(data):
            if not known_public_test(rel):raise SystemExit('Unreviewed potential private key literal: '+rel)
            owner=max((x for x in subs if rel.startswith(x['path']+'/')),key=lambda x:len(x['path']),default=None)
            if owner is None:raise SystemExit('No pinned public upstream provenance for marker: '+rel)
            subroot=root/owner['path'];inside=rel[len(owner['path'])+1:];oid=git(subroot,'rev-parse','HEAD:'+inside).decode().strip()
            if git_blob_sha(data)!=oid:raise SystemExit('Public test fixture modified: '+rel)
            record['upstreamPublicFixture']={'commit':owner['commit'],'blob':oid,'purpose':'upstream-pinned public cryptographic unit test or parser marker; not a signing credential'}
    if sha(src)!=before:raise SystemExit('Source changed during manifest computation: '+rel)
    return record

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('source',type=Path);ap.add_argument('destination',type=Path)
    ap.add_argument('--patch',type=Path,required=True,help='Exact reviewed textual overlay to identify permitted additions/deletions; not exported')
    ap.add_argument('--manifest-only',action='store_true',help='Write the exact same source manifest without copying source files')
    args=ap.parse_args();root=args.source.resolve();dst=args.destination.resolve();patch=args.patch.resolve()
    if dst.exists() or root==dst or root in dst.parents:raise SystemExit('Choose a fresh staging destination outside source')
    if git(root,'rev-parse','HEAD').decode().strip()!=PIN:raise SystemExit('Unexpected pinned upstream revision')
    extra,removed=verify_inputs(root,patch)
    files,subs,excluded=source_scan(root,extra=extra,removed=removed)
    verify_optional_lfs_pointers(root, files)
    audit_vendor_defaults(root,files+[(patch,'reviewed textual patch','100644')])
    manifest={'format':2,'versionName':'1.1.0','versionCode':74350,'applicationId':'com.vodkagram.client','variant':'afatStandalone','abi':'arm64-v8a','debuggable':False,'publicUpdaterEnabled':True,'vendorOAuthDefault':'disabled','upstream':{'url':'https://github.com/arsLan4k1390/Cherrygram','commit':PIN},'androidBuildInputsMaterialized':all(s['materialized'] or s['optionalUpstreamTestOnly'] for s in subs),'allRecursivePinsMaterialized':all(s['materialized'] for s in subs),'submodules':sorted(subs,key=lambda s:s['path']),'excluded':sorted(excluded,key=lambda x:x['path']),'removedSourcePaths':removed,'releaseAssets':{'added':{p:h for p,(_,h) in release_assets.ADDED.items()},'retired':release_assets.REMOVED},'sourceDocs':{},'files':{}}
    if not manifest['androidBuildInputsMaterialized']:raise SystemExit('Incomplete required source; no export')
    props=(root/'gradle.properties').read_text()
    if 'VG_PUBLIC_VERSION_NAME=1.1.0' not in props or 'VG_PUBLIC_VERSION_CODE=74350' not in props:raise SystemExit('Unexpected release version')
    dst.mkdir(parents=True)
    for src,rel,mode in sorted(files,key=lambda v:v[1]):
        record=make_file_record(root,src,rel,mode,subs)
        manifest['files'][rel]=record
        if args.manifest_only:continue
        dest=dst/'android'/rel;dest.parent.mkdir(parents=True,exist_ok=True)
        if mode=='120000':
            os.symlink(record['link'],dest)
            if os.readlink(src)!=record['link']:raise SystemExit('Source symlink changed: '+rel)
        else:
            shutil.copyfile(src,dest)
            if sha(dest)!=record['sha256'] or sha(src)!=record['sha256']:raise SystemExit('Source changed during export: '+rel)
            os.chmod(dest,0o755 if mode=='100755' else 0o644)
    # Resolve links in source, but only exported paths/directories count as existing.
    dirs={''}
    for rel in manifest['files']:
        dirs.update(x.as_posix() for x in PurePosixPath(rel).parents if x.as_posix()!='.')
    for rel,record in manifest['files'].items():
        if record['mode']!='120000':continue
        target=(root/rel).resolve(strict=False)
        if not target.is_relative_to(root):raise SystemExit('Exported symlink escapes source tree: '+rel)
        relative=target.relative_to(root).as_posix();record['dangling']=not (relative=='.' or relative in manifest['files'] or relative in dirs)
        if not args.manifest_only:
            copied=(dst/'android'/rel).resolve(strict=False)
            if not copied.is_relative_to(dst/'android') or (not copied.exists())!=record['dangling']:raise SystemExit('Source/archive symlink discrepancy: '+rel)
    manifest['sourceIdentity']=hashlib.sha256(json.dumps(manifest['files'],sort_keys=True,separators=(',',':')).encode()).hexdigest()[:40]
    fixed=Path(__file__).resolve().parents[1]/'candidate-docs'
    docs={name:fixed/name for name in ('README.md','THIRD_PARTY_NOTICES.md','PRIVACY.md')}
    docs.update({name:root/name for name in ('LICENSE','ADDITIONAL_TERMS.md')})
    docs['tools/verify_public_source.py']=Path(__file__).with_name('verify_public_source.py')
    audit_vendor_defaults(root,[(src,rel,'100644') for rel,src in docs.items()])
    for rel,src in sorted(docs.items()):
        if src.is_symlink() or not src.is_file():raise SystemExit('Unexpected fixed source document: '+rel)
        manifest['sourceDocs'][rel]={'sha256':sha(src),'size':src.stat().st_size}
        if not args.manifest_only:
            dest=dst/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
            if sha(dest)!=manifest['sourceDocs'][rel]['sha256']:raise SystemExit('Source doc changed: '+rel)
    output=dst/'SOURCE_MANIFEST.json';output.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print(f"Source manifest: {len(files)} files, {len(subs)} pinned submodules; Android build inputs materialized={manifest['androidBuildInputsMaterialized']}; all upstream recursive pins materialized={manifest['allRecursivePinsMaterialized']}")
    print('SOURCE_MANIFEST_SHA256 '+sha(output))
if __name__=='__main__':main()
