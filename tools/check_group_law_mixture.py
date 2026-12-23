"""Known cases for heterogeneous and shared complete writing laws."""
from pathlib import Path
import json, sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.statistics.group_law_mixture import geometry, MARGINS


def run():
    result={}
    for n in (43,45):
        rng=np.random.default_rng(2259000+n)
        base=np.tile([.22,.02,.025,.028,.015],(n,1))
        profile=base.copy()
        cut=n//2
        profile[:cut,0]+=.15
        profile[cut:,1]+=.018
        alternation=np.arange(n)<cut
        for label,target,expected in (
                ("common",.42*profile+.58*base,("ATTAINABLE","ATTAINABLE")),
                ("group",np.where(alternation[:,None],profile,base),("EXCLUDED","ATTAINABLE")),
                ("neither",base+np.array([0,0,.016,0,0]),("EXCLUDED","EXCLUDED"))):
            generated=[np.stack([a + rng.uniform(-.04,.04,(n,5))*MARGINS for _ in range(19)]) for a in (profile,base)]
            p,e=[x.mean(axis=0) for x in generated]
            for flex in [False,True]:
                cases=[]
                for omit in [-1,*range(n)]:
                    keep=np.arange(n)!=omit
                    args=(target[keep],p[keep],e[keep],flex)
                    x=geometry(*args)
                    y=geometry(*args,audit=True)
                    assert x["status"]==y["status"]==expected[int(flex)]
                    assert abs(x["upper"]-y["lower"])<2e-7
                    cases.append(x["upper"])
                result[f"{n}/{label}/{'group' if flex else 'common'}"]=[min(cases),max(cases)]
    return result


if __name__=="__main__":
    value=run()
    dest=Path("results/preparation/20261123_group_law_mixture/known_geometry.json")
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("x") as f:json.dump(value,f,indent=2)
    print(value)
