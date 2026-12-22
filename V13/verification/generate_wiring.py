"""Generate printable V13 wiring sheets and verify the firmware connections."""
from pathlib import Path
import re
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
root=Path(__file__).resolve().parents[1]
ino=(root/'controller/controller_v10/controller_v10.ino').read_text()
pins=dict(re.findall(r'([A-Z]+)_PIN=(\d+)',ino))
assert pins==dict(STEP='2',DIR='3',ENABLE='4',HALL='6',LED='5',BUTTON='8',SERVO='9',TOKEN='12')
for t in ['analogRead(A1)','analogRead(A2)','200L*16*4','digitalWrite(ENABLE_PIN,HIGH)','digitalWrite(ENABLE_PIN,LOW)','pinMode(TOKEN_PIN,INPUT_PULLUP)','pinMode(BUTTON_PIN,INPUT_PULLUP)']:
    assert t in ino,t
for name,file in [('R','arial'),('B','arialbd')]:
    win=Path('C:/Windows/Fonts/'+file+'.ttf')
    alt=Path('/usr/share/fonts/truetype/liberation/LiberationSans-'+('Bold' if name=='B' else 'Regular')+'.ttf')
    fm.registerFont(TTFont(name,str(win if win.exists() else alt)))
out=root/'controller/V13-wiring.pdf'
W,H=936,684
c=canvas.Canvas(str(out),pagesize=(W,H))
c.setTitle('V13 | Watterott TMC2209 wiring and checks')
ink='#142F44'; teal='#006A67'; blue='#244BB0'; red='#AD341D'; purple='#743398'; gray='#466071'; pale='#EEF4F6'; white='#FFFFFF'; amber='#FFF0DC'
def rect(x,y,w,h,color=pale,r=6):
    c.setFillColor(HexColor(color));c.roundRect(x,H-y-h,w,h,r,stroke=0,fill=1)
def txt(x,y,t,size=11,col=ink,b=False,align='l',maxw=0):
    f='B' if b else 'R'
    if maxw:size=min(size,maxw/fm.stringWidth(t,f,1))
    c.setFont(f,size);c.setFillColor(HexColor(col))
    {'l':c.drawString,'r':c.drawRightString,'c':c.drawCentredString}[align](x,H-y,t)
def wire(x,y,u,v,col=ink,width=2):
    c.setStrokeColor(HexColor(col));c.setLineWidth(width);c.line(x,H-y,u,H-v)
def dot(x,y,col,r=3):
    c.setFillColor(HexColor(col));c.circle(x,H-y,r,stroke=0,fill=1)
def header(n,t,desc):
    rect(0,0,W,74,ink,0);txt(26,34,t,22,white,True);txt(26,56,desc,11,'#D6E7EB')
    txt(910,35,'V13    /    0'+str(n)+'   OF   02',12,white,True,'r')
def foot(links):
    wire(26,644,910,644,'#CBD9DE',1);txt(26,664,'REFERENCE',9,teal,True)
    x=114
    for label,url in links:
        w=fm.stringWidth(label,'B',10);txt(x,664,label,10,blue,True)
        c.linkURL(url,(x,H-668,x+w,H-651),relative=0);x+=w+28
    txt(910,664,'V13 camera game    /    Nano firmware V13',9,gray,False,'r');c.showPage()
def box(x,y,w,h,title,lines,col=teal,bg=pale):
    rect(x,y,w,h,bg);txt(x+13,y+21,title,12,col,True,maxw=w-26)
    for i,line in enumerate(lines):txt(x+13,y+41+16*i,line,10.7,ink,maxw=w-26)
