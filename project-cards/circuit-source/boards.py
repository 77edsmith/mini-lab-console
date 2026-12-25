# Mini Lab Console circuits. Each part: (ref, value, footprint key, {pin: net})
SLOT_A={1:'GND',2:'GND',3:'+5V',4:'+5V',5:'+9V',6:'+9V',7:'-9V',9:'GND',10:'PA1',11:'PAW',12:'PA3',13:'PB1',14:'PBW',15:'PB3',16:'PC1',17:'PCW',18:'PC3',19:'PD1',20:'PDW',21:'PD3',22:'BTN1',23:'BTN2',24:'BTN3',25:'BTN4'}
SLOT_B={1:'GND',2:'GND',3:'+5V',4:'+5V',5:'+9V',6:'+9V',7:'-9V',9:'GND',10:'S1',11:'S2',12:'S3',13:'S4',14:'S5',15:'S6',16:'S7',17:'S8',18:'GND',19:'SPK+',20:'SPK-',21:'JACK1',22:'JACK2',23:'JACK3',24:'JACK4',25:'GND'}
class Card:
    def __init__(s,num,key,title,rails=('V',),alias=None):
        s.num,s.key,s.title=num,key,title; s.parts=[]; s.alias=alias or {}; s.n={}; s.steps=[]; s.notes=[]; s.sig={}
        m={'V':('+9V','I1'),'V5':('+5V','I2'),'N9':('-9V','I3')}
        for r in rails:
            raw,j=m[r]; s.add('J'+j,raw+' current link','J2',{1:raw,2:r})
            pos,neg=(r,'GND') if r!='N9' else ('GND',r)
            s.cp('47uF 25V',pos,neg)
        s.rails=rails
    def add(s,ref,val,fp,pins): s.parts.append((ref,val,fp,{str(k):v for k,v in pins.items()}))
    def nx(s,p): s.n[p]=s.n.get(p,0)+1; return p+str(s.n[p])
    def r(s,v,a,b): s.add(s.nx('R'),v,'R',{1:a,2:b})
    def c(s,v,a,b): s.add(s.nx('C'),v,'C',{1:a,2:b})
    def cp(s,v,p,n): s.add(s.nx('C'),v,'CP8' if v.startswith(('220','100uF')) else 'CP',{1:p,2:n})
    def d(s,v,a,k,fp='D'): s.add(s.nx('D'),v,fp,{1:k,2:a})
    def led(s,a,k,v='LED red 3mm'): s.add(s.nx('D'),v,'LED',{1:k,2:a})
    def ledr(s,a,k,r='1k'):
        m='LK%d'%(s.n.get('D',0)+1); s.led(a,m); s.r(r,m,k)
    def ic(s,v,pins,dec='V'):
        n=max(pins); ref=s.nx('U'); s.add(ref,v,'DIP%d'%{8:8,14:14,16:16}[n],pins)
        if dec: s.c('100nF',dec,'GND')
    def q(s,v,a,b,c): s.add(s.nx('Q'),v,'TO92',{1:a,2:b,3:c})
    def jp(s,v,*nets): s.add(s.nx('JP'),v,'J%d'%len(nets),{i+1:n for i,n in enumerate(nets)})
    def term(s,v,*nets): s.add(s.nx('J'),v,'T%d'%len(nets),{i+1:n for i,n in enumerate(nets)})
    def sigs(s,**k): s.sig=k
B=[]
def pot(c,l,hi,w,lo): c.alias.update({f'P{l}1':hi,f'P{l}W':w,f'P{l}3':lo})

# 1 -------------------------------------------------------------- 555
c=Card(1,'555-timers','555 TIMERS'); B.append(c)
pot(c,'A','PA1','T1','T1'); pot(c,'B','PB1','S4','S4'); c.alias['S2']='T1'
c.ic('NE555P',{1:'GND',2:'T1',3:'S1',4:'RST1',5:'CV1',6:'T1',7:'DIS1',8:'V'})
c.r('1k','V','DIS1'); c.r('1k','DIS1','PA1'); c.cp('10uF 25V','CSLOW','GND'); c.c('100nF','CFAST','GND')
c.jp('SPEED: 1-2 slow, 2-3 fast','CSLOW','T1','CFAST'); c.c('10nF','CV1','GND')
c.jp('RUN: 1-2 always, 2-3 timed','V','RST1','S3'); c.jp('VCO: jack 1 bends pitch','JACK1','VC'); c.r('4.7k','VC','CV1')
c.ic('NE555P',{1:'GND',2:'BTN1',3:'S3',4:'V',5:'CV2',6:'S4',7:'S4',8:'V'}); c.c('10nF','CV2','GND')
c.r('10k','V','BTN1'); c.r('1k','V','PB1'); c.cp('47uF 25V','S4','GND'); c.ledr('S3','GND')
c.cp('10uF 25V','S1','SPA'); c.r('220','SPA','SPB'); c.jp('SPEAKER on','SPB','SPK+'); c.r('0','SPK-','GND')
Q=[3,2,4,7,10,1,5,6]
c.ic('CD4017BE',{8:'GND',13:'GND',14:'S1',16:'V',9:'RS',15:'RS',11:None,12:None,**{p:('S5' if i==0 else 'S6' if i==1 else 'Q%d'%i) for i,p in enumerate(Q)}})
for i in range(8): c.led('S5' if i==0 else 'S6' if i==1 else 'Q%d'%i,'LC')
c.r('1k','LC','GND')
c.sigs(S1='Oscillator output',S2='Capacitor ramp',S3='One-shot output',S4='One-shot capacitor',S5='Chaser step 1',S6='Chaser step 2')
c.steps=['SPEED on 1-2 and RUN on 1-2: LEDs chase. Knob A sets the speed.','SPEED on 2-3 with SPEAKER on: a tone. Knob A sets the pitch.','RUN on 2-3: press button 1 for a timed run. Knob B sets the time, up to about 5 seconds.','VCO on: a voltage of 0 to 5 V at jack 1 bends the pitch.']

