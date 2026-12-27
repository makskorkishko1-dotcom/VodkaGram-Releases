#!/usr/bin/env python3
"""Remove exact vendor defaults from a clean pinned public upstream checkout."""
import re, subprocess, sys
from pathlib import Path
PIN='2b70c7430f31f9d02309187b533f4faa2fdd70b8'
ROOT=Path(sys.argv[1]).resolve()
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args])
if git('rev-parse','HEAD').decode().strip()!=PIN:raise SystemExit('Unexpected pinned source')
if git('status','--porcelain','--untracked-files=all').strip():raise SystemExit('Sanitize only a clean fresh upstream checkout')
p=ROOT/'TMessagesProj/src/main/java/org/telegram/messenger/BuildVars.java';s=p.read_text()
for typ,name,value,pattern_value in [('int','APP_ID','0',r'[0-9]+'),('String','APP_HASH','""',r'"[^"\r\n]*"'),('String','HUAWEI_APP_ID','""',r'"[^"\r\n]*"'),('String','GOOGLE_AUTH_CLIENT_ID','""',r'"[^"\r\n]*"')]:
 pattern=re.compile(r'(?m)^(\s*public static '+typ+' '+name+r' = )('+pattern_value+r')(;\s*)$')
 if len(pattern.findall(s))!=1:raise SystemExit('Unexpected declaration: '+name)
 s=pattern.sub(lambda m:m[1]+value+m[3],s,count=1)
p.write_text(s)
paths=['debug/AndroidManifest.xml','debug/AndroidManifest_SDK23.xml','release/AndroidManifest.xml','release/AndroidManifest_SDK23.xml','release/AndroidManifest_standalone.xml']
pattern=re.compile(r'(android:name="com\.google\.android\.maps\.v2\.API_KEY"\s+android:value=")([^"]*)(")')
for rel in paths:
 p=ROOT/'TMessagesProj/config'/rel;s=p.read_text();m=list(pattern.finditer(s))
 if len(m)!=1 or len(m[0][2])!=39:raise SystemExit('Unexpected Maps declaration: '+rel)
 p.write_text(pattern.sub(lambda x:x[1]+x[3],s,count=1))
print('Pinned upstream vendor defaults neutralized.')
