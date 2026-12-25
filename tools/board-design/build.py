import sys,os,math,subprocess,json,re,shutil
import pcbnew as K
from boards import *
from projects import P,BY,KS
FP='/usr/share/kicad/footprints/'; mm=K.FromMM; OUT='/home/claude/kit/work/'; os.makedirs(OUT,exist_ok=True)
LIB={'TRIM':('Potentiometer_THT','Potentiometer_Bourns_3386P_Vertical'),'S18':('Connector_PinSocket_2.54mm','PinSocket_1x18_P2.54mm_Vertical'),'S224':('Connector_PinSocket_2.54mm','PinSocket_2x24_P2.54mm_Vertical'),'S24':('Connector_PinSocket_2.54mm','PinSocket_1x24_P2.54mm_Vertical'),'USBC':('Connector_USB','USB_C_Receptacle_GCT_USB4085'),'HDMI':('Connector_HDMI','HDMI_A_Amphenol_10029449-x01xLF_Horizontal'),'R':('Resistor_THT','R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal'),'C':('Capacitor_THT','C_Disc_D5.0mm_W2.5mm_P5.00mm'),'CP':('Capacitor_THT','CP_Radial_D6.3mm_P2.50mm'),'CP8':('Capacitor_THT','CP_Radial_D8.0mm_P3.50mm'),
'D':('Diode_THT','D_DO-35_SOD27_P7.62mm_Horizontal'),'D41':('Diode_THT','D_DO-41_SOD81_P10.16mm_Horizontal'),'LED':('LED_THT','LED_D3.0mm'),'LED5':('LED_THT','LED_D5.0mm'),
'DIP8':('Package_DIP','DIP-8_W7.62mm_LongPads'),'DIP14':('Package_DIP','DIP-14_W7.62mm_LongPads'),'DIP16':('Package_DIP','DIP-16_W7.62mm_LongPads'),'TO92':('Package_TO_SOT_THT','TO-92_Inline_Wide'),'TO220H':('Package_TO_SOT_THT','TO-220-3_Horizontal_TabDown'),'TO220':('Package_TO_SOT_THT','TO-220-3_Vertical'),
'T2':('TerminalBlock','TerminalBlock_bornier-2_P5.08mm'),'T3':('TerminalBlock','TerminalBlock_bornier-3_P5.08mm'),'RELAY':('Relay_THT','Relay_SPDT_SANYOU_SRD_Series_Form_C'),'NANO':('Module','Arduino_Nano'),'SEG7':('Display_7Segment','D1X8K'),
'TP':('TestPoint','TestPoint_Keystone_5005-5009_Compact'),'SIP9':('Resistor_THT','R_Array_SIP9'),'PTC':('Capacitor_THT','C_Disc_D7.5mm_W5.0mm_P5.00mm'),'SW12':('Button_Switch_THT','SW_PUSH-12mm'),'POT':('Potentiometer_THT','Potentiometer_Alps_RK09K_Single_Vertical'),
'PWR':('Button_Switch_THT','SW_Push_2P2T_Toggle_CK_PVA2OAH5xxxxxxV2'),'JACK':('Connector_Audio','Jack_3.5mm_PJ320E_Horizontal'),'H24':('Connector_PinHeader_2.54mm','PinHeader_1x24_P2.54mm_Vertical'),'H2x8':('Connector_PinHeader_2.54mm','PinHeader_2x08_P2.54mm_Vertical')}
for i in (2,3,4): LIB[f'J{i}']=('Connector_PinHeader_2.54mm',f'PinHeader_1x0{i}_P2.54mm_Vertical')
def custom(bd,key):
    f=K.FOOTPRINT(bd); f.SetAttributes(K.FP_THROUGH_HOLE)
    def pad(n,x,y,d,w,h=None,off=0,sq=False):
        p=K.PAD(f); p.SetNumber(str(n)); h=h or w; p.SetAttribute(K.PAD_ATTRIB_PTH); p.SetShape(K.PAD_SHAPE_RECT if sq else (K.PAD_SHAPE_CIRCLE if w==h else K.PAD_SHAPE_OVAL)); p.SetSize(K.VECTOR2I(mm(w),mm(h)))
        p.SetDrillSize(K.VECTOR2I(mm(d),mm(d))); p.SetLayerSet(p.PTHMask()); p.SetOffset(K.VECTOR2I(mm(off),0)); p.SetPos0(K.VECTOR2I(mm(x),mm(y))); p.SetPosition(K.VECTOR2I(mm(x),mm(y))); f.Add(p)
    def box(a,b,c,d,l=K.F_SilkS,crt=True):
        for L in ((l,K.F_CrtYd) if crt else (l,)):
            s=K.FP_SHAPE(f); s.SetShape(K.SHAPE_T_RECT); s.SetStart(K.VECTOR2I(mm(a),mm(b))); s.SetEnd(K.VECTOR2I(mm(c),mm(d))); s.SetStart0(K.VECTOR2I(mm(a),mm(b))); s.SetEnd0(K.VECTOR2I(mm(c),mm(d))); s.SetLayer(L); s.SetWidth(mm(.15 if L==K.F_SilkS else .05)); f.Add(s)
    if key=='SOCK': pad(1,0,0,2.2,4.0); box(-2.6,-2.6,2.6,2.6,K.F_Fab)
    if key=='T2MIC': pad(1,0,0,.9,1.7,sq=True); pad(2,2.54,0,.9,1.7); box(-3.6,-4.9,6.1,4.9)
    if key=='LDR': pad(1,0,0,.8,1.7,sq=True); pad(2,3.4,0,.8,1.7); box(-1.2,-2.6,4.6,2.6)
    if key=='SIP7':
        for n in (1,2,4,5,6): pad(n,(n-1)*2.54,0,1.0,1.7,sq=n==1)
        box(-3.2,-6.2,17.2,3)
    if key=='INA':
        for n in range(1,7): pad(n,(n-1)*2.54,0,1.0,1.7,sq=n==1)
        box(-6,-3,18.7,22)
    if key=='OLED':
        for n in range(1,8): pad(n,(n-4)*2.54,0,1.0,1.7,sq=n==1)
        box(-10.2,-1.4,10.2,1.4)
    if key=='PICO':
        for i in range(20):
            pad(i+1,-8.89,-24.13+2.54*i,1.0,3.2,1.7,-.75,sq=i==0); pad(40-i,8.89,-24.13+2.54*i,1.0,3.2,1.7,.75)
        pad('TP2',1,-24.33,1.0,1.5); pad('TP3',-1,-24.33,1.0,1.5)
        box(-10.5,-25.5,10.5,25.5,crt=False); box(-11.4,-25.6,11.4,25.6,K.F_Fab)
    if key=='EDGE':
        for k in range(1,26):
            x=-30.48+2.54*(k-1); pad(f'A{k}',x,2.54,1.1,1.7,sq=k==1); pad(f'B{k}',x,-2.54,1.1,1.7)
        box(-37.5,-4.7,37.5,4.7)
    if key=='SLOT':
        f.SetAttributes(K.FP_SMD)
        for k in range(1,26):
            if k==8: continue
            for L,r in ((K.F_Cu,'A'),(K.B_Cu,'B')):
                p=K.PAD(f); p.SetNumber(f'{r}{k}'); p.SetAttribute(K.PAD_ATTRIB_CONN); p.SetShape(K.PAD_SHAPE_RECT); p.SetSize(K.VECTOR2I(mm(1.6),mm(7.6)))
                ls=K.LSET(); ls.AddLayer(L); ls.AddLayer(K.F_Mask if r=='A' else K.B_Mask); p.SetLayerSet(ls); q=K.VECTOR2I(mm(-30.48+2.54*(k-1)),mm(5.6)); p.SetPos0(q); p.SetPosition(q); f.Add(p)
    return f
