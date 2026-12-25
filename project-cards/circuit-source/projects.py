# Project cards: one complete build from the books per card. Number = family (first digits) + 01, 02 ...
# To add another project: copy a block, give it the next number in its family, list the parts, then run ./newcards.sh <number>
from boards import *
P=[]
def new(num,key,title,book,rails=('V',)):
    c=Card(num,key,title,rails); c.book=book; c.changes=[]; c.flow=[]; P.append(c); return c
def trim(c,v,a,w,b): c.add(c.nx('RT'),v+' trimmer, Bourns 3386P','TRIM',{1:a,2:w,3:b})
def amp(c,vol,out='SPO',hi=False):   # LM386 on the 5 V rail, speaker coupled through a capacitor
    c.ic('LM386N-1',{1:'G1' if hi else None,2:'GND',3:vol,4:'GND',5:out,6:'V5',7:None,8:'G8' if hi else None},'V5')
    if hi: c.cp('10uF 25V','G1','G8')
    c.r('10',out,'ZB'); c.c('47nF','ZB','GND'); c.cp('220uF 16V',out,'SPK+'); c.r('0','SPK-','GND')

# 101 ---------------------------------------------------------- Atari Punk Console
c=new(101,'atari-punk-console','ATARI PUNK CONSOLE','555 Timer IC Circuits, page 22, Stepped-Tone Generator')
pot(c,'A','V','R1','R1'); pot(c,'B','V','R3','R3'); pot(c,'C','VO','SPR','SPR')
c.r('1k','R1','D1'); c.r('220','D1','S2'); c.c('47nF','S2','GND')
c.r('1k','R3','S3'); c.c('220nF','S3','GND')
c.ic('NE556N',{1:'D1',2:'S2',3:'CVA',4:'V',5:'S1',6:'S2',7:'GND',8:'S1',9:'S4',10:'V',11:'CVB',12:'S3',13:'S3',14:'V'})
c.c('10nF','CVA','GND'); c.c('10nF','CVB','GND')
c.cp('10uF 25V','S4','VO'); c.r('100','SPR','SPK+'); c.r('0','SPK-','GND')
c.sigs(S1='First timer output',S2='First timer ramp',S3='Second timer ramp',S4='Stepped tone')
c.flow=[['Knob A','First timer','S1','Second timer','S4'],['Knob B','S3','Second timer'],['S4','Knob C volume','Speaker']]
c.steps=['Turn knob C to the middle. A tone starts at once.','Knob A sweeps the first timer. Knob B makes the pitch jump in steps.','Watch S1 and S4 together: one S4 pulse lasts for several S1 pulses, and each jump in the count is a step you hear.']
c.changes=['Knobs are 100k where the book uses 500k. Both timing capacitors are larger to make up for it. The lowest stepped notes are about 40 Hz instead of 18 Hz.','Two 1k resistors and one 100 ohm resistor are added so no knob position can short a chip or overload the 9 V supply.','The speaker connects to ground instead of to the plus supply, so the headphone jack can be used. A 10k knob sets the volume where the book uses 5k.','Two 10 nF capacitors steady the chip.']

