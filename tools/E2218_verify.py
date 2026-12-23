"""Rebuild vocabulary expectations, finite-trace sums and original replay controls."""
from collections import Counter
from math import fsum
from pathlib import Path
from types import SimpleNamespace
import sys
import time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2218 as run
from tools.E2206_independent import Law
from tools.E2212_verify import extent_tables
from tools.E2217_verify import scalar_draw

base=run.base
ALPHABET=run.core.reference.ALPHABET


def independent_probabilities(records,texts,prior,stock,mixture):
    compiled=run.stock_law.compile_stock(stock,ALPHABET)
    page=None
    probabilities=[]
    for record,text in zip(records,texts,strict=True):
        assert list(map(len,text.split(" ")))==list(map(len,record["text"].split(" ")))
        if record["page"]!=page:
            counts=np.zeros_like(prior,dtype=np.int64)
            history=[]
            position=0
            page=record["page"]
        a=b=len(ALPHABET)
        words=text.split(" ")
        for wi,word in enumerate(words):
            snapshot=(20*prior+counts)/(20+counts.sum(axis=2,keepdims=True))
            rows=SimpleNamespace(p=snapshot,a=a,b=b,glyphs=26,space=26)
            fresh,_,_=run.stock_law.unfamiliar_probability(rows,compiled,len(word),True)
            bank=Counter(value for value,start in history if start>=max(position-512,0) and len(value)==len(word))
            cached=sum(count for value,count in bank.items() if value not in stock)/sum(bank.values()) if bank else fresh
            recalled=mixture["weights"][0]*fresh+mixture["weights"][2]*cached
            probabilities.append([fresh,recalled])
            path=[a,b]
            for char in word:
                c=ALPHABET.index(char)
                path.append(c)
                a,b=b,c
            path.append(26)
            np.add.at(counts,(path[:-2],path[1:-1],path[2:]),1)
            a,b=b,26
            history.append((word,position))
            position+=len(word)+(wi+1<len(words))
    return probabilities


