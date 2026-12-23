"""Reconstruct amended synthetic panels independently and compare each stored credit."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata
from zipfile import ZipFile
from tools.sbj_transfer_audit import load_panel,longest,avg,ROOT

RESULT=ROOT/"results/E2367/r02_calibration.json"
distance=lru_cache(maxsize=16000)(longest)


def read_vocab(field,chars):
    types=defaultdict(set)
    base={}
    def plain(x):
        return "".join(c for c in unicodedata.normalize("NFD",x.lower()) if "a"<=c<="z")
    with ZipFile(ROOT/"literature/raw/UNIHAN_17/Unihan.zip") as z:
        for line in z.read("Unihan_Readings.txt").decode().splitlines():
            if not line.startswith("U+"):
                continue
            code,kind,reading=line.split("\t")
            ch=int(code[2:],16)
            if ch not in chars:
                continue
            if kind==field:
                base[ch]=plain(reading.split()[0])
            if field=="kMandarin" and kind in {"kXHC1983","kHanyuPinyin"}:
                for word in reading.split():
                    types[ch].update(map(plain,word.partition(":")[2].split(",")))
    if field=="kCantonese":
        lines=(ROOT/"literature/raw/RIME_CANTONESE/jyut6ping3.chars.dict.yaml").read_text(encoding="utf8").splitlines()
        for line in lines:
            m=re.fullmatch(r"(.)\t([a-z]+)[1-6](?:\t[^\t]*)?",line)
            if m and ord(m[1]) in chars:
                types[ord(m[1])].add(m[2])
    if set(base)!=chars or not all(base.values()):
        raise ValueError("Required reading missing")
    return base,{ch:sorted(v-{base[ch],""}) for ch,v in types.items() if v-{base[ch],""}}


def digest(*parts):
    return sha256("|".join(str(p) for p in parts).encode("utf8")).digest()


def make_windows(parts,field,base,alts,seed,mode,permutation_seed):
    w={}
    for name,(meta,segments) in parts.items():
        for g,chars in enumerate(segments):
            words=[]
            for i,ch in enumerate(chars):
                b=0 if seed is None else int(digest("R02","reading",field,seed,name,g,i).hex(),16)
                if b&1 and ch in alts:
                    words.append(alts[ch][(b>>1)%len(alts[ch])])
                else:
                    words.append(base[ch])
            if meta["split"]=="validation":
                if mode=="right": words=words[-1:]+words[:-1]
                elif mode=="left": words=words[1:]+words[:1]
                elif mode=="shuffle":
                    words=[v for _,v in sorted((digest("R02","shuffle",permutation_seed,name,g,i),v)
                                                for i,v in enumerate(words))]
            stream="".join(words)
            for i in range(len(words)):
                k=int(F(2*i+1,2)*F(len(stream)+1,len(words)+1)+F(1,2))
                w[name,g,i]=("."*18+stream+"."*18)[k:k+36]
    return w


def inventory(parts,excluded):
    subsets=defaultdict(list)
    for name,(meta,gaps) in sorted(parts.items()):
        for g,chars in enumerate(gaps):
            for i,ch in enumerate(chars):
                j=len(chars)-i-1
                if abs(j-i)>2 and ch!=chars[j] and ch not in excluded:
                    subsets[meta["split"]].append((name,g,i,j,ch,meta["folio"]))
    def attr(r):
        name,g,i,j,_,_=r
        v=parts[name][1][g]
        return ({v[z] for z in [i-1,i+1] if 0<=z<len(v)},v[j],F(2*i+1,2*len(v)))
    cases=[];pools=[]
    for t in subsets["validation"]:
        neighbors,mir,_=attr(t)
        allowed=[r for r in subsets["train"] if not (attr(r)[0]&neighbors) and mir!=attr(r)[1]]
        true=[r for r in allowed if r[4]==t[4]]
        if not true:continue
        cases.append((t,true))
        choices=[]
        for r in true:
            z=attr(r)[2]
            c=[(abs(attr(s)[2]-z),s) for s in allowed if r[5]==s[5] and s[4]!=t[4]
               and ((s[2]<s[3])==(r[2]<r[3])) and abs(attr(s)[2]-z)<=F(1,8)]
            choices.append([s for _,s in sorted(c)[:5]])
        pools.append(choices)
    if len(cases)!=24 or sum(len(v) for _,v in cases)!=41:
        raise ValueError("Amended panel mismatch")
    return cases,pools


def margin(t,r,w):
    tn,tg,i,j,*_=t
    rn,rg,k,l,*_=r
    return (distance(w[tn,tg,i],w[rn,rg,k])+distance(w[tn,tg,j],w[rn,rg,l])
            -distance(w[tn,tg,i],w[rn,rg,l])-distance(w[tn,tg,j],w[rn,rg,k]))


def summarize(cases,credits):
    grouped=defaultdict(list)
    for (t,_),credit in zip(cases,credits,strict=True):
        grouped[t[5],t[0],t[1]].append(credit)
    for lev in (2,1):
        reduced=defaultdict(list)
        for k,v in grouped.items():
            reduced[k[:lev]].append(avg(v))
        grouped=reduced
    leaves=[avg(v) for v in grouped.values()]
    overall=avg(leaves)
    omit=[(sum(leaves)-x)/(len(leaves)-1) for x in leaves]
    support=(overall*3>=2 and min(leaves)*2>=1 and sum(v*2>1 for v in leaves)>=4 and min(omit)*5>=3)
    return str(overall),support


def audit_trial(cases,delta):
    credits=[]
    for t,refs in cases:
        by_leaf=defaultdict(list)
        for r in refs:by_leaf[r[5]].append(delta(t,r))
        m=avg(avg(v) for v in by_leaf.values())
        credits.append(F(1+(m>0)-(m<0),2))
    return [*summarize(cases,credits),list(map(str,credits))]


def run():
    result=json.loads(RESULT.read_bytes())
    parts,excluded=load_panel()
    cases,pools=inventory(parts,excluded)
    chars={ch for _,seq in parts.values() for gap in seq for ch in gap}
    for field,data in result.items():
        base,alts=read_vocab(field,chars)
        if len(alts)!=data["affected_types"]:
            raise ValueError("Alternative-reading coverage mismatch")
        def compute(seed,mode,ps):
            w=make_windows(parts,field,base,alts,seed,mode,ps)
            return audit_trial(cases,lambda t,r:margin(t,r,w))
        for mode,trial in data["fixed"].items():
            if compute(None,mode,0)!=trial: raise ValueError("Fixed mode "+mode)
        for key,rows in data["trials"].items():
            group,mode=key.split("_")
            if len(rows)!=200: raise ValueError("Missing seeds")
            for i,trial in enumerate(rows):
                if compute(None if group=="fixed" else i,mode,i)!=trial:
                    raise ValueError(f"Trial mismatch {field} {key} {i}")
            if sum(r[1] for r in rows)!=data["rates"][key]:raise ValueError("Family total")
        w=make_windows(parts,field,base,alts,None,"correct",0)
        get=lru_cache(None)(lambda t,r:margin(t,r,w))
        dist=Counter();support=0
        for d in range(1024):
            alternative=[]
            for i,((t,_),options) in enumerate(zip(cases,pools,strict=True)):
                refs=[row[int(digest("R02","baseline",d,i,j).hex(),16)%len(row)] for j,row in enumerate(options)]
                alternative.append((t,refs))
            overall,verdict,_=audit_trial(alternative,get)
            dist[overall]+=1;support+=verdict
        by_side=defaultdict(list)
        for t,refs in cases:
            for r in refs:
                by_side["same" if (t[2]<t[3])==(r[2]<r[3]) else "opposite"].append(get(t,r))
        p95=sorted(map(F,dist.elements()))[972]
        passed=F(data["fixed"]["correct"][0])>p95 and avg(by_side["opposite"])>0
        bench=dict(distribution=dict(dist),supports=support,p95=str(p95),passes=passed,
                   side={k:[len(v),str(avg(v))] for k,v in by_side.items()})
        if bench!=data["positional"]: raise ValueError("Baseline mismatch")
        rates=data["rates"]
        qualifies=(passed and data["fixed"]["correct"][1] and not any(data["fixed"][k][1] for k in ("left","right"))
                   and rates["variant_correct"]>=160 and max(v for k,v in rates.items() if k!="variant_correct")<=10)
        if qualifies!=data["passes"]:raise ValueError("Release mismatch")
        print(field,"1003 panels and 1024 baseline draws matched; calibration pass =",qualifies,flush=True)


if __name__=="__main__":
    run()
