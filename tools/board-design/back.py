# Prints each card's own guide on its back, keeping clear of every solder pad
import sys,re,math,textwrap,pcbnew as K
from collections import Counter
sys.path.insert(0,'.'); from boards import *
from projects import P,BY
g=open('guide.py').read(); exec(g[g.index('FLOW={'):g.index('def flow(')])
FLOW.update({c.num:c.flow for c in P if c.flow})
mm=K.FromMM; OX,OY=150,110; W='/home/claude/kit/work/'; CW=1.0   # widest letter, as a share of its height
SAFE={10:['RELAY: 12 V DC OR LESS. NEVER WALL POWER','BATTERY: NiMH ONLY. NEVER LITHIUM','SOLAR: 6 V, 100 mA OR LESS. MOTOR: 300 mA OR LESS'],11:['KEEP ANTENNA AWAY FROM POWER LINES','DISCONNECT IT IN STORMS'],12:['PULL LINK I2 BEFORE USING ARDUINO USB'],501:['USE THE SPEAKER, NOT HEADPHONES'],801:['CHECK PHOTOTRANSISTOR DATASHEET: EMITTER TO PAD 1'],901:['NOT FOR MEDICAL, FOOD OR FIRE ALARM USE'],1001:['ONE SMALL SOLAR CELL ONLY. NEVER A BATTERY'],1101:['KEEP ANTENNA AWAY FROM POWER LINES','DISCONNECT IT IN STORMS','DO NOT USE EARPHONES: VERY LOUD'],8:['CHECK PHOTOTRANSISTOR DATASHEET: EMITTER TO PAD 1']}
def strip(f):   # drop everything already printed on the back
    s=open(f).read(); out=[]; i=0
    for m in re.finditer(r'\n  \((?:gr_text|gr_line|gr_poly|gr_arc) ',s):
        if m.start()<i: continue
        j=m.start()+3; d=0; q=False
        while True:
            ch=s[j]
            if ch=='"' and s[j-1]!='\\': q=not q
            elif not q and ch=='(': d+=1
            elif not q and ch==')':
                d-=1
                if d==0: break
            j+=1
        b=s[m.start():j+1]
        if '"B.SilkS"' in b: out.append(s[i:m.start()]); i=j+1
    out.append(s[i:]); open(f,'w').write(''.join(out))
def U(t):
    t=t.upper()
    for a,b in (('KHZ','kHz'),('HZ','Hz'),('MV','mV'),('MA','mA'),('NIMH','NiMH')): t=re.sub(r'\b'+a+r'\b',b,t)
    return t
S=.25                                  # search grid, mm
def tw(bd,t,h):
    q=K.PCB_TEXT(bd); q.SetText(t); q.SetTextSize(K.VECTOR2I(mm(h),mm(h))); q.SetTextThickness(mm(max(.15,h*.15))); return q.GetBoundingBox().GetWidth()/1e6
