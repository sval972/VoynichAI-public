"""Source-free final preparation for complete-record comparisons."""
from collections import Counter,defaultdict
from copy import deepcopy
from itertools import combinations
from math import isclose
from pathlib import Path
import json,shutil,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2206 as run

def fixture(out):
    assert run.base.sha(run.OWNED_BASE)==run.OWNED_SHA
    original=out+"/immutable_original.json.gz"
    shutil.copyfile(ROOT/run.OWNED_BASE,ROOT/original)
    archive=run.reference.read_archive(original,run.OWNED_SHA)
    layout=run.base.load("results/E2202/owned/1795060845274085000/invented_layout.json")
    edits=[]
    for view in run.VIEWS:
        records=archive["views"][view]["frames"]
        pages=defaultdict(list)
        for row in records:pages[row["page"]].append(row)
        before_words=sum(len(r["source_word_indices"]) for r in records)
        for p,rows in sorted(pages.items()):
            words=[r["text"].split(" ") for r in rows]
            before=[r["text"] for r in rows]
            for j in range(0,len(words)-1,2):
                assert len(words[j+1])>=3
                words[j].append(words[j+1].pop())
            maximum=max(map(len,words))
            for j,(row,here) in enumerate(zip(rows,words,strict=True)):
                here[0]=here[0][0]*(2+maximum-len(here))
                row["text"]=" ".join(here)
                row["source_word_indices"]=list(range(1,len(here)+1))
                if row["text"]!=before[j]:
                    edits.append(dict(view=view,page=p,locus=row["locus"],before=before[j],after=row["text"],
                        before_sha256=run.digest(before[j]),after_sha256=run.digest(row["text"])))
        assert before_words==sum(len(r["source_word_indices"]) for r in records)
        _,info,_=run.reference.spatial.fitted(records,view,False,lambda:None)
        archive["views"][view]=dict(frames=records,fits=info)
    archive["invented_stress_variant"]=True
    archive["prior_scientific_statistics_removed_as_stale"]=True
    run.reference.projected(archive,layout["split"],layout["folds"],True)
    path=out+"/invented_stress.json.gz"
    run.base.write(path,archive,True)
    expected=run.base.sha(path)
    run.base.write(out+"/invented_stress_manifest.json",dict(original=original,original_sha256=run.OWNED_SHA,
        output=path,output_sha256=expected,edits=edits,layout=layout,source_payload_reads=0,
        preserved="IDs/groups/pages/folds/start/locus and per-view record/word totals",
        changed="Invented within-page word allocation, first-word widths and derived index lists",
        fits_recomputed=True))
    return path,expected,layout

def qualify():
    start=time.monotonic()
    m=run.metrics
    count=0
    alphabet=" abc"
    cases=[["a a ab b","aa ba bb","c cc"],["aaaa bbbb","abbb aabb aaaa","bbba aaaa"],
        ["a "*20+"b","aa ab ba bb","c a c"],["abc cba aaa bbb"],["a  ab"," ab a "]]
    for rows in cases:
        stock={"a","ba"}
        values,suff=m.page_statistics(rows,stock,alphabet)
        assert (values,suff)==m.page_statistics(rows,stock,alphabet,True)
        naive=run.previous.moments({"p":rows},stock,True)
        assert values[:9]==naive
        naive_distinct=sum(len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1
            for row in rows for a,b in combinations(row.split(),2))
        assert values[5]==naive_distinct
        left,right=m.correlation([suff]),m.correlation([suff],True)
        assert left is right or isclose(left,right,abs_tol=1e-15)
        count+=1
    assert m.correlation([[2,4,8,8,32,16]]) is None
    positive=[[3,9,12,29,50,38],[2,9,13,41,85,59]]
    assert isclose(m.correlation(positive),m.correlation(positive,True),abs_tol=1e-15)
    law=run.reference.spatial.memory.SparseSignLaw(["ab ba","a bb","b aa"],alphabet,False)
    hazard=run.model.BoundaryLaw(["ab ba","a bb","b aa"],alphabet)
    params=dict(onset=.2,persistence=.4)
    rows=[dict(page="ownedr",locus="ownedr."+str(j),text="ab ba",source_word_indices=[1,2]) for j in range(3)]
    poisoned=[dict(r,text="QUERY TARGET WITH DIFFERENT SPELLING AND LENGTH"*100,source_word_indices=[999]) for r in rows]
    for mi in range(4):
        for draw in range(5):
            actual=run.generated_group(rows,law,hazard,{"a"},params,2206000,mi,draw,False,lambda:None)
            assert actual==run.generated_group(poisoned,law,hazard,{"a"},params,2206000,mi,draw,False,lambda:None)
            audit=run.generated_group(rows,law,hazard,{"a"},params,2206000,mi,draw,True,lambda:None)
            assert actual==audit
            assert actual["extent_scale"]==run.Random(2206000+90000000+draw).gammavariate(2,1)
    # Complete outcome branches without touching manuscript sources.
    support=dict(passes=True,actual_correlation_defined=True)
    tests={name:dict(status="POSITIVE") for name,_,_ in run.CONTRASTS}
    views={v:dict(assessment=dict(support=deepcopy(support),tests=deepcopy(tests),
        generation={"LOCAL_CACHE":dict(joint=True)})) for v in run.VIEWS}
    assert run.verdict(views)=="COMBINED_COMPLETE_RECORD_CANDIDATE"
    for reason in ("score","joint","support","correlation"):
        candidate=deepcopy(views)
        a=candidate[run.VIEWS[0]]["assessment"]
        if reason=="score":a["tests"][run.CONTRASTS[0][0]]["status"]="OPEN"
        if reason=="joint":a["generation"]["LOCAL_CACHE"]["joint"]=False
        if reason=="support":a["support"]["passes"]=False
        if reason=="correlation":a["support"]["actual_correlation_defined"]=False
        expected="UNASSESSABLE_COMPLETE_RECORD" if reason in ("support","correlation") else "COMBINED_CRITERION_NOT_MET"
        assert run.verdict(candidate)==expected
    # An undefined generated correlation must remain visible, with all draws retained.
    template=dict(words=2000,full=[0.,0.,0.,0.],symbols=10000,
        observed=[2,4,0,2,0,0,0,4,0,8],observed_sufficient={"p":positive[0]},
        generation={name:[dict(counts=[2,4,0,2,0,0,0,4,0,8],
            page_sufficient={"p":[2,4,8,8,32,16]}) for _ in range(19)] for name in run.MODELS})
    book={str(i):deepcopy(template) for i in range(20)}
    for audit in (False,True):
        assessment=run.assess(book,0,audit)
        assert assessment["support"]["passes"]
        for name in run.MODELS:
            cell=assessment["generation"][name]["tests"]["FIRST_WIDTH_COUNT"]
            assert cell["status"]=="UNDEFINED_CORRELATION" and cell["values"]==[None]*19
            assert not cell["passes"] and cell["range"] is None
        assert json.loads(run.encode(assessment))==assessment
    result=dict(status="PASS",metric_cases=count,poisoned_spelling_and_length_cases=20,
        producer_auditor_generation_identities=20,verdict_cases=5,undefined_generated_correlations_retained=True,
        source_payload_reads=0,protected_payload_reads=0,seconds=time.monotonic()-start)
    run.base.write(run.OUT+"/preparation/qualification.json",result)
    print(json.dumps(result))

if __name__=="__main__":
    qualify()
