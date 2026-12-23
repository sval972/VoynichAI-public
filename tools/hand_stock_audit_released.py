"""Independent verification of the eight committed E2393 r02 certificates; no fitter."""
from contextlib import closing
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sqlite3


def packed(x):
    return json.dumps(x,sort_keys=True,separators=(",",":")).encode()


def load(path):
    return json.loads(Path(path).read_bytes())


def hash_bytes(raw):
    return sha256(raw).hexdigest()


def run():
    from tools.hand_stock_release_r02 import authorize
    gate = authorize()
    from tools.hand_stock_audit import check, recover_counts, require
    from tools.hand_stock_source_audit import run as audit_attribution
    require(audit_attribution()==load("results/E2393/hand_source_audit.json"),"changed source attribution")
    frame = load("results/E2393/hand_frame.json")
    scope = load("results/E2389/frame.json")["pages"]
    with closing(sqlite3.connect(Path("data/processed/corpus.sqlite3").resolve().as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        counts = recover_counts(db,frame,load("results/E2392/frame.json"),scope,load("data/metadata/folio_split.json"))
    out = Path("results/E2393/r02")
    panels,proofs = {},{}
    expected_files = set()
    for h,arms in counts.items():
        for unit,c in arms.items():
            if not c:
                require(h=="5" and frame["totals"][h]["lines"]==0,"empty represented hand")
                continue
            f=out/f"hand{h}_{unit}.json.gz"
            expected_files.add(f.name)
            blob=f.read_bytes()
            data=json.loads(gzip.decompress(blob))
            binding=dict(hand=h,unit=unit,inventory=hash_bytes(packed(c)),gate=gate)
            require(data["binding"]==binding and hash_bytes(packed(data["payload"]))==data["sha256"],
                    "wrapped panel is misbound")
            require(set(data["payload"])=={"certificate"},"unfinished or unrecognized producer record")
            cert=data["payload"]["certificate"]
            fit=check(cert,c)
            lo,hi=fit["lower"],fit["upper"]
            decision = "compatible" if hi<=44 else "excluded" if lo>=45 else "unresolved"
            name=h+"_"+unit
            panels[name]=dict(occurrences=sum(c.values()),types=len(c),roles=fit["widths"],width=[lo,hi],
                              decision=decision,compatible_by_size=(len(c)+2)//3 + 1<=44)
            proofs[name]=dict(**panels[name],volume_lower=fit["volume_lower"],charge=fit["charge"],
                              inventory_sha256=binding["inventory"],compressed_certificate_sha256=hash_bytes(blob),
                              checked_split_count=len(cert["cuts"]))
    require({p.name for p in out.glob("hand*.json.gz")}==expected_files and len(expected_files)==8,
            "unexpected panel checkpoint set")
    represented={}
    for u in ["raw","compound"]:
        statuses=[panels[h+"_"+u]["decision"] for h in "1234"]
        represented[u]=("compatible" if all(s=="compatible" for s in statuses)
                        else "excluded" if any(s=="excluded" for s in statuses) else "unresolved")
    comparison=dict(gate=gate,hand5="unassessable",represented_hands=represented,panels=panels)
    summary=(out/"direct_bounds.json").read_bytes()
    require(json.loads(summary)==comparison and summary==packed(comparison),"recorded summary differs")
    result=dict(gate=gate,represented_hands=represented,hand5="unassessable",panels=proofs,
                physical_lines=len(frame["hands"]),by_page=len(frame["by_page"]),
                summary_sha256=hash_bytes(summary),replay_mismatches=0)
    payload=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    save=out/"independent_audit.json"
    if save.exists():
        require(save.read_bytes()==payload,"prior independent audit differs")
    else:
        with save.open("xb") as stream:
            stream.write(payload)
    print(hash_bytes(payload))


if __name__=="__main__":
    run()
