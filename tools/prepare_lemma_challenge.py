"""Create an invented workload at the full received TRAIN byte volume, without reading TRAIN."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import run_lemma_control


def tag(n):
    return "".join(chr(97+(n//(26**i))%26) for i in range(3))


def generate():
    base=Path(run_lemma_control.PREP)
    source=base/"invented.conllu.gz"
    size=0
    sentence=0
    with source.open("xb") as dst,gzip.GzipFile(filename="",fileobj=dst,mode="wb",mtime=0,compresslevel=3) as out:
        while size<41136848:
            stem="z"+tag(sentence%2000)
            other="w"+tag((sentence+73)%2000)
            text=[f"# sent_id = synthetic-{sentence}","# text = independently invented rows"]
            for i in range(24):
                k=i%6
                word=(stem,stem+"s",other+"u",other,other+"r",stem+"m")[k]
                lemma=(stem,stem,other,other,other,"alien")[k]
                pos="NOUN" if i<18 else "VERB"
                case="Nom" if k in (0,3) else "Acc"
                text.append(f"{i+1}\t{word}\t{lemma}\t{pos}\t_\tCase={case}|Number=Sing\t0\troot\t_\t_")
            text.extend(["25-26\tjoined\t_\t_\t_\t_\t_\t_\t_\t_",
                         "25\tjoin\tjoin\tNOUN\t_\t_\t0\troot\t_\t_",
                         "26\ted\ted\tPART\t_\t_\t0\troot\t_\t_",
                         "26.1\tx\tx\tX\t_\t_\t_\t_\t_\t_",
                         "27\t.\t.\tPUNCT\t_\t_\t0\troot\t_\t_"])
            payload=("\n".join(text)+"\n\n").encode()
            out.write(payload);size+=len(payload);sentence+=1
    paths={Path("tests/test_lemma_control.py"),Path("experiments/20261123_ITTB_LEMMA_DECISION.md"),Path("tools/prepare_lemma_challenge.py")}
    for mod in list(sys.modules.values()):
        name=getattr(mod,"__file__",None)
        if name:
            path=Path(name).resolve()
            if path.is_relative_to(ROOT) and path.suffix==".py" and path.is_file():paths.add(path.relative_to(ROOT))
    bindings={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    (base/"qualification").mkdir(exist_ok=False)
    spec=dict(owned=True,role="INVENTED_CONTROL",out=(base/"qualification").as_posix(),source=source.as_posix(),
              sha256=hashlib.sha256(source.read_bytes()).hexdigest(),bindings=bindings,
              original_bytes=size,sentences=sentence)
    with (base/"owned_spec.json").open("x",encoding="utf8") as f:json.dump(spec,f,sort_keys=True,indent=2)
    print(size,sentence,len(bindings))


if __name__=="__main__":
    generate()