# 2 -------------------------------------------------------------- op amps
c=Card(2,'op-amps','OP AMPS + COMPARATORS',('V','N9')); B.append(c)
pot(c,'A','PA1','S2','S2'); pot(c,'B','PB1','S3','S3'); pot(c,'C','V','S4','GND'); pot(c,'D','V','PDW','N9')
c.jp('INPUT: 1-2 jack 1, 2-3 knob D','JACK1','S1','PDW'); c.r('100k','S1','GND')
c.ic('TL072CP',{1:'S2',2:'N1',3:'GND',4:'N9',5:'S1',6:'N2',7:'S3',8:'V'}); c.c('100nF','N9','GND')
c.r('10k','S1','N1'); c.r('1k','N1','PA1'); c.r('10k','N2','GND'); c.r('1k','N2','PB1')
c.ic('LM339N',{1:'O2',2:'O1',3:'V',4:'S4',5:'T1',6:'S4',7:'T2',8:'S4',9:'T3',10:'S4',11:'T4',12:'GND',13:'O4',14:'O3'})
c.r('22k','V','T4'); c.r('10k','T4','T3'); c.r('10k','T3','T2'); c.r('10k','T2','T1'); c.r('10k','T1','GND')
for i in range(1,5): m=f'LA{i}'; c.r('1k','V',m); c.led(m,f'O{i}')
c.alias['S5']='O1'
c.sigs(S1='Input',S2='Inverting amp output',S3='Non-inverting amp output',S4='Bargraph input',S5='Comparator 1 output')
c.steps=['INPUT on 2-3: knob D sends a voltage from -9 to +9 V. S2 moves the opposite way to S1, and S3 moves the same way. Stay within about 5 V either way of zero, because the amplifiers flatten out beyond that.','Knob A sets the inverting gain from 0.1 to about 10. Knob B sets the other gain from 1.1 to about 11.','INPUT on 1-2: feed audio into jack 1 and compare S1 with S2.','Turn knob C: the four LEDs light one after another as a voltage bargraph.']

# 3 -------------------------------------------------------------- filters
c=Card(3,'filters-waveforms','FILTERS + WAVEFORMS',('V','N9')); B.append(c)
pot(c,'A','PA1','IN2','IN2')
c.ic('TL074CN',{1:'S1',2:'GND',3:'PX',4:'V',5:'GND',6:'IN2',7:'S2',8:'S3',9:'S3',10:'LP2',11:'N9',12:'HP2',13:'S4',14:'S4'}); c.c('100nF','N9','GND')
c.r('10k','S2','PX'); c.r('22k','S1','PX'); c.r('1k','S1','PA1')
c.c('100nF','CI1','S2'); c.c('10nF','CI2','S2'); c.jp('RANGE: 1-2 low, 2-3 high','CI1','IN2','CI2')
c.jp('FILTER IN square','S1','S5'); c.jp('FILTER IN triangle','S2','S5'); c.jp('FILTER IN jack 1','JACK1','S5'); c.jp('FILTER IN Bluetooth','JACK4','S5'); c.r('100k','S5','GND')
c.r('10k','S5','LP1'); c.r('10k','LP1','LP2'); c.c('22nF','LP1','S3'); c.c('10nF','LP2','GND')
c.c('22nF','S5','HP1'); c.c('22nF','HP1','HP2'); c.r('10k','HP1','S4'); c.r('22k','HP2','GND')
c.sigs(S1='Square wave',S2='Triangle wave',S3='Low-pass output, about 1.1 kHz',S4='High-pass output, about 470 Hz',S5='Filter input')
c.steps=['Look at S1 and S2: a square and a triangle wave. Knob A sets the frequency.','RANGE on 1-2 gives about 55 Hz to 5 kHz. RANGE on 2-3 gives about ten times that.','Fit only ONE of the four FILTER IN jumpers.','With the square wave selected, S3 rounds off the edges and S4 keeps only the edges.']

