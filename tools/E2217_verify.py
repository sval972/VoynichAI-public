"""Independent supplied-width densities, bounded cache and output replay."""
from collections import Counter
from math import fsum,log
from pathlib import Path
from random import Random
from types import SimpleNamespace
import sys
import time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2217 as run
from tools.E2206_independent import Law
from tools.E2212_verify import extent_tables,forward_word_mass
from tools.E2211_verify import scalar_mix

base=run.base
SPACE=26


def scalar_forecasts(records,indices,prior,stock,mixture):
    alphabet=run.reference.ALPHABET
    panels={name:dict(n=0,sums=[0.,0.]) for name in ("FULL","UNFAMILIAR","FAMILIAR")}
    words=[]
    page=None
    for index,record in zip(indices,records,strict=True):
        if record["page"]!=page:
            counts=np.zeros_like(prior,dtype=np.int64)
            history=[]
            position=0
            page=record["page"]
        a=b=len(alphabet)
        actual_words=record["text"].split(" ")
        for wi,word in enumerate(actual_words):
            snapshot=(20*prior+counts)/(20+counts.sum(axis=2,keepdims=True))
            normalizer=forward_word_mass(snapshot,(a,b),len(word))
            path=[a,b]
            raw=[]
            for char in word:
                c=alphabet.index(char)
                raw.append(log(float(snapshot[a,b,c])))
                path.append(c)
                a,b=b,c
            fresh=fsum(raw)+log(float(snapshot[a,b,SPACE]))-normalizer
            bank=Counter(value for value,start in history if start>=max(position-512,0) and len(value)==len(word))
            copied=fresh if not bank else log(bank[word]/sum(bank.values())) if bank[word] else -np.inf
            recalled=scalar_mix([fresh,fresh,copied],mixture["weights"])
            scores=[fresh/log(2),recalled/log(2)]
            unfamiliar=word not in stock
            name="UNFAMILIAR" if unfamiliar else "FAMILIAR"
            panels[name]["n"]+=1
            for mi,value in enumerate(scores):
                panels[name]["sums"][mi]+=value
                panels["FULL"]["sums"][mi]+=value
            words.append([index,wi,unfamiliar,scores])
            path.append(SPACE)
            np.add.at(counts,(path[:-2],path[1:-1],path[2:]),1)
            a,b=b,SPACE
            history.append((word,position))
            position+=len(word)+(wi+1<len(actual_words))
    panels["FULL"]["n"]=len(words)
    return panels,words


