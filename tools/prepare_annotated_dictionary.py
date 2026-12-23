"""Full-volume annotated teacher with a known price for dictionary consistency."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import run_annotated_dictionary as runner


def main():
    base=Path(runner.BASE)
    (base/"qualification").mkdir()
    sentences=[]
    size=0
    i=0
    while size<3310717:
        group=i%43
        code=chr(97+group//26)+chr(97+group%26)
        stem="hh"+code+"g"
        words=[(stem+"x"*j,stem) for j in range(4)]
        words.extend([("nn"+code,"first"),("nn"+code+"x","second")])
        words.extend([("fixturefiller","filler")]*14)
        rows=[f"# sent_id = invented{i}"]
        for j,(form,lemma) in enumerate(words,1):
            rows.append("\t".join([str(j),form,lemma,"NOUN","_","_","0","root","_","_"]))
        rows.append("21\t.\t.\tPUNCT\t_\t_\t0\tpunct\t_\t_")
        block=("\n".join(rows)+"\n\n").encode("utf8")
        sentences.append(block)
        size+=len(block)
        i+=1
    raw=b"".join(sentences)
    path=base/"invented.conllu.gz"
    payload=gzip.compress(raw,mtime=0)
    with path.open("xb") as f:f.write(payload)
    files={Path("tools/prepare_annotated_dictionary.py"),Path("tests/test_annotated_dictionary.py"),
           Path("experiments/20261123_ANNOTATED_DICTIONARY_DECISION.md")}
    for module in list(sys.modules.values()):
        name=getattr(module,"__file__",None)
        if name:
            p=Path(name).resolve()
            if p.is_relative_to(ROOT) and p.suffix==".py" and p.is_file():files.add(p.relative_to(ROOT))
    spec=dict(owned=True,out=(base/"qualification").as_posix(),source=path.as_posix(),
              sha256=hashlib.sha256(payload).hexdigest(),source_bytes=len(raw),
              expected_outcome="CONSISTENCY_COST_OVER_FIVE_POINTS",expected_sensitivity="NINETY_PERCENT_SENSITIVITY_EXCLUDED",
              bindings={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    runner.previous.save(base/"owned_spec.json",spec)
    print(i,len(raw),len(payload))


if __name__=="__main__":
    main()