# 4 -------------------------------------------------------------- audio
c=Card(4,'audio','AUDIO',('V','V5')); B.append(c)
pot(c,'A','PA1','TF','TF'); pot(c,'C','VCUT','VOL','GND')
c.add('MK1','Electret microphone','T2MIC',{1:'MIC',2:'GND'}); c.r('10k','V','MIC'); c.cp('1uF 50V','MIC','MB')
c.r('1M','S1','MB'); c.r('4.7k','V','S1'); c.q('2N3904','GND','MB','S1'); c.cp('1uF 50V','S1','MOUT')
c.ic('NE556N',{1:'DS',2:'TS',3:'CVS',4:'V',5:'S4',6:'TS',7:'GND',8:'TF',9:'FO',10:'V',11:'CVF',12:'TF',13:'DF',14:'V'})
c.r('10k','V','DS'); c.r('68k','DS','TS'); c.cp('10uF 25V','TS','GND'); c.c('10nF','CVS','GND'); c.r('10k','S4','CVF')
c.r('10k','V','DF'); c.r('10k','DF','PA1'); c.c('10nF','TF','GND'); c.r('100k','FO','SIR'); c.r('4.7k','SIR','GND')
c.jp('SOURCE microphone','MOUT','S2'); c.jp('SOURCE siren','SIR','S2'); c.jp('SOURCE jack 1','JACK1','S2'); c.jp('SOURCE Bluetooth','JACK4','S2')
c.cp('1uF 50V','S2','VCUT'); c.r('100k','S2','GND')
c.ic('LM386N-1',{1:'G1',2:'GND',3:'VOL',4:'GND',5:'S3',6:'V5',7:'BYP',8:'G8'},'V5')
c.cp('10uF 25V','G1','GJ'); c.jp('HIGH GAIN','GJ','G8'); c.cp('10uF 25V','BYP','GND')
c.r('10','S3','ZB'); c.c('47nF','ZB','GND'); c.cp('220uF 16V','S3','SPK+'); c.r('0','SPK-','GND')
c.sigs(S1='Microphone amplifier output',S2='Selected source',S3='Speaker amplifier output',S4='Siren sweep')
c.steps=['Turn knob C (volume) fully left before you switch on.','Fit only ONE SOURCE jumper.','Siren: knob A sets the pitch, and S4 shows the slow sweep.','Microphone: keep it away from the speaker or it will howl. HIGH GAIN raises the gain from 20 to 200.']

# 5 -------------------------------------------------------------- transistors
c=Card(5,'transistors-diodes','TRANSISTORS + DIODES'); B.append(c)
c.q('2N3906','V','B1','S1'); c.r('10k','B1','BTN1'); c.r('100k','V','B1'); c.ledr('S1','GND')
c.q('2N3904','GND','B2','S2'); c.q('2N3904','GND','B3','S3')
c.r('1k','V','L2'); c.led('L2','S2'); c.r('1k','V','L3'); c.led('L3','S3')
c.r('47k','V','B2'); c.r('47k','V','B3'); c.cp('10uF 25V','S2','B3'); c.cp('10uF 25V','S3','B2')
c.q('2N7000','GND','S4','DR'); c.r('1M','V','S4'); c.cp('10uF 25V','S4','GND'); c.r('100','S4','BTN2'); c.r('1k','V','L4'); c.led('L4','DR')
c.q('2N5060 SCR','GND','G','S5'); c.r('1k','V','L5'); c.led('L5','S5'); c.r('1k','G','GND')
c.q('2N3906','V','B6','C6'); c.r('10k','B6','BTN3'); c.r('100k','V','B6'); c.r('4.7k','C6','G'); c.alias['BTN4']='S5'
c.r('1k','V','S6'); c.d('1N4733A 5.1V zener','GND','S6','D41')
c.sigs(S1='Transistor switch output',S2='Flasher side 1',S3='Flasher side 2',S4='MOSFET gate',S5='SCR anode',S6='Zener reference, about 5 V')
c.steps=['Button 1: a PNP transistor switches its LED on.','Two LEDs flash in turn with no chip at all. Compare S2 and S3.','Button 2: the MOSFET LED goes out, then comes back by itself after about 2 seconds as S4 charges.','Button 3 latches the SCR LED on. Button 4 turns it off.','S6 stays near 5 V while the 9 V rail moves.']

