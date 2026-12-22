"""Single turntable service bore above either bracket fastener."""
import cadquery as cq


def apply(d):
    # Rotate the deck by +/- atan(15/81.5) for the two screw centres.
    # 10 mm also clears a 5.7 mm head at +/- 1.5 mm adjustment.
    bore = cq.Solid.makeCylinder(5, 20, (0, -83, 0))
    d['turntable2'] = d['turntable2'].cut(bore).clean()
