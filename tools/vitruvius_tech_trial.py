"""Four-book technical-Latin trial. No access to any of the five history authors."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from xml.etree import ElementTree as ET
from tools import phase1_lock_calibration as reader
from tools import vitruvius_technical_width as width

RID="phase1-vitruvius-technical-prose-methods-r01"
ARM=("full","wrong_only","switched","shuffled")
SIZES=(480,144,144)
FILES={"custody":["reference","prefix","first","second","truth"],"fit":["locks"],
       "admit":["calls"],"forecast":["predictions"]}


def check(ok):
    if not ok:raise ValueError("technical trial integrity")


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def load(p):
    return json.loads(p.read_bytes())


def put(p,value):
    data=reader.bytesof(value)
    with p.open("xb") as f:f.write(data)


def first_chains(rows):
    chains=[]
    prev=None
    for r in rows:
        key=(r["book"],r["paragraph"],r["segment"])
        check(prev is None or key>prev)
        if not r["eligible"] or r["reserved"]:
            prev=key
            chains.append([])
            continue
        if not chains or not r["continues_previous"] or prev is None or prev[0]!=key[0]:
            chains.append([])
        chains[-1].append(r)
        prev=key
    chosen={}
    for chain in chains:
        if not chain or sum(r["letters"] for r in chain)<768:continue
        book=chain[0]["book"]
        if book in chosen:continue
        remaining=768
        pieces=[];breaks=[]
        for r in chain:
            if pieces and pieces[-1][1]!=r["paragraph"]:breaks.append(768-remaining)
            n=min(r["letters"],remaining)
            pieces.append([book,r["paragraph"],r["segment"],n])
            remaining-=n
            if not remaining:break
        chosen[book]=dict(pieces=pieces,paragraph_break_offsets=breaks)
    return [chosen[b] for b in sorted(chosen)[:4]]


def seed(book,arm,purpose):
    raw=reader.bytesof(["VoynichAI-Vitruvius-tech-Latin-v1",str(book),arm,purpose])
    return int.from_bytes(sha256(raw).digest(),"big")


def encipher(book,letters,arm):
    alpha=list(range(26)); Random(seed(book,"shared","alphabet")).shuffle(alpha)
    switch=list(range(26))
    if arm=="switched":
        rng=Random(seed(book,arm,"derangement"))
        while any(i==v for i,v in enumerate(switch)):rng.shuffle(switch)
    parts=[list(map(lambda c:ord(c)-97,t)) for t in (letters[:480],letters[480:624],letters[624:])]
    check(tuple(map(len,parts))==SIZES)
    if arm=="shuffled":
        rng=Random(seed(book,arm,"positions"))
        for part in parts:rng.shuffle(part)
    return [[switch[alpha[i]] if j else alpha[i] for i in part] for j,part in enumerate(parts)],parts[-1]


def custody(priv,root,cfg):
    source=root/cfg["source"]
    raw=source.read_bytes()
    check(sha256(raw).hexdigest()==cfg["source_sha256"])
    plan=load(root/cfg["allocation"])
    check(sha(root/cfg["allocation"])==cfg["allocation_sha256"])
    wanted={tuple(t[:3]):t[3] for rec in plan for t in rec["pieces"]}
    parts={};rows=[]
    for b,p,i,a,s in width.segments(ET.fromstring(raw)):
        rows.append(dict(book=b,paragraph=p,segment=i,letters=len(s),continues_previous=a,eligible=True,reserved=False))
        if (b,p,i) in wanted:parts[b,p,i]=s[:wanted[b,p,i]]
    check(first_chains(rows)==plan and len(plan)==4 and sha(source)==cfg["source_sha256"])
    check(sha(root/cfg["widths"])==cfg["width_sha256"] and load(root/cfg["widths"])["rows"]==rows)
    ref=root/cfg["reference"]
    check(sha(ref)==cfg["reference_sha256"])
    store={x:{} for x in FILES["custody"] if x!="reference"}
    for rec in plan:
        book=rec["pieces"][0][0]
        text="".join(parts[tuple(t[:3])] for t in rec["pieces"])
        for arm in ARM:
            # IDs and menu order are fixed independently of any letter, and readers
            # receive no case/role crosswalk or seed. Each fit uses its own input.
            handle=sha256(reader.bytesof([RID,"opaque",book,arm])).hexdigest()[:24]
            case,gold=encipher(book,text,arm)
            menu=["F"] if arm=="wrong_only" else ["F","L"]
            Random(seed(book,arm,"menu")).shuffle(menu)
            for name,val in zip(store,([menu,case[0]],case[1],case[2],[book,arm,gold]),strict=True):
                store[name][handle]=val
    for n,data in store.items():put(priv/(n+".json"),data)
    put(priv/"reference.json",load(ref))


def independent_audit(priv):
    refs={l:reader.model(tris) for l,tris in load(priv/"reference.json").items()}
    locks,calls,pred,truth,prefix,first,second=[load(priv/(n+".json")) for n in
        ("locks","calls","predictions","truth","prefix","first","second")]
    ids=set(truth)
    check(len(ids)==16 and all(set(d)==ids for d in (locks,calls,pred,prefix,first,second)))
    rows=[]
    for h,(b,arm,gold) in sorted(truth.items(),key=lambda x:(x[1][0],x[1][1])):
        menu,train=prefix[h]
        check(set(menu)==({"F"} if arm=="wrong_only" else {"F","L"}) and tuple(map(len,(train,first[h],second[h])))==SIZES)
        for j,method in enumerate(("trigram","frequency")):
            opts=locks[h]["options"]
            check(set(opts)==set(menu))
            best=max(opts[m][j][1] for m in menu)
            wins=[m for m in menu if opts[m][j][1]==best]
            m=wins[0] if len(wins)==1 and not opts[wins[0]][j][2] else None
            check(m==locks[h]["winner"][j])
            strengths={}
            for l in menu:
                key=opts[l][j][0]
                check(sorted(key)==list(range(26)))
                obs=[key[x] for x in first[h]]
                strengths[l]=sum(int(refs[l][1][x,y,z]) for x,y,z in zip(obs,obs[1:],obs[2:]))/(len(obs)-2)/1e6
            call=m if m and strengths[m]>=refs[m][2] and all(strengths[m]-strengths[n]>.05 for n in menu if n!=m) else None
            check(call==calls[h][j])
            expected=[opts[call][j][0][x] if call and x in train else None for x in second[h]]
            check(expected==pred[h][j] and len(gold)==len(expected)==144)
            good=sum(v==g for v,g in zip(expected,gold,strict=True));miss=expected.count(None)
            rows.append(dict(book=b,arm=arm,method=method,call=call,correct=good,abstained=miss,wrong=144-miss-good))
    check(Counter((r["book"],r["arm"],r["method"]) for r in rows)==Counter(
        (b,a,m) for b in (1,2,3,4) for a in ARM for m in ("trigram","frequency")))
    pos=[r for r in rows if r["method"]=="trigram" and r["arm"]=="full" and r["call"]]
    adverse=sum(r["call"] is not None for r in rows if r["arm"]!="full" and r["method"]=="trigram")
    return dict(rows=rows,pass_mark=len(pos)>=3 and all(r["call"]=="L" and r["correct"]>=116 for r in pos) and adverse==0,
                genuine_releases=len(pos),false_releases=adverse,
                genuine_correct_gain=sum((1 if r["method"]=="trigram" else -1)*r["correct"] for r in rows if r["arm"]=="full"))


def stage(mode,priv,pub,root,runtime):
    cfg=load(root/"experiments/technical_latin_config.json")
    check(reader.np.__version__==runtime["numpy"])
    if mode=="custody":
        custody(priv,root,cfg)
    for name in FILES:
        if name==mode:break
        seal=load(pub/(name+".json"))
        check(seal=={n:sha(priv/(n+".json")) for n in FILES[name]})
    reader.BOX=priv
    if mode=="fit":reader.fit_stage()
    elif mode=="admit":reader.release_stage()
    elif mode=="forecast":reader.forecast()
    elif mode=="audit":
        put(pub/"audit.json",independent_audit(priv))
        return
    put(pub/(mode+".json"),{n:sha(priv/(n+".json")) for n in FILES[mode]})
