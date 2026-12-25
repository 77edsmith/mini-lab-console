# Original tune in D Dorian. Every pitched voice is a simulated Atari Punk Console:
# 555 no. 1 runs free at F; each of its pulses triggers 555 no. 2, a one-shot of width w, unless it is still busy.
# The output drops to F/n as w grows, which gives the circuit its stepped, raspy tone.
import numpy as np, wave
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sr=48000; OS=4; hi=sr*OS; L=46.2; N=int(L*sr); rng=np.random.default_rng(5); mix=np.zeros((N,2)); wet=np.zeros((N,2))
f=lambda m:440*2**((m-69)/12)
def flt(x,c,k,o=2): return sosfilt(butter(o,c,k,fs=sr,output='sos'),x)
lp=lambda x,c,o=2:flt(x,c,'low',o); hp=lambda x,c,o=2:flt(x,c,'high',o)
T=lambda d:np.arange(int(round(d*sr)))/sr
def apc(F,w):                      # F, w: arrays at the high rate (Hz, seconds)
    n=len(F); ph=np.cumsum(F)/hi; e=np.flatnonzero(np.floor(ph)>np.floor(np.concatenate([[ph[0]-F[0]/hi],ph[:-1]]))); fr=(ph[e]-np.floor(ph[e]))/F[e]*hi
    d=np.zeros(n+2); busy=-1.
    for i,q in zip(e,fr):
        s=i-q
        if s<busy: continue
        b=s+w[i]*hi; busy=b
        for p,g in((s,1),(b,-1)):
            if 0<=p<n: k=int(p); a=p-k; d[k]+=g*(1-a); d[k+1]+=g*a
    y=np.cumsum(d)[:n]; y=resample_poly(y,1,OS); return y
def voice(m,d,n=4,sw=.35,vib=0,bend=0):   # a note: F/n lands on the pitch, the one-shot width wobbles for tone
    k=int(round(d*sr))*OS; t=np.arange(k)/hi; p=f(m)*2**((bend*np.exp(-t/.03)+vib*np.sin(2*np.pi*5.6*t)*np.clip((t-.18)/.2,0,1))/12); F=p*n
    w=(n-1+.5+sw*np.sin(2*np.pi*(1.1/max(d,.4))*t-1.2))/F; y=apc(F,w); y=hp(y-y.mean(),35); r=max(1e-6,np.sqrt((y**2).mean())); return y/r*.3
def env(x,a=.003,r=.02,dec=None):
    t=np.arange(len(x))/sr; e=np.minimum(1,t/a)*np.minimum(1,np.maximum(0,(len(x)/sr-t)/r)); return x*e*(np.exp(-t/dec) if dec else 1)
def add(s,t,g=1,pan=0,w=0):
    i=int(round(t*sr))
    if i<0 or i>=N: return
    s=s[:N-i]; st=np.stack([s*np.cos((pan+1)*np.pi/4),s*np.sin((pan+1)*np.pi/4)],1)*1.414*g; mix[i:i+len(s)]+=st; wet[i:i+len(s)]+=st*w
def lofi(x,h): return np.repeat(x[::h],h)[:len(x)]            # held noise, like an old game chip
def kick(): t=T(.26); return np.sign(np.sin(2*np.pi*(50*t+130*.03*(1-np.exp(-t/.03)))))*np.exp(-t/.075)*.35+np.sin(2*np.pi*(50*t+130*.03*(1-np.exp(-t/.03))))*np.exp(-t/.1)*.8
def snare(): t=T(.2); return (lofi(rng.choice([-1.,1.],len(t)),7)*np.exp(-t/.05)*.5+np.sin(2*np.pi*190*t)*np.exp(-t/.03)*.5)
def hat(d=.018): t=T(.09); return hp(lofi(rng.choice([-1.,1.],len(t)),2),6000)*np.exp(-t/d)*.4
# D Dorian: D E F G A B C.  Dm7 - G - Dm7 - C, one bar (2 s) each; B natural is the Dorian colour
D,E_,F_,G,A,B,C=62,64,65,67,69,71,72
root=[38,43,38,36]; arp=[[62,65,69,72],[62,67,71,74],[62,65,69,71],[60,64,67,71]]
q=.25
def riff(bar): return [
 [(0,D,2),(2,F_,1),(3,G,1),(4,A,2),(6,B,1),(7,A,1)],
 [(0,G,2),(2,B,1),(3,D+12,2),(5,C,1),(6,B,1),(7,G,1)],
 [(0,A,1),(1,C,1),(2,B,2),(4,A,1),(5,G,1),(6,F_,1),(7,E_,1)],
 [(0,G,2),(2,E_,1),(3,C-12,1),(4,E_,1),(5,G,1),(6,B,2)]][bar%4]
