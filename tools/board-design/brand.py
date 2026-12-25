import sys,math,re,pcbnew as K
from collections import Counter
sys.path.insert(0,'.'); from boards import *
from projects import P,BY
mm=K.FromMM; OX,OY=150,110; W='/home/claude/kit/work/'; NAME='MINI LAB CONSOLE'
class D:
    def __init__(s,bd,cx,cy,k): s.b,s.x,s.y,s.k=bd,cx,cy,k
    def P(s,x,y): return K.VECTOR2I(mm(OX+s.x+x*s.k),mm(OY+s.y+y*s.k))
    def pl(s,*p,w=.25):
        for a,b in zip(p,p[1:]):
            q=K.PCB_SHAPE(s.b); q.SetShape(K.SHAPE_T_SEGMENT); q.SetLayer(K.F_SilkS); q.SetWidth(mm(w)); q.SetStart(s.P(*a)); q.SetEnd(s.P(*b)); s.b.Add(q)
    def arc(s,cx,cy,r,a,b,n=20,w=.25): s.pl(*[(cx+r*math.cos(math.radians(a+(b-a)*i/n)),cy+r*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)],w=w)
    def rect(s,a,b,c,d,w=.25): s.pl((a,b),(c,b),(c,d),(a,d),(a,b),w=w)
    def arrow(s,a,b,h=.9):
        s.pl(a,b); t=math.atan2(b[1]-a[1],b[0]-a[0])
        for e in (2.6,-2.6): s.pl(b,(b[0]+h*math.cos(t+e),b[1]+h*math.sin(t+e)))
    def t(s,x,y,t,h): txt(s.b,t,s.x+x*s.k,s.y+y*s.k,h*s.k,K.F_SilkS)
def mv(q,t,x,y,h):
    q.SetText(t); q.SetPosition(K.VECTOR2I(mm(OX+x),mm(OY+y))); q.SetTextSize(K.VECTOR2I(mm(h),mm(h))); q.SetTextThickness(mm(max(.15,h*.17)))
def txt(bd,t,x,y,h,L,bold=True):
    q=K.PCB_TEXT(bd); q.SetText(t); q.SetPosition(K.VECTOR2I(mm(OX+x),mm(OY+y))); q.SetTextSize(K.VECTOR2I(mm(h),mm(h))); q.SetTextThickness(mm(max(.15,h*.17))); q.SetLayer(L); q.SetMirrored(L==K.B_SilkS); bd.Add(q)
def chip(d,label,h):
    d.rect(-6,-2.6,6,2.6); d.arc(-6,0,.8,-90,90,8)
    for i in range(4):
        for s in(-1,1): d.rect(-4.9+2.8*i,s*2.6,-3.5+2.8*i,s*3.9)
    d.t(.3,0,label,h)
def s1(d): chip(d,'555',2.6)
def s2(d):
    d.pl((-3.6,-4),(4,0),(-3.6,4),(-3.6,-4)); d.pl((-6.5,-2),(-3.6,-2)); d.pl((-6.5,2),(-3.6,2)); d.pl((4,0),(6.5,0)); d.pl((-2.9,-2),(-1.7,-2)); d.pl((-2.9,2),(-1.7,2)); d.pl((-2.3,1.4),(-2.3,2.6))
def s3(d):
    d.pl(*[(-7+6*i/40,-2.4*math.sin(2*math.pi*i/40)) for i in range(41)]); d.pl((1,2.4),(1,-2.4),(2.7,-2.4),(2.7,2.4),(4.4,2.4),(4.4,-2.4),(6.1,-2.4),(6.1,2.4),(7,2.4))
def s4(d):
    d.pl((-5,-1.5),(-3,-1.5),(0,-4),(0,4),(-3,1.5),(-5,1.5),(-5,-1.5)); d.pl((-3,-1.5),(-3,1.5)); [d.arc(0,0,r,-38,38,12) for r in (2,3.7,5.4)]
def s5(d):
    d.arc(0,0,4,0,360,40); d.pl((-6.5,0),(-1.2,0)); d.pl((-1.2,-2.4),(-1.2,2.4),w=.45); d.pl((-1.2,-1),(1.7,-2.8),(1.7,-4.4)); d.arrow((-1.2,1),(1.7,2.8)); d.pl((1.7,2.8),(1.7,4.4))
def s6(d):
    d.pl((0,-3),(-4,-3),(-4,3),(0,3)); d.arc(0,0,3,-90,90,20); d.arc(3.6,0,.6,0,360,12); d.pl((4.2,0),(6.5,0)); d.pl((-6.5,-1.5),(-4,-1.5)); d.pl((-6.5,1.5),(-4,1.5))
def s7(d):
    for x,dg in((-3.4,'abged'),(3.4,'abgcd')):
        g={'a':((-1.6,-4),(1.6,-4)),'b':((2,-3.6),(2,-.4)),'c':((2,.4),(2,3.6)),'d':((-1.6,4),(1.6,4)),'e':((-2,.4),(-2,3.6)),'f':((-2,-3.6),(-2,-.4)),'g':((-1.6,0),(1.6,0))}
        for q in dg: a,b=g[q]; d.pl((a[0]+x,a[1]),(b[0]+x,b[1]),w=.6)
def s8(d):
    d.pl((-6.5,1),(-2,1)); d.pl((-2,-1.4),(-2,3.4),(2,1),(-2,-1.4)); d.pl((2,-1.4),(2,3.4)); d.pl((2,1),(6.5,1)); d.arrow((-.4,-1.4),(1.6,-3.8)); d.arrow((1.6,-1.4),(3.6,-3.8))
