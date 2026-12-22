"""Exercise the printed target through the real detector and a simple pixel response model."""
from pathlib import Path
import subprocess, sys, tempfile
import cv2
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scoring'))
from score import analyze, follow, command
assert __debug__
with tempfile.TemporaryDirectory() as td:
    stem=Path(td)/'page'
    subprocess.run(['pdftoppm','-f','24','-l','24','-singlefile','-r','120','-png',str(root/'V13-assembly-guide.pdf'),str(stem)],check=True)
    page=cv2.imread(str(stem)+'.png')
target=analyze(page,0)
assert len(target.polygons)==1
x,y,w,h=cv2.boundingRect(target.polygons[0])
assert 59.5<w*25.4/120<60.5 and abs(w-h)<3,(w,h)
print('PASS PDF page 24, ID 7, black square mm (80 including border)',round(w*25.4/120,2))
tile=cv2.resize(page[y-38:y+h+38,x-38:x+w+38],(96,96))
for dx in (-200,0,200):
    for dy in (-150,0,150):
        for t in range(30):
            image=np.full((480,640,3),240,np.uint8)
            image[192+dy:288+dy,272+dx:368+dx]=tile
            code=follow(analyze(image,t),t)
            assert 'A'<=code<='Y'
            k=command(code)[1]-65
            if k==12: break
            # Synthetic image displacement only. Actual direction and speed need calibration.
            dx-=7*(k%5-2)
            dy+=7*(k//5-2)
        assert abs(dx)<=12 and abs(dy)<=9,(dx,dy)
print('PASS 9 simulated starting positions to centre lock. No physical plant or latency model.')

