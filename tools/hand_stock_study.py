"""E2393 released width bounds on the frozen handwriting partitions."""
from collections import Counter
import gzip
import json
from pathlib import Path
import subprocess
import sys
from tools import hand_stock_release
from tools.hand_stock_audit import check
from tools.hand_stock_frame import OUT,build
from tools.released_equal_lines import lines


def run():
    gate=hand_stock_release.authorize()
    part=json.loads(OUT.read_bytes())
    assert part==build()
    results={}
    counts={h:{u:Counter() for u in ("raw","compound")} for h in "12345"}
    seen=set()
    for key,forms in lines():
        assert key not in seen
        seen.add(key)
        hand=part["hands"][key]
        if hand is not None:
            for u,words in forms.items(): counts[hand][u].update(words)
    assert seen==set(part["hands"]) and len(seen)==483
    for hand,views in counts.items():
        for unit,c in views.items():
            assert c.total()==part["totals"][hand]["occurrences"]
            if not c: continue
            path=OUT.parent/f"hand{hand}_{unit}.json.gz"
            cap=path.with_suffix(".cap.json")
            if cap.exists():
                assert json.loads(cap.read_bytes())["gate"]==gate
                continue
            if path.exists():
                record=json.loads(gzip.decompress(path.read_bytes()))
                assert (record["hand"],record["unit"],record["gate"])==(hand,unit,gate)
                cert=record["certificate"]
            else:
                try:
                    work=subprocess.run([sys.executable,"-m","tools.hand_stock_candidate"],
                        input=json.dumps(c).encode(),capture_output=True,timeout=900,check=True)
                except subprocess.TimeoutExpired:
                    cap.write_text(json.dumps(dict(gate=gate,cause="900 second panel timeout")))
                    continue
                cert=json.loads(gzip.decompress(work.stdout))
                check(cert,c)
                record=dict(hand=hand,unit=unit,gate=gate,certificate=cert)
                raw=json.dumps(record,sort_keys=True,separators=(",",":")).encode()
                partial=path.with_suffix(".partial")
                compressed=gzip.compress(raw,mtime=0)
                if len(compressed)+sum(f.stat().st_size for f in OUT.parent.glob("*.json.gz"))>100*1024**2:
                    cap.write_text(json.dumps(dict(gate=gate,cause="100 MiB total certificate budget")))
                    continue
                partial.write_bytes(compressed);partial.replace(path)
            check(cert,c)
            result=dict(types=len(c),occurrences=c.total(),width=[cert["lower"]["0"],cert["upper"]],
                        roles=[len(s) for s in cert["stocks"]])
            results[f"{hand}_{unit}"]=result
            print(hand,unit,result,flush=True)
    raw=(json.dumps(results,sort_keys=True,indent=2)+"\n").encode()
    out=OUT.parent/"direct_bounds.json"
    if out.exists(): assert out.read_bytes()==raw
    else:out.write_bytes(raw)


if __name__=="__main__":run()