def s9(d):
    d.pl((-6.5,0),(-4,0),(-3.3,-1.6),(-2,1.6),(-.7,-1.6),(.7,1.6),(2,-1.6),(3.3,1.6),(4,0),(6.5,0)); d.arrow((-3.2,3.6),(3.4,-3.8))
def s10(d):
    d.arc(-3.8,0,1.6,0,360,24)
    for i in range(8): a=math.pi*i/4; d.pl((-3.8+2.2*math.cos(a),2.2*math.sin(a)),(-3.8+3.2*math.cos(a),3.2*math.sin(a)))
    d.arc(3.8,0,2.8,0,360,30); d.t(3.8,0,'M',2.4)
def s11(d):
    d.pl((0,-3),(0,4)); d.pl((-1.8,4),(1.8,4)); d.arc(0,-3,.4,0,360,10)
    for r in(2,3.6,5.2): d.arc(0,-3+.9,r,-35,35,10); d.arc(0,-3+.9,r,145,215,10)
def s12(d):
    d.rect(-3,-3,3,3); d.t(0,0,'MCU',1.35)
    for i in(-2,-.7,.7,2):
        for s in(-1,1): d.pl((i,s*3),(i,s*4)); d.pl((s*3,i),(s*4,i))
def s13(d):
    for i in range(6):
        for j in range(4): d.arc(-5+2*i,-3+2*j,.35,0,360,8,.2)
    d.pl((-5,1),(-1,1),(-1,-1),(5,-1),w=.35)
SYM=[s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12,s13]
def SY(c): return SYM[c.num//100-1 if c.num>100 else min(c.num,13)-1]
if __name__=='__main__':
  ONLY=[int(a) for a in sys.argv[1:]]
  for c in (list(BY.values()) if ONLY else B):
    if ONLY and c.num not in ONLY: continue
    f=W+c.key+'.kicad_pcb'; bd=K.LoadBoard(f); T=f'CARD {c.num:02d}  {c.title}'
    TX={}
    for d in list(bd.GetDrawings()):
        if d.GetClass() not in('PTEXT','PCB_TEXT'): continue
        t=d.GetText()
        if c.num==0 and t=='RSFM 555 LAB': d.SetText(NAME)
        elif c.num and d.GetLayer()==K.F_SilkS and t in('RSFM 555 LAB',T): TX[t==T]=d
        elif t=='RSFM 555 LAB': d.SetText(NAME); d.SetTextSize(K.VECTOR2I(mm(4.4),mm(4.4))); d.SetTextThickness(mm(.75))
    msg=''
    if getattr(c,'port',False):
        y=-c.h+2.9; mv(TX[False],NAME,-28,y,1.9); mv(TX[True],T,12,y,1.35); SY(c)(D(bd,43,y,.42)); msg='strip'
    elif c.num==13:
        mv(TX[False],NAME,-26,-60.6,2); mv(TX[True],T,13,-60.6,1.5); SYM[12](D(bd,42,-60.9,.55)); msg='strip'
    elif c.num:
        bx=[]
        for F in bd.GetFootprints():
            if F.GetReference() in('P1','H0','H1'): continue
            b=F.GetBoundingBox(True,False); bx.append((b.GetX()/1e6-OX-.7,b.GetY()/1e6-OY-.7,b.GetRight()/1e6-OX+.7,b.GetBottom()/1e6-OY+.7))
        if getattr(c,'bb',False): bx+=[(-50,-84,50,-25),(-31,-16,31,-3)]
        if c.num>100: bx+=[(-46.5,-16.6,32,-2)]
        g=18 if c.num in(14,701) else 0
        def find(w,h):
            y=-63.2-g
            while y+h<-4:
                for x in sorted([i*.5 for i in range(-98,int((49-w)*2)+1)],key=lambda x:abs(x+w/2)):
                    if all(x>=q[2] or x+w<=q[0] or y>=q[3] or y+h<=q[1] for q in bx): return x,y
                y+=.5
        done=False
        for k in (1.35,1.2,1.05,.95,.85,.75,.65):
            w=max(38*k,len(T)*1.25*k+3); p=find(w,21*k)
            if p:
                x,y=p; cx=x+w/2; mv(TX[False],NAME,cx,y+1.8*k,2.4*k); mv(TX[True],T,cx,y+5.1*k,1.4*k); SY(c)(D(bd,cx,y+13.3*k,1.45*k)); msg='scale %.2f'%k; done=True; break
        if not done:   # crowded card: name and symbol go in separate free spots
            for k in (.95,.85,.75,.65):
                w=max(38*k,len(T)*1.25*k+3); p=find(w,7*k)
                if p: break
            if p: x,y=p; mv(TX[False],NAME,x+w/2,y+1.8*k,2.4*k); mv(TX[True],T,x+w/2,y+5.1*k,1.4*k); bx.append((x,y,x+w,y+7*k))
            else:   # one line just under the grip bar
                print('strip room to',min(q[1] for q in bx)); mv(TX[False],NAME,-25,-61.9-g,1.7); mv(TX[True],T,20,-61.9-g,1.5); bx.append((-49,-63.5-g,49,-60.9-g)); k=0
            for m in (.85,.75,.65,.55,.45,.35):
                q=find(20*m,14*m)
                if q: break
            assert q,c.key
            SY(c)(D(bd,q[0]+10*m,q[1]+7*m,1.45*m)); msg='split %.2f %.2f'%(k,m)
    K.SaveBoard(f,bd); K.WriteDRCReport(bd,f[:-9]+'drc',K.EDA_UNITS_MILLIMETRES,True); e=Counter(re.findall(r'^\[(\w+)\]',open(f[:-9]+'drc').read(),re.M)); print(c.key,msg,{a:b for a,b in e.items() if not a.startswith(('silk','lib_','text_'))})
