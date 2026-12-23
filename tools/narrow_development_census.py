"""Opportunity counts and outcome-free commitments on the new protected projection."""
from collections import Counter,defaultdict
import json,random,sqlite3,sys
from math import comb
from pathlib import Path
from src.corpus.atomic_units import UnitMap
from tools.soft_space_opportunity import admission,connection,lock,read
from tools.narrow_space_projection import fixtures,plan,project
from tools.multiset_opportunity import census
from tools.multiset_controls import matched

RULES={w:UnitMap.read(Path("data/raw/E008_sources")/f) for w,f in
       (("IT","STA-EvaT_def.bit"),("ZL","STA-Eva_def.bit"))}


def shapes(w,word):
    # No surface-order key, ordered unit sequence, or neighbor enters the ledger.
    result=[]
    try:
        units,_=RULES[w].encode(word)
    except ValueError as err:
        if str(err)!="Unmapped lowercase input":raise
        units=None
    for panel,seq in (("literal",word),("STA",units)):
        if seq is None:continue
        freq=Counter(seq)
        result.append((panel,lock([panel,sorted(freq.items())]),tuple(sorted(freq.values(),reverse=True))))
    return result


def acc(spacing,bags,attr,locmeta,out,twins,protected):
    locus,sheet,hand,section=locmeta
    for ix,w in enumerate(("IT","ZL")):
        words=out[ix];n=len(words)
        attr[w+"_slots"]+=n
        attr[w+"_safe"]+=sum(v is not None for v in words)
        prefix=("protected_" if protected else "other_")+w
        attr[prefix+"_slots"]+=n
        attr[prefix+"_safe"]+=sum(v is not None for v in words)
        for i,word in enumerate(words):
            if word is None:continue
            j=twins.get(i) if ix==0 else None
            role=int(2*i>=n)
            comparable=shapes("ZL",out[1][j]) if j is not None and role==int(2*j>=len(out[1])) else ()
            for panel,k,size in shapes(w,word):
                row=((locus,i),k,size,sheet,role)
                bags[w,panel].append(row)
                if (panel,k,size) in comparable:
                    bags["agreed",panel].append(row)
            for width in (1,2):
                if i<1 or i+width>=n or not all(words[i-1:i+width+1]):continue
                if width==2 and words[i]==words[i+1]:continue
                # Token and compound protections were applied to the two flanks
                # in SQL as well as the center. No flank identity leaves this loop.
                center=lock("".join(words[i:i+width]))
                seam=len(word) if width==2 else 0
                role3=min(2,3*i//(n-width))
                item=(locus,i,width,sheet,hand,section,role3)
                spacing[w][center,seam].append(item)
                if j is not None and j>=1 and j+width<len(out[1]) and role3==min(2,3*j//(len(out[1])-width)):
                    if all(twins.get(i+h)==j+h for h in range(-1,width+1)):
                        spacing["agreed"][center,seam].append(item)


def trials(sites):
    centers=defaultdict(dict)
    stats=Counter()
    for (c,cut),rs in sites.items():centers[c][cut]=rs
    offers=[]
    for c,groups in centers.items():
        stats["all_joined"]+=len(groups.get(0,[]))
        stats["all_split"]+=sum(len(rs) for k,rs in groups.items() if k)
        if 0 not in groups or len(groups)==1:continue
        if len(groups)>2:
            stats["ambiguous_centers"]+=1;stats["ambiguous_occ"]+=sum(map(len,groups.values()))
            continue
        stats["unique_centers"]+=1
        stats["opposite_joined_occ"]+=len(groups[0])
        other=next(v for k,v in groups.items() if k)
        stats["opposite_split_occ"]+=len(other)
        for a in groups[0]:
            for b in other:
                if a[4] is None or a[5] is None or a[4:]!=b[4:]:continue
                if a[0]==b[0] and not (a[1]+a[2]<b[1]-1 or b[1]+b[2]<a[1]-1):continue
                offers.append((c,a,b))
    stats["comparable_pairs_before_disjointness"]=len(offers)
    # Support ceiling allowing different sheets within a pair. A training
    # contrast may not use either sheet in the test contrast.
    by=defaultdict(list)
    for c,a,b in offers:by[c,a[4:]].append((a,b))
    possible=[];valid=set()
    for k,pairs in by.items():
        sets={frozenset((a[3],b[3])) for a,b in pairs}
        for a,b in pairs:
            if any(s.isdisjoint((a[3],b[3])) for s in sets):
                possible.append((k,a,b));valid.add(k[0])
    stats["potential_paired_holds"]=len(possible);stats["potential_centers"]=len(valid)
    stats["potential_sheets"]=len({p[3] for _,a,b in possible for p in (a,b)})
    stats["unique_sheets_before_matching"]=len({p[3] for groups in centers.values()
                                              if len(groups)==2 and 0 in groups for rs in groups.values() for p in rs})
    used=set();chosen=[]
    def slots(a):return {(a[0],i) for i in range(a[1]-1,a[1]+a[2]+1)}
    for k,a,b in sorted(possible,key=lambda x:lock(x[1:])):
        s=slots(a)|slots(b)
        if used.isdisjoint(s):used.update(s);chosen.append((k,a,b))
    held=[(k,a,b) for k,a,b in chosen if any(q==k and {a[3],b[3]}.isdisjoint((c[3],d[3])) for q,c,d in chosen)]
    stats["packed_pairs_with_training"]=len(held)
    stats["packed_centers"]=len({k[0] for k,a,b in held})
    stats["packed_sheets"]=len({p[3] for _,a,b in held for p in (a,b)})
    return dict(counts=stats,packed_commitment=lock(held))


def geometry_roles(rows):
    # Designate an entire sheet for fitting or evaluation. Maximize certified
    # feasible support for the fixed prespecified address-hash partitions. Also
    # give an upper bound over all possible partitions.
    bags=defaultdict(lambda:defaultdict(Counter))
    for addr,b,shape,s,r in rows:
        if len(shape)>1:bags[b][s][r]+=1
    complete=Counter()
    def arm(fit,held):
        records=[];edges=defaultdict(set)
        for b,ss in bags.items():
            ft=sum((v for s,v in ss.items() if s in fit),Counter())
            ht=sum((v for s,v in ss.items() if s in held),Counter())
            if not all(ft[r] and ht[r] for r in (0,1)):continue
            for r in (0,1):
                if 2*(ft[r]//2+1)>=ft.total():continue
                for s in held & ss.keys():
                    if ss[s][r]:
                        records.append((b,s,r,ss[s][r]));edges[s].add(b)
        fit_counts={b:sum((v for s,v in ss.items() if s in fit),Counter()) for b,ss in bags.items()}
        # Match sheet and multiset once. Choices depend only on the geometry.
        owner={}
        def augment(s,seen):
            for key in sorted(edges[s]-seen):
                seen.add(key)
                if key not in owner or augment(owner[key],seen):
                    owner[key]=s
                    return True
            return False
        for s in sorted(edges):augment(s,set())
        assert len(owner)==matched(edges)
        addresses=defaultdict(dict)
        for addr,key,shape,s,r in rows:
            if owner.get(key)==s:addresses[key][addr]=r
        roles={(b,s,r) for b,s,r,n in records}
        panel=[]
        for key,s in sorted(owner.items()):
            addr,r=min(((addr,r) for addr,r in addresses[key].items() if (key,s,r) in roles),
                       key=lambda t:lock(["narrow-held",t[0]]))
            ft=fit_counts[key]
            panel.append((key,s,addr,r,ft[r],ft[1-r]))
        return dict(occ=sum(n for _,_,_,n in records),bags=len({b for b,s,r,n in records}),
                    sheets=len(edges),independent=len(panel),panel_commitment=lock(panel),
                    anonymous_training_sizes=[[m,n] for _,_,_,_,m,n in panel])
    sheets={s for ss in bags.values() for s in ss}
    # Each proposed fit/held role must be represented somewhere outside the other's sheets.
    for b,ss in bags.items():
        sites=list(ss)
        if all(len({s for s in sites if ss[s][r]})>=2 for r in (0,1)):
            complete["possible_bags_both_roles"]+=1
            complete["possible_occ_both_roles"]+=sum(v.total() for v in ss.values())
    split=sorted(sheets,key=lambda s:lock(["narrow-roles-20261203",s]))
    a=set(split[::2]);b=set(split[1::2])
    return dict(optimistic=complete,fit_even=arm(a,b),fit_odd=arm(b,a),split_digest=lock(split))


def summary(roster,loss,collect):
    attr=Counter();spacing=defaultdict(lambda:defaultdict(list));bags=defaultdict(list)
    for g,split,page,locus,sheet,hand,sec,protected,sources in roster:
        out,twins=collect(g,split,page,locus,protected,sources)
        attr["protected_lines" if protected else "other_lines"]+=1
        attr["jointly_aligned_clear"]+=len(twins)
        acc(spacing,bags,attr,(locus,sheet,hand,sec),out,twins,protected)
    return dict(addresses_sha256=lock(roster),line_counts=loss,projection=attr,
                spacing={w:trials(rs) for w,rs in spacing.items()},
                bags={w+"/"+p:dict(counts=census(rs),geometry=geometry_roles(rs),
                                    commitment=lock(rs)) for (w,p),rs in bags.items()})

def export_fixtures():
    fixtures()
    def run(variants,ordinary):
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE loci(source_id,folio_group,split,page,locus_id,locus_type,record_json)")
            db.create_function("narrow_plan",5,plan)
            roster=[]
            for k in range(12):
                locus=f"test{k}"
                v,other=variants
                bench="c" if k%3==0 else "s"
                center=["ak"] if k%2 else ["a","k"]
                for w in ("IT","ZL"):
                    protected=[bench+"h"+v] if w=="IT" else [bench,"h"+other]
                    words=["q",*protected,"l",ordinary,*center,"r","d","s","y"]
                    rec=dict(segments=words,boundaries=["certain"]*(len(words)-1))
                    db.execute("INSERT INTO loci VALUES (?,?,?,?,?,?,?)",
                               (w,"g","train","p",locus,"P0",json.dumps(rec)))
                roster.append(("g","train","p",locus,str(k),"1","x",True,("IT","ZL")))
            return summary(roster,{},lambda *a:project(db,*a))
    def bytes_of(x):return json.dumps(x,sort_keys=True,separators=(",",":")).encode()
    base=run(("e","o"),"t")
    assert base["spacing"]["agreed"]["counts"]["potential_centers"]>0
    assert bytes_of(base)==bytes_of(run(("o","e"),"t"))==bytes_of(run(("[o:e]","[e:o]"),"t"))
    assert bytes_of(base)!=bytes_of(run(("e","o"),"p"))

def artificial_power(sizes):
    # Each synthetic bag has two orders. For the held geometry role, fit a
    # unique role mode and unique pooled mode. Ties earn no exact hit.
    rng=random.Random(1203601)
    def winner(k,n):
        return None if k*2==n else int(k*2>n)
    totals={}
    for label,p,q in (("invariant",0.,0.),("iid",.3,.3),("moderate",.65,.30),
                      ("strong",.85,.10)):
        count=Counter()
        for _ in range(1000):
            up=down=minority=0
            for m,n in sizes:
                a=sum(rng.random()<p for _ in range(m))
                b=sum(rng.random()<q for _ in range(n))
                y=int(rng.random()<p)
                role,pool=winner(a,m),winner(a+b,m+n)
                up+=role==y and pool!=y
                down+=pool==y and role!=y
                minority+=role==y and pool==1-y and 0<a+b<m+n
            d=up+down
            tails=sum(comb(d,i) for i in range(up,d+1))
            count["admitted"]+=minority>0 and 20*tails<=2**d
            count["won"]+=up;count["lost"]+=down;count["minority_recovered"]+=minority
        totals[label]=dict(count)
    return totals

def analyze():
    with connection() as db:
        db.execute("BEGIN")
        db.create_function("narrow_plan",5,plan)
        roster,loss=admission(db,True,False,True)
        return summary(roster,loss,lambda *a:project(db,*a))

if __name__=="__main__":
    export_fixtures()
    if sys.argv[1:]==["--self-test"]:
        print("End-to-end protection fixtures passed.")
        raise SystemExit
    if sys.argv[1:]!=["--census"]:raise SystemExit("specify --census or --self-test")
    out=analyze()
    for p in ("agreed/literal","agreed/STA"):
        arm=out["bags"][p]["geometry"]["fit_even"]
        arm["synthetic_1000"]=artificial_power(arm["anonymous_training_sizes"])
    path=Path("results/preparation/narrow_development_opportunity.json")
    path.write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps({k:v for k,v in out.items() if k!="bags"},indent=1))
    print({k:v["geometry"] for k,v in out["bags"].items()})
