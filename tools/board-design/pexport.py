import subprocess,os,shutil,glob,csv,zipfile,re
from collections import OrderedDict
from projects import *
from reportlab.lib.pagesizes import letter
from reportlab.platypus import *
from reportlab.lib.styles import ParagraphStyle as S
from reportlab.lib import colors
from reportlab.lib.units import inch
W='/home/claude/kit/work/'; O='/home/claude/kit/out/Mini-Lab-Console-project-cards'; shutil.rmtree(O,ignore_errors=True)
for d in('gerbers','kicad','parts-lists','wiring-lists','circuit-source'): os.makedirs(f'{O}/{d}')
C=sorted([c for c in P],key=lambda c:c.num)
C=[c for c in C if c.num>100]+[c for c in C if c.num<100]
KIND={'R':'Resistor 1/4 W','C':'Ceramic capacitor','CP':'Electrolytic capacitor','CP8':'Electrolytic capacitor','LED':'','J2':'Pin header 1x2 + jumper cap','J3':'Pin header 1x3 + jumper cap','TP':'Test loop, Keystone 5005 or similar','S18':'Female socket strip 1x18, 2.54 mm','S24':'Female socket strip 1x24, 2.54 mm'}
def bom(c):
    g=OrderedDict()
    def a(k,r): g.setdefault(k,[]).append(r)
    for r,v,k,p in c.parts:
        if r.startswith('TH'): n=v.split(',')[0]
        elif k=='J2' or k=='J3': n=KIND[k]
        elif k=='S224': n='Female socket strip, double row 2x24, 2.54 mm'
        elif k in('R','C','CP','CP8'): n=KIND[k]+', '+(v+' ohm' if k=='R' else v)
        else: n=v
        if k in('T2','T3'): n=f'Screw terminal, {k[1]} way, 5.08 mm'
        if k=='J4': n='Pin header 1x4'
        a(n,r)
        if k=='NANO': a('Female socket strip 1x15, for the Arduino',r); a('Female socket strip 1x15, for the Arduino',r)
        if k.startswith('DIP'): a(f'IC socket, {k[3:]} pin',r)
    return g
def refs(q): return ', '.join(dict.fromkeys(q))
from prices import price
def cost(c): return sum(len(q)*price(k)[1] for k,q in bom(c).items())
VN={'V':'+9V','V5':'+5V','N9':'-9V'}
def wires(c):
    g=OrderedDict()
    for r,v,k,p in c.parts:
        if k=='S224': continue
        for a,b in p.items():
            if b: g.setdefault(c.alias.get(b,b),[]).append(f'{r} pin {a}')
    return g
def supply(c):
    o=[]
    for r,v,k,p in c.parts:
        if k.startswith('DIP'):
            q=[(a,VN[b]) for a,b in p.items() if b in VN]; z=[a for a,b in p.items() if b=='GND']; pw={'NE555P':'8','NE556N':'14','MC1458P':'84','LM741CN':'74','LM386N-1':'6','TL072CP':'84','LM393P':'8','LM339N':'3','TL074CN':['4','11'],'SN74LS90N':'5','CD4026BE':['16'],'CD4017BE':['16'],'SN74LS47N':['16']}.get(v,['14'])
            pw=[pw] if isinstance(pw,str) and pw in('14','16') else list(pw); q=[(a,b) for a,b in q if a in pw]; assert q,(c.num,r,v); o.append([r,v,', '.join(f'pin {a}: {b}' for a,b in q)])
    return o
for c in C:
    n=f'{c.num:02d}-{c.key}'; g=f'/tmp/g/{n}'; shutil.rmtree(g,ignore_errors=True); os.makedirs(g); f=W+c.key+'.kicad_pcb'
    for x in(['gerbers','-l','F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts','--subtract-soldermask'],['drill','--format','excellon','--excellon-separate-th']):
        r=subprocess.run(['kicad-cli','pcb','export',x[0],'-o',g+'/']+x[1:]+[f],capture_output=True,text=True); assert r.returncode==0,r.stderr
    with zipfile.ZipFile(f'{O}/gerbers/{n}.zip','w',zipfile.ZIP_DEFLATED) as z:
        for q in sorted(glob.glob(g+'/*')):
            if not q.endswith('.gbrjob'): z.write(q,os.path.basename(q))
    shutil.copy(f,f'{O}/kicad/{n}.kicad_pcb')
    with open(f'{O}/parts-lists/{n}.csv','w',newline='') as h:
        w=csv.writer(h); w.writerow(['Quantity','Part','Marked on the board','Price each, USD','Total, USD','Price type','Supplier'])
        for k,q in bom(c).items(): z=price(k); w.writerow([len(q),k,refs(q),'%.2f'%z[1],'%.2f'%(len(q)*z[1]),z[2],z[0]])
    with open(f'{O}/wiring-lists/{n}.csv','w',newline='') as h:
        w=csv.writer(h); w.writerow(['Connection','Joins these pins'])
        for k,q in wires(c).items(): w.writerow([VN.get(k,k),', '.join(q)])
