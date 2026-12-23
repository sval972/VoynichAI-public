"""Construct the matched opportunities from only Chinese labels and native padding counts."""
from collections import Counter, defaultdict
from functools import lru_cache
import json

from tools.sbj_opportunity import SOURCE


def exact_boundaries(singles, adjacent):
    pairs = list(zip(singles, singles[1:]))
    # Place the published pairs as an ordered subsequence of possible adjacencies.
    # A missing adjacency is exactly a gap boundary; demand a unique solution.
    @lru_cache(None)
    def paths(i,j):
        if i==len(pairs):
            return ((),) if j==len(adjacent) else ()
        if len(pairs)-i < len(adjacent)-j:
            return ()
        solutions = [(i+1,)+p for p in paths(i+1,j)]
        if j<len(adjacent) and pairs[i]==adjacent[j]:
            solutions.extend(paths(i+1,j+1))
        return tuple(solutions[:2])
    result = paths(0,0)
    if len(result)!=1:
        raise ValueError("Nonunique or inconsistent boundary map")
    return (0,*result[0],len(singles))


def panel():
    metadata={r["file"]:r for r in json.loads((SOURCE/"opportunity_metadata.json").read_bytes())}
    index={r["file"]:r for r in json.loads((SOURCE/"eligible_dictionary_index.json").read_bytes())}
    excluded={ch for key,entry in metadata.items() if index[key]["stage"]==0
              for row in entry["rows"] for ch in row["ch"]}
    standard=json.loads((SOURCE/"standard_clue_characters.json").read_bytes())["characters"]
    if len(standard)!=19 or any(type(c) is not int for c in standard) or len(set(standard))!=19:
        raise ValueError("Expected 19 distinct numeric clue characters")
    excluded.update(standard)
    groups={}
    for key,entry in metadata.items():
        m=index[key]
        if m["stage"]!=2:
            continue
        other=key[:-5]+"1.dic"
        rows=metadata[other]["rows"]
        single=[r["ch"][0] for r in rows]
        pairs=[tuple(row["ch"]) for row in entry["rows"]]
        bounds=exact_boundaries(single,pairs)
        groups[other]=(m,[single[i:j] for i,j in zip(bounds,bounds[1:])])
    return groups,excluded


def eligible(groups,excluded):
    train=defaultdict(list)
    val=[]
    for entry,(m,gaps) in sorted(groups.items()):
        for g,gap in enumerate(gaps):
            for i,ch in enumerate(gap):
                j=len(gap)-i-1
                if ch in excluded or abs(i-j)<3 or gap[j]==ch:
                    continue
                row=(entry,g,i,j,ch,m["folio"])
                if m["split"]=="train":
                    train[ch].append(row)
                elif m["split"]=="validation":
                    val.append(row)
                else:
                    raise ValueError("Unexpected split")
    return train,[r for r in val if r[4] in train]


def comparison_cases(groups, excluded):
    train, held = eligible(groups, excluded)

    def neighbors(row):
        entry, number, i, _, _, _ = row
        gap = groups[entry][1][number]
        return set(gap[max(0,i-1):i] + gap[i+1:i+2])

    def mirror(row):
        return groups[row[0]][1][row[1]][row[3]]

    result = []
    for row in held:
        refs = [r for r in train[row[4]] if not neighbors(r) & neighbors(row) and mirror(r) != mirror(row)]
        if refs:
            result.append((row, refs))
    tested={r[4] for r,_ in result}
    if len(tested)!=16 or tested & excluded:
        raise ValueError("Incorrect or excluded tested identity")
    return result


if __name__=="__main__":
    groups,excluded=panel()
    train,held=eligible(groups,excluded)
    print(len(groups),len(held),len({r[4] for r in held}),dict(sorted(Counter(r[5] for r in held).items())))
