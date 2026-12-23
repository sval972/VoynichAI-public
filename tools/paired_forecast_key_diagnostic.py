"""Eight exposed positives only. Reproduce the original grade before joining the generating key."""
from collections import Counter
from hashlib import sha256
from itertools import permutations
from math import exp,fsum,log,perm
from pathlib import Path
from random import Random

import numpy as np
from tools import paired_law_practice as p
from tools.monitored_study_pass import run

OUT=Path("results/preparation/phase1/paired_forecast_key_diagnostic")
HIST_SHA="0c6504d45d254fd939c7a80bf2d7663dffae4c4269695507b0755dbc11f0a17f"


def need(ok):
    if not ok:raise ValueError("unassessable: source or replay mismatch")


def same(a,b):
    need(np.allclose(a,b,atol=1e-9,rtol=0))


def pinned(path,expected):
    raw=path.read_bytes()
    need(sha256(raw).hexdigest()==expected)
    return p.json.loads(raw)


def conditional_score(lines,key,model):
    tri,four=model
    terms=[]
    for line in lines:
        a=[int(key[v]) for v in line]
        terms.append(tri[a[0],a[1],a[2]])
        terms.extend(four[i,j,k,l] for i,j,k,l in zip(a,a[1:],a[2:],a[3:]))
    need(len(terms)==134)
    return fsum(terms)


def marginal(lines,k,seen,model):
    active=sorted({int(x) for line in lines for x in line}-set(seen))
    rest=sorted(set(range(26))-{k[i] for i in seen})
    need(perm(len(rest),len(active))<=100000)
    values=[]
    for images in permutations(rest,len(active)):
        key=list(k)
        for i,v in zip(active,images,strict=True):key[i]=v
        values.append(conditional_score(lines,key,model))
    high=max(values)
    return high+log(fsum(exp(v-high) for v in values)/len(values))


def rival_check(lock,lines,refs,lang):
    """Disjoint loops for the donor HMM and conditional probability counts."""
    prefix=lock["prefix"];donor=np.concatenate(prefix);n=len(donor)
    ends=set(np.cumsum(list(map(len,prefix)))-1)
    heads=[i for i in range(1,n) if i-1 not in ends]
    heads=np.asarray(heads)
    copy=0.
    uni=Counter();bi=Counter();tri=Counter()
    for row in prefix:
        uni.update(row);bi.update(zip(row,row[1:]));tri.update(zip(row,row[1:],row[2:]))
    prefix_pairs=Counter()
    for (x,y,z),count in tri.items():prefix_pairs[x,y]+=count
    beginnings=Counter()
    for (y,z),count in bi.items():beginnings[y]+=count
    lp=[];lu=[]
    for line in lines:
        path=np.full(n,1/n)
        for t,v in enumerate(line):
            if t:
                restart=fsum(float(path[i])*(1. if i in ends else .125) for i in range(n))
                nxt=np.full(n,restart/n);nxt[heads]+=.875*path[heads-1];path=nxt
            path*=np.where(donor==v,.98,.02/25)
            z=float(path.sum());path/=z
            if t>=2:
                copy+=log(z)
                a,b=line[t-2:t]
                u=(uni[v]+1)/(n+26)
                back=(bi[b,v]+4*u)/(beginnings[b]+4)
                lp.append(log((tri[a,b,v]+8*back)/(prefix_pairs[a,b]+8)))
                lu.append(log(u))
    other=next(m for m in refs if m!=lang)
    return [copy,fsum(lp),fsum(lu),marginal(lines,lock["keys"][other],lock["seen"],refs[other]["model"])]