# 201 ---------------------------------------------------------- percussion synthesizer
c=new(201,'percussion-synth','PERCUSSION SYNTHESIZER','Op Amp IC Circuits, page 39, Percussion Synthesizer',('V','N9','V5'))
pot(c,'A','S2','GND','GND'); pot(c,'B','S3','TB','TB'); pot(c,'C','VIN','VOL','GND')
c.ic('MC1458P',{1:'S1',2:'CR',3:'HY',4:'N9',5:'BI',6:'TA',7:'S3',8:'V'}); c.c('100nF','N9','GND')
c.c('2.2uF','CR','GND'); trim(c,'1M','CR','S1','S1'); c.r('10k','HY','GND'); c.r('15k','S1','HY')
c.jp('STRIKE: 1-2 automatic, 2-3 button 1','S1','STR','BTN1'); c.r('100k','V','BTN1'); c.r('1k','STR','DA'); c.d('1N4148','DA','TA')
c.r('100k','BI','GND'); c.c('10nF','TA','S2'); c.c('10nF','S2','S3'); trim(c,'100k','TA','TB','TB'); c.c('10nF','TB','GND')
c.c('100nF','S3','VC'); c.r('100k','VC','VIN'); amp(c,'VOL','S4')
c.sigs(S1='Strike pulses',S2='Ringing filter',S3='Drum sound',S4='Speaker amplifier output')
c.flow=[['RT1 rate','Strike pulses','S1','STRIKE jumper'],['STRIKE jumper','Ringing filter (knobs A and B)','S3'],['S3','Knob C volume','LM386 amp','S4','Speaker']]
c.steps=['Turn knob C fully left and set knobs A and B and both trimmers to the middle. STRIKE on 1-2.','Turn knob C up a little. Set trimmer RT1 for 2 or 3 clicks a second.','Turn knob A until you hear a steady tone, then back until the tone just stops. Each click now rings like a drum or a bell.','Knob B and trimmer RT2 set the pitch.','STRIKE on 2-3: press button 1 to strike it by hand.']
c.changes=['The console gives plus and minus 9 V where the book uses 6 V, and the speaker chip runs from 5 V.','The ringing filter uses 100k controls and 10 nF capacitors where the book uses 1M and 1 nF. The pitch range is the same.','A 100k resistor before the volume knob keeps the signal inside the speaker chip limit.']

# 301 ---------------------------------------------------------- function generator
c=new(301,'function-generator','FUNCTION GENERATOR','Op Amp IC Circuits, page 48, Function Generator',('V','N9'))
pot(c,'A','RX','S2X','S2X')
c.ic('MC1458P',{1:'S1',2:'S2X',3:'HY',4:'N9',5:'P2',6:'I2',7:'S2',8:'V'}); c.c('100nF','N9','GND')
c.r('47k','S1','RX'); c.c('10nF','S2X','GND'); c.r('100k','S1','HY'); c.r('27k','HY','GND')
c.r('10k','S1','I2'); c.r('100k','I2','S2'); c.c('100nF','I2','S2'); c.r('10k','P2','GND')
c.ic('MC1458P',{1:'S4',2:'I3',3:'P3',4:'N9',5:'GND',6:'I4',7:'S3',8:'V'}); c.c('100nF','N9','GND')
c.r('100k','S2','I3'); c.r('100k','I3','S4'); c.c('1nF','I3','S4'); c.r('10k','P3','GND')
c.r('10k','S4','I4'); c.r('27k','I4','S3')
c.jp('JACK 2 OUT: 1-2 sine, 2-3 triangle','S3','OUT','S2'); c.r('1k','OUT','JACK2')
c.sigs(S1='Square wave',S2='Triangle wave',S3='Sine wave',S4='Rounded triangle')
c.flow=[['Knob A','Square wave stage','S1','Integrator','S2'],['S2','Filter','S4','Amplifier','S3'],['S2 or S3','Jumper','Jack 2']]
c.steps=['Look at S1, S2 and S3: square, triangle and sine.','Knob A sets the frequency, from about 750 Hz to 2 kHz.','The triangle and sine get smaller as the frequency goes up. That is how this circuit works.','The jumper sends the sine or the triangle to jack 2, so you can feed another circuit.']
c.changes=['The book fixes the rate resistor at 100k. Here it is 47k plus knob A, so you can tune it.','Jack 2 and its jumper are added.','The sine is an approximation, made by rounding off a triangle.']

