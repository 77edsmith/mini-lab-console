from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.table import Table
DK,MO,TA,EB,NW,LC,JA,AD,AM,JL='DigiKey','Mouser','Tayda Electronics','eBay','Newark','LCSC','Jameco','Adafruit','Amazon or similar','JLCPCB'
E='Estimate'; P='Published price'
# part, supplier, pack price, pack size, qty first, qty full, basis, link, note
R=[
('MAIN PARTS',),
('Card slot connector, EDAC 395-050-520-202',DK,12,1,1,1,E,'https://www.digikey.com/en/products/result?keywords=395-050-520-202','Buy first. A DigiKey page showed 23 in stock. Price converted from its China site.'),
('Raspberry Pi Pico W',AD,6,1,1,1,P,'https://www.adafruit.com/product/5526','List price. Adafruit showed it out of stock, so check DigiKey, Mouser or Micro Center too.'),
('2.42 inch OLED, SSD1309, 7-pin SPI, white',EB,16.58,1,1,1,P,'https://www.ebay.com/itm/172967324243','Must be the 7-pin SPI version. Shipping is on the Boards sheet.'),
('Power module, XP Power IA0509S',DK,6.12,1,1,1,P,'https://www.digikey.com/en/products/detail/xp-power/IA0509S/4487728','Replaces the Mornsun part, which DigiKey sells only in packs of 25.'),
('Current sensor module, INA219',JA,13.15,1,1,1,P,'https://www.jameco.com/z/904-Adafruit-Industries-Ina219-High-Side-DC-Current-Sensor-Breakout-26V-3-2A-Max-Stemma-QT_2503239.html','Check the pin order against the board. Unbranded versions cost less.'),
('Signal selector chip, DG408DJ-E3',DK,2.71,1,2,2,P,'https://www.digikey.com/en/products/result?keywords=DG408DJ-E3',''),
('Power transistor, IPP80P03P4L-04',LC,3.64,1,1,1,P,'https://www.lcsc.com/product-detail/C537256.html','New in revision B. Some versions are being discontinued.'),
('Power switch, C&K PVA2 EE H1 (push-push)',DK,2.81,1,1,1,P,'https://www.digikey.com/en/products/result?keywords=PVA2%20EE%20H1','Must say EE. The OA types spring back.'),
('Knob control 100k linear, Alps RK09K',DK,1.81,1,2,2,E,'https://www.digikey.com/en/products/result?keywords=RK09K%20100k','Priced from the 10k version.'),
('Knob control 10k linear, Alps RK09K1130A5R',DK,1.81,1,2,2,P,'https://www.digikey.com/en/products/detail/alps-alpine/RK09K1130A5R/21721633','Match the 6 mm shaft and its length to the printed knobs.'),
('Test sockets 2 mm, Hirschmann 930224101 (5 pack)',NW,4.91,5,15,15,P,'https://www.newark.com/hirschmann-testmeasurement/930224101/socket-2mm-pcb-pk5-von/dp/06WX5860','These are red. Check the pin against the 2.2 mm board hole.'),
('Push button 12 x 12 x 7.3 mm',TA,0.25,1,4,4,E,'https://www.taydaelectronics.com',''),
('3.5 mm jack, PJ-320E through-hole',AM,7,10,4,4,E,'','Confirm the pins match the PJ-320E drawing.'),
('BNC panel socket',TA,1.5,1,2,2,E,'https://www.taydaelectronics.com',''),
('Headphone panel jack, stereo, switched, insulated',TA,1.25,1,1,1,E,'https://www.taydaelectronics.com',''),
('Speaker 40 mm, 8 ohm, 4 mm thick at most',AM,7,2,1,1,E,'',''),
('Resettable fuse 500 mA',DK,0.45,1,1,1,E,'https://www.digikey.com',''),
('Resettable fuse 100 mA, 30 V',DK,0.45,1,2,2,E,'https://www.digikey.com',''),
('Resistor networks, 9 pin: 1M and 1k',DK,0.6,1,2,2,E,'https://www.digikey.com',''),
('CHIPS',),
('NE555 timer',TA,0.25,1,2,5,P,'https://www.taydaelectronics.com/ne555-ic-555-timer-dip-8.html',''),
('CD4017BE counter',TA,0.5,1,1,1,E,'https://www.taydaelectronics.com',''),
('CD4050BE buffer',TA,0.5,1,2,2,E,'https://www.taydaelectronics.com',''),
('MCP6002-I/P op amp',DK,0.55,1,1,1,E,'https://www.digikey.com',''),
('TL072CP op amp',TA,1.49,1,0,1,P,'https://www.taydaelectronics.com/tl072-low-noise-j-fet-dual-op-amp-ic.html',''),
('TL074CN op amp',TA,1.5,1,0,1,E,'https://www.taydaelectronics.com',''),
('LM339N comparator',TA,0.4,1,0,1,E,'https://www.taydaelectronics.com',''),
('LM393P comparator',TA,0.35,1,0,2,E,'https://www.taydaelectronics.com',''),
('LM386N-1 audio amplifier',TA,0.85,1,0,3,P,'https://www.taydaelectronics.com','Price from a saved Tayda cart.'),
('NE556N dual timer',TA,0.6,1,0,1,E,'https://www.taydaelectronics.com',''),
('CD4093BE gates',TA,0.5,1,0,1,E,'https://www.taydaelectronics.com',''),
('CD4001BE gates',TA,0.5,1,0,1,E,'https://www.taydaelectronics.com',''),
('CD4070BE gates',TA,0.5,1,0,1,E,'https://www.taydaelectronics.com',''),
('CD4013BE flip-flop',TA,0.5,1,0,1,E,'https://www.taydaelectronics.com',''),
('CD4026BE display counter',DK,1.45,1,0,2,P,'https://www.digikey.com/en/products/detail/texas-instruments/CD4026BE/528411',''),
('Chip socket, 8 pin',TA,0.03,1,3,12,P,'https://www.taydaelectronics.com',''),
('Chip socket, 14 pin',TA,0.05,1,0,7,E,'https://www.taydaelectronics.com',''),
('Chip socket, 16 pin',TA,0.06,1,5,7,P,'https://www.taydaelectronics.com',''),
('CARD PARTS',),
('Test loop, Keystone 5005 (100 pack)',DK,19.94,100,0,99,P,'https://www.digikey.com/en/products/detail/keystone-electronics/5005/255329',''),
('Test loop, Keystone 5005 (singles)',DK,0.35,1,8,0,P,'https://www.digikey.com/en/products/detail/keystone-electronics/5005/255329','The full set uses the 100 pack instead.'),
('Arduino Nano compatible',AM,8,1,0,1,E,'','The official board costs more.'),
('7-segment display, 0.56 inch, common cathode',TA,0.7,1,0,2,E,'https://www.taydaelectronics.com',''),
('Relay, 5 V, SRD-05VDC-SL-C',TA,0.9,1,0,1,E,'https://www.taydaelectronics.com',''),
('Transistors: IRLZ44N, 2N7000, 2N5060',DK,3.2,3,0,3,E,'https://www.digikey.com','One of each, priced as a set.'),
('Transistors 2N3904 and 2N3906',TA,0.05,1,0,12,E,'https://www.taydaelectronics.com','Seven 2N3904 and five 2N3906.'),
('Diodes: 1N4148 x3, 1N5819 x2, 1N4733A, 1N34A',TA,2,7,0,7,E,'https://www.taydaelectronics.com','Priced as a set. The 1N34A is the costly one.'),
('Sensors: photoresistor, thermistor, Hall switch, microphone',TA,3,4,0,4,E,'https://www.taydaelectronics.com','Priced as a set.'),
('Infrared LED and phototransistor pair',TA,0.8,2,0,2,E,'https://www.taydaelectronics.com',''),
('Screw terminals, 5.08 mm (seven 2-way, one 3-way)',TA,0.35,1,0,8,E,'https://www.taydaelectronics.com',''),
('ASSORTMENT PACKS',),
('Resistor assortment, 1/4 W',AM,12,1,1,1,E,'','Must include 1 ohm to 1M, plus 1.5k, 20k, 68k and 220k.'),
('Ceramic capacitor assortment',AM,9,1,1,1,E,'','Needs 100pF, 1nF, 10nF, 22nF, 47nF and 35 of 100nF.'),
('Electrolytic capacitor assortment',AM,12,1,1,1,E,'','Needs 20 of 47uF for the full set.'),
('LEDs, 3 mm red (100 pack)',AM,6,100,17,39,E,'',''),
('Pin headers, socket strips and jumper caps',AM,10,1,1,1,E,'',''),
('CASE HARDWARE',),
('M3 screws, M2.5 screws and M3 heat-set inserts',AM,14,1,1,1,E,'','Inserts are 5.7 mm long and 4.6 mm across.'),
('Rubber feet, 12 mm (pack)',AM,5,1,1,1,E,'',''),
('Hookup wire, small assortment',AM,9,1,1,1,E,'',''),
('OPTIONAL',),
('Bluetooth audio receiver module, 5 V',AM,8,1,0,0,E,'','Set a quantity to 1 to include it.'),
]
B=[ # item, supplier, cost first, cost full, basis, note   (numbers or formula)
('CIRCUIT BOARDS',),
('Console board, 4 layers, 5 pieces',JL,45,45,E,'Five is the usual minimum. Worked out from published prices for smaller boards.'),
('Cards, 2 layers, 5 of each design',JL,'=B4*9','=B5*9',E,'About $9 a design, because the cards are wider than 100 mm.'),
('ENIG gold finish for the cards',JL,'=B4*17','=B5*17',P,'$16.60 to $18 a design. Needed so the slot fingers stay clean.'),
('Beveled gold fingers',JL,'=B4*10','=B5*10',E,'Reports disagree: some say free, others $10 to $20 an order.'),
('US import charge on boards, 35%',JL,'=0.35*SUM(D10:D13)','=0.35*SUM(E10:E13)',P,'JLCPCB collects this at checkout. The rate changes often.'),
('Shipping for boards',JL,25,45,E,''),
('3D PRINTING',),
('Printed case, slot guide, knobs and buttons',"3D print service",60,60,E,'About 286 g of PETG. Get a real quote, because service prices vary widely.'),
('Extra card grip bars',"3D print service",0,15,E,'One per extra card.'),
('Shipping for prints',"3D print service",12,12,E,''),
('SHIPPING FOR PARTS',),
('DigiKey',DK,7,7,E,''),('Tayda Electronics',TA,6,8,E,''),('eBay screen',EB,5.79,5.79,P,''),('LCSC, Newark, Jameco and Adafruit',"Several",30,30,E,'Buying their items at DigiKey or Mouser instead could save most of this.'),
]
S=[('Circuit boards','JLCPCB','https://jlcpcb.com','Lowest prices for small runs. Collects the US import charge for you.'),('Circuit boards','PCBWay','https://www.pcbway.com','Similar prices. Good second quote.'),('Circuit boards','OSH Park','https://oshpark.com','Made in the USA and purple is its standard color. Charges by area, so it costs much more for boards this size.'),
('Parts','DigiKey','https://www.digikey.com','Best single source here: connector, power module, switch, knob controls and test loops.'),('Parts','Mouser','https://www.mouser.com','Same kind of stock as DigiKey. Compare totals before you order.'),('Parts','Tayda Electronics','https://www.taydaelectronics.com','Low prices on common chips, sockets and connectors.'),('Parts','LCSC','https://www.lcsc.com','Low prices from China. Import charges may apply.'),('Parts','Jameco','https://www.jameco.com','US hobby supplier.'),('Parts','Newark','https://www.newark.com','Has the 2 mm test sockets.'),
('3D printing','JLC3DP','https://jlc3dp.com','Usually the cheapest, but it did not list PETG in one comparison. Ask about nylon or resin.'),('3D printing','Craftcloud','https://craftcloud3d.com','Compares quotes from many printers at once. Start here.'),('3D printing','Xometry','https://www.xometry.com','Fast and professional. Often the highest price.'),('3D printing','PCBWay','https://www.pcbway.com/rapid-prototyping/','Can ship prints together with your boards.'),('3D printing','Local library or makerspace','','Often about $0.10 to $0.15 a gram. Check that the bed is at least 230 x 160 mm.')]
wb=Workbook(); H=PatternFill('solid',fgColor='E6DDF3'); G=PatternFill('solid',fgColor='F3F3F3'); Y=PatternFill('solid',fgColor='FFF4CC'); b=Font(bold=True); W=Alignment(wrap_text=True,vertical='top'); M='$#,##0.00'
s=wb.active; s.title='Summary'; p=wb.create_sheet('Parts'); q=wb.create_sheet('Boards and printing'); v=wb.create_sheet('Suppliers')
hd=['Part','First build','Full set','Supplier','Price','Pack size','Qty first','Qty full','Price type','Notes','Link']
p.append(hd)
for r in R:
    n=p.max_row+1
    if len(r)==1: p.append([r[0]]); [setattr(c,'fill',G) for c in p[n][:11]]; [setattr(c,'font',b) for c in p[n]]; continue
    a,sup,pr,ps,q1,q2,ba,ln,no=r
    p.append([a,f'=ROUNDUP(G{n}/F{n},0)*E{n}',f'=ROUNDUP(H{n}/F{n},0)*E{n}',sup,pr,ps,q1,q2,ba,no,ln or None])
    for c in 'BCE': p[f'{c}{n}'].number_format=M