def main():
    c=p.c
    offers={c.key(["query",a,i,"full"])[:24]:(a,i,lang) for a,lang in (("Guizot","F"),("Sallust","L")) for i in range(4)}
    data={}
    for name,h in {**p.PINS,"first":"ff9436547596751695f06d4e8c0515367b18d31265af99bebf35a4d6bb3c65bd"}.items():
        d=pinned(c.BOX/(name+".json"),h)
        data[name]=d if name=="reference" else {k:d[k] for k in offers}
    layout=pinned(p.BASE/"shared_grade_layout.json",p.LAYOUT_SHA)["plan"]
    archive=pinned(p.BASE/"paired_law_practice/historical.json",HIST_SHA)
    expected={(r["author"],r["trial"]):r for r in archive if r["arm"]=="full"}
    need(len(expected)==8)
    refs=p.references(data["reference"],[r[2] for r in layout["admission"]])
    cache={};saved={}
    for h,(a,i,lang) in offers.items():
        menu,pre=data["prefix"][h]
        need(set(menu)=={"F","L"})
        z=p.fragment(data["second"][h],[r[3] for r in layout["grade"]])
        for k,w in enumerate(p.VIEWS):
            lines=[s.copy() for s in z]
            if w=="IT":
                lines[2]=np.append(lines[2],lines[2][-1]);lines[4]=lines[4][:-1]
            need([len(v) for v in lines]==[r[k+2] for r in layout["grade"]])
            f=p.fragment(pre,[r[2] for r in layout["fitting"][w]])
            adm=p.fragment(data["first"][h],[r[k+2] for r in layout["admission"]])
            lock=p.fit_admit(f,adm,range(26),refs,menu,cache)
            sheets=[r[1] for r in layout["grade"]]
            reproduced=p.evaluate(lock,lines,refs,sheets)
            need(reproduced==expected[a,i]["views"][w])
            v=np.concatenate(lock["prefix"])
            fits=cache[(tuple(v),tuple(map(len,lock["prefix"])))]
            saved[h,w]=(lock,lines,fits,adm,sheets)
    # Only after all sixteen archived outputs agree exactly is the exposed answer used.
    grade=pinned(c.BOX/"practice_key.json","4cb1cd89db5d642606103aab115621b780916ac6512a0133acde670370529613")
    used={h:grade[h] for h in offers};del grade
    out=[]
    for h,(a,i,lang) in offers.items():
        owner,trial,arm,label,plain=used[h]
        need((owner,trial,arm,label)==(a,i,"full",lang))
        alphabet=list(range(26));Random(c.key(["enc",a,i,"full"])).shuffle(alphabet)
        enc=np.asarray(alphabet)
        need(enc[plain].tolist()==data["second"][h])
        plain_lines=p.fragment(plain,[r[3] for r in layout["grade"]])
        views={}
        for w in p.VIEWS:
            lock,lines,fits,adm,sheets=saved[h,w]
            tran=lock["transport"]
            y=[np.asarray([tran[x] for x in v]) for v in lines]
            dec=np.argsort([tran[x] for x in enc])
            ans=[s.copy() for s in plain_lines]
            if w=="IT":
                ans[2]=np.append(ans[2],ans[2][-1]);ans[-1]=ans[-1][:-1]
            need(all(np.array_equal(enc[answer],line) and np.array_equal(dec[obs],answer)
                     for answer,line,obs in zip(ans,lines,y,strict=True)))
            fitted=p.evaluate(dict(lock,call=lang),lines,refs,sheets)
            need(fitted["reason"]=="graded" and fitted["events"]==134)
            rivals=fitted["log_laws"][1:]
            same(rival_check(lock,y,refs,lang),rivals)
            known=conditional_score(y,dec,refs[lang]["model"])
            # Full key, no marginalization over truly supplied residual values.
            known_ref,n=p.reference_log(y,dec,range(26),refs[lang]["model"])
            need(n==1)
            same(known,known_ref)
            other=next(m for m in refs if m!=lang)
            idx=p.events([np.array([tran[x] for x in r]) for r in adm])
            admission={m:float(refs[m]["integer"][tuple(np.array(fits[m][0])[idx])].mean()/1e6) for m in refs}
            high=max(v[1] for v in fits.values())
            winners=[m for m,v in fits.items() if v[1]==high]
            winner=winners[0] if len(winners)==1 and not fits[winners[0]][2] else None
            call=winner if winner and admission[winner]>=refs[winner]["floor"] and admission[winner]-admission[next(m for m in refs if m!=winner)]>.05 else None
            need(call==lock["call"])
            original=expected[a,i]["views"][w]
            if original["reason"]=="graded":
                need(call==lang)
                same(original["log_laws"][1:],rivals)
            else:need(call is None)
            contrasts=[known-q for q in rivals]
            views[w]=dict(replayed=True,events=134,winner=winner,call=call,observed_handles=len(lock["seen"]),
                          fit_correct_handles=sum(int(fits[lang][0][x]==dec[x]) for x in lock["seen"]),
                          admission_minus_floor=admission[lang]-refs[lang]["floor"],admission_margin=admission[lang]-admission[other],
                          rivals=rivals,archived_pass=original["pass20"],ungated_fitted=fitted["log_laws"][0],
                          fitted_ratios=fitted["log_ratios"],fitted_pass=fitted["pass20"],given_key=known,
                          given_ratios=contrasts,given_pass=bool(min(contrasts)>=p.MIN_LOG))
        out.append(dict(author=a,trial=i,views=views))
    return dict(rows=out,counts={a:{test:sum(all(r["views"][w][test] for w in p.VIEWS) for r in out if r["author"]==a)
              for test in ("archived_pass","fitted_pass","given_pass")} for a in ("Guizot","Sallust")})


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=False)
    run(OUT,"verified",main,cpu_cap=120,memory_cap=512*1024**2)