def load(bd,key):
    if key in LIB:
        l,n=LIB[key]; f=K.FootprintLoad(FP+l+'.pretty',n); assert f,(l,n)
    else: f=custom(bd,key)
    for x in f.Models(): pass
    return f
def geom(f):
    o=f.GetPosition(); P=[(p.GetNumber(),(p.GetPosition().x-o.x)/1e6,(p.GetPosition().y-o.y)/1e6) for p in f.Pads()]
    L=(K.F_CrtYd,K.B_CrtYd); bs=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayer() in L]
    if not bs: bs=[p.GetBoundingBox() for p in f.Pads()]
    b=[(min(x.GetX() for x in bs)-o.x)/1e6,(min(x.GetY() for x in bs)-o.y)/1e6,(max(x.GetRight() for x in bs)-o.x)/1e6,(max(x.GetBottom() for x in bs)-o.y)/1e6]
    return P,b
import faulthandler; faulthandler.dump_traceback_later(int(os.environ.get('DUMP',100000)),exit=True)
OX,OY=150,110
def line(bd,pts,layer=K.Edge_Cuts,w=.1,close=True):
    n=len(pts)
    for i in range(n if close else n-1):
        a,b=pts[i],pts[(i+1)%n]; s=K.PCB_SHAPE(bd); s.SetShape(K.SHAPE_T_SEGMENT); s.SetLayer(layer); s.SetWidth(mm(w)); s.SetStart(K.VECTOR2I(mm(OX+a[0]),mm(OY+a[1]))); s.SetEnd(K.VECTOR2I(mm(OX+b[0]),mm(OY+b[1]))); bd.Add(s)
def text(bd,t,x,y,h=1.2,layer=K.F_SilkS,just=0,bold=False):
    s=K.PCB_TEXT(bd); s.SetText(t); s.SetPosition(K.VECTOR2I(mm(OX+x),mm(OY+y))); s.SetTextSize(K.VECTOR2I(mm(h),mm(h))); s.SetTextThickness(mm(h*(.2 if bold else .15))); s.SetLayer(layer); s.SetMirrored(layer==K.B_SilkS)
    s.SetHorizJustify({0:K.GR_TEXT_H_ALIGN_CENTER,-1:K.GR_TEXT_H_ALIGN_LEFT,1:K.GR_TEXT_H_ALIGN_RIGHT}[just]); bd.Add(s)
