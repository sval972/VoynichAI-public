"""Physical-onset and rendition calibration, historical manuscript only."""
from collections import Counter,defaultdict
import hashlib,itertools,json,math,re,unicodedata
from pathlib import Path
from statistics import median,pstdev
from xml.etree import ElementTree as ET
from PIL import Image
import numpy as np
from tools.fr24432_words import SOURCE,corpus
OUT=Path("results/feasibility/paragraph_room_20261202")
VIEWS={125:"61r",597:"295r"}
def key(s):
    return "".join(c.lower() for c in unicodedata.normalize("NFD",s) if c.isalpha())
def units(s):
    return [c for c in unicodedata.normalize("NFD",s) if not unicodedata.combining(c)]
def width(words):return sum(len(units(w)) for w in words)+len(words)-1
def cls(w,ref):return "tight" if 10*w>=9*ref else "slack" if 5*w<=3*ref else "middle"

def records():
    assert hashlib.md5(SOURCE.read_bytes()).hexdigest()=="06521032f0a060bbc901507efce434b4"
    tree=ET.parse(SOURCE)
    for e in tree.iter():e.tag=e.tag.split("}")[-1]
    index=defaultdict(dict)
    for w,genre,uid,ls,es in corpus(tree.find(".//body")):
        if genre!="prose" or len(ls)!=len(es):continue
        nonempty=[i for i,r in enumerate(ls) if any(t for t,_ in r.tokens)]
        for i,(a,b) in enumerate(zip(ls,es,strict=True)):
            if a.folio not in VIEWS.values() or a.bad or b.bad or not a.hand or len(a.tokens)!=len(b.tokens) or not a.tokens:continue
            if not all(t and u and f==g for (t,f),(u,g) in zip(a.tokens,b.tokens)):continue
            rec=dict(work=w,paragraph=uid,ordinal=i,hand=a.hand,pf=i==nonempty[-1],starts_divided=a.before=="no",
                     ends_divided=i+1<len(ls) and ls[i+1].before=="no",W=[t for t,_ in a.tokens],E=[t for t,_ in b.tokens],flags=[f for _,f in a.tokens])
            for mode in ("W","E"):index[a.folio,key(" ".join(rec[mode]))][w,uid,i]=rec
    out=[];coverage={}
    for view,folio in VIEWS.items():
        stem=SOURCE.parent/f"btv1b52516597g_f{view}"
        tree=ET.parse(stem.with_suffix(".xml"));img=np.asarray(Image.open(stem.with_suffix(".jpg")).convert("L"))
        for col,block in enumerate(tree.findall(".//{*}TextBlock"),1):
            lines=block.findall("{*}TextLine")
            bases=[list(map(int,l.get("BASELINE").split())) for l in lines]
            pitch=median(b[1]-a[1] for a,b in zip(bases,bases[1:]))
            leftmost=min(int(l.get("HPOS")) for l in lines)
            for ordinal,(l,base) in enumerate(zip(lines,bases),1):
                text=" ".join(s.get("CONTENT","") for s in l.findall("{*}String"))
                opt=index[folio,key(text)];rid=f"{view}.{col}.{ordinal}";sample=ordinal in {9,12,15,21,26,32}
                geom=dict(view=view,col=col,ordinal=ordinal)
                if len(opt)!=1:
                    if sample:coverage[rid]=geom|{"reason":"no unique paired TEI row"}
                    continue
                rec=next(iter(opt.values())).copy()
                rec.update(geom);out.append(rec)
                if not sample:continue
                if view!=597 or col!=1:
                    coverage[rid]=geom|{"reason":"no independently traced intended right boundary"};continue
                y0=base[1];x0=base[0];x1=base[2];slope=(base[3]-y0)/(x1-x0)
                lft=int(l.get("HPOS"));right=lft+int(l.get("WIDTH"))
                x=np.arange(lft,right); baseline=np.rint(y0+(x-x0)*slope).astype(int)
                ink=((img[baseline[:,None]+np.arange(-round(.48*pitch),-round(.06*pitch)),x[:,None]]<155).sum(1)>1)
                runs=[(b,a[-1]) for v,group in itertools.groupby(enumerate(ink),lambda t:t[1]) if v for a in [[i for i,_ in group]] if len(a)>1 for b in [a[0]]]
                onsets=[]
                for frac in (.12,.17,.22):
                    starts=[runs[0][0]]+[v[0] for u,v in zip(runs,runs[1:]) if v[0]-u[1]-1>=frac*pitch] if runs else []
                    if len(starts)==len(rec["W"]):onsets.append(lft+starts[-1])
                if len(onsets)!=3 or max(onsets)-min(onsets)>.10*pitch:
                    coverage[rid]=geom|{"reason":"final onset not stable at registered group count"};continue
                edge=1508+(y0-445)*(1397-1508)/(3760-445)
                delta=.15*pitch
                room=[edge-delta-max(onsets),edge+delta-min(onsets)]
                pct=[room[0]/(edge+delta),room[1]/(edge-delta-leftmost)]
                category="tight" if pct[1]<=.1 else "slack" if pct[0]>=.4 else "middle" if pct[0]>.1 and pct[1]<.4 else "unknown"
                coverage[rid]=geom|dict(onsets=onsets,room_pixels=room,fraction=pct,category=category)
    return out,coverage

