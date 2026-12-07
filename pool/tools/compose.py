#!/usr/bin/env python3
"""Finish a Nechamit video: AI clip + title + logo + closing card + music (+ optional voice).
usage: compose.py clip.mp4 spec.json music_style out.mp4 [voice.mp3]
spec.json: {"kicker","title", and either "need"+"how"+"needT"+"howT" (steps card) or "line" (one sentence card); optional "card_secs" (default 5)}"""
import sys,os,json,subprocess,tempfile
D=os.path.dirname(os.path.abspath(__file__))
clip,specf,style,out=sys.argv[1:5]; voice=sys.argv[5] if len(sys.argv)>5 else None
spec=json.load(open(specf)); tmp=tempfile.mkdtemp()
def run(c): subprocess.run(c,check=True)
if spec.get("skip_start"):
    ss=float(spec["skip_start"]); cl2=tmp+"/clean.mp4"
    run(["ffmpeg","-v","error","-y","-ss",str(ss),"-i",clip,"-an","-filter_complex","[0:v]split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0","-c:v","libx264","-preset","veryfast","-crf","18",cl2]); clip=cl2
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",clip],capture_output=True,text=True).stdout)
hascard=bool(spec.get("need") or spec.get("line") or spec.get("shabbat")); C=float(spec.get("card_secs",5)) if hascard else 0; T=round(dur+C,2)
env=dict(os.environ); env["NODE_PATH"]=subprocess.run(["npm","root","-g"],capture_output=True,text=True).stdout.strip()
subprocess.run(["node",D+"/overlays.js",specf,tmp],check=True,env=env)
musicwav=tmp+"/m.wav"
mfile=style if os.path.isfile(style) else D+"/music/"+style+".m4a"   # a real track: a file path (from the Drive music library) or pool/tools/music/<style>.m4a
if os.path.exists(mfile):
    ss=str(spec.get("music_start",0)); fo=max(0.0,T-1.5)
    run(["ffmpeg","-v","error","-y","-ss",ss,"-stream_loop","-1","-i",mfile,"-t",str(T),"-af",f"afade=t=in:d=0.6,afade=t=out:st={fo}:d=1.5","-ac","2","-ar","44100",musicwav])
elif style!="none": run(["python3",D+"/music.py",style,str(T),musicwav])
inp=["-i",clip,"-loop","1","-t",str(T),"-i",tmp+"/title.png","-loop","1","-t",str(T),"-i",tmp+"/logo.png"]
fc=[f"[0:v]scale=720:1280,setsar=1,fps=30,format=yuv420p,trim=duration={dur},setpts=PTS-STARTPTS,split=2[v][vl]",
    f"[1:v]fps=30,format=rgba,fade=in:st=0.4:d=0.6:alpha=1,fade=out:st={max(4.4,dur-1.1)}:d=0.6:alpha=1[t]","[v][t]overlay=0:0:shortest=1[v1]"]
n=3
if hascard:
    inp+=["-loop","1","-t",str(C+1),"-i",tmp+"/card.png","-loop","1","-t",str(C+1),"-i",tmp+"/cardbg.png"]
    if spec.get("card_bg")=="blur":  # old look: the last frame blurred behind the card
        fc+=[f"[vl]trim=start={max(0,dur-0.1)},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={C+1},trim=duration={C},boxblur=18:2,eq=brightness=-0.18:saturation=1.1[bg]",f"[{n+1}:v]nullsink"]
    else:  # default: clean background, so no text ever sits on Nechamit's face
        fc+=["[vl]nullsink",f"[{n+1}:v]fps=30,format=yuv420p,trim=duration={C},setpts=PTS-STARTPTS[bg]"]
    fc+=[f"[{n}:v]fps=30,format=rgba[cd]","[bg][cd]overlay=0:0:shortest=1,fade=in:st=0:d=0.6[card]","[v1][card]concat=n=2:v=1:a=0[vv]"]; n+=2
else: fc+=["[vl]nullsink","[v1]null[vv]"]
fc+=[f"[2:v]fps=30,format=rgba,fade=in:st=0.8:d=0.6:alpha=1,fade=out:st={max(1,dur-0.6)}:d=0.5:alpha=1[lg]","[vv][lg]overlay=0:0:shortest=1[out]"]
amix=[]
if style!="none":
    inp+=["-i",musicwav]; fc+=[f"[{n}:a]atrim=0:{T},volume={spec.get('music_gain',0.35) if voice else 1.0}[mus]"]; amix.append("[mus]"); n+=1
if voice:
    inp+=["-i",voice]; vd=int(float(spec.get("voice_delay",0.6))*1000); fc+=[f"[{n}:a]adelay={vd}|{vd},apad,atrim=0:{T},volume={spec.get('voice_gain',1.6)}[vo]"]; amix.append("[vo]"); n+=1
if amix:
    fc+=[("".join(amix)+f"amix=inputs={len(amix)}:normalize=0," if len(amix)>1 else amix[0]+"anull,")+f"afade=out:st={T-1.4}:d=1.4,alimiter=limit=0.95[a]"]
cmd=["ffmpeg","-loglevel","error","-y"]+inp+["-filter_complex",";".join(fc),"-map","[out]"]+(["-map","[a]"] if amix else [])+["-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart","-t",str(T),out]
run(cmd); print(out,T)
