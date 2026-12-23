"""Separate custodian, anonymous relation solver and post-commit grader on Psalm 101."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip,json,random,re,unicodedata
from tools.psautier_room_inventory import INPUT,clean_xml
from tools.alberti_held_pairs import nondisk
from tools.margin_disk_feasibility import OUTER
from tools.anonymous_disk_reader import test_small

OUT=Path("results/feasibility/psalter_address_disk")
BAD={"gap","del","sic","corr","supplied","unclear","damage","add","note","surplus"}
MODES=("ordinal","oracle","rank","verse","absent","nondisk","nondisk_oracle")

def surface(node,expanded):
    if node.tag=="choice":
        names=("expan","reg") if expanded else ("abbr","orig")
        picked=next((c for n in names for c in node if c.tag==n),None)
        return surface(picked,expanded) if picked is not None else "?"
    if node.tag in ("lb","pb","cb"):return ""
    text=(node.text or "")+"".join(surface(c,expanded)+(c.tail or "") for c in node)
    return "".join(text.split())

def read_words(doc,expanded):
    vs=defaultdict(list)
    v=None
    def visit(e,bad=False):
        nonlocal v
        bad |= e.tag in BAD
        if e.tag=="milestone" and e.get("unit")=="vers":
            mark=re.fullmatch(r"101:(\d+)",e.get("n",""))
            v=int(mark[1]) if mark else None
        if e.tag=="w":
            if v is None:return
            flagged=bad or any(c.tag in BAD for c in e.iter())
            text=unicodedata.normalize("NFD",surface(e,expanded).lower())
            groups=[]
            for c in text:
                if unicodedata.combining(c) and groups:groups[-1]+=c
                else:groups.append(c)
            seq=[]
            for g in groups:
                atom={"j":"i","u":"v","k":"c","y":"i","w":"vv","h":""}.get(g,g)
                seq.extend([None] if len(g)!=1 or any(c not in OUTER[:20] for c in atom)
                           else [None if flagged else a for a in atom])
            vs[v].append((seq or [None],e.find(".//lb") is not None,text))
            return
        for c in e:visit(c,bad)
    visit(doc.find(".//body"))
    return vs

def slots(vs,v):
    return {(i,k):c for i,(word,_,_) in enumerate(vs.get(v,[])) for k,c in enumerate(word)}

def assemble(links):
    # Equal opaque signs within a state and explicit cross-state links imply equivalence.
    classes=[]
    for group in links:
        s=set(group)
        if not s:continue
        merged=[g for g in classes if not g.isdisjoint(s)]
        classes=[g for g in classes if g.isdisjoint(s)]
        classes.append(s.union(*merged))
    return classes

def feasible(clusters,n):
    # Each state is injective. Colour components by unknown letter, allowing unlinked
    # components to share it. Colours are anonymous; only one fresh colour is needed.
    states=[{s for s,_ in g} for g in clusters]
    if any(len(ss)!=len(g) for ss,g in zip(states,clusters)):return False
    if len(states)<=n:return True
    adj=[{j for j,t in enumerate(states) if j!=i and t&ss} for i,ss in enumerate(states)]
    colors={}
    def visit():
        if len(colors)==len(states):return True
        pending=[i for i in range(len(states)) if i not in colors]
        forbid={i:{colors[j] for j in adj[i] if j in colors} for i in pending}
        i=max(pending,key=lambda i:(len(forbid[i]),len(adj[i])))
        for c in range(min(n,max(colors.values(),default=-1)+2)):
            if c not in forbid[i]:
                colors[i]=c
                if visit():return True
                del colors[i]
        return False
    return visit()

def forecast(links,offers,alphabet):
    classes=assemble(links)
    ok=feasible(classes,len(alphabet))
    edges=defaultdict(set)
    for group in links:
        for s,x in group:
            for t,y in group:
                if s!=t:edges[s,t,x].add(y)
    U={x:ys for (s,t,x),ys in edges.items() if (s,t)==(0,1)}
    V={x:ys for (s,t,x),ys in edges.items() if (s,t)==(0,2)}
    by_anchor={}
    for a in set(offers.values()):
        if a is None:by_anchor[a]=["no_peer",None]; continue
        if not ok:by_anchor[a]=["contradiction",None];continue
        predicted={w for x,us in U.items() if a in V.get(x,()) for u in us for w in V.get(u,())}
        if not predicted:by_anchor[a]=["abstain",None];continue
        if len(predicted)>1:by_anchor[a]=["contradiction",None];continue
        y,=predicted
        possible=[b for b in alphabet if feasible(assemble([*classes,[(0,a),(1,b)]]),len(alphabet))]
        assert possible
        by_anchor[a]=(["contradiction",None] if y not in possible else
                      ["distinctive" if len(possible)>1 else "independent_forced",y])
    return ok,{h:by_anchor[a] for h,a in offers.items()}

def case(copies,fit,v,mode,alphabet,keys):
    oracle=mode.endswith("oracle")
    ax=lambda vv:vv+int(mode=="verse")
    rows=[slots(d,ax(fit) if s==0 else fit) for s,d in enumerate(copies)]
    def key(s,c):return keys[s][OUTER.index(c)]
    def indexed(s,coord):
        i,k=coord
        return (i+int(s==0 and mode=="rank"),k)
    links=defaultdict(list)
    alignment=Counter()
    for s,row in enumerate(rows):
        for (i,k),c in row.items():
            if c is not None:
                addr=c if oracle else (i-int(mode=="rank" and s==0),k)
                links[addr].append((s,key(s,c)))
    # Repeated oracle letters contribute one observed edge independently of multiplicity.
    links=[sorted(set(g)) for g in links.values()]
    for coord in set.union(*(set(row) for row in rows)):
        for a,b in combinations(range(3),2):
            x,y=(rows[s].get(indexed(s,coord)) for s in (a,b))
            alignment["fit_slots"]+=1
            if None not in (x,y):
                alignment["fit_comparable"]+=1
                alignment["fit_equal"]+=x==y
    anchor,target=slots(copies[0],ax(v)), slots(copies[1],v)
    alignment["held_peer_slots"]=len(anchor) if mode!="absent" else 0
    alignment["held_target_slots"]=len(target)
    alignment["held_unpaired_anchor_slots"]=sum((i-int(mode=="rank"),k) not in target for i,k in anchor) if mode!="absent" else 0
    alignment["fit_assertions"]=sum(len(g)*(len(g)-1)//2 for g in links)
    alignment["fit_correct_assertions"]=(alignment["fit_assertions"] if oracle else sum(
        keys[s].index(x)==keys[t].index(y) for g in links for (s,x),(t,y) in combinations(g,2)))
    offers,truth={},{}
    seen=set(rows[1].values())
    for (i,k),c in target.items():
        handle=f"{i}/{k}"
        a=anchor.get(indexed(0,(i,k)))
        if oracle:a=c if c is not None and c in anchor.values() else None
        if mode=="absent":a=None
        offers[handle]=key(0,a) if a is not None else None
        truth[handle]=dict(c=c,answer=key(1,c) if c is not None else None,seen=c in seen,
                           peer=a,split=copies[1][v][i][1],swapped=c in ("e","t"))
    ok,pred=forecast(links,offers,alphabet)
    return dict(fit_consistent=ok,calls=pred),truth,dict(alignment)

def grade(pred,truth):
    counts=Counter(); per=defaultdict(list)
    for h,t in truth.items():
        status,guess=pred["calls"][h]
        c=t["c"]
        counts["target_slots"]+=1
        counts["split_word_slots"]+=t["split"]
        if c is None:
            counts["erased"]+=1
            continue
        counts["encodable"]+=1
        counts["comparable"]+=t["peer"] is not None
        counts["aligned"]+=t["peer"]==c
        if t["seen"]:
            counts["seen"]+=1
            continue
        counts["unseen_slots"]+=1
        if status in ("distinctive","independent_forced"):
            status+="_correct" if guess==t["answer"] else "_wrong"
        counts["occ_"+status]+=1
        per[c].append((status,guess))
    counts["unseen_pairs"]=len(per)
    for c,arr in per.items():
        issued={(s,g) for s,g in arr if g is not None}
        if len({g for _,g in issued})>1 or any(s=="contradiction" for s,g in arr):s="contradiction"
        elif issued:s=next((s for s,g in issued if s.startswith("distinctive")),sorted(issued)[0][0])
        else:s="abstain"
        counts["pair_"+s]+=1
        if c in ("e","t"):counts["swap_pair_"+s]+=1
    return counts

def main():
    test_small()
    assert sha256(INPUT.read_bytes()).hexdigest()=="dcbcf33bded31d30efbd5b15b6c898e9f6f999ccbbc9007f059eb0c31e7d1e64"
    docs=[d for d in clean_xml(INPUT).iter("TEI") if d.find(".//body") is not None]
    eligible=[i for i,d in enumerate(docs) if all(sum(e.get("unit")=="vers" and e.get("n")==f"101:{v}"
             for e in d.find(".//body").iter("milestone"))==1 for v in range(2,30))]
    saved={}; keys={}; diagnostics={}; contrasts={}
    for i in range(len(eligible)//3):
        ids=eligible[3*i:3*i+3]
        rng=random.Random(f"psalter-address-20261202/{i}")
        ring=[f"{rng.getrandbits(96):024x}" for _ in OUTER]
        shifts=rng.sample(range(24),3)
        good=[[ring[(x+d)%24] for x in range(24)] for d in shifts]
        altered=[k[:] for k in good]
        e,t=map(OUTER.index,"et")
        altered[1][e],altered[1][t]=altered[1][t],altered[1][e]
        def indexed(bank):return [[ring.index(x) for x in row] for row in bank]
        assert not nondisk(indexed(good)) and nondisk(indexed(altered))
        for view in ("written","expanded"):
            copies=[read_words(docs[n],view=="expanded") for n in ids]
            for v in range(2,29,2):
                if view=="expanded":
                    bodies=[[w[2] for w in d[v]] for d in copies]
                    contrasts[f"{i}/{v}"]=int(bodies[0]==bodies[1]==bodies[2])
                for mode in MODES:
                    panel=f"{view}/{mode}/{i}/{v}"
                    pred,truth,alignment=case(copies,3+2*i,v,mode,ring,altered if mode.startswith("nondisk") else good)
                    saved[panel]=pred
                    keys[panel]=truth
                    diagnostics[panel]=alignment
    OUT.mkdir(parents=True,exist_ok=True)
    path=OUT/"predictions.json.gz"
    payload=gzip.compress(json.dumps(saved,separators=(",",":"),sort_keys=True).encode(),mtime=0)
    if path.exists():assert path.read_bytes()==payload
    else:
        with path.open("xb") as f:f.write(payload)
    del saved
    result={}
    for panel,p in json.loads(gzip.decompress(path.read_bytes())).items():
        result[panel]=dict(fit_consistent=p["fit_consistent"],fit=diagnostics[panel],counts=grade(p,keys[panel]))
    (OUT/"graded.json").write_text(json.dumps(dict(eligible=eligible,prediction_hash=sha256(payload).hexdigest(),
        expanded_verse_equality=contrasts,panels=result),separators=(",",":"),sort_keys=True))
    print("graded",len(result),eligible)
if __name__=="__main__":main()
