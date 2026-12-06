#!/usr/bin/env python3
"""Burn Hebrew subtitles (what Nechamit says) onto a finished video.
usage: subs.py in.mp4 subs.json out.mp4
subs.json: [{"t0":0.2,"t1":4.1,"text":"שלום ילדים!"}, ...]  optional "pos":"top" (default bottom, right of the logo).
Keep each piece short (≤ ~45 chars, 2 lines). Time it from the speech (loudness of the voice band) – see PIPELINE 4d-subs."""
import sys,os,json,subprocess,tempfile
D=os.path.dirname(os.path.abspath(__file__)); src,sf,out=sys.argv[1:4]; subs=json.load(open(sf)); tmp=tempfile.mkdtemp()
env=dict(os.environ); env["NODE_PATH"]=subprocess.run(["npm","root","-g"],capture_output=True,text=True).stdout.strip()
subprocess.run(["node",D+"/subs.js",sf,tmp],check=True,env=env)
inp=["-i",src]; fc=[]; last="0:v"
for i,s in enumerate(subs):
    inp+=["-loop","1","-i",f"{tmp}/s{i}.png"]
    t0,t1=float(s["t0"]),float(s["t1"])
    fc.append(f"[{i+1}:v]format=rgba,fade=in:st={t0}:d=0.15:alpha=1,fade=out:st={t1-0.15}:d=0.15:alpha=1[p{i}]")
    fc.append(f"[{last}][p{i}]overlay=0:0:shortest=1:enable='between(t,{t0},{t1})'[o{i}]"); last=f"o{i}"
subprocess.run(["ffmpeg","-loglevel","error","-y"]+inp+["-filter_complex",";".join(fc),"-map",f"[{last}]","-map","0:a?","-c:v","libx264","-preset","veryfast","-crf","19",
                "-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",out],check=True)
print(out)
