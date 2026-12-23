"""Source-only tests of the forty-line rule under sparse, uncertain row offsets."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
from random import Random
from time import process_time

from tools.forward_column_controls import words
from tools.workshop_section_pilot import shuffle_lines
from tools.workshop_table_calibration import encode, load_sources, plaintext_plan, preferences, prepare
from tools.workshop_table_language import classify
from tools.workshop_sparse_roster import OUT

DEST = Path("results/feasibility/workshop_sparse_books")
ALL = (1 << 20) - 1


def fits(rows, budget, period=40, universe=ALL):
    """Bitsets for possible active triples by phase and spent omissions in active block."""
    states = {(p,0):universe for p in range(period)}
    prev = None
    for pos, mask in rows:
        mask = mask or universe
        if prev is not None:
            moved = {}
            for (p,k), options in states.items():
                for delta in range(1,pos-prev+2):
                    wrap,q = divmod(p+delta,period)
                    key = (q,0 if wrap else k)
                    moved[key] = moved.get(key,0) | (universe if wrap else options)
            states = moved
        updated = {}
        for (p,k), options in states.items():
            good = options & mask
            if good:
                updated[p,k] = updated.get((p,k),0) | good
            if k < budget:
                updated[p,k+1] = updated.get((p,k+1),0) | options
        states,prev = updated,pos
    return bool(states)


def exhaustive(rows,budget,period=3):
    for phase in range(period):
        gaps = [range(1,b[0]-a[0]+2) for a,b in zip(rows,rows[1:])]
        for steps in product(*gaps):
            pos = phase
            blocks = {}
            for step,(_,mask) in zip((0,*steps),rows):
                pos += step
                blocks.setdefault(pos//period,[]).append(mask or 3)
            if all(min(sum(not(mask & bit) for mask in block) for bit in (1,2)) <= budget
                   for block in blocks.values()):
                return True
    return False


def main():
    for masks in product(range(4),repeat=4):
        rows = list(zip((0,1,2,4),masks))
        for b in (0,1):
            assert fits(rows,b,3,3) == exhaustive(rows,b)
    pages = json.loads(OUT.read_bytes())["pages"]
    plain = "".join(words("Vitruvius")).replace("w","uu").replace("k","c").replace("j","i")
    _,cells = load_sources()
    rank,banks = preferences(cells),prepare()
    DEST.mkdir(exist_ok=True)
    clock = process_time()
    for index in range(10):
        seed = 612020+index
        rng = Random(seed)
        visible, lengths = [], []
        for page,rows in pages.items():
            # Start an independent side at a fresh block, then mask its initial phase.
            lengths.extend([7]*((-len(lengths))%40 + rng.randrange(40)))
            start = len(lengths)
            lengths.extend([7]*(rows[-1][0]-rows[0][0]+1))
            for n,size,*_ in rows:
                address = start+n-rows[0][0]
                visible.append((page,n,address))
                lengths[address] = size
        segment = plain[len(plain)*index//10:len(plain)*(index+1)//10]
        plan = plaintext_plan(segment,lengths,seed)
        true = encode(plan,cells,3,seed+100,rank)[0]
        six = encode(plan,cells,6,seed+100,rank)[0]
        true,six = ([book[i] for _,_,i in visible] for book in (true,six))
        shuffle = shuffle_lines(true,seed+610)
        assert Counter(shuffle)==Counter(true) and list(map(len,shuffle))==list(map(len,true))
        cache = {}
        record = {}
        for name,book in (("true",true),("six",six),("shuffle",shuffle)):
            sides = {p:[] for p in pages}
            for (p,n,_),row in zip(visible,book,strict=True):
                if row not in cache:
                    cache[row] = sum(1<<i for i,(fw,bw,_) in enumerate(banks.values())
                                     if classify(row,fw,bw)!="incompatible")
                sides[p].append((n,cache[row]))
            record[name] = dict(lines=len(book),impossible=sum(not m for rs in sides.values() for _,m in rs),
                                failed=[[p for p,rs in sides.items() if not fits(rs,b)] for b in (0,1)])
        assert not record["true"]["impossible"] and not any(record["true"]["failed"])
        (DEST/f"{seed}.json").write_text(json.dumps(record,indent=2))
        print(seed,[(a,[len(x) for x in v["failed"]]) for a,v in record.items()],flush=True)
        if process_time()-clock > 900:
            raise TimeoutError("book checkpoint")
if __name__=="__main__":
    main()
