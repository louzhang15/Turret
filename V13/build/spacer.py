"""Printed tilt axle spacer. Replaces five 8 x 12 x 0.2 shims. Lengths in mm."""
from pathlib import Path
import cadquery as cq
ring=(cq.Workplane('XY').circle(5.75).circle(4.15).extrude(1)
      .faces('>Z').edges('%CIRCLE').edges(cq.selectors.RadiusNthSelector(0)).chamfer(.5))
assert ring.val().isValid() and len(ring.solids().vals())==1
out=Path(__file__).resolve().parents[1]/'stl/axle_spacer.stl'
ring.val().exportStl(str(out),tolerance=.005,angularTolerance=.05)
print('PASS',out.name,round(ring.val().Volume(),2),'mm3')
