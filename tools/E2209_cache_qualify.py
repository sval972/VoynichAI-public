"""Verify the single bounded full-rehearsal storage correction."""
from itertools import product,combinations_with_replacement
from pathlib import Path
import ast,json,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2209 as run
from src.statistics import page_edit_support as edits
from tools.E2198_span import SparseSignLaw

def main():
    start=time.monotonic()
    old=ast.parse((ROOT/"results/E2209/preparation/all_fold_indexes_v1.py.txt").read_text(encoding="utf8"))
    new=ast.parse((ROOT/run.CODE).read_text(encoding="utf8"))
    names=("assess","verdict","projected","parameters","run_once","owned","main")
    for name in names:
        before=next(n for n in old.body if isinstance(n,ast.FunctionDef) and n.name==name)
        after=next(n for n in new.body if isinstance(n,ast.FunctionDef) and n.name==name)
        assert ast.dump(before,include_attributes=False)==ast.dump(after,include_attributes=False)
    words=["".join(p) for n in range(1,5) for p in product("ab",repeat=n)]
    count=0
    for size in range(1,4):
        for values in combinations_with_replacement(words,size):
            assert edits.indexed_support(values)==edits.audited_support(values)
            count+=1
    params=[dict(onset=.1+.05*j,persistence=.2+.03*j) for j in range(10)]
    records=[dict(words=[["acaca","acaca"],["bcbcb","bcbcb"]]),
        dict(words=[["acaca","acaca"],["bcbcb","bcbcb"]]),
        dict(words=[["cccc","cccc"],["zzzz","zzzz"]])]
    laws={}
    for fold in range(2):
        texts=["a b acaca"] if fold==0 else ["a b bcbcb"]
        law=SparseSignLaw(texts,tuple(" abcz"))
        stock=set(texts[0].split(" "))
        laws[fold]={form:(law,stock) for form in run.model.FORMS}
    pages={"pageA":1,"pageB":0,"pageC":1,"pageD":0}
    all_indexes={fold:[edits.WordSupportIndex(laws[fold][f][1]) for f in run.model.FORMS] for fold in range(2)}
    original={p:run.model.page_scores(records,laws[fold],params,all_indexes[fold]) for p,fold in sorted(pages.items())}
    replacement={}
    for fold in range(2):
        indexes=[edits.WordSupportIndex(laws[fold][f][1]) for f in run.model.FORMS]
        for p,h in sorted(pages.items()):
            if h==fold:replacement[p]=run.model.page_scores(records,laws[fold],params,indexes)
        indexes=None
    assert original==dict(sorted(replacement.items()))
    run.base.write(run.OUT+"/preparation/cache_recovery_qualification.json",dict(status="PASS",
        unchanged_nonorchestration_functions=list(names),legacy_support_multisets=count,
        complete_paired_pages_exactly_identical=4,scientific_rule_changes=False,
        full_size_resource_retries_authorized=1,source_payload_reads=0,protected_payload_reads=0,
        seconds=time.monotonic()-start))
    print("PASS5455support cases,4paired pages,7AST-identical functions")

if __name__=="__main__":main()
