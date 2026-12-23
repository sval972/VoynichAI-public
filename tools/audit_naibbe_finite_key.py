"""Independent row-by-row exact enumeration, with factorial completion of unused signs."""
from collections import Counter, defaultdict
from itertools import permutations
from math import factorial
from time import process_time
from tools.naibbe_finite_key import HANDLES, OUT, load, stocks, translate, write


def all_keys(words, alphabet, stock, seconds=20):
    start = process_time()
    unique = set(words)
    by_len = defaultdict(list)
    for t in sorted(stock):
        by_len[len(t)].append(t)
    rows = []
    for w in sorted(unique):
        rows.append([(w,t) for t in by_len[len(w)]
                     if len(set(zip(w,t))) == len(set(w)) == len(set(t))])
    count = 0
    possibilities = defaultdict(set)
    partial = []
    def visit(key,back,rows):
        nonlocal count
        if process_time()-start>seconds:raise TimeoutError("independent audit cap")
        if not rows:
            assert all(translate(w,key) in stock for w in unique)
            missing=set(alphabet)-key.keys()
            destinations=set("".join(stock))-back.keys()
            assert len(missing)==len(destinations)
            count+=factorial(len(missing))
            partial.append(dict(key))
            for k in alphabet: possibilities[k].update([key[k]] if k in key else destinations)
            return
        valid=[]
        for row in rows:
            filtered=[(w,t) for w,t in row if all(key.get(a,b)==b and back.get(b,a)==a for a,b in zip(w,t))]
            if not filtered:return
            valid.append(filtered)
        i=min(range(len(valid)),key=lambda j:len(valid[j]))
        rest=valid[:i]+valid[i+1:]
        for w,t in valid[i]:
            visit(key|dict(zip(w,t)),back|dict(zip(t,w)),rest)
    visit({}, {}, rows)
    return dict(keys=count,values={k:sorted(v) for k,v in sorted(possibilities.items())},
                observed_partial_keys=partial)


def main():
    words=["XX","XY"]
    toy={"aa","ab","bc","dd"}
    got=all_keys(words,"WXYZ",toy)["keys"]
    brute=sum(all(translate(w,dict(zip("WXYZ",p))) in toy for w in words)
              for p in permutations("abcd"))
    assert got==brute==2
    assert all_keys(["XX","XY","YY"],"WXYZ",toy)["keys"]==0
    frames=load(OUT/"training.json")
    secret=load(OUT/"revealed_key.json")
    grades=load(OUT/"held_grades.json")
    stock=stocks()[1]
    summary={}
    for panel in ("short","full","control"):
        expected=load(OUT/(panel+"_fit.json"))
        audit=all_keys(frames[panel],HANDLES,stock)
        assert bool(audit["keys"])==(expected["status"]=="feasible")
        forced={k:v[0] for k,v in audit["values"].items() if len(v)==1}
        assert forced==expected["forced"]
        assert all(secret[v]==k for k,v in forced.items())
        assert {k for k,v in audit["values"].items() if len(v)>1}==set(expected["ambiguous"])
        for b in (2,3):
            for row in grades[f"{b}-{panel}"]["details"]:
                w=row["observed"]
                assert translate(row["canonical"],secret)==w
                if not audit["keys"]:label="codebook rejected"
                elif all(x in forced for x in w):label="correct" if translate(w,forced)==row["canonical"] else "wrong"
                else:label="ambiguous"
                assert label==row["status"]
        summary[panel]=audit
        print(panel,audit["keys"],len(audit["observed_partial_keys"]),forced)
    write(OUT/"exact_key_audit.json",summary)


if __name__=="__main__":main()
