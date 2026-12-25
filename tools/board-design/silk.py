import sys,pcbnew as K,re
from collections import Counter
sys.path.insert(0,'.'); from boards import *
from projects import P,BY
ONLY=[int(a) for a in sys.argv[1:]]
SHORT={'MOTOR':'MOTOR','RELAY':'COM/NO/NC','SOLAR':'SOLAR','BATTERY':'BATTERY','ANTENNA':'ANT+EARTH','COIL':'COIL','TUNING':'TUNING','TOUCH':'PROBE'}
mm=K.FromMM
for c in ([BY[n] for n in ONLY] if ONLY else [M]+B):
    f='/home/claude/kit/work/'+c.key+'.kicad_pcb'; bd=K.LoadBoard(f); k={r:(kk,v) for r,v,kk,p in c.parts}
    for d in list(bd.GetDrawings()):
        if d.GetClass() in('PTEXT','PCB_TEXT') and d.GetText().startswith('~'): bd.Remove(d)
    for F in bd.GetFootprints():
        r=F.GetReference(); kk,v=k.get(r,('',''))
        bs=[p.GetBoundingBox() for p in F.Pads()]
        cr=[g.GetBoundingBox() for g in F.GraphicalItems() if g.GetLayer() in(K.F_CrtYd,K.B_CrtYd)] or bs
        x=(min(b.GetX() for b in cr)+max(b.GetRight() for b in cr))//2; y0=min(b.GetY() for b in cr); y1=max(b.GetBottom() for b in cr); R=F.Reference()
        if kk in('CP','CP8','TO92','TO220','PTC','LDR'): R.SetPosition(K.VECTOR2I(x,y0-mm(.45))); R.SetTextAngle(K.EDA_ANGLE(0,K.DEGREES_T))
        if kk in('J2','J3','J4','TP','LED') or r.startswith(('S','GND','+','NEG')) and not kk: R.SetTextAngle(K.EDA_ANGLE(0,K.DEGREES_T))
        if kk in('T2','T3'):
            R.SetTextAngle(K.EDA_ANGLE(0,K.DEGREES_T)); R.SetPosition(K.VECTOR2I(x,y0+mm(1.3)))
            for w,t in SHORT.items():
                if v.startswith(w) and not any(d.GetClass() in('PTEXT','PCB_TEXT') and d.GetText()==t for d in bd.GetDrawings()):
                    s=K.PCB_TEXT(bd); s.SetText(t); s.SetLayer(K.F_SilkS); s.SetTextSize(K.VECTOR2I(mm(1),mm(1))); s.SetTextThickness(mm(.15)); s.SetPosition(K.VECTOR2I(x,y1-mm(1.3))); bd.Add(s)
    K.SaveBoard(f,bd); rep=f[:-9]+'drc'; K.WriteDRCReport(bd,rep,K.EDA_UNITS_MILLIMETRES,True); e=Counter(re.findall(r'^\[(\w+)\]',open(rep).read(),re.M)); print(c.key,{a:b for a,b in e.items() if not a.startswith(('silk','lib_'))})
