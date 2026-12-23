"""Rebuild all saved calibration, word forecasts and new cohorts from current outputs."""
from collections import Counter
from math import exp, isfinite, log
from pathlib import Path
from types import SimpleNamespace
import sys
import time

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2220 as run
from tools.E2206_independent import Law
from tools.E2212_verify import extent_tables

ALPHABET=run.core.reference.ALPHABET


def literal_trace(records,prior,stock,compiled,offset,indices=None,reserve=False):
    simple=SimpleNamespace(p=prior,start=len(ALPHABET),alphabet=ALPHABET,
                           index={char:i for i,char in enumerate(ALPHABET)})
    totals=Counter()
    for record in records:
        totals[record["group"]]+=len(record["text"].split(" "))
    page=None
    output=[]
    identities=[]
    for record_index,record in enumerate(records):
        if record["page"]!=page:
            counts=np.zeros_like(prior,dtype=np.int64)
            rows=run.study.model.WordRows(simple,True)
            page=record["page"]
        a=b=len(ALPHABET)
        for wi,word in enumerate(record["text"].split(" ")):
            rows.p=(20*prior+counts)/(20+counts.sum(axis=2,keepdims=True))
            rows.a,rows.b=a,b
            kernel=run.study.model.WordKernel(rows,compiled,len(word),True)
            flag=word not in stock
            if reserve:
                output.append((kernel.log_known,kernel.log_unknown,flag,1/totals[record["group"]]))
                identities.append([record["page"],record["locus"],wi])
            else:
                probability,_=kernel.adjusted(offset)
                fresh=run.study.model.word_log_probability(rows,word,kernel.normalizer)/log(2)
                score=kernel.log_probability(word,stock,offset)/log(2)
                output.append([indices[record_index],wi,flag,exp(kernel.log_unknown),
                               probability,fresh,score])
            path=[a,b]+[simple.index[char] for char in word]+[26]
            np.add.at(counts,(path[:-2],path[1:-1],path[2:]),1)
            a,b=path[-2:]
    if not reserve:
        return output
    fitted=run.study.model.fit_offset(output)
    support=dict(words=sum(totals.values()),groups=len(totals))
    support["passes"]=support["words"]>=200 and support["groups"]>=6
    return dict(fitted,support=support,equal_group_word_denominators=dict(totals),
        before_target_events=[[k if isfinite(k) else None,u if isfinite(u) else None,y,w]
                             for k,u,y,w in output],
        event_identity_sha256=run.base.digest(identities),records_sha256=run.base.digest(records))