last=p.max_row
q['A1']='Boards, 3D printing and shipping'; q['A1'].font=Font(bold=True,size=14)
q['A3']='Change these to update the costs'; q['A3'].font=b
q['A4']='Card designs in the first build'; q['B4']=1; q['A5']='Card designs in the full set'; q['B5']=13
for c in('B4','B5'): q[c].fill=Y
for i,h in enumerate(['Item','Supplier','Price type','First build','Full set','Notes'],1): q.cell(8,i,h)
for r in B:
    n=q.max_row+1
    if len(r)==1: q.append([r[0]]); [setattr(c,'fill',G) for c in q[n][:6]]; [setattr(c,'font',b) for c in q[n]]; continue
    q.append([r[0],r[1],r[4],r[2],r[3],r[5]])
    for c in 'DE': q[f'{c}{n}'].number_format=M
ql=q.max_row
rows={q[f'A{i}'].value:i for i in range(9,ql+1)}; bp=rows['CIRCUIT BOARDS']; dp=rows['3D PRINTING']; sp=rows['SHIPPING FOR PARTS']
assert bp==9
s['A1']='Mini Lab Console: what it costs'; s['A1'].font=Font(bold=True,size=16)
s['A2']='Prices looked up December 24, 2026, in US dollars. Sales tax and tools are not included.'
for i,h in enumerate(['Cost','First build: console + card 01','Full set: console + 13 cards'],1): s.cell(4,i,h)
pt=f"Parts!%s2:%s{last}"; Q="'Boards and printing'!"
for a,f,g in [('Parts',f"=SUM({pt%('B','B')})",f"=SUM({pt%('C','C')})"),('Circuit boards',f"=SUM({Q}D{bp}:D{dp-1})",f"=SUM({Q}E{bp}:E{dp-1})"),('3D printing',f"=SUM({Q}D{dp}:D{sp-1})",f"=SUM({Q}E{dp}:E{sp-1})"),('Shipping for parts',f"=SUM({Q}D{sp}:D{ql})",f"=SUM({Q}E{sp}:E{ql})")]: s.append([a,f,g])
s.append(['Subtotal','=SUM(B5:B8)','=SUM(C5:C8)']); s.append(['Allowance for price changes and mistakes','=B9*B13','=C9*B13']); s.append(['Total','=B9+B10','=C9+C10'])
for r in range(5,12):
    for c in 'BC': s[f'{c}{r}'].number_format=M