# 6 -------------------------------------------------------------- gates
c=Card(6,'logic-gates','LOGIC GATES'); B.append(c)
pot(c,'A','PA1','RC','RC')
for i in range(1,5): c.r('10k','V',f'BTN{i}')
c.ic('CD4093BE',{1:'BTN1',2:'BTN2',3:'S1',4:'S4',5:'BTN3',6:'QN',7:'GND',8:'BTN4',9:'S4',10:'QN',11:'S5',12:'S4',13:'RC',14:'V'})
c.ic('CD4001BE',{1:'BTN1',2:'BTN2',3:'S2',4:'S6',5:'S2',6:'S2',7:'GND',8:'GND',9:'GND',10:None,11:None,12:'GND',13:'GND',14:'V'})
c.ic('CD4070BE',{1:'BTN1',2:'BTN2',3:'S3',4:None,5:'GND',6:'GND',7:'GND',8:'GND',9:'GND',10:None,11:None,12:'GND',13:'GND',14:'V'})
c.r('1k','S5','PA1'); c.c('100nF','RC','GND'); c.r('10k','S5','QB'); c.q('2N3906','V','QB','QC'); c.r('220','QC','SPK+'); c.r('0','SPK-','GND')
for s in ('S1','S2','S3','S4','S6'): c.ledr(s,'GND','2.2k')
c.sigs(S1='NAND of buttons 1 and 2',S2='NOR of buttons 1 and 2',S3='XOR of buttons 1 and 2',S4='Latch output',S5='Gated oscillator',S6='OR of buttons 1 and 2')
c.steps=['A button that is NOT pressed is a logic 1. Pressed is a logic 0.','Try all four combinations of buttons 1 and 2 and write a truth table from the LEDs.','Button 3 sets the latch and button 4 resets it.','The tone sounds only while the latch is set. Knob A sets the pitch.']

# 7 -------------------------------------------------------------- counters
c=Card(7,'counters-displays','COUNTERS + DISPLAYS',('V5',)); B.append(c)
pot(c,'A','PA1','T','T')
c.ic('NE555P',{1:'GND',2:'T',3:'S1',4:'V5',5:'CV',6:'T',7:'DIS',8:'V5'},'V5'); c.r('1k','V5','DIS'); c.r('1k','DIS','PA1'); c.cp('10uF 25V','T','GND'); c.c('10nF','CV','GND')
c.jp('COUNT: 1-2 clock, 2-3 button 1','S1','CNT','BTN1'); c.r('10k','V5','BTN1'); c.cp('1uF 50V','BTN1','GND'); c.alias['S5']='CNT'
c.q('2N3906','V5','BR','RES'); c.r('10k','BR','BTN2'); c.r('100k','V5','BR'); c.r('10k','RES','GND')
for k,clk,co in ((0,'CNT','S2'),(1,'S2',None)):
    seg={10:'a',12:'b',13:'c',9:'d',11:'e',6:'f',7:'g'}
    c.ic('CD4026BE',{1:clk,2:'GND',3:'V5',4:None,5:co,8:'GND',14:None,15:'RES',16:'V5',**{p:f'U{k}{s}' for p,s in seg.items()}},'V5')
    c.add('DS%d'%(k+1),'7-segment, 0.56 in, common cathode','SEG7',{1:f'D{k}e',2:f'D{k}d',3:'GND',4:f'D{k}c',5:None,6:f'D{k}b',7:f'D{k}a',8:'GND',9:f'D{k}f',10:f'D{k}g'})
    for s in 'abcdefg': c.r('470',f'U{k}{s}',f'D{k}{s}')
c.ic('CD4013BE',{1:'S3',2:'N1',3:'CNT',4:'GND',5:'N1',6:'GND',7:'GND',8:'GND',9:'N2',10:'GND',11:'N1',12:'N2',13:'S4',14:'V5'},'V5')
c.ledr('S3','GND','2.2k'); c.ledr('S4','GND','2.2k')
c.sigs(S1='Clock',S2='Carry to the tens digit',S3='Clock divided by 2',S4='Clock divided by 4',S5='Counted pulses')
c.steps=['COUNT on 1-2: the display counts from 00 to 99. Knob A sets the speed.','COUNT on 2-3: each press of button 1 adds one.','Button 2 resets the display to 00.','Compare S1, S3 and S4 to see divide by 2 and divide by 4.']

