"""Reconstruct compact readable calibration from newly emitted frames only."""
from collections import Counter
from math import fsum,log2
from pathlib import Path
import json,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2209 as run
from tools.E2206_independent import Law
from src.statistics.page_edit_support import edit_distance

def matching(a,b):
    if isinstance(a,float) or isinstance(b,float):
        assert abs(a-b)<1e-9,(a,b)
    elif isinstance(a,dict):
        assert a.keys()==b.keys()
        for key in a:matching(a[key],b[key])
    elif isinstance(a,(tuple,list)):
        assert len(a)==len(b)
        for x,y in zip(a,b,strict=True):matching(x,y)
    else:assert a==b,(a,b)

def logsum(values):
    peak=max(values)
    return float(peak)+log2(fsum(2**(float(x)-float(peak)) for x in values))

def row_path(text,law,counts,totals):
    a=b=law.start
    values=[]
    for char in text:
        c=law.index[char]
        values.append((20*law.row(a,b)[c]+counts[a,b,c])/(20+totals[a,b]))
        counts[a,b,c]+=1;totals[a,b]+=1
        a,b=b,c
    return np.array(values)

def eligibility(records,stocks):
    candidates=[(ri,wi,pair) for ri,row in enumerate(records) for wi,pair in enumerate(row["words"][:-1])
        if all(pair[fi] not in stocks[fi] for fi in range(2))]
    supports=[]
    for fi in range(2):
        words=[pair[fi] for row in records for pair in row["words"]]+sorted(stocks[fi])
        queries={pair[fi] for _,_,pair in candidates}
        supports.append(run.model.direct_support(words,queries))
    proof=[];selected=[];coverage=Counter()
    checked=set()
    for ri,wi,pair in candidates:
        donors=[supports[fi][pair[fi]] for fi in range(2)]
        for fi,donor in enumerate(donors):
            if donor is not None and (pair[fi],donor) not in checked:
                assert edit_distance(pair[fi],donor)<=1
                checked.add((pair[fi],donor))
        state="".join("U" if donor is None else "C" for donor in donors)
        coverage[state]+=1;proof.append([ri,wi,*donors])
        if state=="UU":selected.append((ri,wi))
    return selected,dict(sorted(coverage.items())),run.digest(proof)

def replay_page(records,laws,parameters):
    stocks=[laws[form][1] for form in run.model.FORMS]
    selected,coverage,proof=eligibility(records,stocks)
    gains={key:[None]*4 for key in selected}
    full=[];components=[]
    for fi,form in enumerate(run.model.FORMS):
        law=laws[form][0]
        counts=Counter();totals=Counter();pool=[]
        cumulative=np.zeros(10);row_full=0.
        for ri,row in enumerate(records):
            text=" ".join(pair[fi] for pair in row["words"])
            q=row_path(text,law,counts,totals)
            increments=np.array([run.native.local.filter_counts(text,q,pool,params["onset"],params["persistence"])
                for params in parameters])
            row_full+=fsum(log2(x) for x in q)
            offset=0
            for wi,pair in enumerate(row["words"]):
                word=pair[fi];final=wi+1==len(row["words"]);stop=offset+len(word)+(not final)
                if (ri,wi) in gains:
                    row_tail=fsum(log2(x) for x in q[offset+1:stop])
                    for panel in range(2):
                        ix=slice(panel*5,(panel+1)*5)
                        head=cumulative[ix]+increments[ix,:offset+1].sum(axis=1)
                        end=cumulative[ix]+increments[ix,:stop].sum(axis=1)
                        gains[ri,wi][2*fi+panel]=logsum(end)-logsum(head)-row_tail
                offset=stop
            assert offset==len(text)
            cumulative+=increments.sum(axis=1)
            pool=(pool+[(c,j+1<len(text)) for j,c in enumerate(text)])[-512:]
        full.append([row_full,*[logsum(cumulative[panel*5:(panel+1)*5])-log2(5) for panel in range(2)]])
        components.append(cumulative.tolist())
    expected=[[ri,wi,*gains[ri,wi]] for ri,wi in selected]
    return dict(primary=expected,n=len(expected),sums=[fsum(row[j+2] for row in expected) for j in range(4)],
        coverage=coverage,support_sha256=proof,full=full,component_totals=components)


