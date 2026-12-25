# Runs a card's own part list through ngspice with the console knobs, buttons and speaker attached
import subprocess,re,sys,numpy as np
from projects import *
MOD='''
.subckt OPA p n o vp vn
Rin p n 2meg
Rb1 p 0 1g
Rb2 n 0 1g
Gm 0 x value={8e-6*tanh((V(p)-V(n))*25)}
Rx x 0 200meg
D1 x vp DS
D2 vn x DS
Cx x 0 16p
Bo y 0 V=(V(vp)+V(vn)+0.5)/2+(V(vp)-V(vn)-2.5)/2*tanh((V(x)-(V(vp)+V(vn)+0.5)/2)/((V(vp)-V(vn)-2.5)/2))
Ro y o 75
Iq vp vn 1.7m
.ends
.subckt T555 g tr o rs cv th ds vp
Ra vp cv 5k
Rb cv m 5k
Rc m g 5k
Bs s 0 V=V(rs,g)<0.7 ? 0 : (V(tr)<V(m) ? 5 : (V(th)>V(cv) ? 0 : V(q)))
Rs s q 100
Cq q 0 1n ic=0
Bo oo g V=V(q)>2.5 ? max(V(vp,g)-1.4,0) : 0.1
Ro oo o 10
S1 ds g d2 0 SW
Bd d2 0 V=V(q)>2.5 ? 0 : 5
Iq vp g 3m
.ends
.subckt A386 n p o vp g
R1 n g 50k
R2 p g 50k
Bo y 0 V=min(max(V(vp)/2+GG*(V(p)-V(n)),0.4),V(vp)-0.6)
Ro y o 0.5
Iq vp g 4m
.ends
.subckt ND a b y vp g
Bo z 0 V=V(vp,g)*(1-1/(1+exp(-(V(a,g)-V(vp,g)/2)*20))*1/(1+exp(-(V(b,g)-V(vp,g)/2)*20)))
Ro z y 500
Co y g 20p
.ends
.model SW SW(VT=2.5 RON=15 ROFF=1g)
.model N2 NPN(IS=1e-14 BF=200 VAF=74 IKF=.3 RB=10 RC=1 CJE=25p CJC=8p TF=.4n TR=46n)
.model P2 PNP(IS=1e-14 BF=200 VAF=50 IKF=.3 RB=10 RC=1 CJE=25p CJC=8p TF=.5n TR=50n)
.model DS D(IS=4n N=1.9 RS=.6 CJO=4p)
.model DG D(IS=2u N=1.3 RS=7 CJO=1p)
.model LR D(IS=1e-18 N=2 RS=5)
.model LI D(IS=1e-13 N=1.7 RS=2)
'''
def val(v):
    m=re.match(r'([\d.]+)\s*([pnumkM]?)',v); return float(m[1])*{'p':1e-12,'n':1e-9,'u':1e-6,'m':1e-3,'k':1e3,'M':1e6,'':1}[m[2]]
