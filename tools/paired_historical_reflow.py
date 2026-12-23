"""Physical lines and greedy fixed/alternating width, on identical selected content."""
from collections import Counter,defaultdict
from fractions import Fraction
from statistics import median
from itertools import chain
from pathlib import Path
import hashlib,json,re,unicodedata
from tools.folger_sonnet_feasibility import SOURCE
from tools.menota_paired_sources import body,tag
from tools.menota_headwords import entity_table
from tools.quartet_measure import tally

EXCLUDE={"head","l","lg","unclear","supplied","gap","del","surplus","damage","sic","add"}
LAYERS={"dipl","norm","facs"}

def surface(w,level):
    choices=[x for x in w.iter() if tag(x)==level]
    if len(choices)!=1:return None
    x=choices[0]
    if any(tag(c) not in {level,"am","ex","hi"} for c in x.iter()):return None
    raw="".join(x.itertext()).strip()
    try:raw=re.sub(r"«([^»]+)»",lambda m:entity_table()[m[1]],raw)
    except KeyError:return None
    if not raw or any(c.isspace() or c in "&;<>«»" for c in raw):return None
    groups=[]
    for c in unicodedata.normalize("NFC",raw.casefold()):
        if unicodedata.category(c).startswith("M"):
            if not groups:return None
            groups[-1]+=c
        else:groups.append(c)
    return tuple(groups)

def law(root,level):
    counts=Counter(); blocks=defaultdict(list); paragraphs=set(); retained=set()
    page=None; para=None; start=None; line=[]; run=[]; invalid=False
    def flush():
        nonlocal run
        if run and page and para:
            blocks[page].append(run)
            retained.add(para)
        run=[]
    def reset():
        nonlocal start,line,invalid
        flush();start=None;line=[];invalid=False
    def step(node,inside_word=False,hidden=False):
        nonlocal start,line,run,invalid,page,para
        t=tag(node)
        if t in LAYERS and t!=level:return
        if t in ("lb","pb","cb") and node.get("ed")=="ms":
            counts[t]+=1
            counts[t+"_inside_word"]+=inside_word
            if t=="pb":
                reset();page=node.get("n");return
            if t=="cb":reset();return
            label=node.get("n","")
            n=int(label) if re.fullmatch(r"[0-9]+",label) else None
            if start is not None and n==start+1 and para and page and line and not invalid and not inside_word and not hidden:
                run.append(line);counts["complete_lines"]+=1
            else:flush()
            start=n;line=[];invalid=inside_word or hidden
            return
        if t=="p":
            reset();old=para;para=counts["paragraphs"]+1;counts["paragraphs"]+=1
            paragraphs.add(para)
        if t in EXCLUDE:
            invalid=True
            hidden=True
        if t=="w":
            counts["words"]+=1
            value=surface(node,level) if not hidden else None
            nested=any(tag(c) in ("lb","cb","pb") and c.get("ed")=="ms" for c in node.iter())
            if not value or nested:invalid=True;counts["barrier_word"]+=1
            elif para is not None and start is not None:line.append(value)
        for c in node:step(c,inside_word or t=="w",hidden)
        if t=="p":reset();para=old
    step(root)
    counts["paragraphs_yielding_bounded_lines"]=len(retained)
    return blocks,dict(counts)

def poems():
    raw=SOURCE.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=="4edceb55d15b87236a5e46069a1edf813864def60497b9fbd6afb0a6a47cdb6e"
    main=raw.decode("utf-8-sig").split("Two Sonnets from The Passionate Pilgrim")[0]
    spl=re.split(r"(?m)^\s*(\d+)\s*$",main)
    result={}
    for n,b in zip(spl[1::2],spl[2::2]):
        ls=[s for s in b.strip().splitlines() if s.strip()]
        if len(ls)!=14:continue
        result[n]=[[[tuple(w.lower()) for w in re.findall(r"[A-Za-z]+(?:['’][A-Za-z]+)*",s)] for s in ls[:12]]]
    assert len(result)==152
    return result,dict(eligible_sonnets=152,numbered_verse_lines=sum(len(b.strip().splitlines()) for b in spl[2::2]),retained_lines=1824)

def width(line):return sum(map(len,line))+len(line)-1
def wrap(lines,limits):
    result=[];line=[];used=0
    for w in chain.from_iterable(lines):
        if line and used+1+len(w)>limits[len(result)%len(limits)]:
            result.append(line);line=[];used=0
        used+=len(w)+bool(line);line.append(w)
    if line:result.append(line)
    assert list(chain.from_iterable(lines))==list(chain.from_iterable(result))
    return result

def rate(rows):
    means=[sum(Fraction(r[i],2*r[0]) for r in rows)/len(rows) for i in range(1,10)]
    lead=lambda j:means[j+1]-max(means[j],means[j+2])
    return list(map(float,means)),[float(lead(0)),float(lead(0)-lead(3))]
def compare(blocks):
    lengths=[width(line) for runs in blocks.values() for run in runs for line in run]
    if not lengths:return dict(paired_documents=0)
    w=int(median(lengths)+.5);d=max(1,w//4)
    totals={};runs=lost=0; eligiblewords=0
    for doc,parts in blocks.items():
        acc=[[0]*11 for _ in range(3)]
        for original in parts:
            arms=[original,wrap(original,(w,)),wrap(original,(w-d,w+d))]
            if min(map(len,arms))<4:lost+=1;continue
            runs+=1; eligiblewords+=sum(map(len,original))
            for stats_,lines in zip(acc,arms):
                for k in range(len(lines)-3):
                    for j,x in enumerate(tally([l[-1] for l in lines[k:k+4]])):stats_[j]+=x
        if acc[0][0]:totals[doc]=acc
    out=dict(widths=[w,w-d,w+d],documents_with_bounded_lines=len(blocks),paired_documents=len(totals),runs=runs,excluded_runs=lost,paired_words=eligiblewords,arms={})
    for j,key in enumerate(("original","fixed","alternating_width")):
        if not totals:continue
        rows=[v[j] for v in totals.values()]
        rates,m=rate(rows)
        # Omission of a single equally weighted document has an exact influence from its rates.
        maxdiff=0
        for row in rows if len(rows)>1 else []:
            one=rate([row])[0]
            omit=[(len(rows)*a-b)/(len(rows)-1) for a,b in zip(rates,one)]
            s=omit[1]-max(omit[0],omit[2]);p=omit[4]-max(omit[3],omit[5])
            maxdiff=max(maxdiff,abs(s-m[0]),abs(s-p-m[1]))
        out["arms"][key]=dict(windows=sum(r[0] for r in rows),rates=rates,margins=m,max_omission_change=maxdiff)
    out["document_counts"]=totals
    return out
def main():
    result={}
    blocks,c=poems();result["Folger"]=dict(counts=c,comparison=compare(blocks))
    for book in ("AM-302-fol","HolmPerg-34-4to-MLB"):
        root=body(book)
        for level in ("facs","dipl"):
            blocks,c=law(root,level)
            result[book+"/"+level]=dict(counts=c,comparison=compare(blocks))
    Path("results/exploratory/20261202_paired_reflow.json").write_text(json.dumps(result,indent=2)+"\n")
    for k,v in result.items():
        x=v["comparison"];print(k,x["paired_documents"],[(key,[round(a,4) for a in val["margins"]]) for key,val in x.get("arms",{}).items()])
if __name__=="__main__":main()
