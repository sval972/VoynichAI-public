"""Historical word-list pilot custody. The estimator receives only anonymous sign strings."""
import csv
from collections import Counter, defaultdict
from pathlib import Path

from seabor_calibration import digest, write_once

IE = ("298", "295")
SEA = ("Mien", "KimMun", "Guangzhou", "MashanBaishan")
ROLES = ("query", "relative", "copy", "broken", "foil1", "foil2")
RESULT = Path("results/feasibility/fullform_20261130")
WORK = Path("tmp/fullform_20261130")


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def inventory():
    records, metadata = {}, {}
    audit = {}
    for source, selected in (("iecor_v12", IE), ("seabor_v11", SEA)):
        base = Path("tmp") / source / "cldf"
        languages = {r["ID"]: r for r in table(base / "languages.csv")}
        metadata.update({lang: {k: languages[lang][k] for k in ("Name", "Glottocode", "Family")}
                         for lang in selected})
        concepts = {r["ID"]: r["Concepticon_ID"] for r in table(base / "parameters.csv")}
        classes = defaultdict(set)
        for r in table(base / "cognates.csv"):
            if r["Cognate_Detection_Method"] == "expert" and r["Doubt"] == "false":
                classes[r["Form_ID"]].add(r["Cognateset_ID"])
        if selected == IE:
            raw = {r["id"]: r for r in table(base.parent / "raw/cognateclass.csv")}
            bad_class = {c for c,r in raw.items() if "True" in
                         (r["loanword"], r["dubiousSet"], r["parallelLoanEvent"], r["ideophonic"],
                          r["parallelDerivation"]) or r["alsoUsedInOtherMeanings"] and not r["supersetid"]
                         or r["proposedAsCognateTo_id"] or r["lateParallelDerivationWithCognate_id"]}
            bad_class.update(r["Cognateset_ID"] for r in table(base / "loans.csv"))
            used = set.union(*classes.values())
            assert used <= raw.keys()
            linked = {c:r["supersetid"] for c,r in raw.items() if r["supersetid"]}
            audit.update(raw_classes=len(raw), raw_with_superset=len(linked), distinct_supersets=len(set(linked.values())),
                         expert_classes=len(used), expert_classes_with_superset=len(used & linked.keys()),
                         flagged_loan_classes=sum(r["loanword"]=="True" for r in raw.values()),
                         loan_rows=len(table(base/"loans.csv")))
            bad_form = set()
            field = "Phonemic_Segments"
        else:
            bad_form = {r["Target_Form_ID"] for r in table(base/"borrowings.csv") if r["ID"].startswith("expert-")}
            bad_class, linked = set(), {}
            field = "Segments"
        options = defaultdict(list)
        for r in table(base/"forms.csv"):
            lang = r["Language_ID"]
            concept = concepts[r["Parameter_ID"]]
            if lang not in selected or not concept:
                continue
            full = tuple(r[field].split())
            ids = classes.get(r["ID"],set())
            if (len(ids)!=1 or r["ID"] in bad_form or ids & bad_class or not full
                    or set(full) & {"+","_","#","?","Ø","/"} or any("/" in s for s in full)):
                continue
            c = next(iter(ids))
            options[lang,concept].append((full, source+":"+c, linked.get(c),r["Source"]))
        records.update({k:v[0] for k,v in options.items() if len(v)==1})
    return records, metadata, audit


