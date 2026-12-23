"""Evaluate the E2327 and E2337 copy constraints on a known self-citation manuscript."""
from collections import defaultdict
from statistics import mean

from src.statistics.adjacent_line_inheritance import capacities, near
from src.statistics.campaign_books import ROOT, observation
from src.statistics.unbounded_component_inheritance import pair
from tools.campaign_known_book import load_book,save


def pairs(rows):
    tails={(r["page"],r["ordinal"]):(r["group"],r["words"][1:]) for r in rows if len(r["words"])>=5}
    for (pg,i),(group,donor) in tails.items():
        if i%2==1 and (pg,i+1) in tails:
            g,target=tails[pg,i+1]
            if g!=group:
                raise ValueError("Different physical groups on one page")
            yield group,pg,i,donor,target


def measure(rows):
    cases=[]
    by_group=defaultdict(list)
    for g,p,i,donor,target in pairs(rows):
        masks=[sum(1<<j for j,y in enumerate(target) if near(x,y)) for x in donor]
        c=capacities(masks,len(target),False)
        broad=pair({"EVA":donor},{"EVA":target},False)
        ind=broad["bounds"]["EVA_IND"]
        rep=broad["bounds"]["EVA_REP"]
        item=dict(group=g,page=p,donor=i,targets=len(target),ordered_visible=c["forward"],
                  ordered_one_edit=c["generous"],free_one_edit=c["any_generous"],
                  ordered_single_block=ind[0],free_single_block=ind[1],
                  ordered_retained=rep[0]/broad["scale"],free_retained=rep[1]/broad["scale"])
        by_group[g].append(item)
        cases.append(item)
    summary={}
    for key in ("ordered_visible","ordered_one_edit","free_one_edit","ordered_single_block","free_single_block",
                "ordered_retained","free_retained"):
        rates=[sum(c[key] for c in items)/sum(c["targets"] for c in items) for items in by_group.values()]
        if not rates:
            continue
        avg=mean(rates)
        omissions=[(sum(rates)-v)/(len(rates)-1) for v in rates] if len(rates)>1 else [avg]
        summary[key]=dict(mean=avg,min=min(avg,*omissions),max=max(avg,*omissions))
    return dict(groups=len(by_group),pairs=len(cases),targets=sum(c["targets"] for c in cases),
                summary=summary,cases=cases)


if __name__=="__main__":
    base=ROOT/"results/E2359"
    books={}
    for w in ("ZL","IT"):
        rows,_=observation(load_book(base/"calibration_v1/reference/timm_0/known_book.json.gz"),w)
        books[w]=measure(rows)
        print(w,books[w]["pairs"],books[w]["targets"],{k:round(v["mean"],4) for k,v in books[w]["summary"].items()})
    save(base/"timm_copy_bounds.json",books)
