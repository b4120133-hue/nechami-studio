#!/usr/bin/env python3
"""Build a voice track that replaces Grok's own speech with Nechamit's ElevenLabs voice, line by line, at the same moments.
usage: voicetrack.py grok.mp4 out.wav "0-15:take_a.mp3,take_b.mp3" "15-25:..." ...
For each shot window it finds where Grok's character speaks, picks the take whose length is closest, trims its silence,
stretches it a little (max ±20%) to fit, and places it where Grok's speech starts."""
import sys,subprocess,numpy as np,tempfile,os
SR=44100
def load(path):
    r=subprocess.run(["ffmpeg","-v","error","-i",path,"-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True,check=True)
    return np.frombuffer(r.stdout,np.int16).astype(np.float32)/32768
def trim(a,th=0.02):
    idx=np.where(np.abs(a)>th)[0]; return a[max(0,idx[0]-int(.03*SR)):idx[-1]+int(.08*SR)] if len(idx) else a
def stretch(a,r):
    t=tempfile.mktemp(suffix=".wav"); o=tempfile.mktemp(suffix=".wav")
    import wave; w=wave.open(t,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(["ffmpeg","-v","error","-y","-i",t,"-af",f"atempo={r:.4f}",o],check=True); return load(o)
grok,out=sys.argv[1],sys.argv[2]; g=load(grok); T=len(g)/SR; track=np.zeros(len(g)+SR)
fr=int(.02*SR); env=np.array([np.sqrt((g[i:i+fr]**2).mean()) for i in range(0,len(g)-fr,fr)])
th=max(0.015,np.percentile(env,60)*0.9)
for spec in sys.argv[3:]:
    win,takes=spec.split(":",1); a,b=map(float,win.split("-")); takes=takes.split(",")
    i0,i1=int(a/.02),min(len(env),int(b/.02)); seg=np.where(env[i0:i1]>th)[0]
    if len(seg): on=(i0+seg[0])*.02; off=(i0+seg[-1])*.02+.1
    else: on=a+.3; off=b-.3
    gd=max(.5,off-on); vs=[trim(load(t)) for t in takes]; v=min(vs,key=lambda x:abs(len(x)/SR-gd))
    r=(len(v)/SR)/gd; r=min(1.12,max(0.92,r)); v=stretch(v,r) if abs(r-1)>.02 else v
    v=v[:int((b-on)*SR)]; s=int(on*SR); track[s:s+len(v)]+=v[:len(track)-s]
    print(f"shot {a}-{b}: grok speech {on:.2f}-{off:.2f} ({gd:.2f}s), take {len(v)/SR:.2f}s, stretch {r:.2f}")
import wave; w=wave.open(out,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(track[:len(g)],-1,1)*32767).astype(np.int16).tobytes()); w.close(); print(out,T)
