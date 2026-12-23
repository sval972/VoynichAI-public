from collections import Counter
from itertools import product
import json
import random
import sqlite3

from src.statistics.campaign_books import ROOT,records
from src.statistics.campaign_generators import script_line
from src.statistics.campaign_rivals import CoordinateCode,Grille
from tools.campaign_encoder_controls import decode_script
from tools.campaign_known_book import load_book,save
from tools.campaign_native_comparison import collect

VOCAB={"".join(parts) for parts in product(*Grille.stocks)}-{""}
CODE=CoordinateCode()


def admitted(word,family):
    if family=="grille":
        return word in VOCAB
    try:
        if family=="coordinate":
            return CODE.line(CODE.decode(word))==[word]
        return script_line(decode_script(word),family,random.Random(0))==[word]
    except ValueError:
        return False


def count(words,families):
    types=Counter(words)
    tables={}
    for f in families:
        accepted={w for w in types if admitted(w,f)}
        tables[f]=dict(admitted_types=len(accepted),excluded_types=len(types)-len(accepted),
                       admitted_tokens=sum(types[w] for w in accepted))
    return dict(tokens=types.total(),types=len(types),families=tables)


def main():
    base=ROOT/"results/E2359"
    if not (ROOT/"reports/E2359_CHALLENGE_RESULTS.md").exists():
        raise ValueError("Release the calibration report before native diagnostics")
    families=("grille","coordinate","plain","abbreviate")
    known={}
    for f in families:
        book=load_book(base/("calibration_v1/reference/"+f+"_0/known_book.json.gz"))
        known[f]=count((w for line in book.values() for w in line),[f])
        if known[f]["families"][f]["excluded_types"]:
            raise ValueError("Generator self-coverage failed")
    m=json.loads((ROOT/"data/metadata/folio_split.json").read_bytes())
    layout=records("layout.jsonl")
    native={}
    result={}
    for w in ("ZL","IT"):
        with sqlite3.connect((ROOT/"data/processed/corpus.sqlite3").as_uri()+"?mode=ro",uri=True) as db:
            native[w]=collect(db,m,layout,[],w)
        result[w]=count((t for line in native[w].values() for t in line),families)
    common={k for k in native["ZL"].keys()&native["IT"].keys() if native["ZL"][k]==native["IT"][k]}
    result["agreed"]=count((t for k in common for t in native["ZL"][k]),families)
    common_layout=[r for r in layout if r["witness"]=="ZL" and (r["page"],r["ordinal"]) in common]
    out=dict(grille_capacity=len(VOCAB),known=known,development=result,agreed_lines=len(common),
             agreed_original_splits=dict(Counter(r["split"] for r in common_layout)),
             agreed_groups=len({r["physical_group"] for r in common_layout}))
    save(base/"native_v1/finite_support.json",out)
    print("agreed",out["agreed_lines"],out["agreed_groups"],result["agreed"])


if __name__=="__main__":
    main()
