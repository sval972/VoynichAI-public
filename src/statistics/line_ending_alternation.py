"""Compare three pairings of identical four terminal words; no pronunciation model."""
from collections import Counter, defaultdict
from itertools import combinations
import re
import statistics

from src.statistics.page_turn_repetition import native_edge

PAIRS = (((0,1),(2,3)), ((0,2),(1,3)), ((0,3),(1,2)))
KEYS = ("adjacent","alternate","nested")
FEATURES = ("suffix","prefix","whole")


def poem_windows(raw):
    text = raw.decode("utf-8-sig")
    lines = text.splitlines()
    starts = [i for i,s in enumerate(lines) if re.match(r"^\*{3}\s*START OF (THIS|THE) PROJECT GUTENBERG",s,re.I)]
    ends = [i for i,s in enumerate(lines) if re.match(r"^\*{3}\s*END OF (THIS|THE) PROJECT GUTENBERG",s,re.I)]
    assert len(starts)==len(ends)==1 and starts[0]<ends[0]
    title = "\n".join(lines[:starts[0]+12]).lower()
    assert "sonnet" in title and "shakespeare" in title
    blocks = {}
    current = None
    for s in lines[starts[0]+1:ends[0]]:
        s = s.strip()
        if re.fullmatch(r"(?:[IVXLCDM]+|[1-9][0-9]{0,2})[.]?",s):
            current = s.rstrip(".")
            assert current not in blocks
            blocks[current] = []
        elif s and current:
            blocks[current].append(s)
    anchored, sliding, excluded = {},{},{}
    for key, lines in blocks.items():
        endings = [re.search(r"([A-Za-z]+(?:['’][A-Za-z]+)*)[^A-Za-z]*$",s) for s in lines]
        if len(lines)!=14 or not all(endings):
            excluded[key] = len(lines)
            continue
        words = [m[1].lower() for m in endings]
        anchored[key] = [tuple(words[i:i+4]) for i in (0,4,8)]
        sliding[key] = [tuple(words[i:i+4]) for i in range(9)]
    return anchored,sliding,excluded


def native(rows,split):
    by_page = defaultdict(list)
    for row in rows:
        g = row["folio_group"]
        assert row["split"]==split[g]["split"]=="train" and row["page"] in split[g]["pages"]
        if g in ("f1","f116") or not re.match(r"f(?:[2-9]|[1-9][0-9]|10[0-9]|11[0-5])[rv]",row["page"]):
            continue
        by_page[row["source_id"],row["page"]].append(row)
    quartets = {"ZL":{},"IT":{}}
    for (view,page), block in by_page.items():
        current = []
        for row in sorted(block,key=lambda r:r["source_line_start"]):
            if row["locus_type"] not in ("P0","P1") or row["locus_id"]=="f111r.14":
                current.clear()
                continue
            end = native_edge(row)["last"]
            if not end or len(end)<3:
                current.clear()
                continue
            n = row["locus_number"]
            if "%" in row["inline_annotations"] or current and current[-1][0]!=n-1:
                current.clear()
            current.append((n,end))
            if len(current)>=4:
                tail = current[-4:]
                quartets[view][row["folio_group"],page,n] = tuple(x[1] for x in tail)
            if "$" in row["inline_annotations"]:
                current.clear()
    quartets["AGREE"] = {k:w for k,w in quartets["ZL"].items() if quartets["IT"].get(k)==w}
    return quartets


def match(a,b,feature):
    if feature=="whole":
        return a==b
    return a!=b and len(a)>=2 and len(b)>=2 and (
        a[-2:]==b[-2:] if feature=="suffix" else a[:2]==b[:2])


def totals(windows,audit):
    sums = {f:[0,0,0] for f in FEATURES}
    ceiling = 0
    for words in windows:
        for f in FEATURES:
            values = [sum(match(words[i],words[j],f) for i,j in pairing) for pairing in PAIRS]
            if audit:
                # Each edge between two slots belongs to exactly one perfect pairing.
                alt = [0,0,0]
                for i,j in combinations(range(4),2):
                    if match(words[i],words[j],f):
                        idx = 1 if j-i==2 else 2 if (i,j) in ((0,3),(1,2)) else 0
                        alt[idx]+=1
                assert alt==values
            for i,n in enumerate(values):
                sums[f][i]+=n
            if f=="suffix":
                ceiling+=max(values)-values[1]
    return dict(windows=len(windows),hits=sums,extra_available=ceiling)


def study(groups,audit):
    measurements = {g:totals(ws,audit) for g,ws in groups.items() if ws}
    def stats(keys):
        if not keys:
            return {}
        means = {f:[statistics.mean(measurements[k]["hits"][f][i]/(2*measurements[k]["windows"])
                                   for k in keys) for i in range(3)] for f in FEATURES}
        gaps = {}
        for i in (0,1):
            advantage = {f:means[f][i]-max(means[f][:i]+means[f][i+1:]) for f in FEATURES}
            gaps[KEYS[i]] = [advantage["suffix"],advantage["suffix"]-advantage["prefix"]]
        return dict(rates=means,gaps=gaps)
    keys = sorted(measurements)
    observed = stats(keys)
    omissions = [stats([k for k in keys if k!=skip]) for skip in keys] if len(keys)>1 else []
    minima = {rule:[min(x["gaps"][rule][i] for x in omissions) for i in range(2)]
              for rule in ("adjacent","alternate")} if omissions else {}
    return dict(groups=measurements,n=len(keys),windows=sum(x["windows"] for x in measurements.values()),
                observed=observed,omission_min=minima,
                ceiling=statistics.mean(m["extra_available"]/(2*m["windows"]) for m in measurements.values())
                if measurements else None)


def group_native(ledger):
    groups = defaultdict(list)
    for (g,p,n),words in ledger.items():
        groups[g].append(words)
    return groups
