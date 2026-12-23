"""Only unordered type handles and geometric metadata leave the E049 adapter."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import gzip,json,re
from math import factorial, prod
from tools.soft_space_opportunity import admission,connection,lock,read

LEDGER=Path("results/E049/v1/occurrences.jsonl.gz")
PANELS=("EVA_CODEPOINT","STA_CANONICAL")


def census(rows):
    groups=defaultdict(list)
    for addr,shape,size,sheet,role in rows:
        groups[shape].append((size,sheet,role,addr))
    counts=Counter(all_tokens=len(rows),all_bags=len(groups))
    eligible_sheets=set();eligible_bags=set()
    for bag,items in groups.items():
        if len(items[0][0])<2:continue
        counts["nonconstant_occ"]+=len(items)
        if len(items)<2:continue
        counts.update(repeating_bags=1,repeating_occ=len(items))
        by=Counter(x[1] for x in items)
        size=items[0][0]
        orders=factorial(sum(size))//prod(factorial(n) for n in size)
        # With just the multiset known, at least ceil(n/K) copies have one
        # order. Canonicalization can only reduce the number of legal orders.
        counts["pooled_exceptions_ceiling"]+=len(items)-(len(items)+orders-1)//orders
        counts["sheet_exceptions_ceiling"]+=sum(n-(n+orders-1)//orders for n in by.values())
        if max(by.values())>=2:
            counts["bags_repeated_within_sheet"]+=1
            counts["within_sheet_occ"]+=sum(n for n in by.values() if n>=2)
        if len(by)<2:continue
        counts.update(cross_bags=1,cross_occ=len(items))
        for _,s,role,_ in items:
            others=[r for _,sheet,r,_ in items if sheet!=s]
            if len(others)>=3:
                counts["at_least_three_off_sheet"]+=1
                if role in others and any(r!=role for r in others):
                    counts["minority_opportunity_ceiling"]+=1
                    eligible_bags.add(bag);eligible_sheets.add(s)
    counts.update(potential_minority_bags=len(eligible_bags),potential_minority_sheets=len(eligible_sheets))
    return counts


def main():
    pins=read("results/E049/report_artifact_manifest.json")["hashes"]
    assert sha256(LEDGER.read_bytes()).hexdigest()==pins[LEDGER.as_posix()]
    with connection() as db:
        allowed,_=admission(db,True,False)
        lines={l:(p,s,g) for g,split,p,l,s,_,_ in allowed if split=="train"}
        # The first JSON field holds the address; skip all payload fields.
        def entries():
            with gzip.open(LEDGER,"rb") as f:
                for raw in f:
                    m=re.match(rb'^\{"id":"([^"]+)"',raw)
                    w,p,l,i=m[1].decode().split("|")
                    yield w,p,l,int(i),raw
        widths=Counter(); before=Counter()
        for w,p,l,i,_ in entries():
            if p!=PANELS[0]:continue
            before[w]+=1
            if l in lines:widths[w,l]+=1
        # Same-address equality only. No word is compared with any word on
        # another physical line. The database returns booleans, never spelling.
        joint={}
        for l in sorted({l for w,l in widths}):
            page,sheet,group=lines[l]
            d={}
            for reverse in (False,True):
                n=min(widths["IT",l],widths["ZL",l])
                aligned=[]
                for j in range(n):
                    i=widths["IT",l]-1-j if reverse else j
                    k=widths["ZL",l]-1-j if reverse else j
                    params=(f"$.strict_tokens[{i}]",f"$.strict_tokens[{k}]",group,page,l)
                    equal=db.execute("""SELECT json_extract(a.record_json,?)=json_extract(b.record_json,?)
                      FROM loci a JOIN loci b USING (folio_group,split,page,locus_id)
                      WHERE a.folio_group=? AND a.page=? AND a.locus_id=? AND a.split='train'
                      AND a.source_id='IT' AND b.source_id='ZL' AND a.eligible AND b.eligible""",params).fetchall()
                    if equal!=[(1,)]:break
                    aligned.append((i,k))
                for i,k in aligned:d.setdefault(i,set()).add(k)
            for i,ks in d.items():
                if len(ks)==1:
                    k,=ks
                    if 0<i<widths["IT",l]-1 and 0<k<widths["ZL",l]-1: joint[l,i]=k
    records=defaultdict(list)
    shared={}
    total=Counter()
    for w,p,l,i,raw in entries():
        if not (l in lines and 0<i<widths[w,l]-1):continue
        r=json.loads(raw)
        # Discard literal token, sequence and historical order certificates
        # immediately. Only multiplicities and multiset equivalence persist.
        parts=Counter(r["units"])
        del r
        size=tuple(sorted(parts.values(),reverse=True))
        opaque=lock([p,sorted(parts.items())])
        role=int(2*i>=widths[w,l]);s=lines[l][1]
        item=((l,i),opaque,size,s,role)
        records[w,p].append(item)
        shared[w,p,l,i]=item
    for p in PANELS:
        for (l,i),k in joint.items():
            a=shared["IT",p,l,i];b=shared["ZL",p,l,k]
            if a[1:3]!=b[1:3]:total["projection_conflict_"+p]+=1;continue
            records["agreed",p].append(a)
    links=defaultdict(set)
    for l,i in joint:
        a=shared["IT",PANELS[0],l,i][1];b=shared["IT",PANELS[1],l,i][1]
        links[a].add(b)
    return dict(original=before,admitted_including_edges={w:sum(n for (src,l),n in widths.items() if src==w) for w in before},
                addresses=len({l for w,l in widths}),joint_addresses=len(joint),projection_conflicts=total,
                literal_bags_with_multiple_STA_bags=sum(len(v)>1 for v in links.values()),
                panels={w+"/"+p:census(r) for (w,p),r in records.items()},
                # Prospective locators and opaque bags; no surface ordering anywhere.
                roster={p:r for (w,p),r in records.items() if w=="agreed"})

if __name__=="__main__":
    out=main()
    path=Path("results/preparation/multiset_opportunity.json")
    path.write_text(json.dumps(out,separators=(",",":"))+"\n")
    print({k:v for k,v in out.items() if k!="roster"})