pinurl='https://learn.watterott.com/silentstepstick/pinconfig/tmc2209/'
faq='https://learn.watterott.com/silentstepstick/faq/'
header(1,'Pan driver   /   Watterott SilentStepStick TMC2209','Top view, v2.x only. Match EN at upper left and VM at upper right before soldering. Verify the actual board revision.')
txt(26,99,'NANO AND CONFIGURATION',11,teal,True)
txt(468,99,'DRIVER   /   TOP',11,teal,True,'c')
txt(687,99,'POWER AND MOTOR',11,teal,True)
rect(342,113,252,314,ink,10)
left=[('EN','D4   •   enable, active low',teal),('MS1','LOGIC +5 V',blue),('MS2','LOGIC +5 V',blue),('SPREAD','GND   •   stealthChop',gray),('PDN_UART','Leave open',gray),('PDN_UART','Leave open',gray),('STEP','D2   •   step pulses',teal),('DIR','D3   •   direction',teal)]
right=[('VM','VM BUS   •   see sheet 2',red),('GND','GND   •   power return',gray),('M2B','Winding 2   /   end B',purple),('M2A','Winding 2   /   end A',purple),('M1A','Winding 1   /   end A',teal),('M1B','Winding 1   /   end B',teal),('VIO','LOGIC +5 V   •   Nano',blue),('GND','GND   •   logic return',gray)]
for i,((p,n,k),(q,m,j)) in enumerate(zip(left,right)):
    y=137+i*38
    rect(26,y-14,195,28,pale);txt(38,y+4,n,11,k,True)
    rect(689,y-14,221,28,pale);txt(701,y+4,m,11,j,True)
    if 'UART' not in p:wire(221,y,358,y,k)
    else:txt(327,y+4,'NC',10,gray,True,'r')
    wire(578,y,689,y,j)
    for x in (358,578):dot(x,y,white,6);dot(x,y,ink,2.5)
    txt(372,y+4,p,11,white,True);txt(564,y+4,q,11,white,True,'r')
for y,t,k in [(137,'10 kΩ to +5 V',blue),(365,'10 kΩ to GND',gray)]:
    dot(284,y,k,4);wire(284,y,284,y+10,k);txt(284,y+22,t,10,k,True,'c')
wire(643,137,643,151,red);wire(632,151,654,151,red);wire(632,160,654,160,gray)
wire(643,160,643,175,gray);dot(643,137,red);dot(643,175,gray);txt(621,151,'+',11,red,True);txt(658,159,'C1',10,ink,True)
txt(468,181,'1/16',19,white,True,'c')
txt(468,199,'STEP / DIR',9,'#B6DDDE',True,'c')
box(26,442,286,94,'Logic straps and pull resistors',['MS1 and MS2 each connect to VIO.','EN has a 10 kΩ pull-up to Nano +5 V.','STEP has a 10 kΩ pull-down to GND.','Leave the UART jumper open.'])
box(325,442,286,94,'Local supply capacitor',['C1 = 100 µF, 25 V, low ESR.','Fit beside VM and GND with short leads.','Capacitor + goes to VM, − to GND.','Join both ground pins to common GND.'],red)
box(624,442,286,94,'17HE15-1504S   /   two coils',['Identify pairs by continuity with the motor','unplugged and all power disconnected.','Keep each pair together. Do not rely on','wire colours or change plugs under power.'],purple)
box(26,548,884,84,'Before enabling motion',['Leave DIAG and INDEX unconnected. VREF is a measurement point. Keep the supplied heatsink clear of pins and fit it per Watterott.',
'Set the current using the actual board revision. Begin around 0.75 A RMS for the 1.5 A motor. With the small passive sink stay at or below 1 A RMS.',
'Check actual temperature and lost steps with the cover installed. Support the head and disengage the drive during initial electrical checks.'],red,amber)
foot([('Pinout and mode table',pinurl),('Current and power sequence',faq),('Motor drawing','https://files.omc-stepperonline.com/17HE15-1504S_Full_Datasheet.pdf')])
header(2,'Power, controls and camera','Matching labels are connected. GND is common. LOGIC +5 V and SERVO +5 V are separate positive rails.')
def node(x,y,w,a,b,k):
    rect(x,y,w,47,pale);txt(x+w/2,y+19,a,11,k,True,'c',w-8);txt(x+w/2,y+35,b,10,ink,False,'c',w-8)
def arrow(x,y,u,k):
    wire(x,y,u,y,k);wire(u-5,y-4,u,y,k);wire(u-5,y+4,u,y,k)
for x,w,a,b in [(26,135,'12 V / 3 A DC','verify centre +'),(181,114,'Inline switch','5.5 × 2.1 mm'),(315,113,'Panel jack','centre contact'),(448,117,'F1 • board holder','2 A MINI, provisional'),(585,133,'1N5822 series','band toward VM'),(738,172,'VM BUS','to driver VM and C1 +')]:
    node(x,91,w,a,b,red)
    if x+w<910:arrow(x+w,114,x+w+20,red)