# 401 ---------------------------------------------------------- 3-state tone
c=new(401,'three-state-tone','3-STATE TONE GENERATOR','555 Timer IC Circuits, page 23, 3-State Tone Generator')
pot(c,'A','AX','S2','S2'); pot(c,'C','CX','S3','S3')
c.ic('NE556N',{1:'D1',2:'S2',3:'CVA',4:'V',5:'S1',6:'S2',7:'GND',8:'S3',9:'S4',10:'RST',11:'CVB',12:'S3',13:'D2',14:'V'})
c.r('2.2k','V','D1'); c.r('1k','D1','AX'); c.cp('3.3uF 50V','S2','GND'); c.c('10nF','CVA','GND'); c.c('10nF','CVB','GND')
c.r('4.7k','V','D2'); c.r('1k','D2','CX'); c.c('100nF','S3','GND')
c.jp('MODE: 1-2 bursts, 2-3 two-tone','RST','S1','TT'); c.r('100k','TT','S3'); c.r('100k','V','RST')
c.r('270','S4','SPK+'); c.r('0','SPK-','GND')
c.sigs(S1='Slow timer output',S2='Slow timer ramp',S3='Tone timer ramp',S4='Tone output')
c.flow=[['Knob A','Slow timer','S1','MODE jumper'],['Knob C','Tone timer','S4','Speaker'],['MODE jumper','Tone timer']]
c.steps=['MODE off: a steady tone. Knob C sets the pitch.','MODE on 1-2: the tone comes in bursts. Knob A sets how fast.','MODE on 2-3: the tone switches between two pitches, like an alarm.']
c.changes=['Knob A replaces the fixed 100k resistor and knob C replaces one fixed 5k resistor, because the book says to experiment with the values.','A three-pin jumper replaces the three-way switch. A 100k resistor holds the reset pin high when the jumper is off.','Two 10 nF capacitors steady the chip.']

# 501 ---------------------------------------------------------- adjustable siren
c=new(501,'adjustable-siren','ADJUSTABLE SIREN','Basic Semiconductor Circuits, page 29, Adjustable Siren')
pot(c,'A','RA','S2','S2')
c.r('150','V','VS'); c.cp('220uF 16V','VS','GND')
c.q('2N3906','VS','BP','PSW'); c.r('10k','BP','BTN1'); c.r('100k','VS','BP')
c.r('22k','PSW','S1'); c.cp('22uF 25V','S1','GND'); c.r('39k','S1','S2'); c.r('15k','GND','RA')
c.q('PN2222A','GND','S2','C1Q'); c.r('100','C1Q','B2Q'); c.q('PN2907A','VS','B2Q','S3')
c.c('22nF','S2','CA'); c.c('47nF','S2','CB'); c.c('100nF','S2','CC')
c.jp('TONE high','CA','S3'); c.jp('TONE middle','CB','S3'); c.jp('TONE low','CC','S3')
c.r('10','S3','SPK+'); c.r('0','SPK-','GND')
c.sigs(S1='Slow rise and fall',S2='First transistor base',S3='Siren output')
c.flow=[['Button 1','Capacitor','S1','2 transistors','S3','Speaker'],['Knob A','S2','2 transistors'],['TONE jumper','2 transistors']]
c.notes=['Use the speaker, not headphones. The pulses are loud.']
c.steps=['Fit ONE of the three TONE jumpers.','Hold button 1: the tone rises. Let go: the tone falls.','Knob A and the TONE jumpers set the range.']
c.changes=['Console buttons switch to ground, so one extra transistor turns that into the plus-side switch in the book.','A 150 ohm resistor and a 220 uF capacitor feed the card, so its strong pulses do not overload the 9 V supply. A 10 ohm resistor protects the speaker and a 100 ohm resistor sits between the transistors.','Knob A is 100k where the book uses 50k.']

