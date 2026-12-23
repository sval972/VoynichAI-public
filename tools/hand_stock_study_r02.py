"""Reviewed per-hand fit; all shared source and inventory checks precede fitting."""
from collections import Counter
import gzip,hashlib,json,os,subprocess,sys
from pathlib import Path

def packed(value):
    return json.dumps(value,sort_keys=True,separators=(",",":")).encode()

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def atomic(path,raw):
    temp=path.with_suffix(path.suffix+".partial")
    with temp.open("wb") as out:
        out.write(raw);out.flush();os.fsync(out.fileno())
    assert temp.read_bytes()==raw
    temp.replace(path)
    assert path.read_bytes()==raw

def label(low,high):
    return "excluded" if low>44 else "compatible" if high<=44 else "unresolved"

def universal(rows):
    decisions={r["decision"] for r in rows}
    return "excluded" if "excluded" in decisions else "compatible" if decisions=={"compatible"} else "unresolved"

def candidate(counts):
    work=subprocess.run([sys.executable,"-m","tools.hand_stock_candidate"],input=packed(counts),
                        capture_output=True,timeout=900,check=True)
    return json.loads(gzip.decompress(work.stdout))

def panel(folder,hand,unit,counts,gate,worker=candidate,budget=100*1024**2):
    from tools.hand_stock_audit import check
    target=folder/f"hand{hand}_{unit}.json.gz"
    bind=dict(hand=hand,unit=unit,gate=gate,inventory=digest(packed(counts)))
    if target.exists():
        stored=json.loads(gzip.decompress(target.read_bytes()))
        assert stored["binding"]==bind and digest(packed(stored["payload"]))==stored["sha256"],"checkpoint integrity"
        payload=stored["payload"]
    else:
        try:
            cert=worker(counts)
            check(cert,counts)
            payload={"certificate":cert}
        except Exception as exc:  # Only this isolated proposal and its initial check can fail locally.
            why="900 second cap" if isinstance(exc,subprocess.TimeoutExpired) else "worker/checker fault: "+type(exc).__name__
            payload={"unfinished":why}
        def encode(value):
            return gzip.compress(packed(dict(binding=bind,payload=value,sha256=digest(packed(value)))),mtime=0)
        raw=encode(payload)
        if "certificate" in payload and len(raw)+sum(f.stat().st_size for f in folder.glob("hand*.json.gz"))>budget:
            payload={"unfinished":"100 MiB certificate cap"}
            raw=encode(payload)
        atomic(target,raw)
    if "unfinished" in payload:return dict(decision="unfinished",reason=payload["unfinished"])
    cert=payload["certificate"];verified=check(cert,counts)
    lo,hi=verified["lower"],verified["upper"]
    return dict(decision=label(lo,hi),width=[lo,hi],roles=verified["widths"],types=len(counts),
                occurrences=counts.total(),compatible_by_size=len(counts)<=129)

def run():
    from tools import hand_stock_release_r02
    gate=hand_stock_release_r02.authorize()
    from tools.hand_stock_attribution import build,SAFE,EVIDENCE,ORIGINAL
    from tools.hand_stock_audit import recover_counts
    from tools.released_equal_lines import lines
    from tools.sheet_coverage_frame import connection
    full,safe=build()
    assert json.loads(SAFE.read_bytes())==safe and json.loads(EVIDENCE.read_bytes())==full
    hand_frame=json.loads(ORIGINAL.read_bytes())
    counts={h:{u:Counter() for u in ("raw","compound")} for h in "12345"}
    seen=set()
    for k,forms in lines():
        assert k not in seen
        seen.add(k);h=safe["panels"][k.split("/")[0]]["hand"]
        if h is not None:
            for unit,words in forms.items():counts[h][unit].update(words)
    assert seen==set(hand_frame["hands"])
    load=lambda path:json.loads(Path(path).read_bytes())
    with connection() as db:
        assert counts==recover_counts(db,hand_frame,load("results/E2392/frame.json"),
                    load("results/E2389/frame.json")["pages"],load("data/metadata/folio_split.json"))
    folder=ORIGINAL.parent/"r02";folder.mkdir(exist_ok=True)
    results={}
    for h in "1234":
        for u,c in counts[h].items():
            assert c and c.total()==hand_frame["totals"][h]["occurrences"]
            results[h+"_"+u]=panel(folder,h,u,c,gate)
            print(h,u,results[h+"_"+u],flush=True)
    decision={u:universal([results[h+"_"+u] for h in "1234"]) for u in ("raw","compound")}
    summary=packed(dict(gate=gate,panels=results,represented_hands=decision,hand5="unassessable"))
    out=folder/"direct_bounds.json"
    if out.exists():assert out.read_bytes()==summary
    else:atomic(out,summary)
if __name__=="__main__":run()
