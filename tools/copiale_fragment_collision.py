"""Source-only partitions first; delayed documentary grading of identical columns."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import io
import json
from tools import run_copiale_count_key as adapter
from src.statistics.copiale_count_key import authenticated_prefix, key_class

DEST = Path("results/exploratory")
SOURCE = DEST / "20261203_copiale_short_source.json"
OUT = DEST / "20261203_copiale_short_grades.json"


def serialize(data):
    return (json.dumps(data,sort_keys=True,indent=2)+"\n").encode()


def get_rows():
    raw=Path(adapter.TRAIN).read_bytes()
    assert sha256(raw).hexdigest()==adapter.HASHES[adapter.TRAIN]
    # E2333 documented the exact prefix length. Never deserialize a later manifest row.
    with gzip.GzipFile(fileobj=io.BytesIO(raw)) as manifest:
        selected=[json.loads(manifest.readline()) for _ in range(1017)]
    assert {r["page_id"] for r in selected}==set(range(1,61))
    assert [r["row_index"] for r in selected]==list(range(1017))
    data=[]
    seen={}
    with Path(adapter.LEDGER).open("rb",buffering=0) as src:
        for meta,blob in zip(selected,authenticated_prefix(src,[r["target_row_blob_sha256"] for r in selected],seen),strict=True):
            r=json.loads(blob)
            assert r["parent_pair"]==meta["parent_pair"] and r["row_index"]==meta["row_index"]
            assert meta["parent_pair"]["pair_role"]=="BODY_FORMAT_CORRESPONDENCE_CANDIDATE"
            pairs=r["cipher_code_counts"]
            assert sorted(dict(pairs).items())==[tuple(x) for x in pairs]
            data.append((meta["page_id"], Counter(dict(pairs))))
    assert seen.items()<=json.loads(Path("results/E2333/producer_prefix.json").read_bytes()).items()
    return data,seen


def group(rows,ids,codes):
    blocks=defaultdict(list)
    for c in codes: blocks[tuple(rows[i][1][c] for i in ids)].append(c)
    return blocks


def counts(blocks):
    return dict(unseen=sum(len(v) for p,v in blocks.items() if not any(p)),
                unique=sum(len(v) for p,v in blocks.items() if any(p) and len(v)==1),
                ambiguous=sum(len(v) for p,v in blocks.items() if any(p) and len(v)>1))


def certificates(rows,ids,codes):
    full=group(rows,ids,codes)
    # Each distinct column needs separating from each other distinct column.
    columns=list(full)
    edges={}
    for a,b in combinations(columns,2):
        mask=sum(1<<i for i,(n,m) in enumerate(zip(a,b)) if n!=m)
        edges.setdefault(mask,(full[a][0],full[b][0]))
    used=0
    disjoint=[]
    for mask,pair in sorted(edges.items(),key=lambda x:(x[0].bit_count(),x[1])):
        if not mask & used:
            used|=mask
            disjoint.append(pair)
    # A Python bitset at each row indexes all pair constraints it covers.
    labels=list(edges)
    bitsets=[sum(1<<j for j,m in enumerate(labels) if m>>i&1) for i in range(len(ids))]
    need=(1<<len(labels))-1
    chosen=[]
    while need:
        i=max(range(len(ids)),key=lambda i:(need & bitsets[i]).bit_count())
        need &= ~bitsets[i]
        chosen.append(i)
    for i in chosen[::-1]:
        cover=0
        for j in chosen:
            if j!=i: cover|=bitsets[j]
        if cover==(1<<len(labels))-1:chosen.remove(i)
    subset=[ids[i] for i in chosen]
    verify=group(rows,subset,codes)
    assert {tuple(x) for x in verify.values()}=={tuple(x) for x in full.values()}
    usedrows=set()
    for c,d in disjoint:
        diff={i for i in ids if rows[i][1][c]!=rows[i][1][d]}
        assert diff and diff.isdisjoint(usedrows)
        usedrows.update(diff)
    return dict(lower=len(disjoint),upper=len(subset),disjoint_pairs=disjoint,cover_global_rows=subset,
                distinct_columns=len(full),distinct_line_constraints=len(labels))


def structural(rows):
    codes=sorted({c for _,x in rows for c in x})
    groups={}
    proof={}
    for h in (0,1):
        ids=[i for i,(p,x) in enumerate(rows) if p%2==h]
        proof[h]=certificates(rows,ids,codes)
        used=set()
        for p in sorted({rows[i][0] for i in ids}):
            ranked=sorted([i for i in ids if rows[i][0]==p],
                          key=lambda i:sha256(f"copiale-short-v1|{p}|{i}".encode()).digest())
            for k in (2,4,8):
                if len(ranked)<k:continue
                key=f"{h}/{p}/{k}"
                ix=ranked[:k]
                groups[key]=(ix,group(rows,ix,codes))
                if k==8:
                    assert used.isdisjoint(ix)
                    used.update(ix)
        groups[f"{h}/all/0"]=(ids,group(rows,ids,codes))
    return codes,groups,proof


def main():
    rows,receipt=get_rows()
    codes,groups,proof=structural(rows)
    def public_block(ix,bs):
        return dict(rows=ix,counts=counts(bs),classes=[dict(members=v,unseen=not any(p)) for p,v in bs.items()])
    structure=dict(inventory=codes,proof=proof,prefix=receipt,
                   panels={k:public_block(*v) for k,v in groups.items()})
    source_bytes=serialize(structure)
    SOURCE.write_bytes(source_bytes)
    # The documentary key enters only after source equivalences & bounds are saved.
    raw=Path(adapter.KEY).read_bytes()
    assert sha256(raw).hexdigest()==adapter.HASHES[adapter.KEY]
    supplied=json.loads(raw)
    key={c:key_class(supplied.get(c)) for c in set(codes)|set(supplied)}
    letters={c:v for c,(kind,v) in key.items() if kind=="letter"}
    grad={}
    example=None
    for name,(ix,bs) in groups.items():
        h=int(name[0])
        opposite=Counter()
        for page,r in rows:
            if page%2!=h: opposite.update(r)
        g=Counter()
        for vector,members in bs.items():
            vs=[c for c in members if c in letters]
            affected=set()
            for c,d in combinations(vs,2):
                if letters[c]==letters[d]:continue
                affected.update((c,d))
                g["different_value_pairs_"+("observed" if any(vector) else "unseen")]+=1
                if example is None and any(vector):
                    orig,alter=letters[c],letters[d]
                    totals=[Counter({orig:rows[i][1][c],alter:rows[i][1][d]}) for i in ix]
                    swapped=[Counter({orig:rows[i][1][d],alter:rows[i][1][c]}) for i in ix]
                    assert totals==swapped
                    example=dict(panel=name,signs=[c,d],letters=[orig,alter],counts=list(vector),target_before_and_after=totals)
            g["observed_letters_with_different_letter_exchange" if any(vector) else "unseen_letters_with_different_letter_exchange"]+=len(affected)
            g["opposite_occurrences_of_exchangeable_letters"]+=sum(opposite[c] for c in affected)
        grad[name]=dict(g)
    assert sha256(SOURCE.read_bytes()).digest()==sha256(source_bytes).digest()
    OUT.write_bytes(serialize(dict(source_sha256=sha256(source_bytes).hexdigest(),example=example,
        classes=Counter(v[0] for v in key.values()),key_only=sorted(set(supplied)-set(codes)),panels=grad)))


if __name__=="__main__":main()
