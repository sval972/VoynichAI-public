"""SEABOR v1.1 historical pilot. Custody, prediction and grading have separate entry points."""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path


def digest(*parts):
    return hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()


def write_once(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    content = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    if path.exists():
        if content != path.read_bytes():
            raise ValueError(f"Existing result differs at {path}")
    else:
        with path.open("xb") as out:
            out.write(content)


def prepare(source, workspace):
    def table(name):
        with (source / (name + ".csv")).open(encoding="utf8", newline="") as stream:
            return list(csv.DictReader(stream))

    languages = {r["ID"]: r for r in table("languages")}
    concepts = {r["ID"]: r["Concepticon_ID"] for r in table("parameters")}
    loans = {r["Target_Form_ID"] for r in table("borrowings") if r["ID"].startswith("expert-")}
    experts = {r["Form_ID"]: r["Cognateset_ID"] for r in table("cognates")
               if r["Cognate_Detection_Method"] == "expert" and r["Doubt"] == "false"}
    pool = defaultdict(lambda: defaultdict(list))
    for row in table("forms"):
        seq = row["Segments"].split()
        if (row["ID"] in experts and row["ID"] not in loans and len(seq) >= 3
                and set(seq).isdisjoint({"+", "_", "#"})):
            pool[row["Language_ID"]][concepts[row["Parameter_ID"]]].append((row, seq))
    valid = {lang: {c for c, forms in by_concept.items() if len(forms) == 1}
             for lang, by_concept in pool.items()}
    pairs = {}
    for family in sorted({r["Family"] for r in languages.values()}):
        candidates = [(a, b) for a, b in combinations(sorted(languages), 2)
                      if languages[a]["Family"] == languages[b]["Family"] == family
                      and languages[a]["Glottocode"] != languages[b]["Glottocode"]]
        cross_source = [(a, b) for a, b in candidates if languages[a]["Dataset"] != languages[b]["Dataset"]]
        pairs[family] = min(cross_source or candidates, key=lambda ab: (-len(valid[ab[0]] & valid[ab[1]]), ab))

    candidates = [b for _, b in pairs.values()]
    parent = {}
    def root(x):
        parent.setdefault(x, x)
        while x != parent[x]:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    common = {}
    records = {}
    owners = {}
    for q, _ in pairs.values():
        common[q] = set.intersection(*(valid[a] for a in [q] + candidates))
        for c in common[q]:
            for lang in [q] + candidates:
                row, seq = pool[lang][c][0]
                obs = (seq[0], seq[(len(seq)-1)//2], seq[-1])
                for key in [(lang, obs), ("expert", experts[row["ID"]])]:
                    previous = owners.setdefault(key, c)
                    parent[root(c)] = root(previous)
                records[lang, c] = (obs, len(seq), experts[row["ID"]], row["Source"])
    components = defaultdict(list)
    for c in parent:
        components[root(c)].append(c)
    groups = sorted(components.values(), key=lambda cs: digest("seabor-split-v1", *sorted(cs)))
    policy = ["fit", "fit", "dev", "held", "held"]
    split = {c: policy[i % len(policy)] for i, group in enumerate(groups) for c in group}
    blind, lengths, truth, info = {}, {}, {}, {}
    for family, (q, positive) in pairs.items():
        panel = digest("panel", q)[:16]
        lists, labels, reference = {}, {}, {}
        query_id = digest("list", panel, q)[:16]
        for lang in [q] + candidates:
            label = digest("list", panel, lang)[:16]
            words = {s: {} for s in ("fit", "dev", "held")}
            for c in common[q]:
                obs, length, cog, _ = records[lang, c]
                handle = digest("word", panel, lang, c)[:24]
                words[split[c]][handle] = [digest("symbol", lang, t)[:24] for t in obs]
                labels[handle] = cog
                reference[handle] = length
            lists[label] = words
        blind[panel] = {"query": query_id, "lists": lists}
        lengths[panel] = reference
        truth[panel] = {"positive": digest("list", panel, positive)[:16], "sets": labels,
                        "family": family, "languages": {digest("list", panel, a)[:16]: a for a in [q]+candidates}}
        info[family] = {"query": q, "positive": positive, "common": len(common[q]),
                        "length_matched": sum(len({records[a,c][1] for a in [q]+candidates}) == 1 for c in common[q]),
                        "source_by_variety": {a: dict(Counter(records[a,c][3] for c in common[q])) for a in [q]+candidates},
                        "concept_counts": dict(Counter(split[c] for c in common[q]))}
    write_once(workspace/"masked.json", blind)
    write_once(workspace/"lengths.json", lengths)
    write_once(workspace/"key.json", truth)
    write_once(workspace/"support.json", {"panels": info, "components": len(groups),
               "distinct_concepts": len(split), "largest_component": max(map(len, groups))})


def profile(words):
    positional = defaultdict(Counter)
    for seq in words.values():
        for i, sign in enumerate(seq):
            positional[sign][i] += 1
    return {sign: (math.sqrt(sum(counts.values())/(3*len(words))),
                   [(counts[i]+1)/(sum(counts.values())+3) for i in range(3)])
            for sign, counts in positional.items()}


def shuffled(words):
    ids = sorted(words)
    parts = [sorted(ids, key=lambda h: digest("shuffle", i, h)) for i in range(3)]
    return {h: [words[parts[i][j]][i] for i in range(3)] for j,h in enumerate(ids)}


def predict(masked, lengths):
    output = {}
    for panel, data in masked.items():
        q = data["query"]
        lists = data["lists"]
        out = {}
        if any(not words[s] for words in lists.values() for s in ("fit","dev","held")):
            output[panel] = {"ineligible": "empty partition"}
            continue
        for method in ("position", "frequency", "length", "shuffled"):
            out[method] = {}
            for phase in ("dev", "held"):
                estimates = {}
                for cand in sorted(set(lists) - {q}):
                    pa, pb = profile(lists[q]["fit"]), profile(lists[cand]["fit"])
                    words = lists[cand][phase]
                    if method == "shuffled":
                        words = shuffled(words)
                    def cost(a, b, u, v):
                        if method == "length":
                            return abs(lengths[panel][a]-lengths[panel][b])
                        parts = []
                        for lsign, rsign in zip(u,v,strict=True):
                            if lsign not in pa or rsign not in pb:
                                parts.append(1.)
                                continue
                            f, pos = pa[lsign]
                            g, other = pb[rsign]
                            diff = abs(f-g)
                            if method != "frequency":
                                diff = 0.5*diff+0.25*sum(abs(x-y) for x,y in zip(pos,other,strict=True))
                            parts.append(diff)
                        return round(sum(parts)/3,12)
                    choices, minima = {}, []
                    for a,u in lists[q][phase].items():
                        costs = {b:cost(a,b,u,v) for b,v in words.items()}
                        best = min(costs.values())
                        winners = [b for b,loss in costs.items() if loss == best]
                        choices[a] = winners[0] if len(winners)==1 else None
                        minima.append(best)
                    estimates[cand] = {"loss":round(math.fsum(minima)/len(minima),12), "choices":choices}
                out[method][phase] = estimates
        output[panel] = out
    return output


def grade(predictions, truth):
    results={}
    for method in ("position","frequency","length","shuffled"):
        calibrator = "position" if method == "shuffled" else method
        run = {p:r for p,r in predictions.items() if "ineligible" not in r}
        if not run:
            return {"ineligible": list(predictions)}
        cutoff = min(v["loss"] for p,r in run.items() for c,v in r[calibrator]["dev"].items()
                     if c != truth[p]["positive"])
        panels = {}
        for p,r in run.items():
            key = truth[p]
            positive = key["positive"]
            held = r[method]["held"]
            def decision(names):
                best = min(held[n]["loss"] for n in names)
                winners = [n for n in names if held[n]["loss"] == best]
                if len(winners)!=1 or best>=cutoff:
                    return "abstain"
                return "true" if winners[0]==positive else "false"
            panel={"present": decision(held), "absent":decision(set(held)-{positive}),
                   "held_loss":{key["languages"][n]:v["loss"] for n,v in held.items()}}
            if method != "shuffled":
                # A shuffled triple need not denote any original lexical item.
                candidate_sets = {key["sets"][h] for h in key["held_candidate_handles"]}
                counts = Counter()
                for a,b in held[positive]["choices"].items():
                    counts["total"] += 1
                    counts["opportunities"] += key["sets"][a] in candidate_sets
                    outcome = "tie" if b is None else "correct" if key["sets"][a]==key["sets"][b] else "wrong"
                    counts[outcome] += 1
                panel["words"] = dict(counts)
            panels[key["family"]] = panel
        results[method] = {"strict_cutoff":cutoff,"panels":panels}
    return results


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["prepare","predict","grade"])
    parser.add_argument("workspace",type=Path)
    parser.add_argument("artifact",type=Path,help="CLDF directory or saved predictions")
    args=parser.parse_args()
    work=args.workspace
    def load(path):
        return json.loads(path.read_bytes())
    if args.stage=="prepare":
        prepare(args.artifact,work)
    elif args.stage=="predict":
        data=load(work/"masked.json")
        lengths=load(work/"lengths.json")
        first=predict(data,lengths)
        for panel in data.values():
            for name,words in panel["lists"].items():
                for partition in words.values():
                    for h,seq in partition.items():
                        partition[h] = [digest("rename",name,s) for s in seq]
        assert first == predict(data,lengths)
        write_once(args.artifact,first)
    else:
        data=load(work/"masked.json")
        key=load(work/"key.json")
        for panel,k in key.items():
            k["held_candidate_handles"]=sorted(data[panel]["lists"][k["positive"]]["held"])
        write_once(args.artifact.with_name("grade.json"),grade(load(args.artifact),key))