def run(num,t,knobs={},jumps={},trims={},btn={},extra='',ic='',gain=20,step=None,watch=(),uic='uic',opts=''):
    c=BY[num]; al={v:v for v in ()}; N=lambda n:'0' if n in('GND',) else 'nc%d'%id(n) if n is None else n.replace('+','p').replace('-','m')
    A=lambda n:N(c.alias.get(n,n)); L=['*card',MOD.replace('GG','%g'%gain)]; k=0
    L+=['Vp zzp 0 9','Vn 0 zzn 9','V5 zz5 0 5','.options rshunt=1e11']
    for raw,net,s in (('+9V','V','zzp'),('-9V','N9','zzn'),('+5V','V5','zz5')): L.append(f'R{net}lk {s} {net} 0.5')
    used={n for p in c.parts for n in p[3].values() if n}
    for l,R in (('A',100e3),('B',100e3),('C',10e3),('D',10e3)):
        if f'P{l}1' not in c.alias: continue
        w=min(max(knobs.get(l,.5),.0001),.9999); L+=[f'RP{l}1 {A(f"P{l}1")} {A(f"P{l}W")} {R*(1-w)+1}',f'RP{l}3 {A(f"P{l}W")} {A(f"P{l}3")} {R*w+1}']
    for i in range(1,5):
        if f'BTN{i}' in used: L+=[f'RB{i} BTN{i} zz5 1meg',f'SB{i} BTN{i} 0 GB{i} 0 SW',f'VB{i} GB{i} 0 '+btn.get(i,'0')]
    if 'SPK+' in used: L+=['Rspk SPKp SPKm 8']
    for i in range(1,9):
        if f'S{i}' in used: L.append(f'RS{i} S{i} 0 1.1meg')
    for ref,v,fp,p in c.parts:
        n={a:(N(b) if b else f'nc_{ref}_{a}') for a,b in p.items()}
        if v.endswith('current link'): continue
        if fp=='R': L.append(f'R{ref} {n["1"]} {n["2"]} {max(val(v),.01)}')
        elif ref.startswith('TH'): L.append(f'R{ref} {n["1"]} {n["2"]} {{T{ref}}}')
        elif ref.startswith('C'): L.append(f'C{ref} {n["1"]} {n["2"]} {val(v)}')
        elif fp=='TRIM': r=val(v); w=trims.get(ref,.5); L+=[f'R{ref}a {n["1"]} {n["2"]} {r*(1-w)+1}',f'R{ref}b {n["2"]} {n["3"]} {r*w+1}']
        elif fp in('J2','J3') : 
            j=jumps.get(ref)
            if j: L.append(f'R{ref} {n[j[0]]} {n[j[1]]} .01')
        elif fp in('D',): L.append(f'D{ref} {n["2"]} {n["1"]} '+('DG' if '34A' in v else 'DS'))
        elif 'Phototransistor' in v: L+=[f'B{ref} {n["2"]} 0 I=max(I(Vir),0)*0.0015*tanh(max(V({n["2"]}),0)*5)']
        elif 'Infrared' in v: L+=[f'Vir {n["2"]} irx 0',f'D{ref} irx {n["1"]} LI']
        elif fp=='LED': L.append(f'D{ref} {n["2"]} {n["1"]} LR')
        elif fp=='TO92': L.append(f'Q{ref} {n["3"]} {n["2"]} {n["1"]} '+('P2' if v in('2N3906','PN2907A') else 'N2'))
        elif v=='MC1458P': L+=[f'X{ref}a {n["3"]} {n["2"]} {n["1"]} {n["8"]} {n["4"]} OPA',f'X{ref}b {n["5"]} {n["6"]} {n["7"]} {n["8"]} {n["4"]} OPA']
        elif v=='LM741CN': L.append(f'X{ref} {n["3"]} {n["2"]} {n["6"]} {n["7"]} {n["4"]} OPA')
        elif v=='NE555P': L.append(f'X{ref} '+' '.join(n[str(i)] for i in range(1,9))+' T555')
        elif v=='NE556N': L+=[f'X{ref}a {n["7"]} {n["6"]} {n["5"]} {n["4"]} {n["3"]} {n["2"]} {n["1"]} {n["14"]} T555',f'X{ref}b {n["7"]} {n["8"]} {n["9"]} {n["10"]} {n["11"]} {n["12"]} {n["13"]} {n["14"]} T555']
        elif v=='LM386N-1': L.append(f'X{ref} {n["2"]} {n["3"]} {n["5"]} {n["6"]} {n["4"]} A386')
        elif v=='CD4011BE':
            for a,b,y in((1,2,3),(5,6,4),(8,9,10),(12,13,11)): L.append(f'X{ref}{y} {n[str(a)]} {n[str(b)]} {n[str(y)]} {n["14"]} 0 ND')
        elif v=='CD4017BE': pass
        elif fp in('T2','T2MIC'): pass
        else: raise Exception(('no model',ref,v))
    L+=[extra]; sig=[s for s in c.sig if s in used or c.alias.get(s)]+list(watch); sp=['V(SPKp)-V(SPKm)'] if 'SPK+' in used else []
    st=step or t/40000
    cur=['-I(Vp)','-I(Vn)','-I(V5)']
    L+=['.options method=gear reltol=0.003 itl4=200',ic,'.control','set wr_singlescale','set wr_vecnames','set numdgt=6',f'tran {st} {t} 0 {st} {uic}']
    L+=[f'let sp=V(SPKp)-V(SPKm)'] if sp else ['let sp=0*V(V)' if 'V' in used else 'let sp=0*time']
    L+=['let ip=-I(Vp)','let in=-I(Vn)','let i5=-I(V5)',f'linearize {" ".join("v("+s+")" for s in sig)} sp ip in i5',f'wrdata /tmp/sim.txt {" ".join("v("+s+")" for s in sig)} sp ip in i5','quit','.endc','.end']
    open('/tmp/sim.cir','w').write('\n'.join(L)); 
    import os; 
    if os.path.exists('/tmp/sim.txt'): os.remove('/tmp/sim.txt')
    r=subprocess.run(['ngspice','-b','/tmp/sim.cir'],capture_output=True,text=True,timeout=400)
    if not os.path.exists('/tmp/sim.txt'): print(r.stdout[-1500:],r.stderr[-2500:]); raise SystemExit
    d=np.loadtxt('/tmp/sim.txt',skiprows=1); return d[:,0],dict(zip(sig+['spk','ip','in','i5'],d[:,1:].T))
def f(t,x,a=.5):
    k=t>t[-1]*a; x=x[k]; t=t[k]; m=(x.max()+x.min())/2; h=(x.max()-x.min())*.15; s=0; e=[]
    for T,v in zip(t,x):
        if s<=0 and v>m+h: e.append(T); s=1
        elif s>=0 and v<m-h: s=-1
    return (len(e)-1)/(e[-1]-e[0]) if len(e)>2 else 0
def rng(t,x,a=.5): k=t>t[-1]*a; return '%.2f..%.2f'%(x[k].min(),x[k].max())
def supply(t,d,a=.3): k=t>t[-1]*a; return ' '.join('%s avg %.0f pk %.0f mA'%(n,1e3*d[n][k].mean(),1e3*d[n][k].max()) for n in('ip','in','i5'))