# intro: the console alone, its width knob stepping down and up through F/n
steps=[1,2,3,4,6,8,6,4,3,2,3,4,2,1,2,1]; Fb=f(74)
k=int(4*hi); t=np.arange(k)/hi; nn=np.array(steps)[np.minimum(len(steps)-1,(t/.25).astype(int))]; w=(nn-.5+.32*np.sin(2*np.pi*2*t))/Fb; y=apc(np.full(k,Fb),w); y=hp(y-y.mean(),40)
add(env(lp(y,4200),.01,.03)*np.clip(T(4.0)/1.2,0.12,1),0,.26,0,.3)
def boom(t0,g=1): t=T(1.6); add(np.sin(2*np.pi*(38*t+45*.08*(1-np.exp(-t/.08))))*np.exp(-t/.45),t0,.85*g,0,.1); add(lp(lofi(rng.choice([-1.,1.],len(t)),9),3000)*np.exp(-t/.25)*.3,t0,.7*g,0,.4)
boom(4); boom(38,.85)
side=np.ones(N)
for bar in range(2,21):                       # 4 s to 42 s
    t0=bar*2.; full=t0>=10 and t0!=34; r=root[bar%4]
    for b in range(4):                        # drums
        tb=t0+b*.5
        if t0>=8 and (full or b%2==0):
            add(kick(),tb,.8 if full else .5); i=int(tb*sr); e=np.exp(-T(.25)/.07); side[i:i+len(e)]=np.minimum(side[i:i+len(e)],1-.5*e)
        if full and b%2: add(snare(),tb,.5,0,.15)
        if t0>=6:
            for h in range(4 if t0>=20 else 2): add(hat(.035 if h==(2 if t0>=20 else 1) else .014),tb+h*(.125 if t0>=20 else .25),.26 if h%2==0 else .17,.3)
    bp=[0,0,12,0,7,0,12,10] if bar%4!=3 else [0,0,12,0,7,0,11,12]   # bass, eighths
    for i,s in enumerate(bp):
        if t0>=6 or i%4==0: add(env(lp(voice(r+s,.21,3,.3),900 if full else 520),.004,.03),t0+i*q,.62)
    if t0>=6:                                  # arpeggio, sixteenths
        for i in range(16): add(env(lp(voice(arp[bar%4][[0,2,1,3][i%4]]+12,.11,2+(i//4)%2,.3),5200),.002,.02,.07),t0+i*.125,.17 if full else .13,(-.55,.55,-.25,.25)[i%4],.25)
    if t0 in(10,12,20,22,24,26,28,30,32,38,40):  # lead
        up=12 if t0>=26 and t0<34 or t0>=38 else 0
        for s,m,l in riff(bar-10 if t0>=20 else bar-5): add(env(lp(voice(m+up,l*q*.92,5 if not up else 4,.4,.18,-1.2 if s==0 else 0),5600),.004,.03),t0+s*q,.40,.05,.35)
# last chord: D minor 7 with the B on top, then a slow step down
for i,m in enumerate((38,50,57,62,65,71)): add(env(lp(voice(m,3.6,3,.45),3800 if i else 700),.01,.4,1.15),42,.5 if i==0 else .17,(-.4,.4)[i%2] if i else 0,.4)
for i,n_ in enumerate((1,2,3,4,6,8)):
    k=int(.16*hi); y=apc(np.full(k,Fb),np.full(k,(n_-.4)/Fb)); add(env(lp(y-y.mean(),4500),.003,.02),42.5+i*.25,.2*(1-i*.1),0,.5)
# picture effects, same moments as before
t=T(.08); add(hp(rng.standard_normal(len(t)),1800)*np.exp(-t/.012),9.95,.6,0,.2); t=T(.18); add(np.sin(2*np.pi*140*t)*np.exp(-t/.04),9.95,.8)
for i,m in enumerate((74,77,81,86)): add(env(voice(m,.09,2),.002,.02),10.35+i*.06,.2,0,.4)
def whoosh(t0,d=.5,g=.25): t=T(d); add(lp(hp(lofi(rng.standard_normal(len(t)),3),500),4200)*np.sin(np.pi*t/d)**2,t0,g,0,.3)
for z in(7.7,13.75,19.75,27.75,33.75,37.6): whoosh(z)
dor=[74,76,77,79,81,83,84,86,88,89,91,93,95]
for i in range(13): add(env(voice(dor[i],.07,2),.002,.02,.04),22.2+i*.4,.2,(-.4,.4)[i%2],.4); add(hat(.01),20.5+i*.13,.5,(i%5-2)/3)
for i in range(18): add(env(voice(dor[i%13]-12*(i%13<0),.05,2),.002,.015,.03),35.1+i*.115,.16,(i%3-1)*.4,.25)
# 14 to 20 s: the knob on screen IS the console's width knob; it steps through in-scale divisions
ss=lambda v:(lambda c:c*c*(3-2*c))(np.clip(v,0,1)); k=int(4.8*hi); t=15+np.arange(k)/hi; kn=ss((t-15.2)/1.4)-ss((t-17.4)/1.2)*.65
div=np.array([8,6,4,3,2,1]); nn=div[np.clip((kn*5.99).astype(int),0,5)]; F1=f(86); y=apc(np.full(k,F1),(nn-.5+.3*np.sin(2*np.pi*6*t))/F1); add(env(lp(hp(y-y.mean(),60),4800),.05,.3),15,.24,-.15,.3)
mix*=side[:,None]
ir=rng.standard_normal((int(1.1*sr),2))*np.exp(-np.arange(int(1.1*sr))/sr/.24)[:,None]; ir[:,0]=lp(ir[:,0],4500); ir[:,1]=lp(ir[:,1],4500); ir/=np.sqrt((ir**2).sum(0))
dl=int(.375*sr); echo=np.zeros_like(wet); echo[dl:]=wet[:-dl]*.35; echo[2*dl:]+=wet[:-2*dl,::-1]*.15
out=mix+echo+.4*np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)
out=np.tanh(out*.95); out/=abs(out).max()/.89; fd=int(1.4*sr); out[-fd:]*=np.linspace(1,0,fd)[:,None]**1.3
wv=wave.open('music2.wav','wb'); wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes((out*32767).astype('<i2').tobytes()); wv.close()
# checks
for m in (38,62,71,74): 
    v=voice(m,1.0,3); a=fftconvolve(v,v[::-1])[len(v)-1:]; lo=int(sr/f(m)*.6); hi_=int(sr/f(m)*1.5); p=lo+np.argmax(a[lo:hi_]); print(m,'wanted %.1f got %.1f Hz'%(f(m),sr/p))
X=out.mean(1); ch=np.zeros(12)
for i in range(4*sr,43*sr,8192):
    S=abs(np.fft.rfft(X[i:i+16384]*np.hanning(16384)))**2; fr=np.fft.rfftfreq(16384,1/sr); g=(fr>130)&(fr<1000); np.add.at(ch,(np.round(69+12*np.log2(fr[g]/440)).astype(int))%12,S[g])
print({n:round(float(v/ch.max()),2) for n,v in zip('C C# D Eb E F F# G G# A Bb B'.split(),ch)})
print([round(20*np.log10(np.sqrt((out[a*sr:(a+4)*sr]**2).mean())+1e-9),1) for a in range(0,46,4)])
