import sys,os,subprocess,csv,re
from collections import OrderedDict,defaultdict
sys.path.insert(0,'/home/claude/kit/src'); from boards import *
from reportlab.lib.pagesizes import letter
from reportlab.platypus import *
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
W='/home/claude/kit/work/'; O='/home/claude/kit/out/Mini-Lab-Console-kit/'; PU=colors.HexColor('#5b2a91'); os.makedirs('/tmp/img',exist_ok=True)
NAME={'R':'Resistor, 1/4 W','C':'Ceramic capacitor, 5 mm lead spacing','CP':'Electrolytic capacitor, up to 6.3 mm wide','CP8':'Electrolytic capacitor, up to 8 mm wide','J2':'Pin header 1x2','J3':'Pin header 1x3','J4':'Pin header 1x4','TP':'Test loop, Keystone 5005 or similar','DIP8':'Chip, 8-pin DIP + socket','DIP14':'Chip, 14-pin DIP + socket','DIP16':'Chip, 16-pin DIP + socket','LED':'LED, 3 mm','T2':'Screw terminal, 2-way 5.08 mm','T3':'Screw terminal, 3-way 5.08 mm','TO92':'TO-92 part','SEG7':'Display','D':'Diode','D41':'Diode','TO220H':'Transistor, laid flat','TH':'Sensor, 5 mm lead spacing','H24':'Pin header or socket 1x24'}
def allparts(c):
    p=list(c.parts)
    if c.num:
        if not getattr(c,'proto',False): p+=[('S'+s[1:],'Test loop','TP',{}) for s in c.sig]
        p+=[('GND','Test loop','TP',{})]+[({'V':'+9V','V5':'+5V','N9':'NEG9V'}[r],'Test loop','TP',{}) for r in c.rails]
    return p
def value(v,k):
    if k=='R' and v=='0': return 'Wire link (0 ohm)'
    if k=='R': return v+' ohm' if v[-1].isdigit() else v
    if k in('J2','J3','J4') : return 'Pin header'
    return v
def group(c):
    g=OrderedDict()
    order=['R','D','D41','DIP8','DIP14','DIP16','C','LED','LED5','TO92','J2','J3','J4','TP','CP','CP8']
    for r,v,k,p in allparts(c):
        val=value(v,k); 
        if k in('T2','T3'): val='Screw terminal'
        if c.num==0 and k=='J2': val='Pin header or wires'
        if 'Thermistor' in v: k='TH'
        g.setdefault((k,val),[]).append(r)
    return sorted(g.items(),key=lambda x:(order.index(x[0][0]) if x[0][0] in order else 50))
def img(c,side='F'):
    k=c.key; s=f'/tmp/img/{k}{side}.svg'; 
    subprocess.run(['kicad-cli','pcb','export','svg','-o',s,'-l',f'{side}.SilkS,{side}.Mask,Edge.Cuts','--page-size-mode','2','--exclude-drawing-sheet','--black-and-white',W+k+'.kicad_pcb']+(['--mirror'] if side=='B' else []),capture_output=True)
    t=open(s).read()
    subprocess.run(['rsvg-convert','-w','2200','-b','white','-o',s[:-3]+'png',s]); subprocess.run(['convert',s[:-3]+'png','-trim','+repage',s[:-3]+'png']); return s[:-3]+'png'