class Back:
    def __init__(s,bd,proto):
        s.b=bd; s.o=[]                 # obstacles as (x0,y0,x1,y1), seen from the back
        for F in bd.GetFootprints():
            for p in F.Pads():
                if not (p.IsOnLayer(K.B_Mask) or p.GetAttribute()==K.PAD_ATTRIB_NPTH or p.IsOnLayer(K.B_Cu)): continue
                r=p.GetBoundingBox(); m=.2; s.o.append((-(r.GetRight()/1e6-OX)-m,r.GetY()/1e6-OY-m,-(r.GetX()/1e6-OX)+m,r.GetBottom()/1e6-OY+m))
        s.n=len(s.o); s.x0,s.x1,s.y0,s.y1=-48.6,48.6,-63.2,-3
    def free(s,x,y,w,h):
        if x<s.x0 or x+w>s.x1 or y<s.y0 or y+h>s.y1: return False
        return not any(x<q[2] and x+w>q[0] and y<q[3] and y+h>q[1] for q in s.o)
    def find(s,w,h,y0=None,left=False):
        y=s.y0 if y0 is None else y0
        while y+h<=s.y1:
            xs=[s.x0+i*.5 for i in range(int((s.x1-s.x0-w)*2)+1)]
            if not left: xs.sort(key=lambda x:abs(x+w/2))
            for x in xs:
                if s.free(x,y,w,h): return x,y
            y+=S
    def take(s,x,y,w,h,g=.5): s.o.append((x-g,y-g,x+w+g,y+h+g))
    def txt(s,t,x,y,h):
        q=K.PCB_TEXT(s.b); q.SetText(t); q.SetPosition(K.VECTOR2I(mm(OX-x),mm(OY+y))); q.SetTextSize(K.VECTOR2I(mm(h),mm(h))); q.SetTextThickness(mm(max(.15,h*.15))); q.SetLayer(K.B_SilkS); q.SetMirrored(True); s.b.Add(q)
    def ln(s,*p,w=.18):
        for a,b in zip(p,p[1:]):
            q=K.PCB_SHAPE(s.b); q.SetShape(K.SHAPE_T_SEGMENT); q.SetLayer(K.B_SilkS); q.SetWidth(mm(w)); q.SetStart(K.VECTOR2I(mm(OX-a[0]),mm(OY+a[1]))); q.SetEnd(K.VECTOR2I(mm(OX-b[0]),mm(OY+b[1]))); s.b.Add(q)
    def block(s,lines,hs,y0=None):
        for h in hs:
            for ls in ([lines] if isinstance(lines[0],str) else lines):
                w=max(tw(s.b,l,h) for l in ls)+.4; H=len(ls)*h*1.6
                p=s.find(w,H,y0)
                if p:
                    for i,l in enumerate(ls): s.txt(l,p[0]+w/2,p[1]+h*1.6*(i+.5),h)
                    s.take(*p,w,H); return h
    def lines(s,ls,hs):               # each line may sit in its own gap, but all keep one size and their order
        for h in hs:
            sv=len(s.o); y=s.y0; pl=[]
            for l in ls:
                w=tw(s.b,l,h)+.4; p=s.find(w,h*1.5)
                if not p: break
                pl.append((l,p,w)); s.take(*p,w,h*1.5,.3)
            else:
                for l,p,w in pl: s.txt(l,p[0]+w/2,p[1]+h*.75,h)
                return h
            del s.o[sv:]
    def row(s,items,h):
        # a row of boxes; gaps between them may stretch to miss pads
        opts=[]
        for t in items:
            o=[]
            for n in (1,2,3):
                c=min((textwrap.wrap(t,k,break_long_words=False) for k in range(1,len(t)+1)),key=lambda z:(len(z)!=n,max(map(len,z))))
                if len(c)==n: o.append((c,max(tw(s.b,q,h) for q in c)+1.4,n))
            opts.append(o)
        best=None
        for nl in (1,2,3):
            H=nl*h*1.4+1.1; bx=[]
            for o in opts:
                k=[z for z in o if z[2]<=nl]; bx.append(min(k,key=lambda z:z[1]))
            tot=sum(b[1] for b in bx)+3*(len(bx)-1)
            if tot>s.x1-s.x0: continue
            y=s.y0
            while y+H<=s.y1:
                st=s.x0
                while st+tot<=s.x1:
                    x=st; pos=[]
                    for j,b in enumerate(bx):
                        while x+b[1]<=s.x1 and not s.free(x,y,b[1],H): x+=S*2
                        if x+b[1]>s.x1: pos=None; break
                        if j and not s.free(pos[-1][0]+pos[-1][1],y+H/2-.5,x-pos[-1][0]-pos[-1][1],1): pos=None; break
                        pos.append((x,b[1],b[0])); x+=b[1]+3
                    if pos:
                        sp=pos[-1][0]+pos[-1][1]-pos[0][0]; cost=(sp-tot)+abs(pos[0][0]+sp/2)*.05+(nl-1)*2+H*.5
                        if best is None or cost<best[0]: best=(cost,y,H,pos)
                    st+=1
                y+=S*2
        return best
    def draw(s,r,h):
        _,y,H,pos=r
        for j,(x,w,ls) in enumerate(pos):
            sig=bool(re.match(r'^S\d',ls[0])); s.ln((x,y),(x+w,y),(x+w,y+H),(x,y+H),(x,y),w=.32 if sig else .16)
            for i,l in enumerate(ls): s.txt(l,x+w/2,y+H/2+(i-(len(ls)-1)/2)*h*1.4,h)
            if j:
                a=pos[j-1][0]+pos[j-1][1]+.4; b=x-.4; c=y+H/2; s.ln((a,c),(b,c)); s.ln((b-.7,c-.6),(b,c),(b-.7,c+.6))
        x0=pos[0][0]; s.take(x0,y,pos[-1][0]+pos[-1][1]-x0,H,.6)