def frame():
    records, metadata, audit = inventory()
    panels = {pair[0]: set.intersection(*[{c for l,c in records if l==lang} for lang in (*pair,*SEA[2:])])
              for pair in (IE, SEA[:2])}
    common = set.union(*panels.values())
    # Construct components before restricting to the common panel, so an unused term can bridge roots.
    by_key = defaultdict(set)
    for (lang,c),(form,cls,sup,_) in records.items():
        by_key[lang,form].add(c)
        by_key["class",cls].add(c)
        if sup: by_key["IE-superset",sup].add(c)
    neighbors = defaultdict(set)
    for cs in by_key.values():
        first = min(cs)
        neighbors[first].update(cs)
        for c in cs: neighbors[c].add(first)
    unseen = set(neighbors)
    groups = []
    while unseen:
        stack = [min(unseen)]
        component = set()
        while stack:
            c = stack.pop()
            if c not in unseen: continue
            unseen.remove(c)
            component.add(c)
            stack.extend(neighbors[c] & unseen)
        if component.intersection(common):
            groups.append(sorted(component))
    groups.sort(key=lambda g: digest("full-form-split-1",*g))
    split = defaultdict(list)
    for i,g in enumerate(groups):
        split[("fit","fit","dev","held")[i%4]].extend(set(g).intersection(common))
    by_panel = {q:{p:sorted(set(cs)&allowed,key=lambda c:digest("full-form-frame",c))
                   for p,cs in split.items()} for q,allowed in panels.items()}
    k = min(16, *(len(parts[p]) for parts in by_panel.values() for p in ("dev","held")))
    for parts in by_panel.values():
        for phase in ("dev","held"): del parts[phase][k:]
    assert all(len(parts["fit"])>=10 for parts in by_panel.values()) and k>=5, (k,{q:{p:len(s) for p,s in ps.items()} for q,ps in by_panel.items()})
    group_index={c:i for i,g in enumerate(groups) for c in g}
    assert len({group_index[c] for cs in split.values() for c in cs})==sum(len({group_index[c] for c in cs}) for cs in split.values())
    info = dict(audit, languages=metadata, common=len(common), connected_groups=len(groups),
                group_counts={p:len({group_index[c] for c in cs}) for p,cs in split.items()},
                sizes={q:{p:len(cs) for p,cs in ps.items()} for q,ps in by_panel.items()},
                enrolled_groups={q:{p:len({group_index[c] for c in cs}) for p,cs in ps.items()} for q,ps in by_panel.items()},
                sources={l:dict(Counter(records[l,c][3] for c in common if (l,c) in records)) for l in metadata})
    return records, by_panel, info


def prepare():
    records,split,info=frame()
    write_once(RESULT/"support.json",info)
    masked,keys={},{}
    for query, relative in (IE, SEA[:2]):
        panel=digest("panel-01",query)[:16]
        names=dict(zip(ROLES,(query,relative,query,query,*SEA[2:]),strict=True))
        lists={}
        key={"roles":{}, "words":{}, "query_name":query}
        for role,lang in names.items():
            label=digest("opaque-list",panel,role)[:24]
            key["roles"][role]=label
            lists[label]={}
            for phase,cs in split[query].items():
                forms={c:list(records[lang,c][0]) for c in cs}
                if role=="broken":
                    for i in range(max(map(len,forms.values()))):
                        dst=sorted(c for c,word in forms.items() if len(word)>i)
                        src=sorted(dst,key=lambda c:digest("break",panel,phase,i,c))
                        vals=[forms[c][i] for c in src]
                        for c,v in zip(dst,vals,strict=True): forms[c][i]=v
                    changes = defaultdict(set)
                    for c,sequence in forms.items():
                        for original,replacement in zip(records[lang,c][0],sequence,strict=True):
                            changes[original].add(replacement)
                    assert any(len(outputs)>1 for outputs in changes.values())
                words={}
                for c,word in forms.items():
                    h=digest("opaque-word",label,c)[:24]
                    words[h]=[digest("opaque-sign",label,s)[:24] for s in word]
                    key["words"][h]=[c,records[lang,c][1]]
                lists[label][phase]=dict(sorted(words.items()))
        masked[panel]={"query":key["roles"]["query"],"lists":lists}
        keys[panel]=key
    write_once(WORK/"masked.json",masked)
    write_once(WORK/"key.json",keys)


if __name__=="__main__":
    prepare()