FLOW={1:[['Knob A','555 osc.','S1','CD4017 chaser','8 LEDs'],['Button 1','555 one-shot','S3','RUN jumper','Runs osc.']],
2:[['Jack 1 or knob D','S1','Inverting amp','S2'],['S1','Non-inverting amp','S3'],['Knob C','S4','4 comparators','4 LEDs']],
3:[['Knob A','Integrator + Schmitt','S1 square / S2 triangle'],['FILTER IN','S5','Low-pass','S3'],['S5','High-pass','S4']],
4:[['Microphone','Transistor amp','S1','SOURCE jumper'],['556 siren (knob A)','SOURCE jumper'],['S2','Knob C volume','LM386 amp','S3','Speaker']],
5:[['Button 1','PNP switch','S1','LED'],['Transistor','S2  <-->  S3','Transistor'],['Button 2','MOSFET timer (S4)','LED'],['Buttons 3 / 4','SCR latch','S5','LED']],
6:[['Buttons 1 + 2','NAND  NOR  XOR','S1  S2  S3'],['Buttons 3 + 4','Latch','S4'],['S4','Gated oscillator','S5','Speaker']],
7:[['555 clock (knob A)','S1','COUNT jumper','Ones digit','Tens digit'],['Counted pulses','Divide by 2: S3','Divide by 4: S4']],
8:[['Photoresistor','S1','Comparator (knob A)','LED'],['Infrared LED','~ beam ~','Photo sensor','S3','Beam LED'],['S3','Knob C volume','LM386 amp','Speaker']],
9:[['Thermistor','S1','Comparator (knob A)','S2 + LED'],['Magnet','Hall switch','S3 + LED'],['Touch or water','2 transistors','S4 + LED'],['Jack 1','S5','Comparator (knob B)','S6 + LED']],
10:[['Knob A','555 pulses','S1','MOSFET','Motor'],['Button 1','Transistor','Relay'],['Solar panel','S4','Diode','NiMH cells','S6 current']],
11:[['Antenna','Coil + capacitor','S1','Diode','S2'],['S2','Transistor amp','LISTEN jumper','LM386 amp','Speaker'],['Button 1 key','555 tone','S4','LISTEN jumper']],
12:[['Knobs A to D','A0 to A3','Arduino Nano','S1 to S8'],['Buttons 1 to 4','D2 D4 D7 D8','Arduino Nano','Speaker on D3']],
13:[['Slot','Labelled holes','Your circuit','S1 to S8']]}
def flow(c):
    rows=FLOW[c.num]; fn=f'/tmp/img/flow{c.num}.png'
    with plt.xkcd(scale=.7,length=120,randomness=2):
        plt.rcParams['font.family']=['DejaVu Sans Mono']; plt.rcParams['path.effects']=[]
        fig,ax=plt.subplots(figsize=(4.1,2.3)); fig.patch.set_facecolor('#fffdf3'); ax.set_facecolor('#fffdf3'); ax.set_xlim(0,100); ax.set_ylim(0,48); ax.axis('off')
        ax.text(2,45,f'CARD {c.num:02d}  {c.title}',fontsize=7.5,fontweight='bold',color='#5b2a91',va='center')
        for i,r in enumerate(rows):
            n=len(r); y=37-i*(38/max(len(rows),3.3)); w=96/n; 
            for j,t in enumerate(r):
                x=2+w*j; sig=bool(re.match(r'^S\d',t)); import textwrap; tt='\n'.join(textwrap.wrap(t,max(6,int((w-6)/1.6)),break_long_words=False)[:3])
                ax.add_patch(plt.Rectangle((x+.8,y-4.9),w-5,9.8,fill=True,fc='#ffe9a8' if sig else 'white',ec='#222',lw=.9)); ax.text(x+.8+(w-5)/2,y,tt,fontsize=6.2,ha='center',va='center',linespacing=.95)
                if j<n-1: ax.annotate('',(x+w+.6,y),(x+w-4,y),arrowprops=dict(arrowstyle='->',lw=.9))
        fig.subplots_adjust(0,0,1,1); fig.savefig(fn,dpi=300); plt.close(fig)
    return fn
st=lambda n,**k: ParagraphStyle(n,fontName=k.pop('f','Helvetica'),fontSize=k.pop('s',10.5),leading=k.pop('l',14),**k)
P0=st('p',spaceAfter=5); H1=st('h1',f='Helvetica-Bold',s=19,l=23,textColor=PU,spaceAfter=7); H2=st('h2',f='Helvetica-Bold',s=13,l=16,textColor=PU,spaceBefore=9,spaceAfter=4); SM=st('s',s=8.8,l=11); SB=st('sb',f='Helvetica-Bold',s=8.8,l=11,textColor=colors.white)
WR=st('w',s=10.5,l=14,backColor=colors.HexColor('#fff1d6'),borderColor=colors.HexColor('#d98a00'),borderWidth=1,borderPadding=6,spaceBefore=8,spaceAfter=10)
p=lambda t,s=P0: Paragraph(t,s)
def ol(xs): return ListFlowable([ListItem(p(x),leftIndent=18) for x in xs],bulletType='1',leftIndent=18,bulletFontSize=10.5)
def ul(xs): return ListFlowable([ListItem(p(x),leftIndent=14) for x in xs],bulletType='bullet',leftIndent=14,bulletFontSize=8)
def tab(rows,w): 
    t=Table([[p(str(x),SB) for x in rows[0]]]+[[p(str(x),SM) for x in r] for r in rows[1:]],colWidths=[x*mm for x in w],repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),PU),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f5f1fa')]),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#cfc4dd')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),2),('BOTTOMPADDING',(0,0),(-1,-1),3)])); return t
