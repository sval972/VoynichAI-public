"""Matched word-position decisions before and after an independently fitted transcription."""
from collections import Counter, defaultdict
from functools import lru_cache

import numpy as np
from src.statistics import unanchored_reading_code as reading
from src.statistics import leaf_pairing
from src.statistics.currier_position_information import games

ARMS = ("FSG", "EXPANSION_TRACE", "CONVERTED", "ACTUAL")
CONTRASTS = {"recorded_gap": (0,3), "expansion": (0,1), "merger": (1,2),
             "conversion": (0,2), "remaining": (2,3)}


def roster(books, metadata, split, owned):
    labels = defaultdict(set)
    identities = set()
    for row in metadata:
        src, group, page, locus = (row[k] for k in ("source","folio_group","page","locus_id"))
        assert row["split"] == split[group]["split"] == "train" and page in split[group]["pages"]
        if src in leaf_pairing.HASH:
            assert owned or row["source_sha256"] == leaf_pairing.HASH[src]
            identities.add((src,group,page,locus))
            labels[src,page].add((row["states"]["L"],row["codes"]["L"]))
    matched = {}
    for key in sorted(set.intersection(*(set(rows) for rows in books.values()))):
        group,page,locus = key
        styles = set()
        for view in books:
            src = leaf_pairing.SOURCE[view]
            assert (src,group,page,locus) in identities
            styles.update(labels[src,page])
        if len(styles)!=1 or next(iter(styles)) not in (("known","A"),("known","B")):
            continue
        if len({len(rows[key]) for rows in books.values()}) == 1:
            matched[key] = next(iter(styles))[1]
    return matched


def fit_signs(books, folds, view, held, audit):
    fg, eva = books["FG_FSG"], books[view]
    counts = defaultdict(Counter)
    for key in sorted(fg.keys() & eva.keys()):
        if folds[key[0]] != held and len(fg[key]) == len(eva[key]):
            for w,y in zip(fg[key],eva[key]):
                counts[w][y] += 1
    votes, _ = reading.candidates(counts,audit)
    return {c:reading.best(v) for c,v in votes.items()}


def render(word, target, code):
    if min(len(word),len(target))<2 or any(not code.get(c) for c in word):
        return None
    trace = tuple((c,i) for c in word for i in range(len(code[c])))
    converted = "".join(code[c][i] for c,i in trace)
    return (word, trace, converted, target)


def matrices(counts, dictionary, arm):
    width = len(next(iter(counts))[arm])
    arr = np.zeros((width,len(dictionary)),dtype=np.int64)
    for forms,n in counts.items():
        for i,c in enumerate(forms[arm]):
            arr[i,dictionary[c]] += n
    return arr


def score_cell(fit, held, audit):
    scores = []
    for arm in range(4):
        alphabet = sorted({c for counts in (*fit,held) for forms in counts for c in forms[arm]})
        idx = {c:i for i,c in enumerate(alphabet)}
        own, other, query = [matrices(counts,idx,arm) for counts in (*fit,held)]
        v = games(own,other,query,audit)
        scores.append(v.tolist())
    return scores


def fold(books, folds, view, index, matched, audit):
    code = fit_signs(books,folds,view,index,audit)
    encode_word = lru_cache(maxsize=None)(lambda w,y:render(w,y,code))
    donors, queries = defaultdict(Counter), defaultdict(Counter)
    doc = defaultdict(set)
    log = Counter()
    evidence = defaultdict(list)
    for key, style in matched.items():
        group = key[0]
        words, target = books["FG_FSG"][key], books[view][key]
        held = folds[group] == index
        for j,(w,y) in enumerate(zip(words,target,strict=True)):
            if held:
                log["ranks_before_filter"] += 1
            forms = encode_word(w,y)
            if forms is None:
                continue
            cell = (len(w),len(forms[1]),len(y),j==len(words)-1)
            if held:
                log["projectable_ranks"] += 1
                queries[group,style,cell][forms] += 1
            else:
                donors[style,cell][forms] += 1
                doc[style,cell].add(group)
    for (group,style,cell), query in sorted(queries.items()):
        labels = (style, "B" if style=="A" else "A")
        if any(len(doc[s,cell])<2 or sum(donors[s,cell].values())<20 for s in labels):
            continue
        fit = [donors[s,cell] for s in labels]
        scores = score_cell(fit,query,audit)
        evidence[group,style].append(dict(cell=cell, words=sum(query.values()), scores=scores))
    result = []
    for (group,style),rows in sorted(evidence.items()):
        n = sum(r["words"] for r in rows)
        scores = sum(r["words"]*np.array(r["scores"]) for r in rows)/n
        result.append(dict(group=group,style=style,words=n,scores=scores.tolist(),cells=rows))
    return result, dict(code=code, coverage=dict(log))


def evaluate(rows, seed):
    if len(rows)<2:
        return dict(decision="INSUFFICIENT",groups=len(rows),words=sum(r["words"] for r in rows))
    x = np.array([r["scores"] for r in rows])
    delta = x[:,:,[0,2]] - x[:,:,[1,3]]
    n = len(rows)
    draws = np.random.default_rng(seed).integers(n,size=(2000,n))
    stats = {}
    for label,(a,b) in CONTRASTS.items():
        z = delta[:,a]-delta[:,b]
        full = z.mean(axis=0)
        omits = np.vstack([full,(z.sum(axis=0)-z)/(n-1)])
        ci = np.quantile(z[draws].mean(axis=1),[.025,.975],axis=0)
        stats[label] = dict(mean=full.tolist(),low=omits.min(axis=0).tolist(),high=omits.max(axis=0).tolist(),ci=ci.tolist())
    assert np.allclose(np.array(stats["expansion"]["mean"])+stats["merger"]["mean"],stats["conversion"]["mean"])
    words = sum(r["words"] for r in rows)
    def positive(k, threshold):
        return np.all(np.array(stats[k]["low"])>threshold) and np.all(np.array(stats[k]["ci"][0])>0)
    def small(k):
        return max(np.abs(np.array([stats[k]["low"],stats[k]["high"],*stats[k]["ci"]])).flat)<.02
    if n<8 or words<300:
        decision = "INSUFFICIENT"
    elif positive("recorded_gap",.015) and positive("conversion",.015) and small("remaining"):
        decision = "CONVERSION_REPRODUCES_GAP"
    elif small("recorded_gap"):
        decision = "MATCHED_GAP_SMALL"
    else:
        decision = "UNRESOLVED"
    return dict(decision=decision, groups=n, words=words, mean_excess=delta.mean(axis=0).tolist(),
                contrasts=stats, geometry_positive=bool(positive("expansion",.01)),
                merger_positive=bool(positive("merger",.01)))