# 8 -------------------------------------------------------------- light
c=Card(8,'light-infrared','LIGHT + INFRARED',('V','V5')); B.append(c)
pot(c,'A','V','PAW','GND'); pot(c,'B','V','PBW','GND'); pot(c,'C','VCUT','VOL','GND')
c.add('LDR1','Photoresistor, 10k to 20k','LDR',{1:'V',2:'S1'}); c.r('10k','S1','GND')
c.ic('LM393P',{1:'S2',2:'PAW',3:'S1',4:'GND',5:'S3',6:'PBW',7:'S4',8:'V'})
c.r('10k','V','S2'); c.r('10k','V','S4'); c.r('1k','V','LA'); c.led('LA','S2'); c.r('1k','V','LB'); c.led('LB','S4')
c.add('D3','Infrared LED 5mm 940nm','LED5',{1:'TC',2:'IRA'}); c.n['D']=3; c.jp('SENDER on','V','IRA'); c.q('2N3904','TE','TB','TC'); c.r('100','TE','GND'); c.r('47k','V','TB'); c.r('10k','TB','GND'); c.cp('1uF 50V','TB','JACK1')
c.add('Q9','Phototransistor 5mm, 940nm','LED5',{1:'S3',2:'V'}); c.r('10k','S3','GND')
c.cp('1uF 50V','S3','VCUT')
c.ic('LM386N-1',{1:None,2:'GND',3:'VOL',4:'GND',5:'S5',6:'V5',7:None,8:None},'V5'); c.r('10','S5','ZB'); c.c('47nF','ZB','GND'); c.cp('220uF 16V','S5','SPK+'); c.r('0','SPK-','GND')
c.sigs(S1='Light level',S2='Dark detector output',S3='Infrared receiver',S4='Beam detector output',S5='Speaker amplifier output')
c.steps=['Cover the photoresistor: the first LED lights. Knob A sets how dark it must be.','SENDER on, with the infrared LED facing the phototransistor: block the beam and the second LED lights. Set knob B.','Feed music into jack 1: it travels over the infrared beam to the speaker. Knob C is the volume.']
c.notes=['Phototransistor: the longer lead is normally the emitter, but check its datasheet. The emitter goes to pad 1 (square).']

# 9 -------------------------------------------------------------- sensors
c=Card(9,'sensors','SENSORS'); B.append(c)
pot(c,'A','V','PAW','GND'); pot(c,'B','V','PBW','GND')
c.add('TH1','Thermistor 10k NTC','C',{1:'S1',2:'GND'}); c.r('10k','V','S1')
c.r('10k','V','JACK1'); c.alias['S5']='JACK1'
c.ic('LM393P',{1:'S2',2:'PAW',3:'S1',4:'GND',5:'JACK1',6:'PBW',7:'S6',8:'V'}); c.r('10k','V','S2'); c.r('10k','V','S6')
c.r('1k','V','LA'); c.led('LA','S2'); c.r('1k','V','LB'); c.led('LB','S6')
c.add('U2','A3144 Hall switch','TO92',{1:'V',2:'GND',3:'S3'}); c.n['U']=2; c.r('10k','V','S3'); c.r('1k','V','LC'); c.led('LC','S3')
c.term('TOUCH or WATER probe','TP1','TP2'); c.r('10k','V','TP1'); c.r('10k','TP2','QB1'); c.r('1M','QB1','GND')
c.q('2N3904','QE','QB1','S4'); c.q('2N3904','GND','QE','S4'); c.r('1k','V','LD'); c.led('LD','S4')
c.sigs(S1='Temperature voltage, falls as it warms',S2='Hot detector output',S3='Magnet detector output',S4='Touch or water output',S5='Sensor at jack 1',S6='Jack 1 detector output')
c.steps=['Warm the thermistor with your fingers: S1 falls. Set knob A until the first LED just goes out, then warm it to light the LED.','Bring a magnet to the Hall switch. If nothing happens, turn the magnet over.','Bridge the probe terminals with a finger or a damp cloth: the touch LED lights.','Plug any resistive sensor into jack 1 and set its trip point with knob B.']

# 10 ------------------------------------------------------------- solar/motor
c=Card(10,'solar-motors','SOLAR + MOTORS',('V5',)); B.append(c)
pot(c,'A','PA1','S1','PA3')
c.ic('NE555P',{1:'GND',2:'T',3:'S1',4:'V5',5:'CV',6:'T',7:None,8:'V5'},'V5'); c.c('10nF','T','GND'); c.c('10nF','CV','GND')
c.d('1N4148','PA1','T'); c.d('1N4148','T','PA3'); c.r('100','S1','G'); c.r('10k','G','GND')
c.add('Q1','IRLZ44N','TO220',{1:'G',2:'S2',3:'GND'}); c.n['Q']=1
c.term('MOTOR, 5 V small hobby type','V5','S2'); c.d('1N5819','S2','V5','D41'); c.cp('100uF 16V','V5','GND')
c.q('2N3906','V5','RB','S3'); c.r('1k','RB','BTN1'); c.r('10k','V5','RB'); c.d('1N4148','GND','S3')
c.add('K1','5 V relay, SRD-05VDC-SL-C','RELAY',{1:'KC',2:'S3',3:'KNO',4:'KNC',5:'GND'}); c.term('RELAY: COM, NO, NC','KC','KNO','KNC')
c.term('SOLAR panel + -','S4','GND'); c.d('1N5819','S4','S5','D41'); c.term('BATTERY + -','S5','S6'); c.r('1','S6','GND')
c.sigs(S1='Motor speed pulses',S2='Motor drive',S3='Relay coil',S4='Solar panel voltage',S5='Battery voltage',S6='Charge current, 1 mV per mA')
c.steps=['Connect a small 5 V hobby motor. Knob A sets its speed. Watch the pulse width change on S1.','Button 1 pulls in the relay.','Connect a small solar panel and a holder with two NiMH AA cells to see them charge on S4, S5 and S6.']
c.notes=['Relay terminals: 12 V DC or less only. NEVER connect wall power to this card.','Battery terminals: NiMH cells only. NEVER connect a lithium battery, because this card has no charge control for one.','Use a solar panel rated 6 V and 100 mA or less, and take the cells off when they are full.','Use a motor that draws 300 mA or less, even when stalled.']