def verify(directory,owned=False):
    started=time.monotonic()
    receipts=[]
    for phase in ("producer","auditor"):
        receipt=run.load(directory+"/"+phase+"_complete.json")
        assert receipt["status"]==("COMPLETE" if phase=="producer" else "AUDIT_PASS")
        assert all(run.files.digest(ROOT/path)==expected for path,expected in receipt["outputs"].items())
        journal=run.load(directory+"/"+phase+"_source_journal.json")
        assert receipt["sources_consumed"]==[journal["path"]]
        assert journal["sha256"]==(run.OWNED_SHA if owned else next(iter(run.SOURCE.values())))
        assert journal["role"]==("OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2218_ALL_TRAIN_FRAMES")
        assert 0<receipt["seconds"]<run.HARD_SECONDS
        receipts.append(receipt)
    assert receipts[0]["freeze_commit"]==receipts[1]["freeze_commit"]
    def output(path,phase=0):
        return run.read_archive(path,receipts[phase]["outputs"][path])
    result=output(directory+"/producer.json.gz")
    run.base.compare(result,output(directory+"/auditor_candidate.json.gz",1))
    tables=output(directory+"/producer_model_tables.json.gz")
    run.base.compare(tables,output(directory+"/auditor_model_tables.json.gz",1))
    expected=run.previous.OWNED_TABLE_SHA if owned else run.previous.TABLE_SHA
    assert result["original_table_reconstruction_sha256"]==expected
    assert run.files.digest(ROOT/directory/"producer_model_tables.json.gz")==expected
    assert result["source_role"]=="DERIVED_E2218_ALL_TRAIN_FRAMES"
    assert result["input_container_role"]=="DERIVED_E2217_ALL_TRAIN_FRAMES"
    assert result["protected_access"] is False
    assert result["base_model_parameter_changes"]==result["fitting_vocabulary_additions"]==0
    if owned:
        packet=run.load(directory+"/invented_layout.json")
        split,folds=packet["split"],packet["folds"]
    else:
        split,folds=run.schema.markers.aligned.edit.coverage.setup.layout_metadata()
    run.schema.projected(result,split,folds,owned)
    valid=True
    components={}
    ntables=nreserve=nwords=nrecords=cohorts=width_checks=0
    maximum=[0.,""]
    for view in run.VIEWS:
        data=result["views"][view]
        frames=data["frames"]
        components[view]={}
        for held in range(5):
            fitting=[row for row in frames if row["fold"] not in (held,(held+1)%5)]
            reserved=[row for row in frames if row["fold"]==(held+1)%5]
            counted=Law([row["text"]+" " for row in fitting],ALPHABET)
            prior=np.array([[counted.row(a,b) for b in range(counted.start+1)]
                            for a in range(counted.start+1)])
            counts=Counter(len(word) for row in fitting for word in row["text"].split(" "))
            stock={word for row in fitting for word in row["text"].split(" ")}
            rho,_,partition,moment,local=extent_tables(counts,len(fitting))
            table=tables[view][str(held)]
            assert np.max(abs(prior-np.array(table["spelling"])))<1e-12
            assert table["stock"]==sorted(stock) and table["rho"]==rho
            assert table["widths"]==[[length,count] for length,count in sorted(counts.items())]
            for name,values in (("partition",partition),("count_moment",moment),("local_expected",local)):
                assert np.max(abs(values[1:]/np.array(table[name])[1:]-1))<1e-9
            info=data["base_fits"][str(held)]
            assert info["model_training_sha256"]==run.base.digest([row["text"]+" " for row in fitting])
            assert info["fitting_sha256"]==run.base.digest(fitting)
            assert info["calibration_sha256"]==run.base.digest(reserved)
            compiled=run.study.model.compile_stock(stock,ALPHABET)
            fitted=literal_trace(reserved,prior,stock,compiled,None,reserve=True)
            maximum=run.base.compare(fitted,data["calibration_fits"][str(held)],
                                     view+".calibration."+str(held),maximum)
            valid &= fitted["status"]=="FINITE_OFFSET" and fitted["support"]["passes"]
            simple=SimpleNamespace(p=prior,start=len(ALPHABET),alphabet=ALPHABET,
                index={char:i for i,char in enumerate(ALPHABET)})
            components[view][held]=(prior,simple,stock,compiled,fitted)
            nreserve+=sum(len(row["text"].split(" ")) for row in reserved)
            ntables+=1
    summaries={}
    for vi,view in enumerate(run.VIEWS):
        data=result["views"][view]
        frames=data["frames"]
        rebuilt={}
        if valid:
            for group,saved in data["ledger"].items():
                indices=[index for index,row in enumerate(frames) if row["group"]==group]
                assert indices==saved["record_indices"]
                records=[frames[index] for index in indices]
                prior,simple,stock,compiled,fitted=components[view][records[0]["fold"]]
                words=literal_trace(records,prior,stock,compiled,fitted["offset"],indices)
                maximum=run.base.compare(words,saved["words"],view+"."+group+".words",maximum)
                assert saved["maximum_original_unfamiliar_probability_delta"]<1e-8
                panels={name:dict(n=0,sums=[0.,0.]) for name in ("FULL","UNFAMILIAR","FAMILIAR")}
                for word in words:
                    selected="UNFAMILIAR" if word[2] else "FAMILIAR"
                    for panel in ("FULL",selected):
                        panels[panel]["n"]+=1
                        for index in (0,1):
                            panels[panel]["sums"][index]+=word[5+index]
                for panel,value in panels.items():
                    maximum=run.base.compare(value,saved[panel],view+"."+group+"."+panel,maximum)
                observed=run.base.moments(records,[row["text"] for row in records],stock,True)
                assert observed==saved["observed"]
                strings=output(directory+"/generation/producer/"+saved["generation_key"]+".json.gz")
                assert strings==output(directory+"/generation/auditor/"+saved["generation_key"]+".json.gz",1)
                assert run.base.digest(strings)==saved["generation_sha256"] and len(strings)==19
                generated=[]
                for draw,text in enumerate(strings):
                    texts=text.split("\n")
                    assert len(texts)==len(records)
                    for record,value in zip(records,texts,strict=True):
                        assert list(map(len,value.split(" ")))==list(map(len,record["text"].split(" ")))
                        width_checks+=1
                    moments=run.base.moments(records,texts,stock,True)
                    replay=run.study.draw(records,simple,stock,compiled,fitted["offset"],
                                          saved["seed"]+draw,True)
                    assert replay["texts"]==texts
                    cell=dict(sha256=run.base.digest(text),moments=moments,
                        base_attempts=replay["base_attempts"],
                        positive_complement_fallbacks=replay["positive_complement_fallbacks"],
                        expected_unfamiliar=replay["expected_unfamiliar"])
                    maximum=run.base.compare(cell,saved["generation"][draw],
                        view+"."+group+".cohort."+str(draw),maximum)
                    generated.append(cell)
                    cohorts+=1
                    assert time.monotonic()-started<run.HARD_SECONDS
                rebuilt[group]=dict(saved,**panels,words=words,observed=observed,generation=generated)
                nwords+=len(words)
                nrecords+=len(records)
            assessment=run.assess(rebuilt,vi,True)
            maximum=run.base.compare(assessment,data["assessment"],view+".assessment",maximum)
        else:
            assert data["ledger"]=={} and data["assessment"]==dict(support=dict(passes=False))
            assessment=data["assessment"]
        summaries[view]=dict(assessment=assessment)
    assert run.verdict(summaries)==result["outcome"]
    package=sum(path.stat().st_size for path in (ROOT/directory).rglob("*") if path.is_file())
    assert package<128*1024**2
    proof=dict(status="PASS",outcome=result["outcome"],seconds=time.monotonic()-started,
        independent_fitting_tables=ntables,reserve_word_events=nreserve,
        query_word_events=nwords,query_records=nrecords,complete_cohorts_replayed=cohorts,
        exact_record_width_vector_checks=width_checks,maximum_delta=maximum,
        literal_dense_prefix_counts_rebuilt=True,original_input_archive_reads=0,
        original_table_body_reads=0,original_generation_sidecar_body_reads=0,
        new_output_TRAIN_text_reconstructed=True,protected_payload_reads=0,
        main_uncompressed_bytes=len(run.files.encode(result)),
        tables_uncompressed_bytes=len(run.files.encode(tables)),package_bytes=package,
        assessment=summaries,receipts=receipts)
    run.write(directory+"/independent_verification.json",proof)
    print({key:value for key,value in proof.items() if key not in ("assessment","receipts")})


if __name__=="__main__":
    verify(sys.argv[1],"/owned/" in sys.argv[1])