for q in('boards.py','projects.py'): shutil.copy(q,O+'/circuit-source/')
K=C; subprocess.run(['python3','show.py']+[c.key for c in K])
for c in K:
    s=open(f'{W}{c.key}-F.svg').read()
    for a,b in(('#C83434','#5b2a91'),('#CB4D93|#D864FF|#CC4A8C','#d8b45a'),('#F2EDA1','#fffffe'),('#FFFFFF','#41206b')): s=re.sub(a,b,s,flags=re.I)
    open('/tmp/p.svg','w').write(s); subprocess.run(['rsvg-convert','-w','1300','-b','#41206b','-o',f'/tmp/pf-{c.key}.png','/tmp/p.svg']); subprocess.run(['convert',f'/tmp/pf-{c.key}.png','-quality','88',f'/tmp/pf-{c.key}.jpg'])
V=colors.HexColor('#41206b'); b=S('b',fontName='Helvetica',fontSize=10.5,leading=14,spaceAfter=4); h1=S('h1',fontName='Helvetica-Bold',fontSize=19,leading=23,textColor=V,spaceAfter=3); h2=S('h2',fontName='Helvetica-Bold',fontSize=12.5,leading=16,textColor=V,spaceBefore=7,spaceAfter=3); sm=S('sm',parent=b,fontSize=9.5,leading=11.8,spaceAfter=0); wb=S('wb',parent=b,backColor=colors.HexColor('#fbf1d3'),borderPadding=6,spaceBefore=8,spaceAfter=10)
X=lambda t:t.replace('&','&amp;').replace('<','&lt;')
def ul(L,num=False): return ListFlowable([ListItem(Paragraph(X(t),b),leftIndent=16) for t in L],bulletType='1' if num else 'bullet',leftIndent=16,bulletFontSize=10)
def tab(rows,w,hd=True):
    t=Table([[Paragraph(X(str(q)),sm) for q in r] for r in rows],colWidths=w,repeatRows=1); t.setStyle([('GRID',(0,0),(-1,-1),.4,colors.HexColor('#b9aecb')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),2.5),('BOTTOMPADDING',(0,0),(-1,-1),3.5)]+([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e6dff1'))] if hd else [])); return t
nt=lambda c:c.title if 0 else c.title.title().replace('Bcd','BCD').replace('Am L','AM L').replace('Am R','AM R').replace('Ir ','IR ').replace('-S','-S')
F=[Paragraph('Mini Lab Console: small cards with breakout ports',h1),Paragraph('Cards 101 to 1101 are builds from the books. Cards 01 to 12 are the original topic cards, made smaller. Card 14 is a plain breakout card. Every one has a port for wiring it into bigger circuits on your own breadboard.',b),
Paragraph('<b>These cards are untested.</b> The analog circuits on cards 201 to 1101 and 101 were run in a simulator with simplified chip models. Cards 01 to 12 were not simulated. All the board files pass the wiring check. No card has been built or powered. Have someone who knows electronics check a card before you switch it on. Build and test one before ordering the rest.',wb),
Paragraph('The cards',h2),tab([['Card','Project','Board size','Parts cost','Book and page']]+[['%02d'%c.num,nt(c),f'100 x {c.h+10} mm','$%.2f'%cost(c),(c.book.split(', ')[0]+', '+c.book.split(', ')[1]) if c.book else ('For any circuit you like' if c.num==14 else 'Original topic card')] for c in C],[.5*inch,2.3*inch,1.1*inch,.8*inch,2.3*inch]),Spacer(1,6),
Paragraph('The first digits of the number are the family. Cards 101, 102 and 103 all go with card 01, the 555 timers.',b),
Paragraph('Parts cost is an estimate for one card, without the circuit board or shipping. The cost sheet has the rest.',b),PageBreak(),Paragraph('Building any of these cards',h1),ul(['Order the board from the gerber zip for that card: sizes are in the table above, 2 layers, 1.6 mm thick, gold (ENIG) finish, beveled edge fingers.','Solder the lowest parts first: resistors and diodes, then chip sockets, small capacitors and pins, then the breakout port, and last the tall capacitors and terminals.','Match the stripe on each diode and the plus sign on each electrolytic capacitor. Match the notch on each chip.','Put jumper caps on the current links JI1, JI2 and JI3, whichever your card has. Pull one off and connect a meter across the pins to measure the current.','Before you fit the chips, plug the card in, switch on, and measure the chip supply pins listed on its page against GND. Switch off and fit the chips only if every reading is right. Cards 05, 12 and 14 have no chips to check.','Switch the console off before you plug in a card or move a wire.'],True),
Paragraph('Using the breakout port',h1),Paragraph('The double-row socket above the edge fingers brings out all 48 connections of the card. They are in the same place on every project card. Push in ordinary jumper wires and run them to a breadboard on the table.',b),
tab([['Label','What it is'],['GND, +5V, +9V, -9V','Ground and the supplies'],['S1 to S8','Signals. The low numbers carry the signals of the card. The rest are free, and anything you connect to them shows on the console lights and screen.'],['PA, PB, PC, PD','The four knobs. 1 and 3 are the ends and W is the middle. Knobs that the card uses are already connected to its circuit.'],['B1 to B4','Buttons. Pressed means connected to GND.'],['SP+ and SP-','Speaker'],['J1 to J4','The four jacks on the side of the console']],[1.7*inch,5.3*inch]),
Paragraph('Two ways to use a card with a breadboard',h2),ul(['Card in the console: the console powers the card and the knobs, buttons and speaker all work. Run wires from GND, the supply and any signals to your breadboard. The 9 V supplies give only about 56 mA each, for the card and the breadboard together.','Card on the table: feed the supplies listed on its page into the port. The console controls are not there, so wire in your own. Knobs A and B are 100k and knobs C and D are 10k. Connect an 8 ohm speaker from SP+ to SP-.']),
Paragraph('<b>Use one power source only.</b> Never connect a bench supply or battery to the port while the card is in the console. Always join the grounds. Most cards run at 9 V, and their signals can damage a 5 V or 3.3 V board such as an Arduino or a Pico. Check every wire before you switch on.',wb)]
for c in C:
    F+=[PageBreak(),Paragraph(f'Card {c.num:02d}: {nt(c)}',h1)]
    if c.book: F.append(Paragraph(X('Circuit from '+c.book+', by Forrest M. Mims III.'),b))
    im=Image(f'/tmp/pf-{c.key}.jpg',3.1*inch,3.1*inch*(c.h+10)/100); sg=[Paragraph('What the signals show',h2)]+[Paragraph(f'<b>{k}</b>  {X(v)}',b) for k,v in (c.sig.items() if c.num!=14 else [('S1 to S8','yours to use')])]
    j=[(r,v) for r,v,k,p in c.parts if r.startswith('JP')]
    if j: sg+=[Paragraph('Jumpers',h2)]+[Paragraph(f'<b>{r}</b>  {X(v)}',b) for r,v in j]
    t=Table([[im,sg]],colWidths=[3.25*inch,3.75*inch]); t.setStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),0)]); F+=[t,Paragraph('Try it',h2),ul(c.steps,True)]
    if getattr(c,'topic',False): c.io=(', '.join(VN[r] for r in c.rails),['Take any of the signals listed above from the port.'],[])
    if getattr(c,'io',None): F+=[Paragraph('Use it in a bigger circuit',h2),ul(['Power: '+c.io[0]+' and GND.']+['Out: '+q for q in c.io[1]]+['In: '+q for q in c.io[2]])]
    if c.notes: F+=[Paragraph('Take care',h2),ul(c.notes)]
    if c.changes: F+=[Paragraph('What is different from the book',h2),ul(c.changes)]
    sp=supply(c)
    if sp: F+=[KeepTogether([Paragraph('Check before fitting the chips',h2),tab([['Chip','Type','Should measure']]+sp,[.8*inch,1.7*inch,4.5*inch])])]
    F+=[Paragraph('Parts, about $%.2f'%cost(c),h2),tab([['Qty','Part','Marked on the board']]+[[len(q),k,refs(q)] for k,q in bom(c).items()],[.45*inch,3.7*inch,2.85*inch])]
def foot(cv,d): cv.setFont('Helvetica',8.5); cv.setFillColor(colors.HexColor('#665a78')); cv.drawString(.75*inch,.5*inch,'Mini Lab Console project cards. Untested design.'); cv.drawRightString(7.75*inch,.5*inch,str(d.page))
SimpleDocTemplate('/home/claude/kit/out/Mini-Lab-Console-project-cards-guide.pdf',pagesize=letter,leftMargin=.75*inch,rightMargin=.75*inch,topMargin=.7*inch,bottomMargin=.8*inch,title='Mini Lab Console project cards',author='Eric Smith').build(F,onFirstPage=foot,onLaterPages=foot)
shutil.copy('/home/claude/kit/out/Mini-Lab-Console-project-cards-guide.pdf',O)
subprocess.run('cd /home/claude/kit/out && rm -f Mini-Lab-Console-project-cards.zip && zip -qr Mini-Lab-Console-project-cards.zip Mini-Lab-Console-project-cards',shell=True)
subprocess.run(['montage']+[f'/tmp/pf-{c.key}.png' for c in C]+['-tile','3x','-background','white','-geometry','1000x+14+14','/home/claude/kit/out/Mini-Lab-Console-project-cards.png'])
print(len(C),'cards exported')
