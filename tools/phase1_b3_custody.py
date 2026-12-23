"""Prepare anonymous offers and seal calls. The stateless reader never receives the bridge."""
from collections import defaultdict
from hashlib import sha256
import hmac
import json
from pathlib import Path
import secrets

from src.statistics.campaign_scoring import FULL,REDUCED
from tools.phase1_b3_books import canonical
from tools.phase1_b3_offers import read_one,train
from tools.phase1_fitted_setting_support import stages

FAMILIES=tuple(sorted(stages()))
WORKS=("Virgil","Vitruvius","Dante","Manzoni")
PANELS={"full":FULL,"reduced":REDUCED}


def store(path,obj):
    data=canonical(obj)
    if path.exists():
        if path.read_bytes()!=data:raise ValueError("conflicting checkpoint: "+path.name)
    else:
        temp=path.with_suffix(path.suffix+".partial")
        # Incomplete writes never serve as sealed outputs or inputs.
        with temp.open("wb") as file:
            file.write(data)
            file.flush()
            import os
            os.fsync(file.fileno())
        temp.replace(path)
    return sha256(data).hexdigest()


def secret(directory):
    p=directory/"handle_salt.bin"
    if not p.exists():
        with p.open("xb") as out:out.write(secrets.token_bytes(32))
    key=p.read_bytes()
    if len(key)!=32:raise ValueError("incomplete private handle salt")
    return key


def handle(key,*fields):
    return hmac.new(key,canonical(fields),"sha256").hexdigest()[:24]


def setting(family,stage,i):
    opts=stages().get(family,["matched"])
    fitted=opts[:3] if family in ("timm","naibbe") else opts
    if stage in ("reference","band"):return fitted[i%len(fitted)]
    return opts[0] if i<5 else opts[-1]


def schedule(plan):
    rows=[]
    for work in WORKS:
        stage=plan["roles"][work]
        for i,seed in enumerate(plan["stage_seeds"][work]):
            for family in (*FAMILIES,*(("delete",) if stage!="reference" else ())):
                value=setting(family,stage,i)
                opts=stages().get(family,["matched"])
                values=[value,opts[0]] if stage=="reference" and value!=opts[0] else [value]
                for v in values:
                    s=json.dumps(v,separators=(",",":"))
                    # These three renderers have no dependence on the random draw.
                    effective=None if family in ("plain","abbreviate","coordinate") else seed
                    sig=sha256(canonical([work,family,v,effective])).hexdigest()
                    rows.append(dict(work=work,stage=stage,index=i,seed=seed,family=family,setting=v,s=s,
                                     sig=sig,fitted=v==value,fixed=v==opts[0]))
    return rows


def arms(family,i,work):
    if family=="delete":return {"deletion":FAMILIES}
    rivals=tuple(f for f in FAMILIES if f!=family)
    # Each rival is omitted once among indices 0-4 and once among 5-9.
    wrong=rivals[(i+FAMILIES.index(family)+int(work=="Manzoni"))%5]
    return {"full":FAMILIES,"true_absent":rivals,"wrong_absent":tuple(f for f in FAMILIES if f!=wrong)}


def selected_bank(rows,profiles,mode,roster,w,version):
    bank={f:defaultdict(list) for f in roster};cal={f:[] for f in roster}
    for r in rows:
        f=r["family"]
        if f not in bank or r["stage"]=="challenge":continue
        p=profiles.get(r["sig"])
        v=p["profiles"][w][version] if p is not None else None
        if r["stage"]=="band":cal[f].append(v)
        elif r[mode]:bank[f][r["s"]].append(v)
    return bank,cal


def issue(query,banks,model,w,panel,key,ident):
    ids={f:handle(key,ident,"candidate",f) for f in banks}
    sids={f:{s:handle(key,ident,"setting",f,s) for s in b} for f,b in banks.items()}
    # The retained training arrays are summaries. All project names and setting
    # strings are replaced and presentation order is independent of source order.
    clean={u:dict(sorted((sids[f][s],v) for s,v in banks[f].items())) for f,u in ids.items()}
    clean=dict(sorted(clean.items()))
    anon_model=(model if "fault" in model else
                {**model,"bands":{ids[f]:band for f,band in model["bands"].items()}})
    call=read_one(query,clean,anon_model,w,panel)
    return call,dict(candidates={u:f for f,u in ids.items()},
                     settings={ids[f]:{u:s for s,u in group.items()} for f,group in sids.items()})


def score(rows,profiles,directory,*,practice=False):
    directory.mkdir(parents=True,exist_ok=True)
    key=secret(directory)
    calls={};joins={};models={}
    for r in rows:
        if r["stage"]!="challenge":continue
        source=profiles.get(r["sig"])
        for arm,roster in arms(r["family"],r["index"],r["work"]).items():
            for w in ("IT","ZL"):
                for panel,d in PANELS.items():
                    for ver in ("joint","original"):
                        for mode in ("fixed","fitted"):
                            k=roster,w,panel,ver,mode
                            if k not in models:
                                b,c=selected_bank(rows,profiles,mode,roster,w,ver)
                                models[k]=b,train(b,c,w,d)
                            banks,model=models[k]
                            query=source["profiles"][w][ver] if source else None
                            ident=handle(key,r["work"],r["family"],r["index"],arm,w,panel,ver,mode)
                            assert ident not in calls
                            calls[ident],bridge=issue(query,banks,model,w,panel,key,ident)
                            joins[ident]=dict(**bridge,work=r["work"],truth=r["family"],index=r["index"],
                                truth_setting=r["s"],book=source["book"] if source else None,
                                arm=arm,witness=w,panel=panel,version=ver,method=mode)
    pin=store(directory/"calls.json",calls)
    # The grade bridge has no input route into read_one. Commit all calls before
    # permitting aggregate grades; preserve both commitments on interruption.
    grade_pin=store(directory/"bridge.json",joins)
    return dict(calls=pin,bridge=grade_pin,rows=len(calls),practice=practice)
