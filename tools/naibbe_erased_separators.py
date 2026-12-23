"""Erase separators on the three exposed finite-key examples. No deck prior in inversion."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from random import Random
import csv
import json
import os
import runpy

from src.statistics.reading_graph import ReadingGraph
from tools import naibbe_finite_key as old

OUT=Path("results/preparation/naibbe_erased_separators.json")


def inventory():
    raw=old.checked(old.CSV,"4e7cfd54b7ec66515d39a51e11ec97e8e19b643b0b189124eebc3982e707dcec")
    rows=list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
    by=defaultdict(list)
    for r in rows:
        kind,_,letter=r["code"].split("_")
        by[kind].append((r["glyphs"],letter))
    d=defaultdict(set);double=defaultdict(list)
    for g,v in by["unigram"]:d[g].add(v)
    for (a,u),(b,v) in product(by["prefix"],by["suffix"]):double[a+b].append(u+v)
    for g,values in double.items():
        if len(values)==1 and g not in d:d[g].update(values)
        if "my" in values:d[g].add("my")
    assert set(d)==old.stocks()[1]
    return dict(d)


def describe(g,tape,words=(),labels=()):
    rec=g.parse(tape);nodes=rec["node_states"];f=rec["forward_path_counts"];n=rec["paths"]
    out={k:rec[k] for k in ("paths","unique_plaintext","minimum_plaintext_length","maximum_plaintext_length")}
    if not n:return out
    forced=[(e["start"],e["end"],e["plaintext"]) for e in rec["edges"]
            if f[e["start"]]*nodes[e["end"]]["paths"]==n]
    cuts=[i for i in range(1,len(tape)) if f[i]*nodes[i]["paths"]==n]
    out.update(forced_edges=forced,forced_internal_cuts=cuts)
    if words:
        assert "".join(words)==tape and all(l in g.book[w] for w,l in zip(words,labels,strict=True))
        starts=list(accumulate([0]+[len(w) for w in words]))
        true_edges={(a,b,l) for a,b,l in zip(starts,starts[1:],labels)}
        assert set(forced)<=true_edges and set(cuts)<=set(starts[1:-1])
        out["anchored_letters"]=sum(len(l) for _,_,l in forced)
        # A second observable: letter at a fixed plaintext index measured from the start.
        # Different paths can shift the index even when the local glyph span is forced.
        reached=[set() for _ in nodes];reached[0].add(0)
        choices=defaultdict(set)
        for edge in rec["edges"]:
            if not edge["active"]:continue
            a,b,l=(edge[k] for k in ("start","end","plaintext"))
            for at in reached[a]:
                for j,char in enumerate(l):choices[at+j].add(char)
                reached[b].add(at+len(l))
        true="".join(labels)
        stable=[i for i in range(min(reached[-1])) if len(choices[i])==1]
        assert all(choices[i]=={true[i]} for i in stable)
        out["forced_plaintext_indices_zero_based"]=stable
    return out


def separator_optimum(g,words,labels):
    # Positive boundaries alone factor the path space into independent subgraphs.
    # Any one segment with two different outputs yields two whole strings by fixing the rest.
    for i,(w,l) in enumerate(zip(words,labels,strict=True)):
        z=g.parse(w)
        assert l in g.book[w]
        for alternate in (z["lexical_minimum"],z["lexical_maximum"]):
            if alternate!=l:
                # Backtrack an actual split attaining this lexical alternative.
                path=[];at=0
                while at<len(w):
                    tail=z["node_states"][at]
                    metric="lexical_minimum" if alternate==z["lexical_minimum"] else "lexical_maximum"
                    e=next(e for e in z["edges"] if e["start"]==at and e["active"] and
                           e["plaintext"]+z["node_states"][e["end"]][metric]==tail[metric])
                    path.append([w[at:e["end"]],e["plaintext"]]);at=e["end"]
                assert "".join(lab for _,lab in path)==alternate
                return dict(possible=False,token_index=i,glyphs=w,true_label=l,alternative=alternate,alternative_path=path)
    # Minimize #segments, charge only the internal boundaries between them.
    routes={0:[]}
    for i in range(len(words)):
        if i not in routes:continue
        for j in range(i+1,len(words)+1):
            z=g.parse("".join(words[i:j]))
            if not z["unique_plaintext"]:break # a differing prefix can be extended with the true suffix
            assert z["lexical_minimum"]=="".join(labels[i:j])
            cand=routes[i]+[j]
            if j not in routes or len(cand)<len(routes[j]):routes[j]=cand
    chosen=routes[len(words)][:-1]
    return dict(possible=True,count=len(chosen),boundaries_after_n_emissions=chosen)


def enumerate_paths(d,tape,i=0):
    if i==len(tape):yield [];return
    for w,ls in d.items():
        if tape.startswith(w,i):
            for l in ls:
                for rest in enumerate_paths(d,tape,i+len(w)):
                    yield [(i,i+len(w),l)]+rest


def fixtures():
    count=0
    for d in ({"x":["a"],"xx":["aa"]},{"x":["a"],"xx":["b"]},{"x":["a","c"],"y":["b"],"yx":["ba"]}):
        g=ReadingGraph(d)
        for n in range(1,6):
            for s in product("xy",repeat=n):
                t="".join(s);ps=list(enumerate_paths(d,t));z=describe(g,t)
                assert len(ps)==z["paths"]
                if not ps:continue
                assert z["unique_plaintext"]==(len({"".join(e[2] for e in p) for p in ps})==1)
                assert set(z["forced_edges"])==set.intersection(*(set(path) for path in ps))
                for p in ps:
                    words=[t[a:b] for a,b,_ in p];labels=[v for _,_,v in p]
                    cuts=[b for _,b,_ in p[:-1]]
                    opt=next((k for k in range(len(cuts)+1) for cs in combinations(cuts,k) if
                              all("".join(v for _,_,v in q)=="".join(labels)
                                  for q in ps if set(cs)<={b for _,b,_ in q})),None)
                    s=separator_optimum(g,words,labels)
                    assert s.get("count")==opt and s["possible"]==(opt is not None)
                    count+=1
    return count


def examples():
    # Same three source addresses, RNG seeds, writer and gold as the exposed exercise.
    old.checked(old.WRITER,"8a28fc7677a9a117ad79e8060b42059eb17069bea58d82ccf7ef1f0747ea06b7")
    assert (old.PRIVATE/"references/naibbe_tables.csv").read_bytes()==old.CSV.read_bytes()
    cwd=Path.cwd()
    try:
        os.chdir(old.PRIVATE)
        m=runpy.run_path(str(old.WRITER),run_name="existing_exposed_examples")
    finally:os.chdir(cwd)
    training=old.load(old.OUT/"training.json");key=old.load(old.OUT/"revealed_key.json")
    grades=old.load(old.OUT/"held_grades.json")
    for b,size in [(1,180),(2,96),(3,96)]:
        recorded=[]
        def capture(text,tables,glyph_map,use_78):
            from io import StringIO
            buf=StringIO()
            result=m["encrypt_naibbe"](text,tables,glyph_map,use_78=use_78,pre_plaintext_file=buf)
            recorded.extend(buf.getvalue().split())
            assert "".join(recorded)==text
            return result
        words=old.emissions(b,size,{**m,"encrypt_naibbe":capture})
        if b==1:
            assert sorted(old.translate(w,key) for w in words)==training["full"]
            assert sorted(old.translate(w,key) for w in words[:12])==training["short"]
        else:assert words==[r["canonical"] for r in grades[f"{b}-full"]["details"]]
        yield b,words,recorded


def main():
    checks=fixtures()
    g=ReadingGraph(inventory());results={}
    for b,words,labels in examples():
        tape="".join(words)
        z=describe(g,tape,words,labels)
        shuffled=list(tape);Random(f"erased separator sign counts v1/{b}").shuffle(shuffled)
        assert Counter(shuffled)==Counter(tape)
        control=describe(g,"".join(shuffled))
        results[b]=dict(signs=len(tape),emissions=len(words),input_letters=sum(map(len,labels)),
                        erased=z,all_positive_paths=__import__("math").prod(g.parse(w)["paths"] for w in words),
                        minimum_separators=separator_optimum(g,words,labels),count_matched_shuffle=control,
                        ordered_emission_hash=sha256(json.dumps(words,separators=(",",":")).encode()).hexdigest())
    old.write(OUT,dict(brute_force_truth_paths=checks,books=results))
    for b,r in results.items():
        z=r["erased"]
        print(b,r["signs"],r["emissions"],z["paths"],len(z["forced_edges"]),len(z["forced_internal_cuts"]),
              z["anchored_letters"],len(z["forced_plaintext_indices_zero_based"]),r["minimum_separators"])
if __name__=="__main__":main()
