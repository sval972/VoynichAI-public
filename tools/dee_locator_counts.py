"""Count ink clusters without exposing letter shapes or assuming they are words."""
from hashlib import sha256
import json
from pathlib import Path

import cv2
import numpy as np

from tools.dee_repeated_phase_opportunity import main


if __name__=="__main__":
    # pdftoppm -f 22 -l 22 -r 200 -gray -png -singlefile ambix.pdf fig7-layout-local
    root=Path("tmp/dee597")
    image=cv2.imread(str(root/"fig7-layout-local.png"),cv2.IMREAD_GRAYSCALE)
    template=cv2.imread(str(root/"edi-line.png"),cv2.IMREAD_GRAYSCALE)
    template=cv2.resize(template,None,fx=.925,fy=.925)
    _,correlation,_,position=cv2.minMaxLoc(cv2.matchTemplate(image,template,cv2.TM_CCOEFF_NORMED))
    assert position==(293,275) and correlation>.91
    x=np.arange(293,984)
    counts={}
    for base in (317,341):
        y=base+np.arange(-8,6)[:,None]-np.rint(.035*(x-295)).astype(int)
        cols=np.where(np.any(image[y,x]<147,axis=0))[0]
        counts[str(base)]={str(g):int(1+(np.diff(cols)>g).sum()) for g in (4,6,8,10,12)}
    print(json.dumps(dict(fit=main(),correlation=correlation,location=position,component_counts=counts,
        local_image_sha256=sha256((root/"fig7-layout-local.png").read_bytes()).hexdigest()),sort_keys=True))
