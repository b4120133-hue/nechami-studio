#!/usr/bin/env python3
"""Rebuild a file the browser sent in pieces.
In the browser page: window.__all = base64 of the file; then for k=0..N-1 run
  "<TAG>"+String(k).padStart(2,"0")+":"+window.__all.slice(k*600000,(k+1)*600000)+":END"
(600000-char pieces always arrive whole; bigger ones get cut.)
usage: grab.py TAG out_file   -> searches all saved tool results and session transcripts for TAGnn:...:END"""
import sys,glob,json,re,base64,os
tag,out=sys.argv[1],sys.argv[2]; parts={}
pat=re.compile(re.escape(tag)+r'(\d\d):([A-Za-z0-9+/=]*):END')
files=glob.glob('/root/.claude/projects/*/*/tool-results/*.txt')+glob.glob('/root/.claude/projects/*/tool-results/*.txt')+glob.glob('/root/.claude/projects/*/*.jsonl')
for f in sorted(files,key=os.path.getmtime):
    try: t=open(f,errors='ignore').read()
    except Exception: continue
    if tag not in t: continue
    if f.endswith('.txt'):
        try: t=''.join(x.get('text','') for x in json.loads(t))
        except Exception: pass
    for m in pat.finditer(t): parts[int(m.group(1))]=m.group(2)
ks=sorted(parts); assert ks==list(range(len(ks))),("missing pieces",ks)
open(out,'wb').write(base64.b64decode(''.join(parts[k] for k in ks))); print(out,len(ks),"pieces",os.path.getsize(out),"bytes")