def pic(f,w):
    from PIL import Image as I; a,b=I.open(f).size; return Image(f,width=w*mm,height=w*mm*b/a)
def bom(c): return [['Qty','Part','Type','Labels on the board']]+[[len(r),v,NAME.get(k,'')+(' + 14-pin socket' if 0 else ''),', '.join(r)] for (k,v),r in group(c)]
S=[]; a=S.append
a(p('Mini Lab Console',st('t',f='Helvetica-Bold',s=30,l=36,textColor=PU))); a(p('Build guide, revision C',st('t2',s=14,l=20,spaceAfter=10)))
a(p('<b>This is an untested first version.</b> The boards pass the design software’s checks for connections and spacing, but none has been built or powered. Order the console and ONE card first. Prove those before you order the rest. Have someone who knows electronics check the design before you switch it on.',WR))
a(p('What is in the kit',H2)); a(ul(['<b>gerbers</b>: one zip per board, ready to upload to a board maker','<b>parts-lists</b>: a shopping list for everything and one list per board','<b>kicad</b>: the editable boards, for the free KiCad program','<b>aluminum-parts</b>: optional metal case and card top, as STEP files for a metal shop','<b>firmware</b>: starter code for the screen and HDMI. It has not been run on real hardware']))
a(p('Order the boards',H2))
a(tab([['Setting','Console board','Cards'],['File','00-console.zip','01 to 13, one order each'],['Layers','4','2'],['Size','211 x 141 mm','100 x 82 mm including the tongue'],['Thickness','<b>1.6 mm</b>','<b>1.6 mm</b>, needed to fit the slot'],['Copper','1 oz','1 oz'],['Color','Purple','Purple'],['Finish','Lead-free HASL or ENIG','<b>ENIG</b>, or hard gold if you will swap cards a lot'],['Gold fingers','No','<b>Yes, with a beveled edge</b>'],['Layer order','F.Cu, In1 (ground), In2, B.Cu','F.Cu, B.Cu']],[32,65,73]))
a(p('Order parts before boards',H2)); a(p('Buy one each of the card connector, screen, jack, power switch, knob control and push button first. Open the board in KiCad, print it at scale 1:1, and set the parts on the paper to check that every pin lines up. The pictures in this guide are not full size. Also check the pin order printed on your own screen, INA219 and power modules, because sellers change them.'))
a(p('Tools',H2)); a(p('Temperature-controlled iron with a small chisel tip, 0.8 mm rosin-core solder, flush cutters, small pliers, solder wick, a multimeter, safety glasses, and a fan or open window. Leaded solder is easier to learn on. Wash your hands after using it.'))
a(PageBreak()); a(p('How to solder these boards',H1))
a(ol(['Heat the pad and the lead together for about 2 seconds, feed in a little solder, then take the solder away and then the iron. A good joint is shiny and curves up the lead.','Work from the shortest part to the tallest: resistors and wire links, diodes, chip sockets, small capacitors, LEDs, transistors, pin headers, test loops, then the tall capacitors, terminals and displays.','Solder one corner of each socket or connector, check it sits flat, then do the rest.','Clip each lead just above the joint. Hold the end so it does not fly.','Look for bridges between pads with a bright light, and check any doubtful pair with the meter.','<b>Keep solder off the gold fingers.</b> Cover them with heat-proof tape while you work.']))
a(p('Which way round',H2))
a(tab([['Part','How to place it'],['Electrolytic capacitor','The long lead goes to the hole marked +. Backward, it can burst.'],['LED','The short lead, by the flat side, goes to the square pad.'],['Diode','The stripe on the part goes to the square pad, at the striped end of the outline.'],['Chip and socket','The notch matches the notch in the outline. Pin 1 is the square pad.'],['TO-92 transistor','The flat side matches the flat side of the outline.'],['Resistors, ceramic capacitors','Either way round.'],['Resistor network','The dot or bar marks pin 1, which goes to the square pad.']],[50,120]))
a(p('Leave the chips out of their sockets until the power test passes.',WR))
a(PageBreak()); a(p('The card slot',H1)); a(p('Every card uses the same connections. Row A is the front of the card. Position 8 is the key gap.'))
a(tab([['Pin','Front (A)','Back (B)']]+[[k,SLOT_A.get(k,'key'),SLOT_B.get(k,'key')] for k in range(1,26)],[20,50,50]))
a(p('P = knob (1 and 3 are its ends, W is its wiper). BTN = button, which connects to ground when pressed. S = signal. SPK = speaker. JACK4 also carries Bluetooth audio.',SM))
# console
a(PageBreak()); a(p('Console board',H1)); a(p('Build this first. Parts you touch go on the FRONT. Chips, resistors, capacitors and modules go on the BACK, where the case has room.'))
a(pic(img(M),172)); a(p('Front of the console board',SM)); a(Spacer(1,6)); a(pic(img(M,'B'),172)); a(p('Back of the console board, as you see it when you turn it over',SM))
a(PageBreak()); a(p('Console parts',H2)); a(tab(bom(M),[12,62,52,46]))
a(p('Build the console',H2))
a(ol(['On the FRONT, solder HDMI socket J10 first, before anything else, while the board still lies flat. Its 19 pads are the hardest joints here, only 0.5 mm apart. Solder the four shell posts, brush flux over the pads, and draw a small bead of solder across them. Remove any bridges with solder wick. If you would rather not do it, ask the board maker to fit this one part.','Solder USB-C socket J9 next. Its pins go through the board. Solder the shell posts, then the pins, with a fine tip.','On the BACK, fit the resistors, sockets for U1 to U5, networks RN1 and RN2, small capacitors, fuses F1 to F4, headers, tall capacitors, then the power module PS1. Bend Q1 flat over its outline with a strip of heat-proof tape under its metal tab, because the tab carries +5 V. Leave the INA219 module M1 until last.','On the FRONT, fit the LEDs. Set each one so its tip reaches the hole in the deck before you solder it.','Fit the jacks, buttons, power switch, knob controls, probe header and test sockets. Rest the printed cover on them so they line up, then solder.','Fit card connector J1. Its key must sit at position 8, which has no contact on the cards.','Put heat-proof tape on the board under the Pico 2 W, leaving the edge pads and the two small holes under its USB end bare. Lay it flat with its USB socket at the rear edge, and solder the edge pads. Then turn the board over and fill those two small holes with solder, near the rear edge. They join the Pico’s USB contacts to the USB-C socket, and the USB-C data link needs both. Tape its top too, because the speaker sits just above it.','Plug the screen into DS1.','Wire the rear parts: BNC A to BNC1 and BNC B to BNC2 (pin 1 is the center, pin 2 the shell), and the speaker to LS1. Use a 40 mm, 8 ohm speaker no more than 4 mm thick, because it sits just above the Pico 2 W.','Headphone jack: use an insulated stereo panel jack with a switch. J7 pin 1 goes to tip AND ring, pin 2 to the tip’s switch contact, and pin 3 to the sleeve. Plugging in then cuts off the speaker. With no jack fitted, join J7 pins 1 and 2 or the speaker stays silent.','Bluetooth audio, if you want it: wire a 5 V Bluetooth audio receiver module to J8. Pin 1 is +5 V, 2 is ground, 3 is left and 4 is right. Buy a module that accepts 5 V, and check that its audio ground is the same as its power ground.']))
a(p('Turn the volume knob fully left before you put headphones on. Raise it slowly, because tones from some cards are loud.',WR))
a(p('First power test',H2)); a(p('Do this with NO card, NO chips and NO INA219 module fitted.'))
a(ol(['With the meter on ohms, check from GND to +5V, +9V and -9V. None should read near 0. Stop and find the short if one does.','Check the USB-C socket with the meter: VBUS (Pico pin 40) must not be joined to GND. Then plug a USB-C cable into J9, from a charger or powered hub that can supply 1 A. Never use the USB-C socket and the Pico’s own micro-USB socket at the same time.','Press the power switch. Measure the sockets: +5V should read 4.6 to 5.2 V, and -9V should read about -8.5 to -11 V. If the switch works backward, that is harmless.','+9V reads nothing yet, because its current passes through M1. Switch off, fit M1 and the current link, and test again: +9V should read about 8.5 to 11 V.','If anything gets hot, smells or reads wrong, unplug at once.','Unplug, wait a minute, fit the chips, and test all three voltages again.']))
a(p('Screen and HDMI code',H2)); a(ol(['Download CircuitPython 9.2 or newer for the Pico 2 W from circuitpython.org. Do this before you close the case. Hold the Pico’s BOOTSEL button while you plug in the USB-C cable, then copy the file to the drive that appears.','Copy <b>code.py</b> from the firmware folder to the CIRCUITPY drive. The top of the file lists the four library folders and one font file it also needs, all free from Adafruit.','Connect a monitor or TV to the HDMI socket. It should show signal A in yellow, signal B in blue and the 9 V current. The small screen shows the same two signals.','Hold button 4 for one second to step signal A and BNC A through S1 to S8. Hold button 3 for signal B and BNC B.']))
a(p('The HDMI socket sends a 640 x 480 picture with no sound. It uses only simple DVI signals, so a few monitors and capture boxes may refuse it.',SM))
a(p('The built-in screen suits audio-speed signals, up to about 20 kHz. Use a USB scope for anything faster. The code sends samples over USB. A Bluetooth phone display is possible with the Pico 2 W, but that software has not been written.',SM))
a(p('Connect an outside scope',H2)); a(ul(['<b>Hantek or PicoScope:</b> connect a BNC cable to BNC A or B.','<b>Analog Discovery 3:</b> push its loose wires onto probe header J6. One row is S1 to S8 and the other is ground.','Connect a scope’s ground only to the console’s ground.']))
a(p('Safety',H2)); a(ul(['Power the console from USB only. Never connect wall power to any part of it.','Switch off before you change a card.','The +9 V and -9 V supplies give about 56 mA each. The whole console is limited to about 500 mA.','This is for learning and experiments. Do not use it for alarms, medical uses or anything where a failure could hurt someone.']))
a(PageBreak()); a(p('Aluminum case, dials and card tops (optional)',H1)); a(p('You can use aluminum for the case, the four dials, the bars on top of the cards, or any mix of them. The files are in the aluminum-parts folder of the kit. The console works the same either way, but metal conducts electricity, so follow these steps as well.'))
a(tab([['Part','How it is made','What to order'],['Case, two halves','Cut from 2 mm 5052 aluminum sheet and folded','folded_cover.step and folded_tray.step. The milled versions cost more. Ask for anodize or powder coat, and for the pressed-in M3 standoffs to be fitted'],['Dials','Bought ready-made','Four aluminum knobs, 20 mm wide, set screw, for a 6 mm round shaft'],['Card tops','Machined from 6061 aluminum','milled_card_top.step, one for each card. Ask for the M2.5 threads to be cut']],[34,58,78]))
a(p('Keep metal away from the electronics',H2))
a(ul(['<b>Line the inside of both halves with insulating film</b> wherever a board, solder joint or wire could touch. Do not trust the anodized or painted finish to insulate.','Hold the board on nylon spacers and washers, and trim every solder lead short.','Use a headphone jack with a plastic thread. Its sleeve must not touch the case.','Line the slot in each metal card top with insulating tape before you fit it. Check with the meter that neither screw connects to any gold finger other than ground.','Check that the shaft of each control is round or knurled and 6 mm across before you buy the dials.','Remove all metal chips and burrs before the board goes in.']))
a(p('Before the first power test, set the meter to ohms and check from the bare metal of the case to +5V, +9V and -9V. All three must read open. Find the cause if any does not.',WR))
a(p('Bluetooth',H2)); a(p('A metal box blocks radio. With both halves in aluminum, expect Bluetooth and Wi-Fi to work badly or not at all. If you want Bluetooth, print one half in plastic, or mount the audio receiver outside the case.'))
TT=lambda c:{1:'555 timers',11:'AM radio + Morse'}.get(c.num,c.title.capitalize())
for c in B:
    a(PageBreak()); a(p(f'Card {c.num:02d}: {TT(c)}',H1)); a(pic(img(c),150)); a(Spacer(1,4))
    a(tab(bom(c),[12,62,56,42]))
    if c.sig:
        a(KeepTogether([p('What the test points show',H2),tab([['Point','Signal']]+[[k,v] for k,v in c.sig.items()],[22,120])]))
    ts=[(r,v,(', '.join(x or '-' for x in {'MOTOR':('either lead','either lead'),'RELAY':('COM','NO','NC'),'SOLAR':('+','-'),'BATTERY':('+','-'),'ANTENNA':('antenna','earth'),'COIL':('one end','other end'),'TUNING':('stator','frame'),'TOUCH':('one probe','other probe')}[v.split()[0].strip(':,')]))) for r,v,k,q in c.parts if k in('T2','T3')]
    if ts: a(KeepTogether([p('Screw terminals',H2),p('Listed from the square pad outward.',SM),tab([['Label','Connect','Terminals, square pad first']]+ts,[22,65,65])]))
    js=[(r,v) for r,v,k,q in c.parts if r.startswith('JP')]
    if js: a(KeepTogether([p('Jumpers',H2),p('Pin 1 is the square pad.',SM),tab([['Label','What it does']]+[[r,v] for r,v in js],[22,120])]))
    a(KeepTogether([p('Use it',H2),ol(c.steps)]))
    J={'V':'I1 carries +9 V','V5':'I2 carries +5 V','N9':'I3 carries -9 V'}
    a(p('<b>Current links.</b> '+', '.join(J[r] for r in c.rails)+'. Fit a jumper on each one for normal use. To measure current, switch off, pull the jumper and put a meter set to mA across the two pins.'))
    if c.notes: a(p('<br/>'.join(c.notes),WR))
    if c.num in(2,3,6,7): a(p('<b>Voltage check.</b> With the chips out, switch on and check the power test loops first. Then switch off and fit the chips.'))
    a(KeepTogether([p('What is printed on the back of the card',H2),pic(img(c,'B'),104)]))
