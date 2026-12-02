import numpy as np, sys, wave
SR=44100
def env(n,a=0.005,d=0.35):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def tone(f,dur,kind="marimba",vol=.3):
    n=int(dur*SR); t=np.arange(n)/SR
    if kind=="marimba": w=np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*4*f*t)*np.exp(-t*18)+.12*np.sin(2*np.pi*10*f*t)*np.exp(-t*40); e=env(n,.002,.28)
    elif kind=="pad": w=sum(np.sin(2*np.pi*f*k*t+k)/k for k in (1,2,3)); e=np.minimum(1,t/.8)*np.minimum(1,(dur-t)/.8)
    elif kind=="pluck": w=np.sign(np.sin(2*np.pi*f*t))*.3+np.sin(2*np.pi*f*t); e=env(n,.002,.18)
    elif kind=="bass": w=np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*2*f*t); e=env(n,.005,.5)
    elif kind=="brass": w=sum(np.sin(2*np.pi*f*k*t)/k**.8 for k in range(1,7)); e=np.minimum(1,t/.06)*np.exp(-t*.6)
    return w*e*vol
def kick(vol=.9):
    n=int(.35*SR); t=np.arange(n)/SR; f=50+90*np.exp(-t*30); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)*vol
def snare(vol=.35):
    n=int(.2*SR); t=np.arange(n)/SR; return (np.random.randn(n)*.7+np.sin(2*np.pi*190*t)*.5)*np.exp(-t*22)*vol
def hat(vol=.12):
    n=int(.05*SR); t=np.arange(n)/SR; return np.random.randn(n)*np.exp(-t*90)*vol
def tom(f=110,vol=.6):
    n=int(.4*SR); t=np.arange(n)/SR; ff=f*(1+.5*np.exp(-t*20)); return np.sin(2*np.pi*np.cumsum(ff)/SR)*np.exp(-t*7)*vol
def put(buf,x,at):
    i=int(at*SR); j=min(len(buf),i+len(x))
    if j>i: buf[i:j]+=x[:j-i]
N=lambda m:440*2**((m-69)/12)
def make(style,dur):
    np.random.seed(7); L=np.zeros(int(dur*SR)+SR); 
    prog=[[60,64,67],[57,60,64],[53,57,60],[55,59,62]]
    if style=="happy":
        bpm=112; b=60/bpm
        for bar in range(int(dur/(4*b))+1):
            ch=prog[bar%4]; t0=bar*4*b
            put(L,tone(N(ch[0]-24),4*b,"bass",.35),t0); put(L,tone(N(ch[0]-24+7),2*b,"bass",.25),t0+2*b)
            pat=[0,1,2,1,2,1,0,2]
            for k,p in enumerate(pat): put(L,tone(N(ch[p]+12),b,"marimba",.22),t0+k*b/2)
            for k in range(4): put(L,kick(.5),t0+k*b) if k%2==0 else put(L,snare(.18),t0+k*b)
            for k in range(8): put(L,hat(.06),t0+k*b/2)
    elif style=="quiet":
        b=60/70
        for bar in range(int(dur/(4*b))+1):
            ch=prog[bar%4]; t0=bar*4*b
            for m in ch: put(L,tone(N(m),4*b+.8,"pad",.08),t0)
            for k,p in enumerate([0,2,1,2]): put(L,tone(N(ch[p]+12),b*1.5,"marimba",.12),t0+k*b)
    elif style=="epic":
        b=60/90; ep=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]
        for bar in range(int(dur/(4*b))+1):
            ch=ep[bar%4]; t0=bar*4*b
            for m in ch: put(L,tone(N(m-12),4*b,"brass",.09),t0)
            put(L,tone(N(ch[0]-24),4*b,"bass",.4),t0)
            for k in range(8): put(L,tom(70 if k%4==0 else 110,.55 if k%4==0 else .3),t0+k*b/2)
    elif style=="drums":
        b=60/100
        for bar in range(int(dur/(4*b))+1):
            t0=bar*4*b
            for k,f in enumerate([90,0,140,90,0,140,180,140]):
                if f: put(L,tom(f,.5),t0+k*b/2)
            for k in range(16): put(L,hat(.05),t0+k*b/4)
            put(L,kick(.7),t0)
    L=L[:int(dur*SR)]
    fade=int(1.2*SR); L[-fade:]*=np.linspace(1,0,fade); L[:int(.05*SR)]*=np.linspace(0,1,int(.05*SR))
    L=L/max(1e-6,np.abs(L).max())*.85
    st=np.stack([L,np.roll(L,int(.012*SR))*.9],1)
    return (st*32767).astype(np.int16)
style,dur,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
a=make(style,dur); w=wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes()); w.close(); print(out)
