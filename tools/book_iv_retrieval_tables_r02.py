"""Descriptive breakdowns requested by the r02 reviewer, from disclosed, committed stages."""
from collections import Counter,defaultdict
import json
from pathlib import Path
from experiments.E2388_r02.core import ALPHABET
from experiments.E2388_r02.generator import encoded
from experiments.E2388_r02.ledger import once
from experiments.E2388_r02.operate import release,OUT
from tools.book_iv_summary_r02 import recorded


def main():
    binding=release()
    load=lambda name:recorded(name,binding)
    grades=load("grade")
    answers=load("answers")
    prefix,future,fit=load("prefix"),load("future"),load("fit")
    forecasts=load("predictions")|{"oracle":answers["oracle_predictions"]}
    declarations=load("decisions")|{"oracle":answers["oracle_decisions"]}
    result={}
    for b,d in grades.items():
        truth=answers["truth"][b]
        true_key=answers["key"][b]
        book=next(iter(truth.values()))["book"]
        freq=Counter("".join(q["prefix"]+future[b][i] for i,q in prefix[b].items()))
        key_rows={s:dict(fitted=fit[b].get(s),oracle=true_key[s],occurrences=freq[s],
                         agrees=fit[b].get(s)==true_key[s]) for s in ALPHABET}
        lengths=defaultdict(lambda:defaultdict(lambda:defaultdict(Counter)))
        unmaps={}
        for method,rows in d["detail"].items():
            byclass=defaultdict(lambda:dict(prefix=Counter(),future=Counter()))
            for i,r in rows.items():
                k=truth[i]["kind"]
                n=len(prefix[b][i]["prefix"])
                pr=forecasts[method][b][i]
                decl=declarations[method][b][i]
                sets=byclass[k]
                for key,offered,missing in (("prefix",prefix[b][i]["prefix"],pr.get("unmapped_prefix_signs",[])),
                                            ("future",future[b][i],decl["unmapped_future_signs"])):
                    sets[key].update(c for c in offered if c in missing)
                t=lengths[n][method][k]
                for f in ("offers","correct_address","clean_opportunity","clean_correct","correct_accepted",
                          "false_accepted","abstained","words_available","words_verified"):
                    t[f]+=int(r[f])
                t["true_address_verified_letters"]+=len(r["verified_letters"]) if r["correct_address"] else 0
            unmaps[method]=byclass
        result[book]=dict(keys=key_rows,by_prefix_length=lengths,unmapped_symbol_occurrences=unmaps)
    once(OUT/"detail_tables.json",encoded(result))
    for book,block in result.items():
        kr=block["keys"].values()
        print(book,"key agreement",sum(k["agrees"] for k in kr),len(kr),
              "weighted",sum(k["occurrences"] for k in kr if k["agrees"]),sum(k["occurrences"] for k in kr))
        for n,data in sorted(block["by_prefix_length"].items()):
            f=data["fitted"]["present"]
            print(n,[f[x] for x in ("offers","clean_opportunity","correct_address","correct_accepted","clean_correct","true_address_verified_letters")])
        print("unmapped",json.dumps(block["unmapped_symbol_occurrences"]["fitted"]))

if __name__=="__main__":
    main()