def verify(directory,owned):
    started=time.monotonic()
    def load(name):return run.base.load(directory+"/"+name)
    def gz(name):return run.base.readgz(directory+"/"+name)
    receipts=[]
    for phase in ("producer","auditor"):
        receipt=load(phase+"_complete.json");journal=load(phase+"_source_journal.json")
        assert receipt["status"]==("COMPLETE" if phase=="producer" else "AUDIT_PASS")
        assert 0<receipt["seconds"]<900 and receipt["peak_working_set_bytes"]<768*1024**2
        assert receipt["sources_consumed"]==[journal["path"]]
        assert all(run.base.sha(p)==h for p,h in receipt["outputs"].items())
        if owned:assert journal["sha256"]==run.OWNED_SHA and journal["role"]=="OWNED_INVENTED_HISTORICAL"
        else:assert run.SOURCE=={journal["path"]:journal["sha256"]} and journal["role"]=="DERIVED_E2198_HISTORICAL_PAIRED_FRAMES"
        receipts.append(receipt)
    assert receipts[0]["freeze_commit"]==receipts[1]["freeze_commit"]
    result=gz("producer.json.gz");matching(result,gz("auditor_candidate.json.gz"))
    tables=gz("producer_model_tables.json.gz");matching(tables,gz("auditor_model_tables.json.gz"))
    assert result["source_role"]=="DERIVED_E2198_HISTORICAL_PAIRED_FRAMES"
    assert result["whole_prior_scores_and_generation_decoded_unused"] and result["E2203_pipeline_and_old_endpoints_not_executed"]
    frames,alphabet=run.projected(result,owned)
    gate=run.base.load(run.historical.GATE)
    assert result["parameter_witness_sha256"]==run.base.sha(run.historical.GATE)
    parameters=[gate["results"]["views"][view]["parameters"][str(fold)]["SPAN"]
        for view in run.native.VIEWS for fold in range(5)]
    assert parameters==result["rate_parameters"]
    laws={}
    counted=0
    for fold in range(5):
        train=sorted(p for p,rows in frames.items() if rows[0]["fold"] not in (fold,(fold+1)%5))
        held=sorted(p for p,rows in frames.items() if rows[0]["fold"]==fold)
        information=dict(train=train,held=held,reserve=(fold+1)%5,forms={})
        laws[fold]={}
        for fi,form in enumerate(run.model.FORMS):
            texts=[" ".join(pair[fi] for pair in row["words"]) for p in train for row in frames[p]]
            law=Law(texts,alphabet)
            stock={w for text in texts for w in text.split(" ")}
            matching(law.export(),tables[str(fold)][form])
            information["forms"][form]=dict(symbols=law.symbols,records=len(texts),stock_size=len(stock),
                stock_sha256=run.digest(sorted(stock)),input_sha256=run.digest(texts))
            laws[fold][form]=law,stock;counted+=1
        assert information==result["fits"][str(fold)]
    nrecords=nwords=selected_words=0
    for p,records in sorted(frames.items()):
        fold=records[0]["fold"];saved=result["ledger"][p]
        assert p in result["fits"][str(fold)]["held"] and p not in result["fits"][str(fold)]["train"]
        replayed=replay_page(records,laws[fold],parameters)
        matching(replayed,saved)
        expected=replayed["primary"]
        nrecords+=len(records);nwords+=sum(len(row["words"]) for row in records);selected_words+=len(expected)
        assert time.monotonic()-started<900 and run.page.working_set()<768*1024**2
    matching(run.assess(result["ledger"],True),result["assessment"])
    assert result["outcome"]==run.verdict(result["assessment"])
    assert nrecords==7985 and nwords==46176 and counted==10
    main_bytes=len(run.encode(result));table_bytes=len(run.encode(tables))
    package=sum(p.stat().st_size for p in (ROOT/directory).rglob("*") if p.is_file())
    assert main_bytes<run.MAIN_BYTES and table_bytes<4*1024**2 and package<128*1024**2
    record=dict(status="PASS",outcome=result["outcome"],assessment=result["assessment"],receipts=receipts,
        independent_records=nrecords,independent_source_word_pairs=nwords,independent_selected_pairs=selected_words,
        independent_count_tables=counted,independent_cumulative_component_remainders=4*selected_words,
        independent_page_support_proofs=len(frames),main_uncompressed_bytes=main_bytes,tables_uncompressed_bytes=table_bytes,
        package_bytes=package,source_payload_reads=0,protected_payload_reads=0,seconds=time.monotonic()-started)
    run.base.write(directory+"/independent_verification.json",record)
    print(json.dumps({k:v for k,v in record.items() if k not in ("assessment","receipts")}))

if __name__=="__main__":
    directory=sys.argv[1] if len(sys.argv)>1 else run.OUT
    verify(directory,"/owned/" in directory)
