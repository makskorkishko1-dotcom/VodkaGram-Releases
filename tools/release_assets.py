"""Provision the reviewed source-only license remedy at the exact public upstream pin.
No network, secrets, recursive deletion, or opaque original binary in our overlay.
"""
import hashlib
from pathlib import Path
import subprocess
import sys

PIN = '2b70c7430f31f9d02309187b533f4faa2fdd70b8'
BASE = Path(__file__).resolve().parents[1] / 'release-assets'
REMOVED = {
    'TMessagesProj/libs/libgsaverification-client.aar': 'fe6fac5a24d8fd576998540fe63c34890818f4b464529729610a3fb3b42d1be4',
    'TMessagesProj/src/main/assets/fonts/gilroy_extrabold.ttf': 'c469b313ad0ba30acf987c3630ca12052193109c163f4d8f15a210b7781d0030',
}
ADDED = {
    'TMessagesProj/src/main/assets/fonts/roboto_black.ttf': ('roboto_black.ttf', '6ca9c892798579f5bf87a497bd9b9e087ecae16c75ee2209ae7bc86e27e8ff64'),
    'TMessagesProj/src/main/assets/fonts/roboto_black.LICENSE.txt': ('roboto_black.LICENSE.txt', 'c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4'),
    'TMessagesProj/src/main/assets/fonts/roboto_black.NOTICE.txt': ('roboto_black.NOTICE.txt', '02348f0c140eaa7266b6e65981e36ed0f1f3934f88d12c164f44123bed879343'),
    'TMessagesProj/src/main/assets/licenses/Boost-LICENSE_1_0.txt': ('Boost-LICENSE_1_0.txt', 'c9bff75738922193e67fa726fa225535870d2aa1059f91452c411736284ad566'),
    'TMessagesProj/src/main/assets/licenses/TinyLID-LICENSE': ('TinyLID-LICENSE', '3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986'),
    'TMessagesProj/src/main/assets/licenses/NATIVE-LICENSE-PROVENANCE.txt': ('NATIVE-LICENSE-PROVENANCE.txt', 'ef05f0746dac4e2312c0e177b592345c4b1e1444128194a6c17975536a81eb79'),
}

def digest(path):
    if path.is_symlink() or not path.is_file():
        raise SystemExit('Expected ordinary source asset file.')
    return hashlib.sha256(path.read_bytes()).hexdigest()

def ensure_path(root, relative):
    p = root / relative
    if p.resolve() != p or not p.is_relative_to(root):
        raise SystemExit('Unexpected symlink or non-local asset path.')
    return p

def provision(root, verify=False):
    root = root.resolve()
    if subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip() != PIN:
        raise SystemExit('Unexpected upstream revision; assets not modified.')
    pending_delete=[]; pending_copy=[]
    for relative, expected in REMOVED.items():
        p = ensure_path(root, relative)
        if verify:
            if p.exists(): raise SystemExit('Retired asset remains: '+relative)
        else:
            if digest(p) != expected: raise SystemExit('Retired asset digest mismatch: '+relative)
            pending_delete.append(p)
    for relative,(name,expected) in ADDED.items():
        src = BASE / name
        if digest(src) != expected: raise SystemExit('Approved license/font asset digest mismatch: '+name)
        p = ensure_path(root, relative)
        if verify:
            if digest(p) != expected: raise SystemExit('Prepared asset digest mismatch: '+relative)
        else:
            if p.exists(): raise SystemExit('New asset would overwrite existing file: '+relative)
            pending_copy.append((p,src.read_bytes()))
    if not verify:
        for p,data in pending_copy:
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb') as f: f.write(data)
        for p in pending_delete: p.unlink()
        provision(root,verify=True)
    print('Reviewed release assets and license notices '+('verified.' if verify else 'prepared.'))

if __name__ == '__main__':
    if len(sys.argv) not in (2,3) or len(sys.argv)==3 and sys.argv[2]!='--verify':
        raise SystemExit('Usage: release_assets.py SOURCE [--verify]')
    provision(Path(sys.argv[1]),len(sys.argv)==3)