if __name__=='__main__':
  only=[int(a) for a in sys.argv[1:]]
  for c in (list(BY.values()) if only else B):
    if only and c.num not in only: continue
    f=W+c.key+'.kicad_pcb'; strip(f); bd=K.LoadBoard(f); s=Back(bd,c.num==13); s.y0=-(c.h-1.2) if hasattr(c,'h') else s.y0; rep=[]
    rows=[[U(t.replace('<-->','AND').replace('~ beam ~','beam')) for t in r] for r in FLOW[c.num]]
    base=len(s.o); T=f'CARD {c.num:02d}  {c.title}'
    warn=['SWITCH POWER OFF BEFORE CHANGING CARDS']+SAFE.get(c.num,[])
    sig=[U(f'{k}: {v}') for k,v in c.sig.items()] if c.num not in(13,14) else ['S1 TO S8: YOURS TO USE']
    jp=[U(f'{r}  {v}') for r,v,k,q in c.parts if r.startswith('JP')]
    # largest sizes that let everything fit
    todo=[]; ok=False
    for hf,ht in ((1.4,1.3),(1.3,1.2),(1.2,1.1),(1.1,1.0),(1.0,1.0),(.95,.9),(.9,.85)):
        del s.o[base:]; plan=[]; good=True
        s0=list(s.o)
        for r in sorted(range(len(rows)),key=lambda i:-sum(len(t) for t in rows[i])):
            b=s.row(rows[r],hf)
            if not b: good=False; break
            _,y,H,pos=b; plan.append((b,hf)); s.take(pos[0][0],y,pos[-1][0]+pos[-1][1]-pos[0][0],H,.6)
        if good:
            def two(ls): return [ls]+([['   '.join(ls[i:i+2]) for i in range(0,len(ls),2)]] if len(ls)>1 else [])
            mark=len(s.o); need=[]
            def can(ls):
                for l in ls:
                    w=tw(bd,l,ht)+.4; p=s.find(w,ht*1.5)
                    if not p: return False
                    s.take(*p,w,ht*1.5,.3)
                return True
            good=can(warn) and can([T]) and can(sig) and can(jp)
        if good: ok=True; break
    del s.o[base:]
    if not ok: print(c.key,'NO FIT'); 
    for b,h in plan: s.draw(b,h)
    n0=s.lines(warn,(1.6,1.4,1.3,1.2,1.1,1.0)) if False else None
    # title, warnings, then lists; blocks if a clear area exists, otherwise line by line
    r1=s.block(warn,(ht,)) or s.lines(warn,(ht,1.0,.9))
    r4=(s.block(jp,(ht,1.0,.9)) or s.lines(jp,(ht,1.0,.9))) if jp else '-'
    bk=getattr(c,'book','')
    if bk:
        q=bk.split(', '); L0=U('Circuit from '+q[0]+', '+q[1]); r5=s.block([[L0+', by Forrest M. Mims III'.upper()],[L0,'BY FORREST M. MIMS III'],[U('Circuit from '+q[0]),U(q[1]+', by Forrest M. Mims III')],[U('Circuit by Forrest M. Mims III'),U(q[0]),U(q[1])],[U(q[0]+', '+q[1].replace('pages','p.').replace('page','p.')),'BY F. M. MIMS III']],(1.3,1.2,1.1,1.0,.9,.85)); print('credit',r5)
    r2=s.block([['MINI LAB CONSOLE',T]],(2.2,1.9,1.6,1.4,1.2)) or s.lines(['MINI LAB CONSOLE  '+T],(1.4,1.2,1.0)) or s.lines([T],(1.2,1.0))
    r3=(s.block(sig,(ht,)) or s.block(['   '.join(sig[i:i+2]) for i in range(0,len(sig),2)],(ht,)) or s.lines(sig,(ht,1.0,.9,.8)))
    K.SaveBoard(f,bd); K.WriteDRCReport(bd,f[:-9]+'drc',K.EDA_UNITS_MILLIMETRES,True); R=open(f[:-9]+'drc').read(); e=Counter(re.findall(r'^\[(\w+)\]',R,re.M))
    print(c.key,ok,'flow',hf,'warn',r1,'title',r2,'sig',r3,'jp',r4,dict(e))