def summary(rows):
    out={}
    for view in VIEWS:
        subset=[r for r in rows if r["view"]==view]
        refs={m:median(width(r[m]) for r in subset if not r["pf"]) for m in ("W","E")}
        cv={m:pstdev(width(r[m]) for r in subset if not r["pf"])/ (sum(width(r[m]) for r in subset if not r["pf"])/sum(not r["pf"] for r in subset)) for m in refs}
        counts=Counter();changes=Counter()
        for r in subset:
            a=cls(width(r["W"]),refs["W"]);b=cls(width(r["E"]),refs["E"])
            c=cls(width(r["W"][:-1]+r["E"][-1:]),refs["W"])
            r["proxy"]=a
            counts[a+"/"+str(r["pf"])]+=1
            for name,z in (("all",b),("final_only",c)):
                if a!=z:changes[name+"/"+a+"_to_"+z]+=1
                for cut in ("tight","slack"):changes[name+"/"+cut]+=((a==cut)!=(z==cut))
                changes[name+"/any"]+=a!=z
        out[view]=dict(lines=len(subset),paragraph_final=sum(r["pf"] for r in subset),ends_divided=sum(r["ends_divided"] for r in subset),reference=refs,cv=cv,cells=counts,crossings=changes)
    return out

def modes(rows,name):
    transformed=[]
    for r in rows:
        new=r.copy(); words=[]; marked=[];onset=0
        for j,word in enumerate(r["E"]):
            forms=units(word);last=j==len(r["E"])-1
            h=hashlib.sha256(f"room-sham/{r['view']}/{r['col']}/{r['ordinal']}/{j}".encode()).digest()
            tag={"pressure":27-onset<=5,"position":last,"content":last and r["pf"],"sham":h[0]%4==0,"genuine":r["flags"][j]}[name]
            if name!="genuine":tag=tag and len(forms)>=2
            spelling=r["W"][j] if name=="genuine" else "".join(forms[:-2]+["§"]) if tag else word
            words.append(spelling);marked.append(tag);onset+=len(forms)+1
        new["S"]=words;new["M"]=marked;transformed.append(new)
    counts=defaultdict(lambda:[Counter(),Counter()]);oracle=Counter();cls_by={};cv_by={}
    for view in VIEWS:
        v=[r for r in transformed if r["view"]==view]
        reference=[width(r["S"]) for r in v if not r["pf"]]
        ref=median(reference);cv_by[view]=pstdev(reference)/(sum(reference)/len(reference))
        for r in v:
            cell=cls(width(r["S"]),ref)+("/final" if r["pf"] else "/nonfinal")
            cls_by[view,r["col"],r["ordinal"]]=cell
            if view==597:oracle[cell+("/tag" if r["M"][-1] else "/untag")]+=1
            if view==125 and cv_by[view]<=.12 and cell=="tight/nonfinal":
                for j,word in enumerate(r["S"]):
                    if j>0:counts["all"][int(j==len(r["S"])-1)][units(word)[-1]]+=1
    m,f=counts["all"];selected=set()
    for sign,n in f.items():
        if n>=20 and n*(sum(m.values())-m[sign])>=2*m[sign]*(sum(f.values())-n):selected.add(sign)
    strata=defaultdict(lambda:defaultdict(lambda:[0,0,0,0]))
    for r in transformed:
        if r["view"]!=597 or cv_by[597]>.12:continue
        cell=cls_by[r["view"],r["col"],r["ordinal"]]
        for j,w in enumerate(r["S"]):
            if j>0:
                idx=(0 if j==len(r["S"])-1 else 2)+(0 if units(w)[-1] in selected else 1)
                strata[cell][len(units(w))][idx]+=1
    beta={}
    for cell,ls in strata.items():
        u=sum(a*d/sum(v) for v in ls.values() for a,b,c,d in [v])
        l=sum(b*c/sum(v) for v in ls.values() for a,b,c,d in [v])
        beta[cell]=math.log(u/l) if u>0 and l>0 else None
    sec=beta.get("slack/final"); pri=beta.get("tight/nonfinal")
    return dict(cv=cv_by,features=len(selected),beta=beta,R=sec/pri if sec is not None and pri else None,oracle=oracle)
if __name__=="__main__":
    out,geometry=records();stats=summary(out)
    by_id={f"{r['view']}.{r['col']}.{r['ordinal']}":r for r in out}
    for k,r in geometry.items():
        if k in by_id:
            row=by_id[k];r.update({s:row[s] for s in ("hand","work","paragraph","pf","starts_divided","ends_divided","proxy")})
    controls={m:modes(out,m) for m in ("pressure","position","content","sham","genuine")}
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"historical.json").write_text(json.dumps(dict(geometry=geometry,stats=stats,controls=controls),indent=2)+"\n")
    print(stats);print(Counter(r.get("reason",r.get("category")) for r in geometry.values()));print({m:(v["features"],v["R"]) for m,v in controls.items()})
