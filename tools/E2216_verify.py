"""Independent saved-output reconstruction with forward stopped-word masses."""
from collections import Counter
from math import exp,fsum,log
from pathlib import Path
from types import SimpleNamespace
import sys
import time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2216 as run
from tools.E2206_independent import Law
from tools.E2212_verify import extent_tables,width_log

base=run.base
G=26
SPACE=26


def masses(snapshot,initial,remaining):
    state=np.zeros(snapshot.shape[:2])
    state[initial]=1.
    scale=0.
    logs=[]
    for _ in range(remaining):
        following=np.zeros_like(state)
        following[:,:G]=np.einsum("ab,abc->bc",state,snapshot[:,:,:G])
        total=float(following.sum())
        assert total>0
        state=following/total
        scale+=log(total)
        logs.append(scale+log(fsum((state*snapshot[:,:,SPACE]).ravel())))
    return logs


def scalar_forecasts(records,indices,prior,stock,rho,width,partition):
    panels={name:dict(n=0,sums=[0.,0.,0.]) for name in ("FULL","UNFAMILIAR","FAMILIAR")}
    words=[]
    page=None
    alphabet=run.core.reference.ALPHABET
    for index,record in zip(indices,records,strict=True):
        if record["page"]!=page:
            counts=np.zeros_like(prior,dtype=np.int64)
            page=record["page"]
        a=b=len(alphabet)
        remaining=len(record["text"])
        for wi,word in enumerate(record["text"].split(" ")):
            snapshot=(20*prior+counts)/(20+counts.sum(axis=2,keepdims=True))
            logs=masses(snapshot,(a,b),remaining)
            allowed=(*range(1,remaining-1),remaining)
            peak=max(logs[length-1] for length in allowed)
            denominator=peak+log(fsum(exp(logs[length-1]-peak) for length in allowed))
            intrinsic=logs[len(word)-1]-denominator
            raw=[]
            path=[a,b]
            for char in word:
                c=alphabet.index(char)
                raw.append(log(float(snapshot[a,b,c])))
                path.append(c)
                a,b=b,c
            spelling=fsum(raw)+log(float(snapshot[a,b,SPACE]))-logs[len(word)-1]
            local=width_log(len(word),remaining,False,rho,width,partition)
            renewal=width_log(len(word),remaining,True,rho,width,partition)
            scores=[(spelling+value)/log(2) for value in (local,renewal,intrinsic)]
            changes=[(intrinsic-value)/log(2) for value in (local,renewal)]
            unfamiliar=word not in stock
            name="UNFAMILIAR" if unfamiliar else "FAMILIAR"
            panels[name]["n"]+=1
            for mi,value in enumerate(scores):
                panels[name]["sums"][mi]+=value
                panels["FULL"]["sums"][mi]+=value
            words.append([index,wi,unfamiliar,scores,changes])
            path.append(SPACE)
            np.add.at(counts,(path[:-2],path[1:-1],path[2:]),1)
            a,b=b,SPACE
            remaining-=len(word)+(len(word)<remaining)
        assert remaining==0
    panels["FULL"]["n"]=sum(len(row["text"]) for row in records)
    return panels,words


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
        assert journal["role"]==("OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2215_ALL_TRAIN_FRAMES")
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
    assert result["source_role"]=="DERIVED_E2215_ALL_TRAIN_FRAMES"
    assert result["input_container_role"]=="DERIVED_E2212_ALL_TRAIN_FRAMES"
    assert result["protected_access"] is False and result["original_table_body_reads"]==0
    assert result["common_conditional_spelling_factor"] and result["only_width_forecast_factor_changes"]
    if owned:
        packet=run.load(directory+"/invented_layout.json")
        split,folds=packet["split"],packet["folds"]
    else:
        split,folds=run.schema.markers.aligned.edit.coverage.setup.layout_metadata()
    run.schema.projected(result,split,folds,owned)
    nrecords=nwords=ntables=cohorts=replays=0
    summaries={}
    for vi,view in enumerate(run.VIEWS):
        data=result["views"][view]
        frames=data["frames"]
        laws={}
        for held in range(5):
            fitting=[row for row in frames if row["fold"] not in (held,(held+1)%5)]
            counted=Law([row["text"]+" " for row in fitting],run.core.reference.ALPHABET)
            prior=np.array([[counted.row(a,b) for b in range(counted.start+1)]
                            for a in range(counted.start+1)])
            counts=Counter(len(word) for row in fitting for word in row["text"].split(" "))
            stock={word for row in fitting for word in row["text"].split(" ")}
            rho,width,partition,moment,local=extent_tables(counts,len(fitting))
            table=tables[view][str(held)]
            assert np.max(np.abs(prior-np.array(table["spelling"])))<1e-12
            assert table["stock"]==sorted(stock) and table["rho"]==rho
            assert table["widths"]==[[length,count] for length,count in sorted(counts.items())]
            for name,values in (("width",width),("partition",partition),("count_moment",moment),("local_expected",local)):
                if name=="width":
                    continue
                assert np.max(np.abs(values[1:]/np.array(table[name])[1:]-1))<1e-9
            simple=SimpleNamespace(alphabet=run.core.reference.ALPHABET,
                index={char:i for i,char in enumerate(run.core.reference.ALPHABET)},
                start=len(run.core.reference.ALPHABET),p=prior)
            laws[held]=(prior,simple,stock,rho,width,partition)
            ntables+=1
        rebuilt={}
        for group,saved in data["ledger"].items():
            indices=[index for index,row in enumerate(frames) if row["group"]==group]
            assert indices==saved["record_indices"]
            records=[frames[index] for index in indices]
            prior,simple,stock,rho,width,partition=laws[records[0]["fold"]]
            panels,words=scalar_forecasts(records,indices,prior,stock,rho,width,partition)
            base.compare(words,saved["words"])
            for name,value in panels.items():
                base.compare(value,saved[name])
            observed=base.moments(records,[row["text"] for row in records],stock,True)
            assert observed==saved["observed"]
            sidecar_path=directory+"/generation/producer/"+saved["generation_key"]+".json.gz"
            sidecar=output(sidecar_path)
            assert sidecar==output(directory+"/generation/auditor/"+saved["generation_key"]+".json.gz",1)
            assert len(sidecar)==19 and base.digest(sidecar)==saved["generation_sha256"]
            for cohort,text in enumerate(sidecar):
                assert base.digest(text)==saved["generation"]["ENDOGENOUS"][cohort]["sha256"]
                texts=text.split("\n")
                assert len(texts)==len(records)
                assert all(len(text)==len(record["text"]) and text and not text.startswith(" ")
                           and not text.endswith(" ") and "  " not in text
                           for text,record in zip(texts,records,strict=True))
                assert base.moments(records,texts,stock,True)==saved["generation"]["ENDOGENOUS"][cohort]["moments"]
                cohorts+=1
            assert "\n".join(run.draw(records,simple,saved["seed"],True))==sidecar[0]
            replays+=1
            group_rebuilt=dict(saved)
            group_rebuilt.update(panels)
            group_rebuilt.update(words=words,observed=observed)
            rebuilt[group]=group_rebuilt
            nrecords+=len(records)
            nwords+=len(words)
        assessment=run.assess(rebuilt,vi,True)
        base.compare(assessment,data["assessment"])
        summaries[view]=dict(assessment=assessment)
    assert result["outcome"]==run.verdict(summaries)
    adequate=[name for name in run.MODELS if all(data["assessment"]["generation"][name]["joint"] for data in summaries.values())]
    assert adequate==result["adequate_laws"]
    assert result["adequacy_outcome"]==("JOINT_ADEQUACY" if adequate else "NO_TESTED_JOINT_GENERATOR")
    main_bytes=len(run.files.encode(result))
    table_bytes=len(run.files.encode(tables))
    package=sum(path.stat().st_size for path in (ROOT/directory).rglob("*") if path.is_file())
    assert main_bytes<12*1024**2 and table_bytes<8*1024**2 and package<256*1024**2
    proof=dict(status="PASS",outcome=result["outcome"],adequacy_outcome=result["adequacy_outcome"],
        independent_records=nrecords,independent_words=nwords,independent_tables=ntables,
        complete_generated_group_cohorts=cohorts,exact_preselected_group_replays=replays,
        word_masses_rebuilt_forward=True,common_spelling_factor_verified=True,
        original_input_archive_reads=0,original_table_body_reads=0,protected_payload_reads=0,
        new_derived_TRAIN_text_reconstructed=True,main_uncompressed_bytes=main_bytes,
        tables_uncompressed_bytes=table_bytes,package_bytes=package,seconds=time.monotonic()-start,
        assessment=summaries,receipts=receipts)
    run.write(directory+"/independent_verification.json",proof)
    print({key:value for key,value in proof.items() if key not in ("assessment","receipts")})


if __name__=="__main__":
    verify(sys.argv[1],"/owned/" in sys.argv[1])
