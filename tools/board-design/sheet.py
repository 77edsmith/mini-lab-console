import re
src=open('pexport.py').read(); SEG=src[src.index('KIND={'):src.index("VN={'V'")]
from collections import OrderedDict
from projects import *
exec(SEG)
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
C=sorted([c for c in P],key=lambda c:c.num); C=[c for c in C if c.num>100]+[c for c in C if c.num<100]
nm=lambda c:c.title.title().replace('Bcd','BCD').replace('Am L','AM L').replace('Am R','AM R')
b=Font(bold=True); H=PatternFill('solid',fgColor='E6DDF3'); Y=PatternFill('solid',fgColor='FFF4CC'); M='$#,##0.00'; W=Alignment(wrap_text=True,vertical='top')
wb=Workbook(); s=wb.active; s.title='Small cards cost'; g=wb.create_sheet('Small cards parts'); l=wb.create_sheet('Small cards shopping')
s['A1']='Small cards with breakout ports: what they cost'; s['A1'].font=Font(bold=True,size=16)
s['A2']='US dollars, December 24, 2026. Yellow cells can be changed. Set a card to 0 to leave it out.'
for r,(a,v,f,n) in enumerate([('Boards, 5 of one design',4,M,'JLCPCB, up to 100 x 100 mm'),('Gold (ENIG) finish, each design',17,M,'$16.60 to $18 seen'),('Beveled gold fingers, each design',10,M,'Estimate. Reports disagree'),('US import charge on boards',.35,'0%','Changes often'),('Shipping for boards',45,M,'Estimate'),('Shipping for parts',25,M,'Estimate, three suppliers'),('Allowance for changes and mistakes',.15,'0%','')],5): s.cell(r,1,a); c=s.cell(r,2,v); c.number_format=f; c.fill=Y; s.cell(r,3,n)
s['A4']='Prices to change'; s['E4']='Totals'; s['A4'].font=s['E4'].font=b
R0=15; n=len(C); R1=R0+n-1
for r,(a,f) in enumerate([('Parts',f'=SUM(F{R0}:F{R1})'),('Circuit boards',f'=SUM(G{R0}:G{R1})'),('Shipping','=IF(SUM(G5:G6)>0,B9+B10,0)'),('Allowance','=SUM(G5:G7)*B11'),('Total for the small cards','=SUM(G5:G8)')],5): s.cell(r,5,a); c=s.cell(r,7,f); c.number_format=M
s['E10']='Total with solder finish instead of gold'; s['G10']=f'=(G5+SUMPRODUCT((D{R0}:D{R1}>0)*(ROUNDUP(D{R0}:D{R1}/5,0)*B5+2))*(1+B8)+G7)*(1+B11)'; s['G10'].number_format=M; s['E13']='Solder finish adds about $2 a design (estimate). The slot fingers wear sooner than gold.'
for c in(s['E9'],s['G9']): c.font=Font(bold=True,size=12); c.fill=H
for k,h in enumerate(['Card','Name','Board size','How many to build','Parts for one','Parts total','Boards, with import charge','Total'],1): c=s.cell(R0-1,k,h); c.font=b; c.fill=H; c.alignment=W
rows=[(c,k,len(q),refs(q)) for c in C for k,q in bom(c).items()]; N=len(rows)+1
uniq=sorted({k for _,k,_,_ in rows},key=lambda k:(price(k)[0],k)); U=len(uniq)+1
for i,c in enumerate(C):
    r=R0+i; v=[f'{c.num:02d}',nm(c),f'100 x {c.h+10} mm',1,f"=SUMIFS('Small cards parts'!$G$2:$G${N},'Small cards parts'!$A$2:$A${N},A{r})",f'=D{r}*E{r}',f'=IF(D{r}>0,ROUNDUP(D{r}/5,0)*$B$5+$B$6+$B$7,0)*(1+$B$8)',f'=F{r}+G{r}']
    for k,x in enumerate(v,1): s.cell(r,k,x)
    for k in(5,6,7,8): s.cell(r,k).number_format=M
    s.cell(r,4).fill=Y; s.cell(r,1).number_format='@'
for k,h in enumerate(['Card','Name','Part','Qty on one card','Marked on the board','Price each','Cost for one card','Qty to buy'],1): c=g.cell(1,k,h); c.font=b; c.fill=H; c.alignment=W
for i,(c,k,q,m) in enumerate(rows,2):
    for a,x in enumerate([f'{c.num:02d}',nm(c),k,q,m,f"=INDEX('Small cards shopping'!$D$2:$D${U},MATCH(C{i},'Small cards shopping'!$A$2:$A${U},0))",f'=D{i}*F{i}',f"=D{i}*INDEX('Small cards cost'!$D${R0}:$D${R1},MATCH(A{i},'Small cards cost'!$A${R0}:$A${R1},0))"],1): g.cell(i,a,x)
    g.cell(i,1).number_format='@'; g.cell(i,6).number_format=g.cell(i,7).number_format=M; g.cell(i,5).alignment=W
for k,h in enumerate(['Part','Qty to buy','Supplier','Price each','Cost','Price type','Link'],1): c=l.cell(1,k,h); c.font=b; c.fill=H
for i,k in enumerate(uniq,2):
    z=price(k)
    for a,x in enumerate([k,f"=SUMIFS('Small cards parts'!$H$2:$H${N},'Small cards parts'!$C$2:$C${N},A{i})",z[0],z[1],f'=B{i}*D{i}',z[2],z[3] or None],1): l.cell(i,a,x)
    l.cell(i,4).number_format=l.cell(i,5).number_format=M; l.cell(i,4).fill=Y
i=U+1; l.cell(i,1,'Total').font=b; c=l.cell(i,5,f'=SUM(E2:E{U})'); c.number_format=M; c.font=b
for ws,w in((s,[34,28,28,12,14,12,16,12]),(g,[8,28,44,11,46,11,12,11]),(l,[46,11,20,11,11,16,70])):
    for a,x in enumerate(w): ws.column_dimensions['ABCDEFGH'[a]].width=x
g.freeze_panes='A2'; l.freeze_panes='A2'
wb.save('/home/claude/kit/out/small-cards-cost.xlsx'); print(N-1,U-1)