def arc(cx,cy,r,a,b,n=8): return [(cx+r*math.cos(math.radians(a+(b-a)*i/n)),cy+r*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
def rrect(x0,y0,x1,y1,r): return arc(x1-r,y0+r,r,-90,0)+arc(x1-r,y1-r,r,0,90)+arc(x0+r,y1-r,r,90,180)+arc(x0+r,y0+r,r,180,270)
def npth(bd,x,y,d,name):
    f=K.FOOTPRINT(bd); p=K.PAD(f); p.SetAttribute(K.PAD_ATTRIB_NPTH); p.SetShape(K.PAD_SHAPE_CIRCLE); p.SetSize(K.VECTOR2I(mm(d),mm(d))); p.SetDrillSize(K.VECTOR2I(mm(d),mm(d))); p.SetLayerSet(p.UnplatedHoleMask()); f.Add(p); f.SetReference(name); f.Reference().SetVisible(False); f.Value().SetVisible(False); f.SetPosition(K.VECTOR2I(mm(OX+x),mm(OY+y))); f.SetAttributes(K.FP_EXCLUDE_FROM_BOM|K.FP_EXCLUDE_FROM_POS_FILES); bd.Add(f)
def load_ses(bd,ses,tw):
    tok=re.findall(r'"[^"]*"|[()]|[^\s()]+',open(ses).read()); i=0
    def parse():
        nonlocal i; o=[]; i+=1
        while tok[i]!=')':
            if tok[i]=='(' : o.append(parse())
            else: o.append(tok[i].strip('"')); i+=1
        i+=1; return o
    t=parse(); routes=[x for x in t if x[0]=='routes'][0]; res=[x for x in routes if x[0]=='resolution'][0]; u={'um':1000,'mm':1000000}[res[1]]/float(res[2])
    for nw in [x for x in routes if x[0]=='network_out'][0][1:]:
        n=bd.FindNet(nw[1]); assert n,nw[1]
        for w in nw[2:]:
            if w[0]=='wire':
                p=[q for q in w if q[0]=='path'][0]; L=bd.GetLayerID(p[1]); wd=int(float(p[2])*u); v=[int(round(float(q)*u)) for q in p[3:] if not isinstance(q,list)]
                P=[K.VECTOR2I(v[k],-v[k+1]) for k in range(0,len(v),2)]
                for a,b in zip(P,P[1:]):
                    s=K.PCB_TRACK(bd); s.SetStart(a); s.SetEnd(b); s.SetWidth(wd); s.SetLayer(L); s.SetNet(n); bd.Add(s)
            if w[0]=='via':
                x=K.PCB_VIA(bd); x.SetPosition(K.VECTOR2I(int(round(float(w[2])*u)),-int(round(float(w[3])*u)))); x.SetWidth(mm(.9)); x.SetDrill(mm(.45)); x.SetNet(n); bd.Add(x)
GR=18   # project cards and the breadboard card stand 18 mm taller, 100 x 100 mm
def LAB(n): return {'V':'+9','+9V':'+9','V5':'+5','+5V':'+5','N9':'-9','-9V':'-9',None:''}.get(n,(n or '').replace('JACK','J').replace('BTN','B').replace('GND','G'))
def up(c): return c.h-72 if hasattr(c,'h') else 0
RAIL={'V':'+9V','V5':'+5V','N9':'-9V'}
def make(c,seed=1,iters=6000000,tw=.4):
    main=c.num==0; bd=K.BOARD(); bd.SetCopperLayerCount(4 if main else 2); ds=bd.GetDesignSettings()
    nc=ds.m_NetSettings.m_DefaultNetClass; nc.SetTrackWidth(mm(tw)); nc.SetClearance(mm(.2 if main else .22)); nc.SetViaDiameter(mm(.9)); nc.SetViaDrill(mm(.45)); ds.m_TrackMinWidth=mm(.2); ds.m_CopperEdgeClearance=mm(.3); ds.m_HoleToHoleMin=mm(.25)
    nets={}
    def net(n):
        if n not in nets: x=K.NETINFO_ITEM(bd,n); bd.Add(x); nets[n]=x
        return nets[n]
    parts=[list(p) for p in c.parts]
    if not main:
        for s in c.sig:
            if getattr(c,'proto',False) or getattr(c,'port',False): break
            parts.append(['TP'+s[1:],'Test loop '+s,'TP',{'1':c.alias.get(s,s)}])
        if not getattr(c,'port',False): parts.append(['TPG','Test loop GND','TP',{'1':'GND'}])
        for r in (() if getattr(c,'port',False) else c.rails): parts.append(['TP'+{'V':'V','V5':'5','N9':'N'}[r],'Test loop '+RAIL[r],'TP',{'1':r}])
        used={n for p in parts for n in p[3].values() if n}
        sl={**{f'A{k}':v for k,v in SLOT_A.items()},**{f'B{k}':v for k,v in SLOT_B.items()}}
        sl={k:c.alias.get(v,v) for k,v in sl.items()}; sl={k:(v if v in used else None) for k,v in sl.items()}
        parts.insert(0,['P1','Edge fingers','SLOT',sl])
        fix={'P1':(0,0,0,'F')}; u=up(c); reg=[-48.7,-62.5-u,48.7,-5.0]; obs=[(-45,-72-u,-37,-62.0-u),(37,-72-u,45,-62.0-u)]
        if c.num==7 and not hasattr(c,'h'): fix.update({'DS2':(-14,-42.5,90,'F'),'DS1':(1,-42.5,90,'F')})
        if c.num==701 or (c.num==7 and hasattr(c,'h')): fix.update({'DS2':(-41,-c.h+24,90,'F'),'DS1':(-26,-c.h+24,90,'F')})
        if getattr(c,'proto',False): fix.update({'JA':(-29.21,-6.5,90,'F'),'JB':(-29.21,-12,90,'F')}); reg=[-49.3,-20.4,49.3,-2.6]; obs=[(-32,-21,32,0)]
        if getattr(c,'bb',False): fix.update({'JA':(-29.21,-6.3,90,'F'),'JB':(-29.21,-12.6,90,'F')}); obs=[(-50,-84,50,-25.2),(-32,-16.4,32,-2)]
        if getattr(c,'port',False): fix['J9']=(-29.21,-9.3,90,'F'); reg=[-46.3,-c.h+5.4,46.3,-3.2]; obs=[(-45,-12.9,32,-2)]
    else:
        fix=dict(c.fix); reg=[-103,-68,103,68]; obs=[(x-6,-y-6,x+6,-y+6) for x in (-97,0,97) for y in (62,-62)]+[(x-4,-y-4,x+4,-y+4) for x,y in ((-65.5,38),(5.5,38),(74.5,-43))]+[(-102,13,-98,17),(-38,13,-34,17),(52,-29,68,-17),(72,-61.2,90.4,-57),(28.5,-63.2,37,-60)]
    fps={}; rows=[]; nid={}; 
    for ref,val,key,pins in parts:
        f=load(bd,key); f.SetReference(ref); f.SetValue(val); side='F'
        if ref in fix:
            x,y,rot,side=fix[ref]; y=-y if main else y
            off=(0,0)
            if main and key=='POT': rot=90; off=(-2.5,7.5)
            if main and key=='SW12': off=(-6.25,-2.5)
            if main and key=='PWR': off=(-2.5,-3)
            if main and key=='LED': off=(-1.27,0)
            if main and key=='JACK': rot=270; off=(-12.3,-2.75)
            if main and key=='H2x8': off=(-1.27,-8.89)
            f.SetOrientationDegrees(rot); x+=off[0]; y+=off[1]
        else:
            if main: bd.Add(f); f.Flip(K.VECTOR2I(0,0),False)
            x=y=0
        P,b=geom(f); fps[ref]=(f,key,pins,val); g=.05 if c.num==13 else .4 if not main and c.num not in(7,701) else .2; b=[b[0]-g,b[1]-g,b[2]+g,b[3]+g]
        if key in('J2','J3','J4') and ref.startswith('J') : b[0]-=.4
        r=[1 if ref in fix else 0,x,y,0,*b,len(P)]
        for n,px,py in P:
            t=pins.get(n); 
            if t is None: r+=[px,py,-1]
            else: r+=[px,py,nid.setdefault(t,len(nid))]
        rows.append(r)
    ws=[.12 if n=='GND' else 3 if n[:2] in('HD','HE','HC','UD') else 1 for n in nid]
    inp=' '.join(map(str,reg))+f' {len(rows)} {len(nid)} {len(obs)}\n'+' '.join(map(str,ws))+'\n'+'\n'.join(' '.join(map(str,o)) for o in obs)+'\n'+'\n'.join(' '.join(map(str,r)) for r in rows)
    pr=subprocess.run(['./place',str(iters),str(seed)],input=inp,capture_output=True,text=True); info=pr.stderr.strip(); print(info,flush=True)
    pos=[tuple(map(float,l.split())) for l in pr.stdout.strip().split('\n')]
    for (ref,(f,key,pins,val)),(x,y,r),row in zip(fps.items(),pos,rows):
        if ref not in fix and r:
            base=[(p[0],p[1]) for p in [(q.GetPosition().x/1e6,q.GetPosition().y/1e6) for q in f.Pads()]]
            u=lambda a,b:{1:(-b,a),2:(-a,-b),3:(b,-a)}[int(r)]
            o0=f.GetOrientationDegrees()
            for a in (90,180,270):
                f.SetOrientationDegrees(o0+a); now=[(q.GetPosition().x/1e6,q.GetPosition().y/1e6) for q in f.Pads()]
                if all(abs(u(*p)[0]-n[0])+abs(u(*p)[1]-n[1])<.02 for p,n in zip(base,now)): break
            else: raise Exception(('rot',ref))
        f.SetPosition(K.VECTOR2I(mm(OX+x),mm(OY+y)))
        if not (main and ref not in fix): bd.Add(f)
        for p in f.Pads():
            t=pins.get(p.GetNumber())
            if t: p.SetNet(net(t))
        if key=='USBC':
            for p in f.Pads(): p.SetLocalClearance(mm(.14))   # maker's own pad gap is 0.15 mm
        bot=f.IsFlipped(); sl=K.B_SilkS if bot else K.F_SilkS
        f.Value().SetVisible(False); R=f.Reference(); 
        _,b=geom(f); 
        if key in('SLOT',): R.SetVisible(False)
        else:
            R.SetLayer(sl); R.SetTextSize(K.VECTOR2I(mm(1),mm(1))); R.SetTextThickness(mm(.15)); R.SetKeepUpright(True); R.SetTextAngle(K.EDA_ANGLE(0,K.DEGREES_T)); 
            R.SetPosition(K.VECTOR2I(mm(OX+x+(b[0]+b[2])/2),mm(OY+y+((b[1]+b[3])/2 if key not in('TP','LED','SOCK','J2','J3','J4') else b[1]-.5)))); 
            if key=='TP': R.SetText(val.replace('Test loop ','').replace('-9V','NEG9V'))
        if key=='SOCK': R.SetVisible(False)
    if not main:
        u=up(c); H=-72-u; out=arc(47,H+3,3,-90,0)+[(50,-2),(32,-2),(32,9.2),(31.2,10)]+[(-11.8,10)]+[(-11.8,-.1)]+arc(-12.7,-.1,.9,0,-180)+[(-13.6,10)]+[(-31.2,10),(-32,9.2),(-32,-2),(-50,-2)]+arc(-47,H+3,3,180,270); line(bd,out)
        for s in (() if getattr(c,'port',False) else (-41,41)): npth(bd,s,-68-u,2.7,'H%d'%(s>0))
        # grip bar covers the top 8 mm, so the title goes on the back and beside the slot
        text(bd,'RSFM 555 LAB',0,-66.5-u+(-1.2 if c.num==13 else 0),1.8,bold=True); text(bd,f'CARD {c.num:02d}  {c.title}',0,-63.4-u+(-.4 if c.num==13 else 0),1.3,bold=True)
        text(bd,'RSFM 555 LAB',0,-52,5,K.B_SilkS,bold=True); text(bd,f'CARD {c.num:02d}',0,-44,3.5,K.B_SilkS,bold=True); text(bd,c.title,0,-38,2.4,K.B_SilkS,bold=True)
        text(bd,'SWITCH POWER OFF BEFORE CHANGING CARDS',0,-32,1.5,K.B_SilkS)
        for i,(s,t) in enumerate(c.sig.items()): text(bd,f'{s}: {t}',0,-28+2.4*i,1.3,K.B_SilkS)
        if getattr(c,'proto',False):
            f=K.FOOTPRINT(bd); f.SetReference('GRID'); f.Reference().SetVisible(False); f.Value().SetVisible(False)
            for i in range(36):
                for j in range(15):
                    p=K.PAD(f); p.SetAttribute(K.PAD_ATTRIB_PTH); p.SetShape(K.PAD_SHAPE_CIRCLE); p.SetSize(K.VECTOR2I(mm(1.6),mm(1.6))); p.SetDrillSize(K.VECTOR2I(mm(1),mm(1))); p.SetLayerSet(p.PTHMask()); q=K.VECTOR2I(mm(OX-44.45+2.54*i),mm(OY-57+2.54*j)); p.SetPos0(q); p.SetPosition(q); f.Add(p)
            f.SetAttributes(K.FP_EXCLUDE_FROM_BOM); bd.Add(f)
            ks=[k for k in range(1,26) if k!=8]
            for m,yy,cc in ((SLOT_A,-9.2,'A'),(SLOT_B,-14.7,'B')):
                for i,k in enumerate(ks): text(bd,m[k].replace('JACK','J').replace('BTN','B').replace('SPK','SP'),-29.21+2.54*i,yy,.8)
    else:
        line(bd,rrect(-105.5,-70.5,105.5,70.5,9))
        for x in (-97,0,97):
            for y in (62,-62): npth(bd,x,-y,3.4,f'H{x}{y}')
        for x in (-100,-36): npth(bd,x,15,2.2,f'HS{x}')
        text(bd,'MINI LAB CONSOLE',-50,60.5,4,bold=True); text(bd,'CONSOLE BOARD  REV C',-50,65.5,1.6)
        for i in range(8): text(bd,f'S{i+1}',-20+10*i,12.2,1.4)
        for x,t in ((-20,'GND'),(-10,'GND'),(0,'+5V'),(10,'+9V'),(20,'-9V'),(45,'CURRENT LINK')): text(bd,t,x,23.4,1.2)
        text(bd,'USB-C POWER + DATA',32,-58.6,1.2); text(bd,'HDMI OUT',81.2,-55.8,1.2)
        text(bd,'CARD FRONT FACES THIS WAY',-30,-31.5,1.4)
    if getattr(c,'bb',False):
        line(bd,[(-41.5,-80.8),(41.5,-80.8),(41.5,-25.6),(-41.5,-25.6)],K.F_SilkS,.2); text(bd,'STICK A 400-HOLE BREADBOARD HERE',0,-55,2.2); text(bd,'83 x 55 mm',0,-50.5,1.6)
        ks=[k for k in range(1,26) if k!=8]
        for m,yy in ((SLOT_A,-8.6),(SLOT_B,-14.9)):
            for i,k in enumerate(ks): text(bd,m[k].replace('JACK','J').replace('BTN','B').replace('SPK','SP'),-29.21+2.54*i,yy,.8)
    if getattr(c,'port',False):
        for m,yy in ((SLOT_A,-4.0),(SLOT_B,-12.1)):
            for i,k in enumerate(KS): text(bd,m[k].replace('JACK','J').replace('BTN','B').replace('SPK','SP'),-29.21+2.54*i,yy,.8)
        text(bd,'BREAKOUT',-39,-9.1,1.3); text(bd,'PORT',-39,-6.9,1.3)
    if not main: # keep tracks off the key slot
        z=K.ZONE(bd); z.SetIsRuleArea(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        z.SetLayerSet(K.LSET.AllCuMask(4 if main else 2)); o=z.Outline(); o.NewOutline()
        for x,y in ((-14.1,-1.6),(-11.3,-1.6),(-11.3,10),(-14.1,10)): o.Append(mm(OX+x),mm(OY+y))
        bd.Add(z)
    if main: # keep all copper out from under the Pico W antenna
        z=K.ZONE(bd); z.SetIsRuleArea(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        z.SetLayerSet(K.LSET.AllCuMask(4 if main else 2)); o=z.Outline(); o.NewOutline()
        for x,y in ((53,-28.5),(67,-28.5),(67,-17.5),(53,-17.5)): o.Append(mm(OX+x),mm(OY+y))
        bd.Add(z)
    dsn=f'{OUT}{c.key}.dsn'; ses=f'{OUT}{c.key}.ses'; pcb=f'{OUT}{c.key}.kicad_pcb'; bd.SetFileName(pcb)
    for p in (dsn,ses):
        if os.path.exists(p): os.remove(p)
    if main: K.SaveBoard(pcb,bd); route_main(bd); K.SaveBoard(pcb,bd); print('routed, saved',flush=True); bd=K.LoadBoard(pcb); print('loaded',flush=True)
    else:
        K.SaveBoard(pcb,bd); bd=K.LoadBoard(pcb); assert K.ExportSpecctraDSN(bd,dsn)
        if main:
            t=open(dsn).read(); t,n=re.subn(r'\(net GND\s*\(pins[^)]*\)\s*\)','(net GND)',t); assert n==1; t,n=re.subn(r'\(layer In1\.Cu\s*\(type signal\)','(layer In1.Cu (type power)',t); assert n==1; open(dsn,'w').write(t)
        r=subprocess.run(['java','-Xmx3500m','-Djava.awt.headless=true','-jar','/home/claude/kit/tools/freerouting.jar','-de',dsn,'-do',ses,'-mp','25' if main else '60','-mt','1','--gui.enabled=false','-da'],capture_output=True,text=True,timeout=1500)
        open(OUT+c.key+'.log','w').write(r.stdout+r.stderr)
        if not os.path.exists(ses): return bd,info+' NO SES'
        load_ses(bd,ses,tw)
    for L in ((K.F_Cu,K.In1_Cu,K.B_Cu) if main else (K.F_Cu,K.B_Cu)):
        z=K.ZONE(bd); z.SetLayer(L); z.SetNet(bd.FindNet('GND')); o=z.Outline(); o.NewOutline()
        for x,y in ([(-49.5,-71.5-up(c)),(49.5,-71.5-up(c)),(49.5,-2.5),(-49.5,-2.5)] if not main else rrect(-105,-70,105,70,9)): o.Append(mm(OX+x),mm(OY+y))
        z.SetLocalClearance(mm(.3)); z.SetMinThickness(mm(.3)); z.SetThermalReliefGap(mm(.35)); z.SetThermalReliefSpokeWidth(mm(.6)); bd.Add(z)
    print('filling',flush=True)
    K.ZONE_FILLER(bd).Fill(bd.Zones()); K.SaveBoard(pcb,bd)
    print('checking',flush=True)
    rep=OUT+c.key+'.drc'; K.WriteDRCReport(bd,rep,K.EDA_UNITS_MILLIMETRES,True); t=open(rep).read()
    from collections import Counter
    return bd,info+' | '+str(dict(Counter(re.findall(r'^\[(\w+)\]',t,re.M))))+' vias %d tracks %d'%(sum(x.GetClass()=='PCB_VIA' for x in bd.GetTracks()),len(bd.GetTracks()))
def route_main(bd):
    names=[]; L=[K.F_Cu,K.In2_Cu,K.B_Cu]; ps=[]
    extra=[]
    def seg_(n,pts,w,layer):
        for a,b in zip(pts,pts[1:]):
            s=K.PCB_TRACK(bd); s.SetStart(K.VECTOR2I(mm(a[0]),mm(a[1]))); s.SetEnd(K.VECTOR2I(mm(b[0]),mm(b[1]))); s.SetWidth(mm(w)); s.SetLayer(layer); s.SetNet(bd.FindNet(n)); bd.Add(s)
            k=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/.1))
            if n!='GND' and n not in names: names.append(n)
            for i in range(k+1): extra.append((a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k,w/2,w/2,(-names.index(n)-2 if n!='GND' else -1)-(1000 if layer==K.F_Cu else 0)))
    def via_(n,p,start=True):
        x=K.PCB_VIA(bd); x.SetPosition(K.VECTOR2I(mm(p[0]),mm(p[1]))); x.SetWidth(mm(.8)); x.SetDrill(mm(.4)); x.SetNet(bd.FindNet(n)); bd.Add(x)
        if n!='GND' and n not in names: names.append(n)
        extra.append((p[0],p[1],.4,.4,names.index(n) if n!='GND' and start else -1))
    FAN=('J9','J10')
    for f in bd.GetFootprints():
        if f.GetReference() not in FAN: continue
        o=f.GetPosition(); g=lambda x,y:(o.x/1e6-x,o.y/1e6-y); nn={p.GetNumber():p.GetNetname() for p in f.Pads()}
        if f.GetReference()=='J10':
            X=lambda k:4.75-.5*(k-1)
            for k in (2,5,8,11,17): seg_('GND',[g(X(k),-5),g(X(k),-2.9)],.2,K.F_Cu); via_('GND',g(X(k),-2.9))
            for k,x in ((1,4.75),(4,3.0),(7,1.5),(10,0.0),(18,-3.75)): seg_(nn[str(k)],[g(X(k),-5),g(X(k),-6.4),g(x,-6.4-abs(x-X(k))),g(x,-7.0)],.2,K.F_Cu); via_(nn[str(k)],g(x,-7.0))
            for k,x in ((3,4.65),(6,2.7),(9,.75),(12,-1.35)): seg_(nn[str(k)],[g(X(k),-5),g(X(k),-7.4),g(x,-7.4-abs(x-X(k))),g(x,-9.0)],.2,K.F_Cu); via_(nn[str(k)],g(x,-9.0))
        else:
            seg_('UDP',[g(2.55,0),g(3.4,1.35)],.2,K.F_Cu); seg_('UDM',[g(3.4,0),g(2.55,1.35)],.2,K.B_Cu)
            for x in (.85,5.1): seg_('VBUS',[g(x,0),g(x,1.35)],.4,K.F_Cu); seg_('VBUS',[g(x,0),g(x,1.35)],.4,K.B_Cu)
            for x in (0,5.95): seg_('GND',[g(x,0),g(x,1.35)],.4,K.B_Cu)
            for n,x,x2,w in (('VBUS',.85,-1.0,.4),('CC1',1.7,.7,.2),('UDP',2.55,2.2,.2),('UDM',3.4,3.75,.2),('VBUS',5.1,5.6,.4)): seg_(n,[g(x,0),g(x,-.6),g(x2,-3.5)],w,K.F_Cu); via_(n,g(x2,-3.5))
            seg_('CC2',[g(4.25,1.35),g(4.25,2.85)],.2,K.F_Cu); via_('CC2',g(4.25,2.85))
    for f in bd.GetFootprints():
        fan=f.GetReference() in FAN
        for p in f.Pads():
            n=p.GetNetname(); q=p.GetBoundingBox(); c=q.GetCenter()
            if fan: ps.append((c.x/1e6,c.y/1e6,q.GetWidth()/2e6,q.GetHeight()/2e6,-names.index(n)-2 if n in names else -1)); continue
            if p.GetAttribute()==K.PAD_ATTRIB_NPTH: ps.append((c.x/1e6,c.y/1e6,q.GetWidth()/2e6+.1,q.GetHeight()/2e6+.1,-1)); continue
            if n and n!='GND' and n not in names: names.append(n)
            # route to the drilled hole, keep clear of the whole pad
            ps.append((c.x/1e6,c.y/1e6,q.GetWidth()/2e6,q.GetHeight()/2e6,names.index(n) if n and n!='GND' else -1))
    ps+=extra
    ext=[int(n in('+5V','V5F','VBUS','+9V','P9M','P9F','P9R')) for n in names]
    inp=f'{OX-105.5} {OY-70.5} {OX+105.5} {OY+70.5} {len(names)} {len(ps)} 1\n'+' '.join(map(str,ext))+'\n'+'\n'.join(' '.join(map(str,p)) for p in ps)+f'\n{OX+60} {OY-23} 7 5.5\n'
    r=subprocess.run(['./route'],input=inp,capture_output=True,text=True); print(r.stderr[-600:],flush=True)
    seg={}
    for l in r.stdout.split('\n'):
        if not l: continue
        k,n,la,*v=l.split(); n=int(n); v=[float(x) for x in v]; nt=bd.FindNet(names[n])
        if k=='V':
            x=K.PCB_VIA(bd); x.SetPosition(K.VECTOR2I(mm(v[0]),mm(v[1]))); x.SetWidth(mm(.8)); x.SetDrill(mm(.4)); x.SetNet(nt); bd.Add(x)
        else:
            a,b_=(round(v[0],4),round(v[1],4)),(round(v[2],4),round(v[3],4))
            if a!=b_: seg.setdefault((n,int(la)),set()).add(tuple(sorted((a,b_))))
    for (n,la),S in seg.items():
        adj={}
        for a,c in S: adj.setdefault(a,[]).append(c); adj.setdefault(c,[]).append(a)
        used=set()
        def dr(a,c): h=math.hypot(c[0]-a[0],c[1]-a[1]); return (round((c[0]-a[0])/h,1),round((c[1]-a[1])/h,1))
        for a,c in S:
            if (a,c) in used: continue
            d=dr(a,c); ends=[a,c]; used|={(a,c)}
            for e,dd in ((1,d),(0,(-d[0],-d[1]))):
                while True:
                    cur=ends[e]; nx=[q for q in adj[cur] if dr(cur,q)==dd and tuple(sorted((cur,q))) not in used]
                    if not nx: break
                    used.add(tuple(sorted((cur,nx[0])))); ends[e]=nx[0]
            s=K.PCB_TRACK(bd); s.SetStart(K.VECTOR2I(mm(ends[0][0]),mm(ends[0][1]))); s.SetEnd(K.VECTOR2I(mm(ends[1][0]),mm(ends[1][1]))); s.SetWidth(mm(.3)); s.SetLayer(L[la]); s.SetNet(bd.FindNet(names[n])); bd.Add(s)
OKAY={'silk_overlap','silk_over_copper','silk_edge_clearance','lib_footprint_issues','lib_footprint_mismatch','track_dangling','via_dangling','text_height','text_thickness','starved_thermal'}
def area(c):
    bd=K.BOARD(); t=0
    for r,v,k,p in c.parts:
        if k=='S224': continue
        b=geom(load(bd,k))[1]; t+=(b[2]-b[0]+.8)*(b[3]-b[1]+.8)
    return t
if __name__=='__main__' and os.environ.get('FIT'):
    import json,fcntl
    for a in sys.argv[1:]:
        c=BY[int(a)]; A=area(c); h=math.ceil(18.3+A/(92.6*float(os.environ['FIT']))); 
        h=max(h,int(os.environ.get('MINH',0)))
        n=0
        while True:
            c.h=h
            try: info=make(c,n%3+1,6000000,.3)[1]
            except Exception as e: info="'EXC': %r"%e
            errs=set(re.findall(r"'(\w+)':",info))-OKAY; ov=re.match(r'overlap (\S+)',info); errs|=({'parts_overlap'} if ov and float(ov[1])>1.5 else set()); print(c.num,'h',h,'area %.0f'%A,'seed',n%3+1,'CLEAN' if not errs and 'NO SES' not in info else 'RETRY '+str(errs),info[:30],flush=True)
            if not errs and 'NO SES' not in info: break
            n+=1
            if n%3==0 or 'parts_overlap' in errs: h+=3
        with open(OUT+'h.lock','w') as l:
            fcntl.flock(l,2); f=OUT+'heights.json'; d=json.load(open(f)) if os.path.exists(f) else {}; d[a]=h; json.dump(d,open(f,'w'))
elif __name__=='__main__':
    for a in sys.argv[1:]:
        c=M if a=='0' else BY[int(a)]
        for seed in range(int(os.environ.get('SEED',1)),int(os.environ.get('SEED',1))+(1 if a=='0' else 8)):
            try: info=make(c,seed,20000000 if a=='0' else 6000000,.35 if a=='0' else .3 if a=='13' or int(a)>13 else .4)[1]
            except Exception as e: info='EXC %r {}'%e; print(c.num,info,flush=True); continue
            errs=set(re.findall(r"'(\w+)':",info))-OKAY
            print(c.num,c.key,'seed',seed,'CLEAN' if not errs else 'RETRY '+str(errs),info,flush=True)
            if not errs and 'NO SES' not in info: break
