"""Controlled geometry and direction for group-local dictionary discrimination."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import run_local_dictionaries as runner


def letters(number):
    return chr(97+number//26)+chr(97+number%26)


def make_words(name,i,g):
    if name=="coherent" and i%7:
        base="mmon"
        k=g%3
    elif name=="clustered":
        base="cc"+letters(g)+"p"
        k=(i//43)%3
    else:
        base="ii"+letters(i%83)+"p"
        k=0
    return [base+"x"*k,base+"x"*(k+1)]


def main():
    for name in runner.SCENARIOS:
        base=Path(runner.PREP)/name
        base.mkdir(parents=True,exist_ok=False)
        (base/"qualification").mkdir()
        views=runner.science.VIEWS
        frames={v:[] for v in views}
        split={}
        folds={}
        for vi,view in enumerate(views):
            for i in range((682,1575)[vi]):
                g=i%43
                group="invent"+letters(g)
                page=group+"r"
                split[group]=dict(split="train",pages=[page])
                folds[group]=g%5
                if i<679:
                    width=7+int(i<((4968,5023)[vi]-7*679))
                    words=make_words(name,i,g)+["zzzzzzzz"]*(width-2)
                    locus="line"+str(i//43)
                else:
                    n=(3,896)[vi]
                    total=(32,7653)[vi]
                    words=["unmatched"]*(total//n+int(i-679<total%n))
                    locus=view+"u"+str(i//43)
                frames[view].append(dict(page=page,group=group,fold=g%5,start=i,locus=locus,
                                         text=" ".join(words),uncertainty="invented",initial_omitted=True))
        matched,disp=runner.previous.common.match_locations(frames,split,folds)
        graphs={v:runner.science.families.counts(rs) for v,rs in matched.items()}
        source=dict(source_role="DERIVED_TRAIN_CANONICAL_FAMILY_CERTIFICATES",original_frames=frames,
                    graphs=graphs,disposition=disp,matched_record_digests={
                        v:runner.previous.common.qualified.old.base.digest(rs) for v,rs in matched.items()})
        payload=gzip.compress(json.dumps(source,sort_keys=True,separators=(",",":")).encode(),mtime=0)
        path=base/"invented.json.gz"
        path.write_bytes(payload)
        runner.previous.save(base/"split.json",split)
        runner.previous.save(base/"folds.json",dict(folds=folds))
        files={Path("tools/prepare_local_dictionaries.py"),Path("tests/test_local_dictionaries.py"),
               Path("experiments/20261123_LOCAL_DICTIONARY_DECISION.md"),base/"split.json",base/"folds.json"}
        for module in list(sys.modules.values()):
            filename=getattr(module,"__file__",None)
            if filename:
                file=Path(filename).resolve()
                if file.is_relative_to(ROOT) and file.suffix==".py" and file.is_file():
                    files.add(file.relative_to(ROOT))
        bindings={f.as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
        spec=dict(owned=True,scenario=name,out=(base/"qualification").as_posix(),source=path.as_posix(),
                  sha256=hashlib.sha256(payload).hexdigest(),metadata=[(base/f).as_posix() for f in ("split.json","folds.json")],
                  bindings=bindings)
        runner.previous.save(base/"spec.json",spec)


if __name__=="__main__":
    main()