# 11 ------------------------------------------------------------- radio
c=Card(11,'radio','AM RADIO + MORSE',('V5',)); B.append(c)
pot(c,'A','PA1','KT','KT'); pot(c,'C','VCUT','VOL','GND')
c.term('ANTENNA, EARTH','ANT','GND'); c.c('100pF','ANT','S1'); c.term('COIL','S1','GND'); c.term('TUNING capacitor','S1','GND')
c.d('1N34A germanium','S1','S2'); c.c('1nF','S2','GND'); c.r('47k','S2','GND'); c.cp('1uF 50V','AB','S2')
c.r('1M','S3','AB'); c.r('4.7k','V5','S3'); c.q('2N3904','GND','AB','S3'); c.cp('1uF 50V','S3','RAD')
c.ic('NE555P',{1:'BTN1',2:'KT',3:'S4',4:'V5',5:'KCV',6:'KT',7:'KD',8:'V5'},'V5'); c.r('10k','V5','KD'); c.r('10k','KD','PA1'); c.c('10nF','KT','BTN1'); c.c('10nF','KCV','BTN1')
c.r('47k','S4','MOR'); c.r('4.7k','MOR','GND'); c.jp('MORSE KEY at jack 1','BTN1','JACK1')
c.jp('LISTEN: 1-2 radio, 2-3 morse','RAD','SEL','MOR'); c.cp('1uF 50V','SEL','VCUT')
c.ic('LM386N-1',{1:'G1',2:'GND',3:'VOL',4:'GND',5:'S5',6:'V5',7:'BYP',8:'G8'},'V5'); c.cp('10uF 25V','G1','G8'); c.cp('10uF 25V','BYP','GND')
c.r('10','S5','ZB'); c.c('47nF','ZB','GND'); c.cp('220uF 16V','S5','SPK+'); c.r('0','SPK-','GND')
c.sigs(S1='Tuned circuit',S2='Detected audio',S3='Audio amplifier output',S4='Morse tone',S5='Speaker amplifier output')
c.steps=['Connect a ferrite rod AM coil (about 330 uH) and a 365 pF tuning capacitor.','Use 5 to 10 m of insulated wire as an antenna. LISTEN on 1-2, then tune slowly.','LISTEN on 2-3: press button 1 to send Morse tones. Knob A sets the pitch.']
c.notes=['Never put the antenna near power lines, and disconnect it when a storm is near.','This card only receives. It has no transmitter, because transmitting has legal limits that depend on the exact circuit and antenna.']

# 12 ------------------------------------------------------------- arduino
c=Card(12,'arduino','ARDUINO',('V5',)); B.append(c)
for l in 'ABCD': pot(c,l,'V5',f'P{l}W','GND')
nano={4:'GND',29:'GND',27:'V5',5:'BTN1',7:'BTN2',10:'BTN3',11:'BTN4',6:'D3',8:'D5',9:'D6',12:'D9',13:'D10',14:'D11',15:'D12',16:'D13',19:'PAW',20:'PBW',21:'PCW',22:'PDW',23:'SDA',24:'SCL',25:'A6',26:'A7'}
c.add('A1','Arduino Nano (in sockets)','NANO',{i:nano.get(i) for i in range(1,31)})
for i,n in enumerate(['D3','D5','D6','D9','D10','D11','D12','D13']): c.r('470',n,f'S{i+1}')
c.r('1k','JACK1','A6'); c.r('1k','JACK2','A7'); c.c('100nF','V5','GND')
c.cp('10uF 25V','D3','SPA'); c.r('220','SPA','SPB'); c.jp('SPEAKER on D3','SPB','SPK+'); c.r('0','SPK-','GND')
c.jp('I2C: GND, 5V, SDA, SCL','GND','V5','SDA','SCL')
c.sigs(S1='D3',S2='D5',S3='D6',S4='D9',S5='D10',S6='D11',S7='D12',S8='D13')
c.steps=['Knobs A to D read as A0 to A3. Buttons 1 to 4 are D2, D4, D7 and D8: use INPUT_PULLUP, and pressed reads LOW.','Outputs D3, D5, D6 and D9 to D13 show up on the eight signal LEDs and sockets.','Jacks 1 and 2 read as A6 and A7. Keep them between 0 and 5 V.']
c.notes=['Before you plug a USB cable into the Arduino, take the card out of the console or remove current link I2. Two 5 V supplies must never be joined.']

# 13 ------------------------------------------------------------- blank
c=Card(13,'prototype','BUILD YOUR OWN',('V','V5','N9')); B.append(c); c.proto=True
for side,m in (('A',SLOT_A),('B',SLOT_B)):
    ks=[k for k in range(1,26) if k!=8]
    c.add('J'+side,'Slot row '+side,'H24',{i+1:m[k] for i,k in enumerate(ks)})