for c in s[11][:3]: c.font=Font(bold=True,size=12); c.fill=H
s['A13']='Allowance'; s['B13']=0.15; s['B13'].number_format='0%'; s['B13'].fill=Y
s['A14']='Share of the parts cost that uses published prices'; s['B14']=f'=SUMIFS(Parts!B2:B{last},Parts!I2:I{last},"Published price")/B5'; s['C14']=f'=SUMIFS(Parts!C2:C{last},Parts!I2:I{last},"Published price")/C5'
for c in('B14','C14'): s[c].number_format='0%'
for i,t in enumerate(['How to use this','Yellow cells can be changed, and every total follows.','"Published price" was seen on a seller or price page. "Estimate" is my figure, so check it before you order.','Boards come in fives, so the first build leaves you four spare consoles and four spare copies of card 01.'],16): s[f'A{i}']=t
s['A16'].font=b
v.append(['For','Supplier','Notes','Link']); [v.append([a,n,d,l or None]) for a,n,l,d in S]
def head(ws,r,n): [ (setattr(c,'fill',H),setattr(c,'font',b),setattr(c,'alignment',W)) for c in ws[r][:n]]
head(p,1,11); head(q,8,6); head(s,4,3); head(v,1,4)
for ws,w in ((s,[48,30,30]),(p,[46,12,12,20,10,10,10,10,16,52,60]),(q,[44,20,16,13,13,60]),(v,[14,28,62,44])):
    for i,x in enumerate(w,1): ws.column_dimensions[L(i)].width=x
for r in p.iter_rows(min_row=2): r[0].alignment=W; r[9].alignment=W
for r in q.iter_rows(min_row=9): r[5].alignment=W
for r in v.iter_rows(min_row=2): r[2].alignment=W
p.freeze_panes='B2'; v.freeze_panes='A2'
wb.save('/home/claude/kit/out/Mini-Lab-Console-costs.xlsx')
