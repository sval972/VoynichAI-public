"""Run three generators and two language controls on local known inputs."""
import hashlib
import argparse
from itertools import islice
import json
import random
from time import perf_counter

from src.corpus.atomic_units import UnitMap
from src.corpus.campaign_slots import project
from src.statistics.campaign_generators import ROOT, Naibbe, known_lines, script_line, timm_lines
from src.statistics.campaign_panel import summarize


def signature(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=True,separators=(",",":")).encode()).hexdigest()


def pilot(output, seed=2359, line_count=128):
    output.mkdir(parents=True,exist_ok=False)
    sources = ["nathist_book16.txt","divina_commedia.txt"]
    cases = {}
    for name in sources:
        raw = list(islice(known_lines(name),line_count))
        if len(raw)!=line_count:
            raise ValueError("Short source")
        for model in ("naibbe","abbreviate","plain","delete"):
            rng = random.Random(seed)
            encryptor = Naibbe(seed) if model=="naibbe" else None
            words = [encryptor.line(line) if encryptor else script_line(line,model,rng) for _,line in raw]
            cases[(name,model)] = (words,[n for n,_ in raw])
    cases[("E026_build","timm")] = (timm_lines(output/"timm",seed,line_count+1),None)
    unit_maps = {k:UnitMap.read(ROOT/f"data/raw/E008_sources/STA-{k}_def.bit") for k in ("Eva","EvaT")}
    summary = []
    for (name,model),(lines,ordinals) in cases.items():
        if any(not line for line in lines):
            raise ValueError("Blank generated line")
        # Synthetic 16-line units serve only as an engineering grouping.
        book = [(i//16,line) for i,line in enumerate(lines)]
        stats = summarize(book)
        tokens = [w for _,line in book for w in line]
        view_support = {}
        for view,mapping in unit_maps.items():
            unsupported = set()
            for word in set(tokens):
                try:
                    mapping.encode(word)
                except ValueError:
                    unsupported.add(word)
            view_support[view] = sum(w not in unsupported for w in tokens)
        view_support["slots"] = sum(project(w) is not None for w in tokens)
        data = {"source":name,"model":model,"seed":seed,"source_line_numbers":ordinals,
                "lines":lines,"statistics":stats,"projection_supported_tokens":view_support}
        path = output/f"{name}.{model}.json"
        path.write_bytes((json.dumps(data,ensure_ascii=True,indent=1)+"\n").encode())
        summary.append(dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),source=name,
                            model=model,tokens=len(tokens),text_digest=signature(lines),lines=len(lines),
                            metrics=sorted(stats["statistics"]),projection_supported_tokens=view_support))
    return summary


if __name__ == "__main__":
    start = perf_counter()
    parser = argparse.ArgumentParser()
    parser.add_argument("--output",default="results/E2359/generator_pilot_v2")
    args=parser.parse_args()
    folder = (ROOT/args.output).resolve()
    if not folder.is_relative_to(ROOT):
        raise ValueError("Project-local output required")
    summary = pilot(folder)
    (folder/"summary.json").write_bytes((json.dumps({"cases":summary,"seconds":perf_counter()-start},indent=2)+"\n").encode())
    print([(r["model"],r["tokens"]) for r in summary])
