"""Build full native-sized independently invented TRAIN roles and uncertainty records."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import run_relative_context as runner


def name(g,k):
    return "c"+chr(97+g//26)+chr(97+g%26)+chr(97+k)


def prepare():
    base=Path(runner.PREP);base.mkdir(exist_ok=False);(base/"qualified").mkdir()
    frames={v:[] for v in runner.VIEWS}
    folds={};split={}
    for vi,v in enumerate(runner.VIEWS):
        for i in range((682,1575)[vi]):
            g=i%43;group=f"SYNTH{g:02}";page=group+"r";k=i//43%3
            folds[group]=g%5
            split[group]=dict(split="train",pages=[page])
            l=i//43
            if i<679:
                n=7+int(i<(4968,5023)[vi]-7*679)
                words=["xaa",name(g,k)+"mt","aaa",name(g,k)+"zt","bbb",name((g+1)%43,k)+"mte","aaa","xx"][:n]
                locus="common"+str(l)
            else:
                missing=i-679
                extra=(32,7653)[vi]
                count=(3,896)[vi]
                n=extra//count+int(missing<extra%count)
                words=["unmatched"]*n
                locus=v+"only"+str(l)
            frames[v].append(dict(group=group,fold=folds[group],page=page,locus=locus,start=i,
                                  text=" ".join(words),uncertainty="invented",original_first_omitted=True))
    matched,disposition=runner.common.match_locations(frames,split,folds)
    data=dict(source_role="DERIVED_TRAIN_PALETTE_RELATIVE_COUNTS",protected_access=False,original_frames=frames,
              matching_disposition=disposition,matched_record_digests={v:runner.common.qualified.old.base.digest(rs) for v,rs in matched.items()})
    assert sum(len(r["text"].split()) for rs in frames.values() for r in rs)==17676
    source=base/"invented_main.json.gz"
    source.write_bytes(gzip.compress(json.dumps(data,sort_keys=True).encode(),mtime=0))
    (base/"split.json").write_text(json.dumps(split),encoding="utf8")
    (base/"folds.json").write_text(json.dumps(dict(folds=folds)),encoding="utf8")
    paths={Path("tests/test_relative_context.py"),Path("tools/prepare_relative_context_fixture.py"),
           Path("experiments/20261123_RELATIVE_CONTEXT_DECISION.md"),base/"split.json",base/"folds.json"}
    for mod in list(sys.modules.values()):
        file=getattr(mod,"__file__",None)
        if file:
            p=Path(file).resolve()
            if p.is_relative_to(ROOT) and p.suffix==".py" and p.is_file():paths.add(p.relative_to(ROOT))
    bindings={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    spec=dict(owned=True,out=(base/"qualified").as_posix(),source=source.as_posix(),
              sha256=hashlib.sha256(source.read_bytes()).hexdigest(),bindings=bindings,
              metadata=[(base/name).as_posix() for name in ("split.json","folds.json")])
    (base/"spec.json").write_text(json.dumps(spec,indent=2,sort_keys=True)+"\n",encoding="utf8")
    print(len(bindings),source.stat().st_size)


if __name__=="__main__":
    prepare()
