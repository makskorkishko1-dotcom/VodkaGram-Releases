#!/usr/bin/env bash
# Reconstruction only. No credentials, APK build, release or artifact upload.
set -euo pipefail
# Retain exact Git LFS pointers for the pinned optional UI-test snapshots.
export GIT_LFS_SKIP_SMUDGE=1
here=$(cd "$(dirname "$0")/.." && pwd)
out=${1:?Supply a new empty destination name}
[[ ! -e "$out" ]] || { echo 'Choose new destination'; exit 2; }
mkdir -p "$out"
out=$(cd "$out" && pwd)
root="$out/upstream"
base=2b70c7430f31f9d02309187b533f4faa2fdd70b8
(cd "$here" && sha256sum -c SHA256SUMS)
git init -q "$root"
git -C "$root" remote add origin https://github.com/arsLan4k1390/Cherrygram.git
git -C "$root" fetch -q --depth 1 origin "$base"
git -C "$root" switch -q --detach FETCH_HEAD
[[ $(git -C "$root" rev-parse HEAD) == "$base" ]]
python3 -B "$here/tools/sanitize_upstream.py" "$root"
python3 -B "$here/tools/release_assets.py" "$root"
git -C "$root" apply --check "$here/vodkagram-public.patch"
git -C "$root" apply "$here/vodkagram-public.patch"
git -C "$root" submodule update --init --recursive --depth=1 --jobs=4
python3 -B "$here/tools/export_public_source.py" "$root" "$out/candidate" --patch "$here/vodkagram-public.patch"
python3 -B "$here/tools/verify_public_source.py" "$out/candidate"
(cd "$out/candidate" && sha256sum -c "$here/EXPECTED_MANIFEST_SHA256")
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -I 'gzip -1' -cf "$out/VodkaGram-v1.2.0-source.tar.gz" -C "$out/candidate" .
[[ $(stat -c %s "$out/VodkaGram-v1.2.0-source.tar.gz") -lt 2147483648 ]] || { echo 'Archive exceeds release asset limit'; exit 1; }
printf '%s\n' 'Source-only verification complete; no artifact uploaded or release modified.'
(cd "$out" && sha256sum -c "$here/EXPECTED_ARCHIVE_SHA256")
