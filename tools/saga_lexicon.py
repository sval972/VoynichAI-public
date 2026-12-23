"""Use anonymous matched passages to predict words on other physical leaves."""
from collections import Counter, defaultdict
import re

from tools.anonymous_saga import Catalogue, DECOY, DONOR, HIDDEN, TARGET, WIDTH, calls, pages


def leaf(page):
    if not re.fullmatch(r"\d+[rv]",page):
        raise ValueError("Unrecognized folio")
    return page[:-1]


def donor_seeds(matches):
    first = {}
    for r in matches:
        first.setdefault(leaf(r["page"]),r)
    leaves = list(first)
    return [first[leaves[k*(len(leaves)-1)//9]] for k in range(10)]


def forecast(sheets,donor,seeds,common,*,shift=0):
    seed_leaves = {leaf(r["page"]) for r in seeds}
    words = defaultdict(set)
    visible = [i for i in range(WIDTH) if i not in HIDDEN]
    for r in seeds:
        for j,i in enumerate(visible):
            identity = sheets[r["page"]][r["start"]+i][0]
            index = visible[(j+shift)%len(visible)]
            lemma = donor[r["donor_page"]][r["donor_start"]+index][1]
            if identity and lemma:
                words[identity].add(lemma)
    mapping = {k:next(iter(v)) for k,v in words.items() if len(v)==1 and not v & common}
    selected = {}
    for page,records in sheets.items():
        group = leaf(page)
        if group in seed_leaves:
            continue
        for i,(identity,_) in enumerate(records):
            if i%WIDTH in HIDDEN or identity not in mapping:
                continue
            selected.setdefault((identity,group),dict(identity=identity,page=page,index=i,
                                                       group=group,prediction=mapping[identity]))
    return list(selected.values())


def geometry(rows):
    by_id = Counter(r["identity"] for r in rows)
    return dict(type_leaves=len(rows),types=len(by_id),lexemes=len({r["prediction"] for r in rows}),
                leaves=len({r["group"] for r in rows}),multileaf_types=sum(k>=2 for k in by_id.values()))


if __name__=="__main__":
    donor = pages(DONOR)
    index = Catalogue(donor)
    for name,sheets in [(DONOR,donor),(TARGET,pages(TARGET))]:
        hits = calls(index,sheets,perturb=name==DONOR)
        seeds = donor_seeds(hits) if name==DONOR else hits
        print(name,geometry(forecast(sheets,donor,seeds,index.common)))
