"""Frozen aggregate-only transport of E2327 within the standing reused-EVA grant."""
from collections import defaultdict
import argparse
import gzip
import hashlib
import json
import re
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import all_fit_near_scope as scope
from tools.profile_cell_runner import install_guard
from src.statistics import adjacent_line_inheritance as study

PREP="results/preparation/20261123_adjacent_inheritance_transport"
SPEC="experiments/E2328_ADJACENT_INHERITANCE_TRANSPORT.md"
APP="data/metadata/E2328_standing_authority_application.json"
GRANT="data/metadata/standing_reused_EVA_VAL_authority_20261031.json"
SPLIT="data/metadata/folio_split.json"
META={GRANT:"5d17d4361059dc8c4b91e6726579e27c84f56c5a8743c95d97c8e459c10ba18b",SPLIT:"8bbc9d6aa1cb718e4f18b1af2ad3a07368d9aa0542d95e99d318ace087c5006e"}
GEOMETRY={"ZL_EVA":(307,2022,10962),"IT_EVA":(702,5130,26562)}
MODULES=(SPEC,"tools/run_adjacent_inheritance_transport.py","tools/all_fit_near_scope.py","tools/E1151_oracle.py",
         "src/statistics/noninitial_transport.py","src/statistics/adjacent_line_inheritance.py",
         "src/statistics/native_phase_cycles.py","tools/profile_cell_runner.py")


def encode(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def save(path,obj):
    with path.open("xb") as f:
        f.write(encode(obj))


def evaluate(records,audit):
    pages = defaultdict(dict)
    for row in records:
        page = row["page"]
        physical = re.fullmatch(re.escape(page) + r"\.([0-9]+)", row["locus"])
        words = row["text"].split(" ")
        assert all(w.isascii() and w.isalpha() and w.islower() for w in words)
        if physical and len(words) >= 4:
            index = int(physical[1])
            assert index not in pages[row["group"],page]
            pages[row["group"],page][index] = words
    counts = defaultdict(lambda: [0,0,0])
    for (group,page), lines in sorted(pages.items()):
        for number,donor in sorted(lines.items()):
            if number % 2 == 0 or number+1 not in lines:
                continue
            target = lines[number+1]
            masks = [(1 << len(target))-1]
            masks.extend(sum(1 << j for j,y in enumerate(target) if study.near(x,y)) for x in donor)
            result = study.direct(masks, len(target)) if audit else study.forward(masks)
            entry = counts[group]
            entry[0] += 1
            entry[1] += len(target)
            entry[2] += result
    values = [maxcopy/n for _,n,maxcopy in counts.values()]
    mean = sum(values)/len(values) if values else None
    upper = max([mean,*((sum(values)-v)/(len(values)-1) for v in values)]) if len(values)>1 else mean
    totals = [sum(x[i] for x in counts.values()) for i in range(3)]
    support = len(values)>=12 and totals[1]>=150
    return dict(groups=len(values), pairs=totals[0], words=totals[1], maximum=totals[2],
                equal_group=mean, omission_max=upper, support=support, distributed=bool(support and upper<.5),
                certificate_commitment=hashlib.sha256(encode(dict(counts))).hexdigest())


def run(phase,freeze,owned):
    audit=phase=="auditor"
    if owned:
        base=ROOT/PREP/owned
        spec=json.loads((base/"spec.json").read_bytes())
        paths={v:(base/(v+".gz")).relative_to(ROOT).as_posix() for v in scope.VIEWS}
        assert not set(spec["sources"].values()) & set(scope.SOURCES.values())
        grant,split=[(base/(n+".json")).relative_to(ROOT).as_posix() for n in ("grant","split")]
        meta=spec["metadata"]
        out=base/"out"
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        for n in MODULES:
            assert (ROOT/n).read_bytes()==subprocess.check_output(["git","show",freeze+":"+n])
        bound=subprocess.check_output(["git","show",freeze+":"+APP])
        meta={**META,APP:hashlib.sha256(bound).hexdigest()}
        grant,split=GRANT,SPLIT
        paths={v:next(k for k in scope.SOURCES if "/"+v+"/" in k) for v in scope.VIEWS}
        out=ROOT/"results/E2328"
        spec={"sources":scope.SOURCES}
    out.mkdir(parents=True,exist_ok=True)
    allow=set()
    install_guard(SPEC,out,allow,set())
    assert not list(out.glob("*failure.json"))
    if audit:
        parent=json.loads((out/"producer_receipt.json").read_bytes())
        assert parent["freeze"]==freeze and parent["status"]=="PASS"
    start=time.monotonic()
    save(out/(phase+"_started.json"),dict(freeze=freeze))
    admitted=[]
    try:
        with (out/(phase+"_admissions.jsonl")).open("xb") as log:
            def read(name,digest,role):
                assert name not in admitted
                log.write(encode(dict(path=name,sha256=digest,role=role))+b"\n")
                log.flush()
                admitted.append(name)
                p=ROOT/name
                allow.add(p)
                try: raw=p.read_bytes()
                finally: allow.remove(p)
                assert hashlib.sha256(raw).hexdigest()==digest
                return raw
            g=json.loads(read(grant,meta[grant],"ROLE_METADATA"))
            s=json.loads(read(split,meta[split],"ROLE_METADATA"))
            if not owned:
                app=json.loads(read(APP,meta[APP],"STANDING_APPLICATION"))
                assert scope.authority(app,g)
                assert app["study"]=="E2328" and app["not_a_new_human_reply"] and app["standing_grant_sha256"]==meta[grant]
            assert len(g["groups"])==17 and len(g["pages"])==34
            summaries={}
            for view,path in paths.items():
                raw=read(path,spec["sources"][path],"INVENTED" if owned else scope.TAG)
                assert len(raw)<16*1024**2
                body=gzip.decompress(raw)
                assert len(body)<64*1024**2
                rows,coverage=scope.project_records(body,g,s,audit)
                assert coverage["groups"]==sorted(g["groups"])
                assert tuple(coverage[k] for k in ("records","words","glyphs"))==GEOMETRY[view]
                summaries[view]=evaluate(rows,audit)
                summaries[view]["coverage"]=coverage
                del body,raw,rows
                assert time.monotonic()-start<180
        answer=dict(views=summaries,transport=all(v["distributed"] for v in summaries.values()),
                    role="INVENTED" if owned else scope.TAG,independent_confirmation=False)
        if owned:
            assert answer["transport"]==(owned=="conflict")
        digest=hashlib.sha256(encode(answer)).hexdigest()
        save(out/(phase+"_aggregate.json"),answer)
        if audit:
            assert parent["sha256"]==digest
            assert (out/"producer_aggregate.json").read_bytes()==encode(answer)
        receipt=dict(status="PASS",sha256=digest,freeze=freeze,seconds=round(time.monotonic()-start,2),
                     admissions=len(admitted),protected_reads=0 if owned else 2)
        save(out/(phase+"_receipt.json"),receipt)
        print(receipt)
    except BaseException as error:
        save(out/(phase+"_original_failure.json"),dict(error_type=type(error).__name__,admissions=admitted,unused_passes_retired=True))
        raise


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor"))
    parser.add_argument("--freeze",default="invented")
    parser.add_argument("--owned",choices=("compatible","conflict"))
    args=parser.parse_args()
    run(args.phase,args.freeze,args.owned)
