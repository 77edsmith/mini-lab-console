import pcbnew as K,re
from projects import *
SN={'P1'}
for c in P:
    f='/home/claude/kit/work/'+c.key+'.kicad_pcb'; bd=K.LoadBoard(f); F={x.GetReference():x for x in bd.GetFootprints()}; bad=[];n=0
    for r,v,k,p in c.parts:
        if r not in F: bad.append(r); continue
        g={q.GetNumber():q.GetNetname() for q in F[r].Pads()}
        for a,b in p.items():
            n+=1
            if (g.get(a,'?') or None)!=b: bad.append((r,a,b,g.get(a)))
    # slot fingers
    g={q.GetNumber():q.GetNetname() for q in F['P1'].Pads()}
    for side,m in(('A',SLOT_A),('B',SLOT_B)):
        for i,s in m.items():
            w=g.get(f'{side}{i}'); al=c.alias.get(s,s); n+=1
            if w!=al: bad.append(('finger',side,i,s,w))
    bx=[]
    for r,x in F.items():
        if r=='P1': continue
        cr=[q.GetBoundingBox() for q in x.GraphicalItems() if q.GetLayer() in(K.F_CrtYd,)]
        if cr: bx.append((r,min(b.GetX() for b in cr),min(b.GetY() for b in cr),max(b.GetRight() for b in cr),max(b.GetBottom() for b in cr)))
    ov=[(a[0],b[0],round(min(a[3],b[3])/1e6-max(a[1],b[1])/1e6,2),round(min(a[4],b[4])/1e6-max(a[2],b[2])/1e6,2)) for i,a in enumerate(bx) for b in bx[i+1:] if min(a[3],b[3])-max(a[1],b[1])>1e5 and min(a[4],b[4])-max(a[2],b[2])>1e5]
    side=[b[0] for b in bx if (b[1]/1e6-150<-47 or b[3]/1e6-150>47)]
    K.WriteDRCReport(bd,'/tmp/x.drc',K.EDA_UNITS_MILLIMETRES,True); e=set(re.findall(r'^\[(\w+)\]',open('/tmp/x.drc').read(),re.M))-{'silk_overlap','silk_over_copper','lib_footprint_issues','track_dangling','starved_thermal','silk_edge_clearance'}
    bb=bd.GetBoardEdgesBoundingBox(); print(c.num,'pins',n,'wrong',bad[:4],'overlap',ov,'in guide',side,'errors',e,'size %.0fx%.0f'%(bb.GetWidth()/1e6,bb.GetHeight()/1e6))