def verify(directory,owned=False):
    start=time.monotonic()
    receipts=[]
    for phase in ("producer","auditor"):
        receipt=run.load(directory+"/"+phase+"_complete.json")
        assert receipt["status"]==("COMPLETE" if phase=="producer" else "AUDIT_PASS")
        assert all(run.files.digest(ROOT/path)==expected for path,expected in receipt["outputs"].items())
        journal=run.load(directory+"/"+phase+"_source_journal.json")
        assert receipt["sources_consumed"]==[journal["path"]]
        assert journal["sha256"]==(run.OWNED_SHA if owned else next(iter(run.SOURCE.values())))
        assert journal["role"]==("OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2217_ALL_TRAIN_FRAMES")
        assert 0<receipt["seconds"]<run.HARD_SECONDS and receipt["peak_working_set_bytes"]<768*1024**2
        receipts.append(receipt)
    assert receipts[0]["freeze_commit"]==receipts[1]["freeze_commit"]
    def output(path,phase=0):
        return run.read_archive(path,receipts[phase]["outputs"][path])
    result=output(directory+"/producer.json.gz")
    base.compare(result,output(directory+"/auditor_candidate.json.gz",1))
    tables=output(directory+"/producer_model_tables.json.gz")
    base.compare(tables,output(directory+"/auditor_model_tables.json.gz",1))
    expected=run.OWNED_TABLE_SHA if owned else run.TABLE_SHA
    assert result["original_table_reconstruction_sha256"]==expected
    assert run.files.digest(ROOT/directory/"producer_model_tables.json.gz")==expected
    assert result["source_role"]=="DERIVED_E2217_ALL_TRAIN_FRAMES"
    assert result["input_container_role"]=="DERIVED_E2216_ALL_TRAIN_FRAMES"
    assert result["protected_access"] is False
    for key in ("original_table_body_reads","original_generation_sidecar_body_reads","model_parameter_changes",
                "fitting_vocabulary_additions","new_random_cohorts"):
        assert result[key]==0
    assert result["original_nineteen_cohorts_exactly_replayed"] is True
    assert result["prior_E2217_outcome"]=="NO_TESTED_SPELLING_LAW_JOINT_ADEQUACY"
    if owned:
        packet=run.load(directory+"/invented_layout.json")
        split,folds=packet["split"],packet["folds"]
    else:
        split,folds=run.schema.markers.aligned.edit.coverage.setup.layout_metadata()
    run.schema.projected(result,split,folds,owned)
    nrecords=nwords=ntables=cohorts=replays=probability_events=0
    summaries={}
    for vi,view in enumerate(run.VIEWS):
        data=result["views"][view]
        frames=data["frames"]
        laws={}
        for held in range(5):
            fitting=[row for row in frames if row["fold"] not in (held,(held+1)%5)]
            reserved=[row for row in frames if row["fold"]==(held+1)%5]
            counted=Law([row["text"]+" " for row in fitting],ALPHABET)
            prior=np.array([[counted.row(a,b) for b in range(counted.start+1)] for a in range(counted.start+1)])
            counts=Counter(len(word) for row in fitting for word in row["text"].split(" "))
            stock={word for row in fitting for word in row["text"].split(" ")}
            rho,width,partition,moment,local=extent_tables(counts,len(fitting))
            table=tables[view][str(held)]
            assert np.max(np.abs(prior-np.array(table["spelling"])))<1e-12
            assert table["stock"]==sorted(stock) and table["rho"]==rho
            assert table["widths"]==[[length,count] for length,count in sorted(counts.items())]
            for name,values in (("partition",partition),("count_moment",moment),("local_expected",local)):
                assert np.max(np.abs(values[1:]/np.array(table[name])[1:]-1))<1e-9
            info=data["fits"][str(held)]
            assert info["model_training_sha256"]==base.digest([row["text"]+" " for row in fitting])
            assert info["fitting_sha256"]==base.digest(fitting)
            assert info["calibration_sha256"]==base.digest(reserved)
            simple=SimpleNamespace(p=prior,start=len(ALPHABET),alphabet=ALPHABET,
                                   index={char:i for i,char in enumerate(ALPHABET)})
            laws[held]=(prior,simple,stock,info["mixture"])
            ntables+=1
        rebuilt={}
        for group,saved in data["ledger"].items():
            indices=[index for index,row in enumerate(frames) if row["group"]==group]
            assert indices==saved["record_indices"]
            records=[frames[index] for index in indices]
            prior,simple,stock,mixture=laws[records[0]["fold"]]
            texts=[row["text"] for row in records]
            observed=base.moments(records,texts,stock,True)
            assert observed==saved["observed"]
            identities=[[index,wi,word not in stock] for index,record in zip(indices,records,strict=True)
                        for wi,word in enumerate(record["text"].split(" "))]
            expected_probs=independent_probabilities(records,texts,prior,stock,mixture)
            native=[identity+[pair] for identity,pair in zip(identities,expected_probs,strict=True)]
            base.compare(native,saved["native_expectations"])
            sums=[fsum(pair[mi] for pair in expected_probs) for mi in range(2)]
            base.compare(sums,saved["native_expected_sums"])
            assert saved["native_score_checks"]==observed[1]
            assert saved["maximum_original_score_delta"]<1e-8 and saved["maximum_roundoff_projection"]<=1e-9
            sidecar=output(directory+"/probabilities/producer/"+saved["probability_key"]+".json.gz")
            base.compare(sidecar,output(directory+"/probabilities/auditor/"+saved["probability_key"]+".json.gz",1))
            expected_sums={}
            for mi,name in enumerate(run.MODELS):
                assert len(sidecar[name])==19 and len(saved["prior_generation"][name])==19
                expected_sums[name]=[]
                for probabilities,old in zip(sidecar[name],saved["prior_generation"][name],strict=True):
                    assert len(probabilities)==observed[1]
                    assert all(-1e-12<=value<=1+1e-9 for value in probabilities)
                    assert [old["moments"][i] for i in (0,1,3,6)]==[observed[i] for i in (0,1,3,6)]
                    expected_sums[name].append(fsum(probabilities))
                    cohorts+=1
                    probability_events+=len(probabilities)
                replay=scalar_draw(run.model.shapes(records),simple,mixture,mi==1,saved["original_seed"])
                old=saved["prior_generation"][name][0]
                assert base.digest("\n".join(replay))==old["sha256"]
                assert base.moments(records,replay,stock,True)==old["moments"]
                replay_probs=independent_probabilities(records,replay,prior,stock,mixture)
                base.compare([pair[mi] for pair in replay_probs],sidecar[name][0])
                replays+=1
            base.compare(expected_sums,saved["generated_expected_sums"])
            assert saved["original_cohorts_replayed"]==38
            group_rebuilt=dict(saved,native_expected_sums=sums,generated_expected_sums=expected_sums)
            rebuilt[group]=group_rebuilt
            nrecords+=len(records)
            nwords+=observed[1]
        assessment=run.assess(rebuilt,vi,True)
        base.compare(assessment,data["assessment"])
        summaries[view]=dict(assessment=assessment)
    assert result["outcome"]==run.verdict(summaries)
    assert not any(all(data["prior_joint_panel"][name]["joint"] for data in result["views"].values())
                   for name in run.MODELS)
    main_bytes=len(run.files.encode(result))
    table_bytes=len(run.files.encode(tables))
    package=sum(path.stat().st_size for path in (ROOT/directory).rglob("*") if path.is_file())
    assert main_bytes<12*1024**2 and table_bytes<8*1024**2 and package<256*1024**2
    proof=dict(status="PASS",outcome=result["outcome"],independent_records=nrecords,independent_native_word_events=nwords,
        independent_tables=ntables,complete_probability_cohorts=cohorts,
        generated_probability_events=probability_events,exact_preselected_original_replays=replays,
        all_native_and_first_cohort_probabilities_independently_rebuilt=True,
        all_generated_probabilities_independently_computed_and_compared=True,
        native_cache_rebuilt_by_literal_address_Counter=True,original_input_archive_reads=0,
        original_table_body_reads=0,original_generation_sidecar_body_reads=0,protected_payload_reads=0,
        new_derived_TRAIN_text_reconstructed=True,main_uncompressed_bytes=main_bytes,
        tables_uncompressed_bytes=table_bytes,package_bytes=package,seconds=time.monotonic()-start,
        assessment=summaries,receipts=receipts)
    run.write(directory+"/independent_verification.json",proof)
    print({key:value for key,value in proof.items() if key not in ("assessment","receipts")})


if __name__=="__main__":
    verify(sys.argv[1],"/owned/" in sys.argv[1])
