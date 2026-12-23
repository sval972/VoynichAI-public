"""After the committed E2388 grade only, tabulate registered results without displaying trial text."""
from collections import Counter,defaultdict
from pathlib import Path
import json
from experiments.E2388_r02.generator import encoded
from experiments.E2388_r02.ledger import checksum
from experiments.E2388_r02.operate import OUT, committed, release


def recorded(name,binding):
    env=json.loads(committed(OUT/(name+".json")))
    if env["binding"]!=binding or env["stage"]!=name or env["sha256"]!=checksum(encoded(env["data"])):
        raise ValueError("Wrong committed stage")
    return env["data"]


def summarize(grade,truth):
    output={}
    for block,data in grade.items():
        answer=truth[block]
        book=next(iter(answer.values()))["book"]
        methods={}
        for method,offers in data["detail"].items():
            groups=defaultdict(Counter)
            for oid,r in offers.items():
                group=groups[answer[oid]["kind"]]
                for field in ("offers","clean","clean_opportunity","correct_address","correct_location",
                              "unique_work","unique_passage","unique_location","correct_accepted","false_accepted",
                              "clean_correct","abstained","unmapped_prefix","unmapped_future","words_available",
                              "words_verified","forecasted","wrong_forecasts","in_virgil","in_aquinas",
                              "in_fit","library_elsewhere"):
                    group[field]+=int(r[field])
                group["verified_letters"]+=len(r["verified_letters"])
                group["correct_source_verified_letters"]+=len(r["verified_letters"]) if r["correct_address"] else 0
                group["letter_slots"]+=len(answer[oid]["truth"])
                group["no_prefix_evidence"]+=r["candidates"] is None
                group["no_location"]+=r["candidates"]==0
                group["multiple_locations"]+=r["candidates"] is not None and r["candidates"]>1
            methods[method]=dict(groups)
        output[book]=dict(methods=methods,decision=data["decision"])
    return output


if __name__=="__main__":
    binding=release()
    grade=recorded("grade",binding)
    truth=recorded("answers",binding)["truth"]
    out=summarize(grade,truth)
    dest=OUT/"summary.json"
    raw=encoded(out)
    if dest.exists() and dest.read_bytes()!=raw:
        raise ValueError("Summary changed")
    dest.write_bytes(raw)
    for book,d in out.items():
        print(book,d["decision"])
        for method,classes in d["methods"].items():
            print(method,{k:[c[f] for f in ("offers","clean_opportunity","correct_accepted","false_accepted","abstained")] for k,c in classes.items()})