def scalar_draw(layout,prior,mixture,copying,seed):
    rng=Random(seed)
    page=None
    texts=[]
    for shape in layout:
        if shape["page"]!=page:
            rows=run.model.WordRows(prior,True)
            history=[]
            position=0
            page=shape["page"]
        rows.reset_context()
        words=[]
        for wi,width in enumerate(shape["widths"]):
            bank=Counter(word for word,start in history if start>=max(position-512,0) and len(word)==width)
            component=rng.random()
            if copying and component<mixture["weights"][2] and bank:
                choices=sorted(bank)
                word=rng.choices(choices,weights=[bank[value] for value in choices],k=1)[0]
                rows.observe_word(word)
            else:
                word=rows.draw_word(width,True,rng)
            history.append((word,position))
            position+=width+(wi+1<len(shape["widths"]))
            words.append(word)
        texts.append(" ".join(words))
    return texts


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
        assert journal["role"]==("OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2216_ALL_TRAIN_FRAMES")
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
    assert result["source_role"]=="DERIVED_E2216_ALL_TRAIN_FRAMES"
    assert result["input_container_role"]=="DERIVED_E2215_ALL_TRAIN_FRAMES"
    assert result["protected_access"] is False and result["original_table_body_reads"]==0
    for key in ("N_layout_K_and_individual_widths_supplied","only_generated_prefix_updates_during_generation",
                "prior_COPY_fit_reused_unchanged","count_row_is_supplied_integrity"):
        assert result[key] is True
    if owned:
        packet=run.load(directory+"/invented_layout.json")
        split,folds=packet["split"],packet["folds"]
    else:
        split,folds=run.schema.markers.aligned.edit.coverage.setup.layout_metadata()
    run.schema.projected(result,split,folds,owned)
    nrecords=nwords=ntables=cohorts=replays=shape_checks=0
    summaries={}
    for vi,view in enumerate(run.VIEWS):
        data=result["views"][view]
        frames=data["frames"]
        laws={}
        for held in range(5):
            fitting=[row for row in frames if row["fold"] not in (held,(held+1)%5)]
            reserved=[row for row in frames if row["fold"]==(held+1)%5]
            counted=Law([row["text"]+" " for row in fitting],run.reference.ALPHABET)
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
            weights=info["mixture"]["weights"]
            assert weights[1]==0 and 0<weights[0]<1 and 0<weights[2]<1 and abs(sum(weights)-1)<1e-12
            simple=SimpleNamespace(alphabet=run.reference.ALPHABET,
                index={char:i for i,char in enumerate(run.reference.ALPHABET)},start=len(run.reference.ALPHABET),p=prior)
            laws[held]=(prior,simple,stock,info["mixture"])
            ntables+=1
        rebuilt={}
        for group,saved in data["ledger"].items():
            indices=[index for index,row in enumerate(frames) if row["group"]==group]
            assert indices==saved["record_indices"]
            records=[frames[index] for index in indices]
            prior,simple,stock,mixture=laws[records[0]["fold"]]
            panels,words=scalar_forecasts(records,indices,prior,stock,mixture)
            base.compare(words,saved["words"])
            for name,value in panels.items():
                base.compare(value,saved[name])
            observed=base.moments(records,[row["text"] for row in records],stock,True)
            assert observed==saved["observed"] and saved["supplied_shape_integrity"]
            sidecar_path=directory+"/generation/producer/"+saved["generation_key"]+".json.gz"
            sidecar=output(sidecar_path)
            assert sidecar==output(directory+"/generation/auditor/"+saved["generation_key"]+".json.gz",1)
            assert base.digest(sidecar)==saved["generation_sha256"]
            layout=run.model.shapes(records)
            for mi,name in enumerate(run.MODELS):
                assert len(sidecar[name])==19
                for cohort,text in enumerate(sidecar[name]):
                    assert base.digest(text)==saved["generation"][name][cohort]["sha256"]
                    texts=text.split("\n")
                    assert len(texts)==len(records)
                    for shape,value in zip(layout,texts,strict=True):
                        assert list(map(len,value.split(" ")))==shape["widths"]
                        shape_checks+=1
                    moments=base.moments(records,texts,stock,True)
                    assert moments==saved["generation"][name][cohort]["moments"]
                    assert [moments[i] for i in (0,1,3,6)]==[observed[i] for i in (0,1,3,6)]
                    cohorts+=1
                texts=scalar_draw(layout,simple,mixture,mi==1,saved["seed"])
                assert "\n".join(texts)==sidecar[name][0]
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
    main_bytes=len(run.files.encode(result))
    table_bytes=len(run.files.encode(tables))
    package=sum(path.stat().st_size for path in (ROOT/directory).rglob("*") if path.is_file())
    assert main_bytes<12*1024**2 and table_bytes<8*1024**2 and package<256*1024**2
    proof=dict(status="PASS",outcome=result["outcome"],independent_records=nrecords,
        independent_words=nwords,independent_tables=ntables,complete_generated_group_cohorts=cohorts,
        exact_preselected_group_replays=replays,exact_record_width_vector_checks=shape_checks,
        forward_spelling_and_independent_bounded_cache=True,original_input_archive_reads=0,
        original_table_body_reads=0,protected_payload_reads=0,new_derived_TRAIN_text_reconstructed=True,
        main_uncompressed_bytes=main_bytes,tables_uncompressed_bytes=table_bytes,package_bytes=package,
        seconds=time.monotonic()-start,assessment=summaries,receipts=receipts)
    run.write(directory+"/independent_verification.json",proof)
    print({key:value for key,value in proof.items() if key not in ("assessment","receipts")})


if __name__=="__main__":
    verify(sys.argv[1],"/owned/" in sys.argv[1])
