"""Inspect the completed, invented-only disk receipts. Never call the study."""
from pathlib import Path
import json,hashlib
from collections import Counter

ROOT=Path("tmp/artificial-seneca-pressure-v1")
DEST=Path("results/preparation/phase1/seneca_r01_invented/rehearsal.json")
sha=lambda b:hashlib.sha256(b).hexdigest()
pack=lambda x:json.dumps(x,sort_keys=True,separators=(",",":")).encode()
domain="artificial-seneca-pressure-v1"
pins=["e78f3ed4599db677bbe60486f9e33d7d4135561a95423d095451cfa61e00d302",
      "05a97bc9cb69d7fd27a47b162475bc2cf3c839e0b38be939806414b27751c83a",
      "639ac50649716b3eddd8c17b5e13dce15248d2ec55a0a462fe30a001488b717c",
      "4f6506cf903af93e404a43e824d068a85909e30a0addcefe3b4ae2732f5aa5f9",
      "ef9975d7adff9c836446e106710805e85854b64c94f11a088469b89cb8720844"]
harness=sha(Path("tools/seneca_stress_prep.py").read_bytes())
assert harness=="b8ebfaa2a1a76809b15186cb9aa585d5610eec745bc4cadd3d3f1edcb5676501"
signature=sha(pack([domain,"0644672b87655c592ccd7c610eb5167f61a6b51989b93df92e1949455453b9fd",
                    harness,sha(Path("tools/seneca_invented_contract_check.py").read_bytes())]))
stages={}
timing={}
for stage,cpu,seal in zip(("prepare","fit","admit","forecast","audit"),(60,450,180,3150,3360),pins,strict=True):
    raw=(ROOT/(stage+".json")).read_bytes()
    assert sha(raw)==seal==(ROOT/(stage+".seal")).read_bytes().decode()
    assert (ROOT/(stage+".start")).read_bytes()==pack(dict(parent=signature,stage=stage))
    record=json.loads(raw)
    assert record["parent"]==signature and record["stage"]==stage
    signature=seal
    m=record["metrics"]
    timings=m.get("timing",[])
    assert len(timings)==(0 if stage=="prepare" else 72)
    if timings:timing[stage]=timings
    info=dict(seal=seal,cpu=record["cpu"],cap=cpu,resources=record["resources"],
              max_case=max((c["cpu"] for c in timings),default=0),prior_bytes=m["bytes"])
    assert info["cpu"]<cpu and info["max_case"]<90 and info["resources"]["peak_working_set_bytes"]<512*2**20
    stages[stage]=info
    print(stage,info["cpu"],info["max_case"],info["resources"]["peak_working_set_bytes"],info["resources"]["private_bytes"])
    if stage=="forecast":links=record["artifacts"]
total=sum(r["cpu"] for r in stages.values())
assert total<7200 and m["replayed"]==216
tags={}
for role in ("full","cycle","wrong_only","shuffled","switched","outside"):
    for i in range(1,13):
        tag=sha(pack([domain,("I" if role=="outside" else "L")+str(i),role,"opaque"]))
        tags[tag]=(role,i)
assert len(tags)==72
folder=ROOT/"invented"
for k,d in links.items():
    assert sha((folder/(k+".json")).read_bytes())==d
assert set(tags)==set(json.loads((folder/"prefix.json").read_bytes()))
roles={}
cases=[]
for j,(tag,row) in enumerate(zip(sorted(tags),m["cases"],strict=True)):
    role,idx=tags[tag]
    bankfile=folder/(tag+"fit.json")
    bank=json.loads(bankfile.read_bytes())
    resultfile=folder/(tag+"record.json")
    receipt=json.loads(resultfile.read_bytes())
    assert row["pairs"]==len(receipt["pairs"])<=94 and row["joint"]==receipt["decision"]["admitted"]
    assert row["bank_bytes"]==bankfile.stat().st_size
    assert row["forecast_bytes"]==resultfile.stat().st_size+sum(f.stat().st_size for f in (folder/tag).iterdir())<3*2**20
    for v,view in row["views"].items():
        assert view["bank"]=={n:len(d["keys"]) for n,d in bank[v]["banks"].items()}
        assert view["call"]==receipt["admissions"][v]["call"]
    info=dict(role=role,example=idx,ordinal=j+1,resources={s:t[j] for s,t in timing.items()},**row)
    cases.append(info)
for role in sorted(set(o["role"] for o in cases)):
    a=[o for o in cases if o["role"]==role]
    assert len(a)==12
    v=[i for o in a for i in o["views"].values()]
    roles[role]=dict(joint=sum(o["joint"] for o in a),pairs=max(o["pairs"] for o in a),
                     banks={k:max(r["bank"][k] for r in v) for k in ("F","L")},
                     selected=max((r["bank"][r["call"]] for r in v if r["call"]),default=None))
    print(role,roles[role])
print(m["coverage"])
v=[r for o in cases for r in o["views"].values()]
assert sum(o["joint"] for o in cases)==m["coverage"]["joint"]>=24
assert max(max(r["bank"].values()) for r in v)==1304
assert sum(o["pairs"]==94 and o["joint"] for o in cases)>=1
assert all(any(o["joint"] and all(r["unseen"]==n for r in o["views"].values()) for o in cases) for n in (2,3))
files={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in ROOT.rglob("*") if p.is_file()}
summary=dict(cpu=total,bank_bytes=sum(o["bank_bytes"] for o in cases),max_comparison=max(o["forecast_bytes"] for o in cases),
             comparison_bytes=sum(o["forecast_bytes"] for o in cases),files=len(files),tree_sha256=sha(pack(files)),
             bytes=sum((ROOT/n).stat().st_size for n in files),max_completions=max(r["completion_max"] for r in v),
             selected_size_max=max(r["bank"][r["call"]] for r in v if r["call"]))
assert summary["bank_bytes"]<32*2**20
print(summary)
output=pack(dict(test_only=True,harness=harness,stages=stages,summary=summary,roles=roles,
                 cases=cases,coverage=m["coverage"],replayed=m["replayed"]))+b"\n"
if DEST.exists():assert DEST.read_bytes()==output
else:
    with DEST.open("xb") as f:f.write(output)
print("digest",sha(output))
