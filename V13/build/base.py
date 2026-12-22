"""Map STEP assembly solids to the V10 regression names by extents."""
from pathlib import Path
import cadquery as cq
import numpy as np
INPUTS = Path(__file__).resolve().parent / "inputs" / "V10"

def load(hand=False):
    data=np.load(INPUTS/'verification'/('handset.npz' if hand else 'assembly.npz'))
    solids=cq.importers.importStep(str(INPUTS/('Handset.step' if hand else 'V10.step'))).solids().vals()
    bounds=[]
    for s in solids:
        b=s.BoundingBox()
        bounds.append([b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax])
    out={}
    for name,v in data.items():
        target=np.r_[v.min((0,1)),v.max((0,1))]
        errors=np.abs(bounds-target).max(axis=1)
        i=errors.argmin()
        if errors[i]>.15:
            print('unmatched',name,errors[i],bounds[i])
            continue
        out[name]=solids[i]
    return out
if __name__=='__main__':
    for flag in [True,False]:
        print(list(load(flag)))
