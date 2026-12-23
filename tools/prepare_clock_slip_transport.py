"""Create two invented occurrence ledgers with the public evaluated dimensions."""
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from random import Random
from tools import run_clock_slip_transport as runner


def create(base,tag):
    base.mkdir(parents=True,exist_ok=False)
    (base/"out").mkdir()
    groups = ["invent"+chr(97+i) for i in range(17)]
    pages = [g+s for g in groups for s in ("r", "v")]
    runner.save(base/"grant.json", dict(groups=groups, pages=pages))
    runner.save(base/"split.json", {g:dict(split="validation", pages=[g+"r",g+"v"]) for g in groups})
    sources = {}
    for view in runner.scope.VIEWS:
        records, words, glyphs = runner.GEOMETRY[view]
        filler = words - 4*records
        filler_letters = glyphs - 22*records - 1
        width, extra = divmod(filler_letters, filler-1)
        filled = 0
        rows = []
        for i in range(records):
            gid = i % 17
            group = groups[gid]
            page = group+("r" if (i//17)%2==0 else "v")
            label = str(i) if i<300 else view+str(i)
            root = "ha"+chr(97+gid)+"p"
            chain = [root+"x"*j for j in range(4)]
            tokens = chain[:]
            if tag=="conflict":
                Random(2304000+i).shuffle(tokens)
            for _ in range(filler//records + int(i < filler%records)):
                suffix = chr(97+i//26)+chr(97+i%26) if i<676 else "z"+chr(97+(i-676)//26)+chr(97+(i-676)%26)
                size=width+int(filled<=extra)
                assert size>=len(suffix)+1
                tokens.append("q" if filled==0 else "z"*(size-len(suffix))+suffix)
                filled += 1
            for index, word in enumerate(tokens, 1):
                q = word.startswith("q")
                base_chars = list(word[int(q):])
                row = dict(source_index=i+1, locus=page+"."+label,index=index,page=page,
                           group=group,base=base_chars,role="invented",q=q,y=False,
                           excluded=not base_chars,analysis_role="validation")
                rows.append(json.dumps(row,separators=(",",":")).encode()+b"\n")
        assert filled == filler
        blob = gzip.compress(b"".join(rows), mtime=0)
        path = base/(view+".gz")
        path.write_bytes(blob)
        sources[path.as_posix()] = hashlib.sha256(blob).hexdigest()
    meta={(base/(name+".json")).as_posix():hashlib.sha256((base/(name+".json")).read_bytes()).hexdigest() for name in ("grant","split")}
    runner.save(base/"spec.json",dict(metadata=meta,sources=sources))


if __name__=="__main__":
    for tag in ("compatible","conflict"):
        create(Path(runner.PREP)/tag,tag)
