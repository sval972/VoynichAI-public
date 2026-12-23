"""Source and synthetic admission for fitting the six E2359 controls."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
from src.statistics.campaign_generators import Naibbe,script_line
from src.statistics.campaign_rivals import CoordinateCode,Grille
from src.statistics.campaign_books import WORKS,plaintext


def stages():
    """Three settings and a reserved fourth only where an authentic switch exists."""
    return {"naibbe":[[78,17],[52,17],[78,18],[52,18]],
            "timm":[10,0,20,15],"grille":["allow","avoid_immediate"],
            "plain":["fixed"],"coordinate":["fixed"],"abbreviate":["documented_er_ur"]}


def naibbe(settings,seed,text):
    d,r=settings
    w=Naibbe(seed)
    e=w.env
    e["RESPACING"]=r
    words=e["encrypt_naibbe"](e["clean_line"](text),w.tables,w.mapping,use_78=(d==78))
    return e["respace_line"](" ".join(words),e["SPACE_REMOVAL_RATE"]).split()


def main():
    settings=stages()
    material="marina terra erat altior aqua clarus eratur verba terra"
    hashes={}
    for seed in (17,49,103,191):
        assert Naibbe(seed).line(material)==naibbe((78,17),seed,material)
        for s in settings["naibbe"]:
            value=naibbe(s,seed,material)
            hashes[str((seed,*s))]=sha256(json.dumps(value).encode()).hexdigest()
    # A short source with no licensed contraction is indistinguishable under
    # plain script, both documented contractions, and length-matched deletion.
    absent="terra aqua alta verba"
    outputs=[script_line(absent,kind,Random(5)) for kind in ("plain","abbreviate","delete")]
    assert outputs[0]==outputs[1]==outputs[2]
    test=" ".join(["pater","dicitur","terra"])
    outputs=[script_line(test,kind,Random(5)) for kind in ("plain","abbreviate","delete")]
    assert outputs[0]!=outputs[1] and list(map(len,outputs[1]))==list(map(len,outputs[2]))
    java=Path("data/processed/E026/v1/primary/src/de/voynich/text/morph/AbstractBaseGroupMorpher.java")
    cfg=Path("results/E026/v1/primary_19/conf.properties")
    assert "rand < Config.methodReuseLastProbability" in java.read_text(encoding="utf8")
    assert "method.morph.reuse_last.probability=10" in cfg.read_text(encoding="utf8")
    # Coordinate plaintext permutations need not be output-glyph relabelings;
    # no parameter is tuned against the nominally fixed reference alphabet.
    code=CoordinateCode()
    assert all(code.decode(v)==k for k,v in code.codes.items())
    source={}
    for work in WORKS:
        words=plaintext(work)
        # A1 starts at the midpoint. No upper bound on source consumption is needed.
        regions={}
        for role,block in (("first",words[:len(words)//4]),("second",words[len(words)//4:len(words)//2])):
            regions[role]={"tokens":len(block),"eligible_endings":dict(Counter(w[-2:] for w in block
                              if len(w)>2 and w.endswith(("er","ur"))))}
        source[work]=regions
    counts={}
    for a,b in product(settings["naibbe"],repeat=2):
        counts[str((a,b))]=sum(hashes[str((s,*a))]!=hashes[str((s,*b))] for s in (17,49,103,191))
    result=dict(settings=settings,synthetic_seeds=4,different_output_sequences=counts,source_regions=source,
                source_pins={str(p):sha256(p.read_bytes()).hexdigest() for p in (java,cfg)})
    out=Path("results/preparation/phase1/fitted_parameters.json")
    data=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    if out.exists() and out.read_bytes()!=data:
        raise ValueError("setting evidence changed")
    out.write_bytes(data)
    print(source)


if __name__=="__main__":
    main()
