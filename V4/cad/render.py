"""Line-drawing render of the assembly: python render.py -> ../docs/assembly_iso.svg/.png"""
import os
import cadquery as cq
import laser_tracker as L

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, "..", "docs")
os.makedirs(out, exist_ok=True)
parts, hw = L.build_all()
shapes = [v.val() for v in parts.values()] + [v.val() for k, v in hw.items() if k != "hw_table"]
d = (1.2, 1.6, 0.9)
comp = cq.Compound.makeCompound(shapes).rotate(cq.Vector(0, 0, 0), cq.Vector(*d), 180)
opts = {"width": 900, "height": 800, "marginLeft": 40, "marginTop": 40,
        "projectionDir": d, "showHidden": False, "strokeWidth": 0.4}
svg = os.path.join(out, "assembly_iso.svg")
cq.exporters.export(cq.Workplane().add(comp), svg, opt=opts)
try:
    import cairosvg
    cairosvg.svg2png(url=svg, write_to=svg[:-4] + ".png", background_color="white", output_width=1200)
except ImportError:
    pass