# 601 ---------------------------------------------------------- random number
c=new(601,'random-number','RANDOM NUMBER GENERATOR','Digital Logic Circuits, page 45, Random Number Generator')
c.ic('CD4011BE',{1:'RX',2:'RX',3:'NX',5:'NX',6:'NX',4:'S1',8:'S1',9:'EN',10:'S2',12:'BTN1',13:'BTN1',11:'EN',7:'GND',14:'V'})
c.r('100k','NX','RX'); c.c('1nF','RX','CF'); c.c('1uF','RX','CS'); c.jp('SPEED: 1-2 random, 2-3 light chaser','CF','S1','CS'); c.r('10k','V','BTN1')
Q=[3,2,4,7,10,1,5,6,9,11]
c.ic('CD4017BE',{8:'GND',13:'GND',15:'GND',14:'S2',16:'V',12:'S4',**{p:('S3' if i==0 else 'Q%d'%i) for i,p in enumerate(Q)}})
for i in range(10): c.led('S3' if i==0 else 'Q%d'%i,'LC')
c.r('1k','LC','GND')
c.sigs(S1='Fast clock',S2='Clock while button is down',S3='Number 0',S4='Carry, once every ten')
c.flow=[['4011 oscillator','S1','Button 1 gate','S2','4017 counter','10 LEDs']]
c.steps=['SPEED on 1-2. Hold button 1: all ten LEDs seem to glow at once.','Let go: one LED stays lit. That is your random number, 0 to 9.','SPEED on 2-3 and hold button 1: the LEDs chase slowly enough to follow.']
c.changes=['The two spare gates in the same 4011 chip connect the clock to the counter while button 1 is down, because console buttons switch to ground.','A jumper picks between the random and light chaser capacitors that the book describes.']

# 701 ---------------------------------------------------------- 2 digit counter
c=new(701,'two-digit-counter','2-DIGIT BCD COUNTER','Digital Logic Circuits, page 26, 2-Digit BCD Counter',('V5',))
pot(c,'A','PA1','T','T')
c.ic('NE556N',{1:'DIS',2:'T',3:None,4:'V5',5:'S1',6:'T',7:'GND',8:'BTN1',9:'ONE',10:'V5',11:None,12:'OT',13:'OT',14:'V5'},'V5')
c.r('1k','V5','DIS'); c.r('1k','DIS','PA1'); c.cp('10uF 25V','T','GND'); c.r('47k','V5','OT'); c.cp('1uF 50V','OT','GND')
c.r('10k','V5','BTN1'); c.cp('1uF 50V','BTN1','GND')
c.jp('COUNT: 1-2 clock, 2-3 button 1','S1','S2','ONE')
c.q('2N3906','V5','BR','RES'); c.r('4.7k','BR','BTN2'); c.r('100k','V5','BR'); c.r('330','RES','GND')
for k,clk,qa,qd in ((0,'S2','S3','S4'),(1,'S4','A1','D1Q')):
    c.ic('SN74LS90N',{14:clk,1:qa,12:qa,9:f'B{k}',8:f'C{k}',11:qd,2:'RES',3:'RES',6:'GND',7:'GND',5:'V5',10:'GND',4:None,13:None},'V5')
    c.ic('SN74LS47N',{7:qa,1:f'B{k}',2:f'C{k}',6:qd,3:'V5',4:None,5:'V5',8:'GND',16:'V5',**{p:f'U{k}{s}' for p,s in {13:'a',12:'b',11:'c',10:'d',9:'e',15:'f',14:'g'}.items()}},'V5')
    c.add('DS%d'%(k+1),'7-segment, 0.56 in, COMMON ANODE','SEG7',{1:f'D{k}e',2:f'D{k}d',3:'V5',4:f'D{k}c',5:None,6:f'D{k}b',7:f'D{k}a',8:'V5',9:f'D{k}f',10:f'D{k}g'})
    for s in 'abcdefg': c.r('470',f'D{k}{s}',f'U{k}{s}')
c.sigs(S1='Clock',S2='Counted pulses',S3='Ones digit, bit A',S4='Carry to the tens digit')
c.flow=[['556 clock (knob A)','S1','COUNT jumper','S2'],['S2','Ones 7490','S4','Tens 7490'],['Each 7490','7447 driver','Display']]
c.steps=['COUNT on 1-2: the display counts 00 to 99. Knob A sets the speed.','COUNT on 2-3: each press of button 1 adds one.','Button 2 resets it to 00.']
c.changes=['The clock and the clean push button are built in. The book tells you to add them yourself.','Button 2 is added as a reset.','The displays must be the common ANODE type. Card 07 uses the common cathode type, and they do not swap.']