c.sigs(**{f'S{i}':f'Signal {i}, yours to use' for i in range(1,9)})
c.steps=['Every slot connection comes out to a labelled hole. Wire your own circuit on the 0.1 inch grid.']

# ================================================================ console board
# fixed positions are the console model's own, in mm, x right, y toward the back
M=Card(0,'console','RSFM 555 LAB',()); M.fix={}
def fx(ref,x,y,rot=0,side='F'): M.fix[ref]=(x,y,rot,side)
m=M
m.add('J1','Card slot, EDAC 395-050-520-202','EDGE',{**{f'A{k}':v for k,v in SLOT_A.items()},**{f'B{k}':v for k,v in SLOT_B.items()}}); fx('J1',-30,38)
pico={3:'GND',8:'GND',13:'GND',18:'GND',23:'GND',28:'GND',33:'GND',38:'GND',36:'3V3',40:'VBUS',1:'ODC',2:'ORES',4:'OSCK',5:'OMOSI',6:'SDA',7:'SCL',9:'MA0',10:'MA1',11:'MA2',12:'MB0',14:'MB1',15:'MB2',
 16:'HD0P',17:'HD0N',19:'HCKP',20:'HCKN',21:'HD2P',22:'HD2N',24:'HD1P',25:'HD1N',26:'PB1K',27:'PB2K',29:'PB3K',34:'PB4K',31:'ADC0',32:'ADC1'}
m.add('A1','Raspberry Pi Pico 2 W','PICO',{**{i:pico.get(i) for i in range(1,41)},'TP2':'UDM','TP3':'UDP'}); fx('A1',60,45)
m.add('J9','USB-C socket, GCT USB4085-GF-A, through-hole','USBC',{'A1':'GND','A12':'GND','B1':'GND','B12':'GND','S1':'GND','A4':'VBUS','A9':'VBUS','B4':'VBUS','B9':'VBUS','A5':'CC1','B5':'CC2','A6':'UDP','B6':'UDP','A7':'UDM','B7':'UDM'}); fx('J9',34.975,64.4,180)
m.r('5.1k','CC1','GND'); m.r('5.1k','CC2','GND')
m.add('J10','HDMI socket, Amphenol 10029449-001RLF','HDMI',{'1':'HE2P','2':'GND','3':'HE2N','4':'HE1P','5':'GND','6':'HE1N','7':'HE0P','8':'GND','9':'HE0N','10':'HEKP','11':'GND','12':'HEKN','17':'GND','18':'H5V','SH':'GND'}); fx('J10',81.2,67.8,180)
for q in ('D0P','D0N','CKP','CKN','D2P','D2N','D1P','D1N'): m.r('220',f'H{q}','HE'+q[1:])
m.add('F4','Resettable fuse 100mA 30V','PTC',{1:'+5V',2:'H5V'})
m.add('F1','Resettable fuse 500mA 16V','PTC',{1:'VBUS',2:'V5F'}); m.add('SW5','Power switch, latching push-push, C&K PVA2 EE H1','PWR',{1:'GND',2:'PG1',3:None,4:None,5:None,6:None}); fx('SW5',85,2)
m.add('Q1','IPP80P03P4L-04 P-channel MOSFET, TO-220, laid flat','TO220H',{1:'PG',2:'+5V',3:'V5F'}); m.r('10k','PG1','PG'); m.r('100k','PG','V5F'); m.c('100nF','PG','V5F')
m.add('PS1','XP Power IA0509S, 5V to +9V and -9V','SIP7',{1:'+5V',2:'GND',4:'N9R',5:'GND',6:'P9R'})
m.add('F2','Resettable fuse 100mA 30V','PTC',{1:'P9R',2:'P9F'}); m.add('F3','Resettable fuse 100mA 30V','PTC',{1:'N9R',2:'-9V'})
m.r('1.5k','P9R','GND'); m.r('1.5k','N9R','GND')
m.cp('10uF 25V','+5V','GND'); m.cp('10uF 25V','P9R','GND'); m.cp('10uF 25V','GND','N9R'); m.cp('100uF 16V','+5V','GND')
m.add('M1','INA219 current sensor module','INA',{1:'3V3',2:'GND',3:'SCL',4:'SDA',5:'P9M',6:'P9F'})
m.add('TPI1','Current socket, blue','SOCK',{1:'P9M'}); fx('TPI1',40,-19); m.add('TPI2','Current socket, blue','SOCK',{1:'+9V'}); fx('TPI2',50,-19)
for i,(x,n,v) in enumerate([(-20,'GND','black'),(-10,'GND','black'),(0,'+5V','red +5V'),(10,'+9V','red +9V'),(20,'-9V','red -9V')]):
    m.add(f'TPS{i+1}','2 mm test socket, '+v,'SOCK',{1:n}); fx(f'TPS{i+1}',x,-19)