wire(824,138,824,158,red);wire(824,158,443,158,red);wire(443,158,443,172,red)
node(349,172,188,'RECOM R-78K5.0-2.0','pin 1 VM  /  2 GND  /  3 out',red)
arrow(537,195,569,purple);node(569,172,139,'SERVO +5 V','regulator pin 3',purple)
arrow(708,195,737,purple);node(737,172,173,'MG90S positive','C2 + at servo supply',purple)
node(26,172,134,'Laptop USB 1','data + power',blue);arrow(160,195,185,blue);node(185,172,141,'Nano USB-C','5 V → LOGIC +5 V',blue)
rect(26,234,884,45,'#E6EFF6')
txt(39,252,'GND',11,ink,True);txt(91,252,'Connect panel jack sleeve, driver GND × 2, regulator pin 2, servo return, Nano GND, both Hall sensors, joystick and button.',11)
txt(39,269,'Capacitors',10,ink,True);txt(107,269,'C2 = 220 µF / 25 V across SERVO +5 V and GND. Both electrolytic negatives go to GND. Keep servo current out of the Nano.',10.5)
txt(26,303,'NANO CONNECTIONS   /   5 V ATmega328P',11,teal,True)
for i,(p,k,dest,note) in enumerate([
('A1, A2',teal,'Joystick VRx, VRy','Joystick VCC → LOGIC +5 V. GND → common. Leave SW open.'),
('D8',teal,'Score button NO','Other terminal → GND. Internal pull-up. Leave button lamp disconnected.'),
('D12',teal,'Key Hall A1101EUA-T OUT','10 kΩ pull-up to LOGIC +5 V. VCC → logic. 100 nF to GND. Magnet key pulls it low.'),
('D6',teal,'Home Hall A1101EUA-T OUT','10 kΩ pull-up to LOGIC +5 V. VCC → logic. 100 nF to GND. Pins: 1 VCC, 2 GND, 3 OUT.'),
('D9',purple,'1 kΩ in series → MG90S signal','Power the servo only from SERVO +5 V. Check plug orientation.'),
('D2, D3, D4',teal,'STEP, DIR, EN','See sheet 1 for the two pull resistors, mode straps and winding connections.'),
('D5',red,'470 Ω series → LED anode','Red nose LED cathode → Nano GND. Fit the resistor at the board.'),
('USB 2',blue,'Laptop → USB camera','Direct laptop connection. Host sends marker offsets over Nano USB.')]):
    y=324+i*23
    if i%2==0:rect(26,y-16,884,22,pale,2)
    txt(38,y,p,11,k,True);arrow(115,y-4,150,k);txt(163,y,dest,11,ink,True);txt(380,y,note,10.6,ink,maxw=516)
box(26,511,430,119,'Power off   /   verify before plugging in',['Never join SERVO +5 V to Nano 5 V, VIN or VIO. Leave VIN open.',
'Meter the adapter plug first: centre must be +. Check fuse and current.',
'Keep load below 3 A. Verify rail currents and fuse sizing.',
'Secure wiring away from gears. Centre controls and align the Hall',
'home mark before USB connection. Serial reconnect can start homing.'],red,amber)
box(470,511,440,119,'Normal sequence   /   variable VIO module',['Start with motor supply VM, then connect Nano USB for VIO.',
'To stop, centre the stick, wait for motion to cease and support the head.',
'Hold Nano RESET so the EN pull-up disables the driver. Disconnect',
'Nano USB first, then motor power. RESET is not a safety disconnect.',
'Remove both supplies before changing wires or testing continuity.'])
foot([('Watterott power guidance',faq),('Regulator pinout','https://recom-power.com/pdf/Innoline/R-78K-2.0.pdf'),('Driver supply capacitor','https://learn.watterott.com/silentstepstick/pinconfig/')])
c.save()
pages=PdfReader(out).pages
assert len(pages)==2
text=' '.join(p.extract_text() for p in pages)
for token in ['D'+v for v in pins.values()]+['12 V / 3 A DC','2 A MINI','470 Ω','D5','1/16','A1, A2','1N5822','100 µF','220 µF','100 nF','R-78K5.0-2.0','Key Hall','Home Hall']:
    assert token in text,token
assert 'jack tip' not in text and 'Pololu' not in text
print('PASS two sheets, Nano pin assignments, 16 microsteps, power parts and labels')
