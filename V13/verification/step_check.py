"""Round-trip the actual deliverables and compare sorted solid volumes to mesh data."""
from pathlib import Path
import numpy as np
import cadquery as cq
root=Path(__file__).resolve().parent
for design,mesh in [('Handset','handset'),('V13','assembly')]:
    solids=cq.importers.importStep(str(root.parent/(design+'.step'))).solids().vals()
    data=np.load(root/(mesh+'.npz'))
    assert len(data.files)==len(solids),(len(data.files),len(solids))
    assert all(s.isValid() for s in solids),design
    def volume(t):
        return np.linalg.det(t.astype(float)).sum()/6
    exact=np.sort([s.Volume() for s in solids])
    approx=np.sort([volume(t) for t in data.values()])
    err=np.abs(exact-approx)/exact
    print(design,len(solids),'valid solids, max relative volume error',err.max(),flush=True)
    assert err.max()<0.005,(exact[err>.005],approx[err>.005])
print('STEP round-trip passed')
