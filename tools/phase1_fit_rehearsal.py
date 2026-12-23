"""External small-book setting rehearsal; no manuscript data path."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import chain
import json
from pathlib import Path
from random import Random
import re
import subprocess
from statistics import mean
from time import monotonic
from src.statistics.campaign_books import WORKS,plaintext
from src.statistics.campaign_calibration import delta
from src.statistics.campaign_generators import ROOT,check,script_line,Naibbe
from src.statistics.campaign_panel import summarize
from src.statistics.campaign_rivals import Grille,CoordinateCode
from tools.phase1_fitted_setting_support import stages

BASE=Path("results/preparation/phase1/fit_rehearsal")
SCALES={1:1,2:1,3:1,4:1,5:.2,6:.05,7:.05,8:.1,10:1,11:1}
FAMS=tuple(stages())


def timm(seed,setting):
    base=ROOT/"results/E026/v1"
    manifest=json.loads((base/"manifest.json").read_bytes())
    old,=[p for p in manifest["processes"] if p["name"]=="primary_19"]
    cmd=old["command"]
    check(Path(cmd[0]),manifest["toolchain"][Path(cmd[0]).as_posix()])
    classes=Path(cmd[cmd.index("-cp")+1])
    hashes={ROOT/p:h for p,h in manifest["artifacts"].items() if p.startswith("data/processed/E026/v1/primary/classes/")}
    assert hashes and set(classes.rglob("*.class"))==set(hashes)
    for p,h in hashes.items():
        check(p,h)
    folder=ROOT/"tmp/phase1_fit_java"/f"{seed}_{setting}"
    folder.mkdir(parents=True,exist_ok=False)
    (folder/"generate").mkdir()
    original=base/"primary_19/conf.properties"
    check(original,manifest["artifacts"][original.relative_to(ROOT).as_posix()])
    config=original.read_text(encoding="utf8")
    for name,v in (("text.lines_to_create",66),("method.random.pseudo.seed",seed),("method.morph.reuse_last.probability",setting)):
        config,n=re.subn("^"+re.escape(name)+"=.*$",name+"="+str(v),config,flags=re.M)
        assert n==1
    (folder/"conf.properties").write_text(config,encoding="utf8")
    subprocess.run(cmd,cwd=folder,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True,timeout=35)
    lines=[s.split() for s in (folder/"generate/generated_text.txt").read_text(encoding="utf8").splitlines()
           if s.strip() and not s.startswith("#")]
    assert len(lines)==66
    return list(chain.from_iterable(lines[1:]))


def generate(family,setting,words,seed):
    if family=="timm":
        return timm(seed,setting)
    if family=="grille":
        g=Grille(seed)
        result=[]
        while len(result)<128:
            length=0
            while length<55:
                for _ in range(500):
                    w=g.draw()
                    if setting=="allow" or not result or w!=result[-1]:
                        break
                else:
                    raise RuntimeError("grille stalled")
                length+=len(w)+int(length>0)
                result.append(w)
            g.end_line()
        return result
    rng=Random(seed)
    enc=Naibbe(seed) if family=="naibbe" else None
    if enc:
        deck,r=setting
        enc.env["RESPACING"]=r
    result=[]
    for j in range(0,len(words),8):
        s=" ".join(words[j:j+8])
        if enc:
            e=enc.env
            emitted=e["encrypt_naibbe"](e["clean_line"](s),enc.tables,enc.mapping,use_78=deck==78)
            result.extend(e["respace_line"](" ".join(emitted),e["SPACE_REMOVAL_RATE"]).split())
        elif family=="coordinate":
            result.extend(CoordinateCode().line(s))
        else:
            result.extend(script_line(s,family,rng))
    return result


def profile(words):
    if len(words)<128:
        return None
    pair=[]
    for lo in (0,64):
        stats=summarize([("external",words[i:i+8]) for i in range(lo,lo+64,8)])["statistics"]
        pair.append({j:stats[j] for j in SCALES})
    return pair


def distance(a,b):
    if a is None or b is None:
        return None
    vals=[delta(j,a[j],b[j]) for j in SCALES]
    return mean(v/s for v,s in zip(vals,SCALES.values())) if None not in vals else None


def measure(panel,bank):
    if panel is None or any(p is None for vs in bank.values() for p in vs):
        return None
    rates={}
    for setting,vs in bank.items():
        halves=[]
        for k in (0,1):
            vals=[distance(p[k],panel[k]) for p in vs]
            if None in vals:
                return None
            halves.append(mean(vals))
        rates[setting]=halves
    order=sorted(rates,key=lambda s:rates[s][0])
    if len(order)>1 and rates[order[0]][0]==rates[order[1]][0]:
        return None
    return order[0],rates[order[0]][1]


def choose(vals,bands):
    if any(v is None or bands[f] is None for f,v in vals.items()):
        return None
    order=sorted(vals,key=lambda f:vals[f][1])
    f=order[0]
    if vals[f][1]>bands[f] or vals[order[1]][1]-vals[f][1]<=.05:
        return None
    return f


def save(path,obj):
    path.write_bytes((json.dumps(obj,sort_keys=True,indent=2)+"\n").encode())


def one_rotation(index,works,deadline):
    parameters=stages()
    references={m:{f:defaultdict(list) for f in FAMS} for m in ("default","fitted")}
    calibration=defaultdict(list)
    blind={}
    key={}
    used={}
    for stage,n,offset,work in zip(("reference","calibration","held"),(12,6,10),(0,12,18),works):
        raw=plaintext(work)
        for i in range(n):
            seed=6000+index*40+offset+i
            lo=152*(offset+i)
            assert lo+152<=len(raw)//2
            words=raw[lo:lo+152]
            for family in (*FAMS,*(("delete",) if stage!="reference" else ())):
                opts=parameters.get(family,["fixed"])
                fit=opts[:3] if family in ("timm","naibbe") else opts
                candidate=fit[i%len(fit)] if stage!="held" else (opts[-1] if i>=5 else opts[0])
                settings=[(candidate,"fitted"),(opts[0],"default")] if stage=="reference" else [(candidate,None)]
                for setting,mode in settings:
                    if monotonic()>deadline:
                        raise TimeoutError("six-minute cap; keep completed rotation")
                    name=json.dumps(setting)
                    sig=family,name,seed
                    if sig not in used:
                        used[sig]=profile(generate(family,setting,words,seed))
                    value=used[sig]
                    if stage=="reference":
                        references[mode][family][name].append(value)
                    elif stage=="calibration":
                        calibration[family].append(value)
                    else:
                        ident=sha256(f"trial|{index}|{family}|{i}".encode()).hexdigest()[:16]
                        blind[ident]=value
                        key[ident]=[family,name,i]
    predictions={}
    for mode,roster in references.items():
        bands={}
        for family,bank in roster.items():
            own=[measure(p,bank) for p in calibration[family]]
            bands[family]=max(v[1] for v in own)+.02 if None not in own else None
        for h,p in sorted(blind.items()):
            vals={f:measure(p,bank) for f,bank in roster.items()}
            calls={drop:choose({f:v for f,v in vals.items() if f!=drop},bands) for drop in ("none",*FAMS)}
            predictions[mode,h]=dict(calls=calls,measured=vals,bands=bands)
    calls_file=BASE/f"calls_{index}.json"
    save(calls_file,{"/".join(k):v for k,v in predictions.items()})
    committed=sha256(calls_file.read_bytes()).hexdigest()
    rows=[]
    for (mode,h),v in predictions.items():
        f,setting,i=key[h]
        selected=v["measured"].get(f)
        rows.append(dict(mode=mode,family=f,rep=i,truth=setting,selected=selected[0] if selected else None,
                         present=v["calls"]["none"] if f!="delete" else None,
                         absent=v["calls"][f if f!="delete" else "none"]))
    return dict(works=works,hash=committed,rows=rows,unique_generated=len(used),
                insufficient=sum(v is None for v in used.values()))


if __name__=="__main__":
    BASE.mkdir(parents=True,exist_ok=False)
    start=monotonic()
    for i,ws in enumerate(((WORKS[0],WORKS[2],WORKS[3]),(WORKS[3],WORKS[1],WORKS[0]))):
        if monotonic()-start>360:
            raise TimeoutError("small-book time cap")
        result=one_rotation(i,ws,start+360)
        save(BASE/f"result_{i}.json",result)
        print(i,result["unique_generated"],result["insufficient"],round(monotonic()-start,1),flush=True)