# 801 ---------------------------------------------------------- lightwave link
c=new(801,'light-link','AM LIGHTWAVE LINK','Optoelectronics Circuits, pages 38 and 39, AM Lightwave Transmitter and Receiver',('V','N9','V5'))
pot(c,'A','MC','AW','AL'); pot(c,'D','DH','S2','DL'); pot(c,'B','RXN','S3','S3'); pot(c,'C','S3','VOL','GND')
c.add('MK1','Electret microphone','T2MIC',{1:'MIC',2:'GND'}); c.r('10k','V','MIC'); c.c('100nF','MIC','MC')
c.r('5.6k','HALF','GND'); c.r('5.6k','V','HALF'); c.r('1M','AL','S1')
c.ic('LM741CN',{1:None,2:'AW',3:'HALF',4:'GND',5:None,6:'S1',7:'V',8:None})
c.cp('10uF 25V','S1','S2'); c.r('1k','V','DH'); c.r('1k','DL','GND'); c.q('PN2222A','LA','S2','LC'); c.r('220','V','LC')
c.add('D1','Infrared LED 5mm 940nm','LED5',{1:'GND',2:'LA'}); c.n['D']=1
c.add('Q9','Phototransistor 5mm, 940nm','LED5',{1:'GND',2:'S5'}); c.r('100k','V','S5'); c.c('100nF','S5','RXN')
c.ic('LM741CN',{1:None,2:'RXN',3:'GND',4:'N9',5:None,6:'S3',7:'V',8:None}); c.c('100nF','N9','GND')
c.r('10k','VOL','VIN'); amp(c,'VIN','S4')
c.sigs(S1='Microphone amplifier',S2='Light level drive',S3='Received signal',S4='Speaker amplifier output',S5='Light sensor')
c.flow=[['Microphone','Knob A gain','S1','Knob D bias','S2','Infrared LED'],['Infrared LED','~ beam ~','Light sensor','S5'],['S5','Knob B gain','S3','Knob C volume','S4 speaker']]
c.steps=['Turn knob C fully left. Bend the infrared LED toward the light sensor, a little off to one side, until S5 reads about 4 to 5 V. Aimed straight on, it blinds the sensor.','Turn knob C up a little and speak at the microphone. If the speaker howls, turn knob C down.','Set knob D for the clearest sound. Knob A sets the microphone gain and knob B the receiver gain.','Block the beam with your hand and the sound stops.','Two cards in two consoles will talk across a dark room. Lenses extend the range.']
c.notes=['Phototransistor: the longer lead is normally the emitter, but check its datasheet. The emitter goes to pad 1 (square).','Use headphones or keep the speaker turned low, because the microphone and speaker are close together. Do not hold the speaker to your ear.']
c.changes=['Sender and receiver share one card. The book builds them separately.','The receiver amplifier uses the minus 9 V supply, so it can follow the sound in both directions.','A 10k resistor feeds the microphone, because modern microphones have two leads.','Knob A is 100k, knob D 10k and knob B 100k. The speaker chip runs from 5 V behind a 10k protection resistor.']

# 901 ---------------------------------------------------------- thermometer
c=new(901,'electronic-thermometer','ELECTRONIC THERMOMETER','Science Projects, pages 32 and 33, Thermistor Amplifier and Temperature Switch',('V','N9'))
pot(c,'D','S1','ZR','ZR'); pot(c,'B','N1','S2','S2'); pot(c,'C','V','S4','GND')
c.add('TH1','Thermistor 10k NTC, thermometer','C',{1:'V',2:'S1'}); c.r('4.7k','ZR','N9'); c.r('1k','S1','N1')
c.ic('LM741CN',{1:None,2:'N1',3:'GND',4:'N9',5:None,6:'S2',7:'V',8:None}); c.c('100nF','N9','GND')
c.add('TH2','Thermistor 10k NTC, switch','C',{1:'V',2:'S3'}); c.r('10k','S3','GND')
c.ic('LM741CN',{1:None,2:'S3',3:'S4',4:'GND',5:None,6:'S5',7:'V',8:None}); c.r('1k','V','LX'); c.led('LX','S5')
c.sigs(S1='Balance point',S2='Thermometer output',S3='Switch sensor',S4='Switch setting',S5='Switch output')
c.flow=[['Thermistor 1','Knob D zero','S1','741 amp (knob B)','S2'],['Thermistor 2','S3','741 comparator','S5','LED'],['Knob C','S4','741 comparator']]
c.steps=['Turn knob B to about the middle. Turn knob D until S2 reads 0 V. That is your zero.','Warm thermistor 1 with your fingers: S2 swings negative. Knob B sets how far.','Turn knob C until the LED just goes out, then warm thermistor 2 to light it.','To calibrate, write down S2 at several known temperatures and draw your own curve.']
c.notes=['Do not use it for medical, food safety or fire alarm purposes.']
c.changes=['The amplifier and the temperature switch are both on this card, each with its own thermistor.','A 4.7k resistor is in series with the zero knob, so the thermistor cannot overheat. Zero can be set from roughly 16 to 43 degrees C.','Knob C is 10k where the book uses 50k.']