a(PageBreak()); a(p('If a card does not work',H1)); a(ol(['Switch off. Check every chip’s notch, every LED and every tall capacitor.','Check that the current links are fitted, and that only one jumper is on where the guide says only one.','Switch on and measure the power test loops, then follow the signal from test point to test point. The fault is between the last good point and the first bad one.','Reheat any dull or lumpy joints.','Clean the gold fingers with isopropyl alcohol.']))
def foot(cv,d): cv.setFont('Helvetica',8.5); cv.setFillColor(colors.grey); cv.drawString(20*mm,10*mm,'Mini Lab Console build guide, rev C. Untested first version.'); cv.drawRightString(196*mm,10*mm,str(d.page))
SimpleDocTemplate(O+'Mini-Lab-Console-build-guide.pdf',pagesize=letter,leftMargin=20*mm,rightMargin=20*mm,topMargin=16*mm,bottomMargin=17*mm,title='Mini Lab Console build guide').build(S,onFirstPage=foot,onLaterPages=foot)
tot=OrderedDict(); 
for c in [M]+B:
    with open(f'{O}parts-lists/{c.num:02d}-{c.key}.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['Qty','Part','Type','Labels']); 
        for (k,v),r in group(c): w.writerow([len(r),v,NAME.get(k,''),' '.join(r)]); t=tot.setdefault((NAME.get(k,''),v),[0,set()]); t[0]+=len(r); t[1].add(f'{c.num:02d}')
soc=defaultdict(int)
for c in [M]+B:
    for r,v,k,q in c.parts:
        if k.startswith('DIP'): soc[k[3:]]+=1
with open(O+'parts-lists/ALL-BOARDS-shopping-list.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Qty','Part','Type','Used on boards'])
    for (n,v),(q,s) in sorted(tot.items(),key=lambda x:(x[0][0] or 'zz',x[0][1])): w.writerow([q,v,n,' '.join(sorted(s))])
    for k,q in sorted(soc.items(),key=lambda x:int(x[0])): w.writerow([q,f'{k}-pin DIP socket','Socket',''])
    for q,v,b in ((40,'2.54 mm jumper cap','all'),(2,'Panel BNC socket','00'),(1,'Stereo 3.5 mm panel jack, insulated, with tip switch','00'),(1,'Speaker 40 mm 8 ohm, 4 mm thick at most','00'),(1,'Bluetooth audio receiver module, 5 V (optional)','00'),(2,'15-pin 2.54 mm socket strip, for the Arduino','12'),(1,'7-pin 2.54 mm socket strip, for the screen','00')): w.writerow([q,v,'Extra',b])
print(sum(len(c.parts) for c in [M]+B),'parts')
