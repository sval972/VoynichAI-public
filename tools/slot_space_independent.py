"""Source-driven parser, rational-path predictions and independent r02 tabulation."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import re

METHODS = ("SPELL", "EDGE", "LENGTH")


@lru_cache(maxsize=1)
def java_rules():
    raw = Path("literature/raw/campaign_w1/slots/SlotAlphabet.java").read_bytes()
    assert sha256(raw).hexdigest()=="27042a6e396afc357fa9d121f9e6e995c0f50a74fa9128ac684d8dfe0663a9e1"
    src = raw.decode()
    blocks = re.findall(r"new ArrayList<String>\(\);(.*?)SLOTS.add\(p\);",src.split("static {",1)[1],re.S)[:12]
    groups = [set(re.findall(r'p.add\("(.*?)"\)', b)) for b in blocks]
    replacements = re.findall(r'txt = txt.replace\("(.*?)", "(.*?)"\);',src.split("public static String fromEva(String txt)",1)[1].split("return txt;",1)[0])
    assert len(groups)==12 and all(groups)
    return groups,replacements


def read(raw):
    assert re.fullmatch("[a-z]+", raw)
    groups,replacements = java_rules()
    mapped = raw
    for a,b in replacements:
        mapped = mapped.replace(a,b)
    widths = {b:len(a) for a,b in replacements if b.isupper() and a.islower()}
    boundaries = [0,*accumulate(widths.get(c,1) for c in mapped)]
    assert boundaries[-1]==len(raw)
    def consumed(s):
        count = 0
        for group in groups:
            if count<len(s) and s[count] in group:
                count += 1
        return count
    if any(all(c not in group for group in groups) for c in mapped):
        return None,[],boundaries
    cuts = [i for i in range(2,len(mapped)-1) if consumed(mapped[:i])==i and consumed(mapped[i:])==len(mapped)-i]
    first = consumed(mapped)
    answer = 0 if first==len(mapped) else boundaries[first] if first in cuts else None
    return answer,[boundaries[i] for i in cuts],boundaries


def predictions(lines, allocation, sheets):
    from tools.slot_space_models import Rivals
    rows = []
    for sheet in sorted(allocation):
        training = {l:ws for l,ws in lines.items() if sheets[l]!=sheet}
        fitted = Rivals(training,True)
        known = {w for ws in training.values() for w in ws}
        for width,one,two in allocation[sheet]:
            for address,index,count in (one,two):
                words = lines[address][index:index+count]
                raw = "".join(words)
                assert len(raw)==width and len(words)==count
                cut = len(words[0]) if count==2 else 0
                call,alts,edges = read(raw)
                rows.append(dict(sheet=str(sheet),locus=address,index=index,input_id=sha256(raw.encode()).hexdigest(),
                                 gold=cut,slot=call,alternatives=alts,cross=bool(cut and cut not in edges),
                                 known=raw in known,**fitted.predict(raw)))
    return rows


def confusion(rows):
    c = {}
    for r in rows:
        y,p = r["gold"],r["slot"]
        arm = "split" if y else "intact"
        for name,flag in ((arm,True),("abstain_"+arm,p is None),("exact_cut",y>0 and p==y),
                          ("wrong_cut",y>0 and p is not None and p>0 and p!=y),
                          ("miss_as_intact",y>0 and p==0),("false_insert",y==0 and bool(p)),
                          ("correct_intact",y==0 and p==0)):
            c[name]=c.get(name,0)+int(flag)
    return c


def matched(rows):
    parser=confusion(rows)
    budget=parser.get("false_insert",0)
    curves={}
    for m in METHODS:
        blocks=defaultdict(Counter)
        for r in rows:
            strength,call=r[m]
            if call is not None:
                blocks[strength]["fp"]+=int(r["gold"]==0)
                blocks[strength]["hit"]+=int(call==r["gold"])
        ordered=sorted(blocks,reverse=True)
        costs=list(accumulate(blocks[v]["fp"] for v in ordered))
        qualifying=[v for v,total in zip(ordered,costs) if total<=budget]
        curves[m]=dict(minimum_score=qualifying[-1] if qualifying else None,
                       exact=sum(blocks[v]["hit"] for v in qualifying),
                       false_insertions=sum(blocks[v]["fp"] for v in qualifying))
    correct=parser.get("exact_cut",0)
    return dict(parser_budget=budget,parser_exact=correct,curves=curves,
                gain=correct-max(c["exact"] for c in curves.values()))


def summarize(rows):
    total=matched(rows)
    by_sheet=defaultdict(list)
    by_input=defaultdict(Counter)
    for r in rows:
        by_sheet[r["sheet"]].append(r)
        by_input[r["input_id"]][r["gold"]]+=1
    local={}
    for s,rs in by_sheet.items():
        c=confusion(rs)
        local[s]=dict(offers=len(rs),exact=c["exact_cut"],false_insertions=c["false_insert"],rivals={})
        for m in METHODS:
            f=Counter(dict.fromkeys(("all","split_comparisons","parser_only","rival_only","known_hits","unseen_hits"),0))
            for r in rs:
                strength,cut=r[m]
                floor=total["curves"][m]["minimum_score"]
                release=cut is not None and floor is not None and strength>=floor
                pred=cut if release else 0
                y=r["gold"]
                if y and pred==y:
                    f["known_hits" if r["known"] else "unseen_hits"]+=1
                if pred!=r["slot"]:
                    f["all"]+=1
                    if y and (pred or r["slot"]):
                        f["split_comparisons"]+=1
                        f["parser_only"]+=int(y==r["slot"])
                        f["rival_only"]+=int(y==pred)
            local[s]["rivals"][m]=dict(f)
    disagreement={}
    for m in METHODS:
        counts=[d["rivals"][m] for d in local.values()]
        disagreement[m]={k:sum(c[k] for c in counts) for k in ("all","split_comparisons","parser_only","rival_only")}
        disagreement[m]["sheets"]=sum(c["split_comparisons"]>0 for c in counts)
    omissions={s:matched([r for r in rows if r["sheet"]!=s]) for s in by_sheet if len(by_sheet)>1}
    deltas={s:b["gain"] for s,b in omissions.items()}
    n=sum(r["gold"]>0 for r in rows)
    enough=n>=200 and len(by_sheet)>=10 and all(d["split_comparisons"]>=30 and d["sheets"]>=8 for d in disagreement.values())
    status="insufficient"
    if enough:
        status="advance" if 20*total["gain"]>=n and all(x>0 for x in deltas.values()) else "failed"
    crossed=[r for r in rows if r["cross"]]
    outcome=Counter(dict.fromkeys(("intact","abstain","exact","wrong"),0))
    for r in crossed:
        p=r["slot"]
        key="abstain" if p is None else "intact" if p==0 else "exact" if p==r["gold"] else "wrong"
        outcome[key]+=1
    report=dict(parser=confusion(rows),known=confusion([r for r in rows if r["known"]]),
        unseen=confusion([r for r in rows if not r["known"]]),rivals=total["curves"],disagreements=disagreement,
        irreducible_errors=sum(c.total()-max(c.values()) for c in by_input.values()),
        conflicting_inputs=sum(len(c)>1 for c in by_input.values()),cross_seam=len(crossed),
        multiple_legal=sum(len(r["alternatives"])>=2 for r in rows),gain=total["gain"],after_omission=deltas,status=status)
    extra=dict(overall=total,omissions=omissions,sheets=local,
               missed_legal=sum(bool(r["gold"]) and r["slot"]!=r["gold"] and r["gold"] in r["alternatives"] for r in rows),
               crossed_outcomes=dict(outcome))
    return report,extra
