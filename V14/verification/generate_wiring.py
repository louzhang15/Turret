"""Generate the one-page V14 laser wiring sheet and check it against the sketch."""
from pathlib import Path
import re
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader

root = Path(__file__).resolve().parents[1]
sketch = (root/'controller/controller_v14/controller_v14.ino').read_text('utf8')
assert 'LASER_PIN=5' in sketch and 'LASER_MAX_TILT=0' in sketch and 'WDTO_250MS' in sketch
for name, file in (('R', 'Regular'), ('B', 'Bold')):
    win = Path('C:/Windows/Fonts/'+('arialbd' if name == 'B' else 'arial')+'.ttf')
    alt = Path('/usr/share/fonts/truetype/liberation/LiberationSans-'+file+'.ttf')
    fm.registerFont(TTFont(name, str(win if win.exists() else alt)))
W, H = 936, 684
out = root/'controller/V14-laser-wiring.pdf'
c = canvas.Canvas(str(out), pagesize=(W, H))
c.setTitle('V14 laser wiring')
INK, TEAL, RED, BLUE, GRAY, PALE = '#142F44', '#006A67', '#AD341D', '#244BB0', '#466071', '#EEF4F6'


def text(x, y, s, size=11, col=INK, bold=False, align='l', maxw=0):
    font = 'B' if bold else 'R'
    if maxw:
        size = min(size, maxw/fm.stringWidth(s, font, 1))
    c.setFont(font, size)
    c.setFillColor(HexColor(col))
    {'l': c.drawString, 'r': c.drawRightString, 'c': c.drawCentredString}[align](x, H-y, s)


def rect(x, y, w, h, col=PALE):
    c.setFillColor(HexColor(col))
    c.roundRect(x, H-y-h, w, h, 6, stroke=0, fill=1)


def wire(col, *points):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(2.2)
    for (x, y), (u, v) in zip(points, points[1:]):
        c.line(x, H-y, u, H-v)


def dot(x, y, col):
    c.setFillColor(HexColor(col))
    c.circle(x, H-y, 4, stroke=0, fill=1)


def part(x, y, w, title, note, col):
    rect(x, y, w, 54)
    text(x+w/2, y+22, title, 12, col, True, 'c', w-12)
    text(x+w/2, y+40, note, 10, INK, False, 'c', w-12)


rect(0, 0, W, 74, INK)
text(26, 34, 'Laser circuit', 22, '#FFFFFF', True)
text(26, 56, 'Replaces the red LED and its 470 Ω resistor. Everything else follows the two V13 wiring sheets.', 11, '#D6E7EB')
text(910, 35, 'V14', 14, '#FFFFFF', True, 'r')

text(26, 104, 'POSITIVE SIDE', 11, RED, True)
part(26, 118, 180, 'Nano +5 V', 'LOGIC +5 V rail', BLUE)
part(276, 118, 220, 'Laser switch', 'hand controller, 2 spare Cat6 cores', RED)
part(566, 118, 344, 'Laser red wire (+)', 'Quarton VLM-650-03 LPT, metal case is also +5 V', RED)
wire(RED, (206, 145), (276, 145))
wire(RED, (496, 145), (566, 145))

text(26, 214, 'SWITCHED GROUND SIDE', 11, TEAL, True)
part(26, 228, 180, 'Nano D5', 'high = laser on', TEAL)
part(276, 228, 130, '1 kΩ', 'gate series', TEAL)
part(476, 228, 150, '2N7000 gate', 'check maker pinout', TEAL)
part(706, 228, 204, '2N7000 drain', 'laser black wire (−)', GRAY)
wire(TEAL, (206, 255), (276, 255))
wire(TEAL, (406, 255), (476, 255))
dot(441, 255, TEAL)
wire(TEAL, (441, 255), (441, 318))
part(376, 318, 130, '10 kΩ', 'gate to GND', GRAY)
part(706, 318, 204, '2N7000 source', 'common GND', GRAY)
wire(GRAY, (441, 372), (441, 398))
wire(GRAY, (808, 372), (808, 398))
wire(GRAY, (808, 282), (808, 318))
text(820, 304, 'inside the 2N7000', 10, GRAY)
rect(26, 398, 884, 28, '#E6EFF6')
text(39, 417, 'GND', 11, INK, True)
text(91, 417, 'Common ground on the control board. Fit 100 nF from laser + to GND at the board.')


def notes(x, w, title, lines, col, bg):
    rect(x, 446, w, 170, bg)
    text(x+14, 470, title, 12, col, True)
    for i, line in enumerate(lines):
        text(x+14, 492+18*i, line, 10.8, maxw=w-28)


notes(26, 434, 'Before the laser goes in the nose', [
    'Read the module label. It must say Class II and below 1 mW.',
    'Test the circuit with an LED and 470 Ω in place of the module.',
    'The LED must stay dark during power-up, reset and sketch upload.',
    'The LED must go dark when the switch opens or USB unplugs.',
    'With the Nano removed, D5 to GND must read about 11 kΩ.',
    'Insulate both splices. The metal case must touch no other wire.'], RED, '#FFF0DC')
notes(476, 434, 'Hand controller cable', [
    'The V13 cable uses 5 of 8 cores. The switch uses 2 more.',
    'Use the centre lug and one outer lug. Leave the other lug open.',
    'Mark the lever position that closes the circuit as LASER.',
    'The laser draws less than 35 mA.',
    'Route the laser pair where the LED pair ran in V13.',
    'Leave slack for full pan and tilt.'], TEAL, PALE)
x = 26
for label, url in (('Laser module', 'https://www.digikey.ca/en/products/detail/quarton-inc/VLM-650-03-LPT/1010454'),
                   ('2N7000', 'https://www.digikey.ca/en/products/detail/onsemi/2N7000/244278'),
                   ('V13 wiring sheets', 'https://github.com/louzhang15/turret/blob/main/V13/controller/V13-wiring.pdf')):
    w = fm.stringWidth(label, 'B', 10)
    text(x, 660, label, 10, BLUE, True)
    c.linkURL(url, (x, H-664, x+w, H-647), relative=0)
    x += w+28
c.save()
pages = PdfReader(out).pages
page = pages[0].extract_text()
assert len(pages) == 1
for token in ('D5', '1 kΩ', '10 kΩ', '100 nF', '2N7000', 'VLM-650-03 LPT', 'Class II'):
    assert token in page, token
print('PASS laser wiring sheet matches the sketch pin and parts')
