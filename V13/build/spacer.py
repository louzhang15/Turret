"""Printed tilt axle spacer. Replaces five 8 x 12 x 0.2 shims. Lengths in mm."""
from pathlib import Path
import cadquery as cq
ring=(cq.Workplane('XY').circle(5.75).circle(4.15).extrude(1)
      .faces('>Z').edges('%CIRCLE').edges(cq.selectors.RadiusNthSelector(0)).chamfer(.5))
assert ring.val().isValid() and len(ring.solids().vals())==1
out=Path(__file__).resolve().parents[1]/'stl/axle_spacer.stl'
def export_spacer():
    out.parent.mkdir(exist_ok=True)
    ring.val().exportStl(str(out),tolerance=.005,angularTolerance=.05)
    step = out.parents[1] / 'axle_spacer.step'
    cq.exporters.export(ring, str(step))
    check = cq.importers.importStep(str(step)).val()
    assert check.isValid() and abs(check.Volume()-ring.val().Volume()) < 1e-5
    print('PASS',out.name,step.name,round(check.Volume(),2),'mm3')

if __name__ == '__main__':
    export_spacer()
