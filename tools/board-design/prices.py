import re
DK,TA,JA,AM='DigiKey','Tayda Electronics','Jameco','Amazon or similar'; E,PB='Estimate','Published price'; T='https://www.taydaelectronics.com'; D='https://www.digikey.com'
X={ # part: supplier, price, basis, link
'NE555P':(TA,.25,PB,T+'/ne555-ic-555-timer-dip-8.html'),'NE556N':(TA,.6,E,T),'CD4017BE':(TA,.5,E,T),'CD4011BE':(TA,.5,E,T),'CD4093BE':(TA,.5,E,T),'CD4001BE':(TA,.5,E,T),'CD4070BE':(TA,.5,E,T),'CD4013BE':(TA,.5,E,T),
'CD4026BE':(DK,1.45,PB,D+'/en/products/detail/texas-instruments/CD4026BE/528411'),'TL072CP':(TA,1.49,PB,T+'/tl072-low-noise-j-fet-dual-op-amp-ic.html'),'TL074CN':(TA,1.5,E,T),'LM339N':(TA,.4,E,T),'LM393P':(TA,.35,E,T),'LM386N-1':(TA,.85,PB,T),
'MC1458P':(DK,.56,PB,D+'/en/products/detail/texas-instruments/MC1458P/277049'),'LM741CN':(JA,.99,PB,'https://www.jameco.com'),'SN74LS90N':(JA,2.49,PB,'https://www.jameco.com/z/SN74LS90N-Texas-Instruments-IC-74LS90-Asynchronous-Decade-Counter_48119.html'),'SN74LS47N':(JA,2.5,E,'https://www.jameco.com'),
'IC socket, 8 pin':(TA,.03,PB,T),'IC socket, 14 pin':(TA,.05,E,T),'IC socket, 16 pin':(TA,.06,PB,T),
'2N3904':(TA,.05,E,T),'2N3906':(TA,.05,E,T),'PN2222A':(TA,.06,E,T),'PN2907A':(TA,.06,E,T),'2N7000':(TA,.2,E,T),'2N5060 SCR':(DK,.7,E,D),'IRLZ44N':(DK,1.6,E,D),
'1N4148':(TA,.03,E,T),'1N5819':(TA,.08,E,T),'1N4733A 5.1V zener':(TA,.06,E,T),'1N34A germanium':(TA,1.4,E,T),
'Electret microphone':(TA,.6,E,T),'Photoresistor, 10k to 20k':(TA,.4,E,T),'Thermistor 10k NTC':(TA,.3,E,T),'A3144 Hall switch':(TA,.7,E,T),'Infrared LED 5mm 940nm':(TA,.2,E,T),'Phototransistor 5mm, 940nm':(TA,.6,E,T),'LED red 3mm':(TA,.04,E,T),
'7-segment, 0.56 in, COMMON ANODE':(TA,.7,E,T),'7-segment, 0.56 in, common cathode':(TA,.7,E,T),'5 V relay, SRD-05VDC-SL-C':(TA,.9,E,T),'Arduino Nano (in sockets)':(AM,8,E,''),
'Screw terminal, 2 way, 5.08 mm':(TA,.35,E,T),'Screw terminal, 3 way, 5.08 mm':(TA,.45,E,T),'Female socket strip, double row 2x24, 2.54 mm':(DK,1.5,E,D),
'Pin header 1x2 + jumper cap':(TA,.06,E,T),'Pin header 1x3 + jumper cap':(TA,.07,E,T),'Pin header 1x4':(TA,.05,E,T),'Female socket strip 1x15, for the Arduino':(TA,.3,E,T)}
def price(n):
    if n in X: return X[n]
    if 'trimmer' in n: return (DK,1.6,E,D)
    if n.startswith('Resistor'): return (TA,.02,E,T)
    if n.startswith('Ceramic'): return (TA,.25 if '2.2uF' in n or ' 1uF' in n else .05,E,T)
    if n.startswith('Electrolytic'): return (TA,.15 if '220uF' in n or '100uF' in n else .07,E,T)
    raise KeyError(n)
