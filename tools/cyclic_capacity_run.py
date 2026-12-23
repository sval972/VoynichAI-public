"""One authenticated census-to-certificate run. Keep phase positions and source hashes local."""
from collections import defaultdict
from hashlib import sha256
import json
import subprocess
import sys
from pathlib import Path
from tools.cyclic_capacity_frame import CENSUS,census,visit
from tools.cyclic_capacity_release import release

OUT=Path("results/E2398")
LIMIT=100*1024**2


def put(name,value):
    raw=(json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode()
    if sum(p.stat().st_size for p in OUT.glob("*.json"))+len(raw)>LIMIT:
        raise ValueError("Registered output byte limit exceeded")
    with (OUT/name).open("xb") as f:f.write(raw)


def worker(payload):
    p=subprocess.run([sys.executable,"-m","tools.cyclic_capacity_worker"],
        input=json.dumps(payload).encode(),capture_output=True,timeout=240)
    if p.returncode:raise RuntimeError(p.stderr.decode()[-3000:])
    return json.loads(p.stdout)


def main():
    gate=release()
    assert census()==json.loads(CENSUS.read_bytes())
    OUT.mkdir(exist_ok=True)
    put("started.json",gate)
    spans=defaultdict(lambda:defaultdict(list))
    def collect(panel,section,sheet,word):
        spans["/".join(panel)][section].append(word)
    visit(collect)
    result={}
    for panel,segments in sorted(spans.items()):
        spans_here=["".join(ws) for ws in segments.values()]
        mass=sum(map(len,spans_here))
        binding=sha256(json.dumps(list(segments.items()),separators=(",",":")).encode()).hexdigest()
        for ghost in (False,True):
            name=panel.replace("/","_")+("_open" if ghost else "_observed")
            request=dict(stretches=spans_here,invisible=ghost)
            try:r=worker(dict(role="producer",**request))
            except subprocess.TimeoutExpired:
                r=dict(classes=[],lower=0,upper=mass,exit="wall cap before completed certificate")
            try:a=worker(dict(role="auditor",result=r,**request))
            except subprocess.TimeoutExpired:
                # No certificate from the checker: publish only the universal interval.
                a=dict(upper_verified=False,replay=dict(lower=0,upper=mass,exit="independent wall cap"))
                low,high=0,mass
            else:
                low=max(r["lower"],a["replay"]["lower"])
                high=min(r["upper"],a["replay"]["upper"]) if a["upper_verified"] else a["replay"]["upper"]
                assert 0<=low<=high<=mass
            put(name+".json",dict(panel=panel,invisible=ghost,segments_digest=binding,producer=r,auditor=a))
            result[name]=dict(lower=low,upper=high,denominator=mass,
               half="excluded" if 2*high<mass else "compatible" if 2*low>=mass else "unresolved")
    put("result.json",result)

if __name__=="__main__": main()
