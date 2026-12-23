"""Create two invented occurrence ledgers with the public evaluated dimensions."""
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import run_dictionary_transport as runner


def create(base):
    base.mkdir(exist_ok=False)
    (base/"qualification").mkdir()
    groups = ["invent"+chr(97+i) for i in range(17)]
    pages = [g+s for g in groups for s in ("r", "v")]
    runner.save(base/"grant.json", dict(groups=groups, pages=pages))
    runner.save(base/"split.json", {g:dict(split="validation", pages=[g+"r",g+"v"]) for g in groups})
    mappings = {}
    sources = {}
    for view in runner.VIEWS:
        records, words, glyphs = runner.GEOMETRY[view]
        filler = words - 4*records
        filler_letters = glyphs - 22*records - 1
        width, extra = divmod(filler_letters, filler-1)
        filled = 0
        rows = []
        maps = {}
        for i in range(records):
            gid = i % 17
            group = groups[gid]
            page = group+("r" if (i//17)%2==0 else "v")
            label = str(i) if i<300 else view+str(i)
            root = "ha"+chr(97+gid)+"p"
            chain = [root+"x"*j for j in range(4)]
            maps.update({chain[0]:chain[1], chain[1]:chain[1], chain[2]:chain[1], chain[3]:chain[3]})
            tokens = chain[:]
            for _ in range(filler//records + int(i < filler%records)):
                tokens.append("q" if filled==0 else "z"*(width+int(filled<=extra)))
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
        mappings[view] = maps
    runner.save(base/"map.json", dict(role="FROZEN_TRAIN_CANONICAL_MAPS", maps=mappings,unlisted="IDENTITY"))
    files = {base/"grant.json",base/"split.json",Path("tools/prepare_dictionary_transport.py"),
             Path("tests/test_dictionary_transport.py"), Path("experiments/20261123_DICTIONARY_TRANSPORT_DECISION.md")}
    for mod in list(sys.modules.values()):
        name = getattr(mod,"__file__",None)
        if name:
            file = Path(name).resolve()
            if file.is_relative_to(ROOT) and file.suffix==".py" and file.is_file():
                files.add(file.relative_to(ROOT))
    bindings = {p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    spec = dict(owned=True, grant=(base/"grant.json").as_posix(),split=(base/"split.json").as_posix(),
                map=(base/"map.json").as_posix(),map_sha256=hashlib.sha256((base/"map.json").read_bytes()).hexdigest(),
                out=(base/"qualification").as_posix(),sources=sources,bindings=bindings,
                invented_expected="TRANSPORTED_NINETY_PERCENT_EXCLUSION")
    runner.save(base/"spec.json",spec)


if __name__ == "__main__":
    create(Path(runner.PREP))