m.add('RN1','1M x8 bussed network, 9 pin','SIP9',{1:'GND',**{i+1:f'LG{i}' for i in range(1,9)}})
m.add('RN2','1k x8 bussed network, 9 pin','SIP9',{1:'GND',**{i+1:f'LK{i}' for i in range(1,9)}})
gi=[3,5,7,9,11,14]; go=[2,4,6,10,12,15]
u4={1:'+5V',8:'GND',13:None,16:None}; u5=dict(u4)
for i in range(6): u4[gi[i]]=f'LG{i+1}'; u4[go[i]]=f'LD{i+1}'
for i,(a,b) in enumerate([('LG7','LD7'),('LG8','LD8'),('BG1','BO1'),('BG2','BO2'),('BG3','BO3'),('BG4','BO4')]): u5[gi[i]]=a; u5[go[i]]=b
m.ic('CD4050BE',u4,'+5V'); m.ic('CD4050BE',u5,'+5V')
for i in range(1,9):
    x=-30+10*i
    m.r('1k',f'S{i}',f'X{i}'); m.r('100k',f'S{i}',f'LG{i}')
    m.add(f'LED{i}','LED red 3mm','LED',{1:f'LK{i}',2:f'LD{i}'}); fx(f'LED{i}',x,4)
    m.add(f'TP{i}','2 mm test socket, yellow','SOCK',{1:f'X{i}'}); fx(f'TP{i}',x,-8)
for i,(x,y) in enumerate([(64,-32),(85,-32),(64,-54),(85,-54)],1):
    m.add(f'SW{i}','Push button 12x12x7.3mm','SW12',{1:'GND',2:f'BTN{i}'}); fx(f'SW{i}',x,y)
    m.r('1M','+5V',f'BTN{i}'); m.r('100k',f'BTN{i}',f'BG{i}'); m.r('3.3k',f'BO{i}',f'PB{i}K'); m.r('6.8k',f'PB{i}K','GND')
for l,x,v in (('A',-82,'100k linear'),('B',-46,'100k linear'),('C',-10,'10k linear'),('D',26,'10k linear')):
    m.add('RV'+l,'Potentiometer '+v+', Alps RK09K','POT',{1:f'P{l}3',2:f'P{l}W',3:f'P{l}1','MP':'GND'}); fx('RV'+l,x,-42)
for i,y in enumerate((10,22,34,46),1):
    m.add(f'J{i+1}','3.5 mm jack, PJ-320E through-hole','JACK',{'T':f'JACK{i}','S':'GND','R1':None,'R2':None}); fx(f'J{i+1}',105.5,y)
for ch,mx,adc,j in (('A','MA','ADC0','BNC1'),('B','MB','ADC1','BNC2')):
    m.ic('DG408DJ',{1:mx+'0',2:'3V3',3:'-9V',4:'S1',5:'S2',6:'S3',7:'S4',8:'CH'+ch,9:'S8',10:'S7',11:'S6',12:'S5',13:'+9V',14:'GND',15:mx+'2',16:mx+'1'},'+9V'); m.c('100nF','-9V','GND')
    m.r('1k','CH'+ch,'BN'+ch); m.add(j,f'To rear BNC socket {ch}','J2',{1:'BN'+ch,2:'GND'})
    m.r('220k','CH'+ch,'DV'+ch); m.r('68k','3V3','DV'+ch); m.r('68k','DV'+ch,'GND')
m.ic('MCP6002-I/P',{1:'ADC0',2:'ADC0',3:'DVA',4:'GND',5:'DVB',6:'ADC1',7:'ADC1',8:'3V3'},'3V3')
m.add('DS1','2.42 inch OLED, 128x64, SSD1309, SPI, 7 pin','OLED',{1:'GND',2:'3V3',3:'OSCK',4:'OMOSI',5:'ORES',6:'ODC',7:'GND'}); fx('DS1',-68,22)
m.add('J6','Probe header 2x8','H2x8',{**{2*i-1:f'X{i}' for i in range(1,9)},**{2*i:'GND' for i in range(1,9)}}); fx('J6',65,-5)
m.add('LS1','To speaker, 8 ohm','J2',{1:'SPKSW',2:'SPK-'})
m.add('J7','To rear headphone jack: 1 tip+ring, 2 tip switch, 3 sleeve','J3',{1:'SPK+',2:'SPKSW',3:'HPS'}); m.r('100','HPS','GND')
m.add('J8','Bluetooth audio receiver: 1 +5V, 2 GND, 3 left, 4 right','J4',{1:'+5V',2:'GND',3:'BTL',4:'BTR'})
m.cp('1uF 50V','BTL','BLA'); m.r('1k','BLA','JACK4'); m.cp('1uF 50V','BTR','BRA'); m.r('1k','BRA','JACK4'); m.cp('100uF 16V','+5V','GND')
