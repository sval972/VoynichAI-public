from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ahead_frame as a,check_paragraph_distance as b
from itertools import product
b.check()
for flags in product(range(2),repeat=4):
    rows=a.p.project(b.records([j for j,v in enumerate(flags) if v]))[0]
    hand={r.page:'H' for r in rows}
    folds={r.sheet:0 for r in rows}
    for bad in [{},{'ok':False},{'loc':'@'},{'serial':97},{'number':43},{'opening':False},{'end':True},{'ids':()}]:
        x=rows.copy()
        x[2]=a.replace(x[2],**bad)
        c,g,_=a.summarize(x,hand,folds)
        for i in range(1,5):
            assert list(a.forward(x[:i],hand,folds))==[z for z in c if z.row in x[:i]]
        if bad=={'ok':False}:
            assert all(z.k<=2 for z in c)
print("forward, backward, censoring and prefix checks passed")