# 1001 --------------------------------------------------------- solar tone
c=new(1001,'solar-tone','LIGHT CONTROLLED TONE','Solar Cell Projects, page 45, High Gain Light Controlled Tone')
pot(c,'A','V','R2','R2'); pot(c,'C','VO','SPR','SPR')
c.term('SOLAR cell + -','REF','SN'); c.r('4.7k','SN','S1'); c.r('22k','V','REF'); c.r('10k','REF','GND'); c.cp('47uF 25V','REF','GND')
c.ic('LM741CN',{1:None,2:'SN',3:'REF',4:'GND',5:None,6:'S1',7:'V',8:None})
c.ic('NE555P',{1:'GND',2:'S2',3:'S3',4:'V',5:'S1',6:'S2',7:'DIS',8:'V'})
c.r('1k','R2','DIS'); c.r('1k','DIS','S2'); c.c('100nF','S2','GND')
c.cp('10uF 25V','S3','VO'); c.r('220','SPR','SPK+'); c.r('0','SPK-','GND')
c.sigs(S1='Light level',S2='Timer ramp',S3='Tone output')
c.flow=[['Solar cell','741 amp','S1','555 timer','S3'],['Knob A','S2','555 timer'],['S3','Knob C volume','Speaker']]
c.steps=['Connect one small silicon solar cell, plus to plus.','Cover the cell and set the pitch you want with knob A.','Let light fall on the cell: the pitch drops. Flicker your fingers over it.']
c.notes=['Use one small silicon cell, about 0.5 V. Do not connect a battery to the solar terminals.']
c.changes=['The cell sits on a 2.8 V reference instead of on ground, so the 741 works properly from one supply.','The console speaker replaces the piezo element, with knob C as the volume.','A 1k resistor protects the 555 when knob A is at its end.']

# 1101 --------------------------------------------------------- radio
c=new(1101,'diode-radio','DIODE RADIO + AMPLIFIER','Communications Projects, page 35, Receiver with Amplifier',('V','N9','V5'))
pot(c,'B','N1','S3','S3'); pot(c,'C','S3','VOL','GND')
c.term('ANTENNA, EARTH','S1','GND'); c.term('COIL and slider','S1','GND'); c.c('470pF','S1','GND')
c.d('1N34A germanium','S1','S2'); c.r('47k','S2','GND'); c.c('1nF','S2','GND'); c.cp('1uF 50V','S2','CI'); c.r('1k','CI','N1'); c.r('1k','P1N','GND')
c.ic('LM741CN',{1:None,2:'N1',3:'P1N',4:'N9',5:None,6:'S3',7:'V',8:None}); c.c('100nF','N9','GND')
c.r('10k','VOL','VIN'); amp(c,'VIN','S4',True)
c.sigs(S1='Tuned circuit',S2='Detected audio',S3='First amplifier',S4='Speaker amplifier output')
c.flow=[['Antenna','Coil and slider','S1','Diode','S2'],['S2','741 amp (knob B)','S3'],['S3','Knob C volume','LM386 amp','S4','Speaker']]
c.steps=['Wind the coil described on page 34 of the book. Connect its top end to one COIL terminal. Connect its bottom end and the slider together to the GND side.','Use 3 m or more of insulated wire as an antenna.','Start with knob C low. Move the slider slowly to tune. Expect loud pops as it moves.','Knob B sets the gain and knob C the volume.']
c.notes=['Do not use earphones or headphones with this card. It can be very loud without warning.','Never put the antenna near power lines, and disconnect it when a storm is near.','This card only receives.']
c.changes=['A 47k resistor and a 1 nF capacitor after the diode let the detector discharge and remove the radio signal, leaving the sound.','The speaker chip runs from 5 V behind a 10k protection resistor.']

