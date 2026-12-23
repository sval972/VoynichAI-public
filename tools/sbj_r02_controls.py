"""E2367 amended controls, exclusively synthetic windows; exact per-leaf grades."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
from statistics import mean
import re
import unicodedata
from zipfile import ZipFile

from tools.sbj_calibration import ARCHIVE, eligible_panel, grade, readings, similarity
from tools.sbj_gap_panel import comparison_cases, eligible, panel
from tools.sbj_opportunity import ROOT

RAW = ROOT/"literature/raw/RIME_CANTONESE/jyut6ping3.chars.dict.yaml"
RESULT = ROOT/"results/E2367/r02_calibration.json"


def hashed(*parts):
    return int.from_bytes(sha256("|".join(map(str,parts)).encode()).digest(),"big")


def variants(chars,field,base):
    found=defaultdict(set)
    def add(ch,s):
        val=re.sub("[^a-z]","",unicodedata.normalize("NFD",s.lower()))
        if ch in chars and val and val!=base[ch]:
            found[ch].add(val)
    if field=="kCantonese":
        if sha256(RAW.read_bytes()).hexdigest()!="9b053a594c80eae76545bcdd83239884a49b1ba48b89ca0ab9e8daac79f33013":
            raise ValueError("Changed alternative source")
        for line in RAW.read_text(encoding="utf-8").splitlines():
            col=line.split("\t")
            if len(col)>=2 and len(col[0])==1 and re.fullmatch("[a-z]+[1-6]",col[1]):
                add(ord(col[0]),col[1])
    else:
        with ZipFile(ARCHIVE) as z:
            for line in z.read("Unihan_Readings.txt").decode().splitlines():
                col=line.split("\t")
                if len(col)==3 and col[1] in ("kHanyuPinyin","kXHC1983"):
                    ch=int(col[0][2:],16)
                    if ch in chars:
                        for loc in col[2].split():
                            for pronunciation in loc.split(":")[-1].split(","):
                                add(ch,pronunciation)
    return {k:sorted(v) for k,v in found.items()}


def render_sounds(groups,field,base,alt,seed):
    result={}
    for entry,(m,gaps) in groups.items():
        for g,gap in enumerate(gaps):
            sounds=[]
            for i,ch in enumerate(gap):
                choice=0 if seed is None else hashed("R02","reading",field,seed,entry,g,i)
                v=alt.get(ch,[])
                sounds.append(v[(choice//2)%len(v)] if v and choice%2 else base[ch])
            result[entry,g]=(m["split"],sounds)
    return result


def render(sounds,mode,seed):
    result={}
    for (entry,g),(split,seq) in sounds.items():
        ordered=seq
        if split=="validation":
            if mode=="left":
                ordered=seq[1:]+seq[:1]
            elif mode=="right":
                ordered=seq[-1:]+seq[:-1]
            elif mode=="shuffle":
                order=sorted(range(len(seq)),key=lambda i:hashed("R02","shuffle",seed,entry,g,i))
                ordered=[seq[i] for i in order]
        tape="".join(ordered)
        n=len(seq)
        padded="."*18+tape+"."*18
        for i in range(n):
            c=((len(tape)+1)*(2*i+1)+n+1)//(2*(n+1))
            result[entry,g,i]=padded[c:c+36]
    return result


def alternatives(groups,excluded,cases):
    t,_=eligible(groups,excluded)
    stock=sorted(r for items in t.values() for r in items)
    def attr(r):
        e,g,i,j,_,_=r
        seq=groups[e][1][g]
        return F(2*i+1,2*len(seq)),seq[j],set(seq[max(0,i-1):i]+seq[i+1:i+2])
    pools=[]
    for target,refs in cases:
        _,mirror,neighbors=attr(target)
        row=[]
        for s in refs:
            pos=attr(s)[0]
            allowed=[]
            for r in stock:
                phi,m,nh=attr(r)
                if (r[5]!=s[5] or r[4]==target[4] or (phi<F(1,2))!=(pos<F(1,2)) or
                        abs(phi-pos)>F(1,8) or mirror==m or nh&neighbors):
                    continue
                allowed.append((abs(phi-pos),r))
            pool=[r for _,r in sorted(allowed)[:5]]
            if not pool:
                raise ValueError("Empty matched pool")
            row.append(pool)
        pools.append(row)
    return pools


def delta(r,s,w):
    a,b=(w[r[0],r[1],i] for i in r[2:4])
    x,y=(w[s[0],s[1],i] for i in s[2:4])
    return similarity(x,a)-similarity(x,b)-similarity(y,a)+similarity(y,b)


def baseline(cases,pools,w):
    observed=grade(cases,w)
    side=defaultdict(list)
    for r,refs in cases:
        for s in refs:
            same=(r[2]<r[3])==(s[2]<s[3])
            side["same" if same else "opposite"].append(delta(r,s,w))
    hist=Counter()
    supports=0
    for d in range(1024):
        chosen=[]
        for i,((r,refs),row) in enumerate(zip(cases,pools,strict=True)):
            chosen.append((r,[opts[hashed("R02","baseline",d,i,j)%len(opts)] for j,opts in enumerate(row)]))
        result=grade(chosen,w)
        hist[F(result["overall"])]+=1
        supports+=result["support"]
    cutoff=sorted(hist.elements())[972]
    return dict(distribution={str(k):v for k,v in sorted(hist.items())},supports=supports,p95=str(cutoff),
                side={k:[len(v),str(F(sum(v),len(v)))] for k,v in side.items()},
                passes=(F(observed["overall"])>cutoff and sum(side["opposite"])>0))


def trial(cases,sounds,mode,seed):
    result=grade(cases,render(sounds,mode,seed))
    # Save every case credit, allowing independent verification of all leaf-weighted decisions.
    return [result["overall"],result["support"],[r["credit"] for r in result["rows"]]]


def run():
    groups,excluded=panel()
    cases=comparison_cases(groups,excluded)
    pools=alternatives(groups,excluded,cases)
    chars={ch for _,gs in groups.values() for gap in gs for ch in gap}
    panels={}
    for field in ("kMandarin","kCantonese"):
        base=readings(chars,field)
        alt=variants(chars,field,base)
        fixed=render_sounds(groups,field,base,alt,None)
        pos=baseline(cases,pools,render(fixed,"correct",0))
        fixed_trials={mode:trial(cases,fixed,mode,0) for mode in ("correct","left","right")}
        families=defaultdict(list)
        for seed in range(200):
            varied=render_sounds(groups,field,base,alt,seed)
            families["fixed_shuffle"].append(trial(cases,fixed,"shuffle",seed))
            for mode in ("correct","left","right","shuffle"):
                families["variant_"+mode].append(trial(cases,varied,mode,seed))
        rates={k:sum(t[1] for t in trials) for k,trials in families.items()}
        passed=(fixed_trials["correct"][1] and not fixed_trials["left"][1] and not fixed_trials["right"][1]
                and pos["passes"] and rates["variant_correct"]>=160
                and all(v<=10 for k,v in rates.items() if k!="variant_correct"))
        panels[field]=dict(affected_types=len(alt),positional=pos,fixed=fixed_trials,rates=rates,
                           trials=families,passes=passed)
        print(field,rates,"position-matched 95th percentile",pos["p95"],"pass",passed,flush=True)
    raw=(json.dumps(panels,separators=(",",":"),sort_keys=True)+"\n").encode()
    if RESULT.exists() and RESULT.read_bytes()!=raw:
        raise ValueError("Revised calibration would change")
    RESULT.write_bytes(raw)


if __name__=="__main__":
    run()