# 14 ----------------------------------------------------------- breakout only
c=new(14,'breakout','BREAKOUT CARD','',('V','V5','N9'))
c.flow=[['Slot','Breakout port','Jumper wires','Your breadboard']]
c.sigs(**{f'S{i}':f'Signal {i}, yours to use' for i in range(1,9)})
c.steps=['Plug the card into the console. Run jumper wires from the port to a breadboard on the table.','Your breadboard now has the console power, knobs, buttons, jacks and speaker.','Wire anything you want to see to S1 to S8, and it shows on the signal lights and the screen.','Switch the console off before you change wires.']
c.notes=['The 9 V supplies give only about 56 mA each. Do not short a supply.']

# cards 01 to 12 again, smaller and with the breakout port. The first versions stay in boards.py and work/
import copy
for o in B[:12]:
    c=copy.deepcopy(o); c.key=o.key+'-port'; c.book=''; c.changes=[]; c.flow=[]; c.topic=True; P.append(c)
    if c.num==12: c.notes=list(c.notes)+['To program the Arduino, lift it out of its sockets first. A tall capacitor sits close to its USB socket.']
# how each card works as a building block in a bigger circuit
IO={101:('+9V',['S4 is the stepped tone. S1 is a steady stream of pulses.'],[]),
201:('+9V, -9V and +5V',['S3 is the drum sound before the volume knob.'],['With STRIKE on 2-3, touch B1 to GND to strike the drum.']),
301:('+9V and -9V',['S1 square, S2 triangle, S3 sine. J2 gives the sine or triangle through a 1k resistor.'],[]),
401:('+9V',['S4 is the tone. S1 is a slow on and off pulse you can use to switch something else.'],[]),
501:('+9V',['S3 is the siren sound.'],['Connect B1 to GND to make the tone rise.']),
601:('+9V',['S3 goes high on number 0. S4 gives one pulse for every ten counts.'],['Connect B1 to GND to run the counter.']),
701:('+5V',['S4 falls once every ten counts.'],['Take the COUNT jumper off and feed 0 to 5 V pulses into S2.']),
801:('+9V, -9V and +5V',['S3 is the received sound.'],['Feed a small sound signal into PA1 through a 100 nF capacitor.']),
901:('+9V and -9V',['S2 is a voltage that follows the temperature. S5 drops low when thermistor 2 is hot.'],[]),
1001:('+9V',['S3 is the tone. S1 rises with the light.'],[]),
1101:('+9V, -9V and +5V',['S3 is the radio sound before the volume knob.'],[])}
for c in P:
    if c.num in IO: c.io=IO[c.num]
# breakout port: every slot connection, in slot order, at the same place on every project card
SWAP={'+9V':'V','+5V':'V5','-9V':'N9'}; KS=[k for k in range(1,26) if k!=8]
for c in P:   # one double-row socket: odd pins are slot row B, even pins slot row A
    c.port=True; net=lambda n: SWAP[n] if SWAP.get(n) in c.rails else c.alias.get(n,n)
    c.add('J9','Breakout port, female socket 2x24','S224',{**{2*i+1:net(SLOT_B[k]) for i,k in enumerate(KS)},**{2*i+2:net(SLOT_A[k]) for i,k in enumerate(KS)}})
import json,os
HF='/home/claude/kit/work/heights.json'; HT=json.load(open(HF)) if os.path.exists(HF) else {}
for c in P: c.h=HT.get(str(c.num),60)   # height above the slot, mm
BY={c.num:c for c in B+P}
