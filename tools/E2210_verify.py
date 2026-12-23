"""Reconstruct all-segmentation unit support and original scalar forecasts."""
from collections import Counter,defaultdict
from math import fsum,log2
from pathlib import Path
import json,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2210 as run
from tools import E2202_source as scalar_model
from src.statistics import page_edit_support as typed_edits
# This pure unigram/backoff counting class predates the parked boundary study.
from tools.E2206_independent import Law

def matching(a,b):
    if isinstance(a,float) or isinstance(b,float):
        assert abs(a-b)<1e-9,(a,b)
    elif isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:matching(a[k],b[k])
    elif isinstance(a,(tuple,list)):
        assert len(a)==len(b)
        for x,y in zip(a,b,strict=True):matching(x,y)
    else:assert a==b,(a,b)

def row_path(text,law,counts,totals):
    a=b=law.start;output=[]
    for char in text:
        c=law.index[char]
        output.append((20*law.row(a,b)[c]+counts[a,b,c])/(20+totals[a,b]))
        counts[a,b,c]+=1;totals[a,b]+=1
        a,b=b,c
    return np.array(output)

def verify(directory,owned):
    start=time.monotonic()
    def load(name):return run.base.load(directory+"/"+name)
    def gz(name):return run.base.readgz(directory+"/"+name)
    receipts=[]
    for phase in ("producer","auditor"):
        r=load(phase+"_complete.json");journal=load(phase+"_source_journal.json")
        assert r["status"]==("COMPLETE" if phase=="producer" else "AUDIT_PASS")
        assert 0<r["seconds"]<300 and r["peak_working_set_bytes"]<768*1024**2
        assert r["sources_consumed"]==[journal["path"]]
        assert all(run.base.sha(p)==h for p,h in r["outputs"].items())
        if owned:assert journal["sha256"]==run.OWNED_SHA and journal["role"]=="OWNED_INVENTED_DERIVED"
        else:assert run.SOURCE=={journal["path"]:journal["sha256"]} and journal["role"]=="DERIVED_E2208_ALL_TRAIN_FRAMES"
        receipts.append(r)
    assert receipts[0]["freeze_commit"]==receipts[1]["freeze_commit"]
    result=gz("producer.json.gz");matching(result,gz("auditor_candidate.json.gz"))
    tables=gz("producer_model_tables.json.gz");matching(tables,gz("auditor_model_tables.json.gz"))
    assert tuple(result["word_columns"])==run.COLUMNS and result["all_segmentations_allowed"]
    assert result["original_forecast_numbers_preserved"] and result["protected_access"] is False
    if owned:
        layout=load("invented_layout.json");split,folds=layout["split"],layout["folds"]
    else:split,folds=run.reference.markers.aligned.edit.coverage.setup.layout_metadata()
    run.reference.projected(result,split,folds,owned)
    palettes=run.parameters()
    matching(result["palettes"],palettes)
    assert result["palette_sha256"]==run.PALETTE_SHA
    gate=run.base.load(run.reference.GATE)
    nrecords=nwords=ntables=0;summaries={}
    for vi,view in enumerate(run.VIEWS):
        data=result["views"][view];frames=data["frames"];laws={}
        for fold in range(5):
            fitting=[r for r in frames if r["fold"] not in (fold,(fold+1)%5)]
            texts=[r["text"] for r in fitting]
            law=Law(texts,run.reference.previous.ALPHABET)
            matching(law.export(),tables[view][str(fold)]["spelling"])
            stock={w for t in texts for w in t.split(" ")}
            assert sorted(stock)==tables[view][str(fold)]["stock"]
            info=data["fits"][str(fold)]
            assert info["input_sha256"]==run.digest(texts) and info["stock_sha256"]==run.digest(sorted(stock))
            assert info["train"]==sorted({r["group"] for r in fitting})
            assert info["held"]==sorted({r["group"] for r in frames if r["fold"]==fold})
            assert info["parameters"]==gate["results"]["views"][view]["parameters"][str(fold)]["SPAN"]
            laws[fold]=law,stock,info["parameters"];ntables+=1
        groups=defaultdict(list)
        for row in frames:groups[row["group"]].append(row)
        for g,members in sorted(groups.items()):
            law,stock,params=laws[members[0]["fold"]]
            saved=data["ledger"][g]
            assert saved["maximum_archived_increment_error"]<1e-9
            lookup={tuple(row[:3]):row for row in saved["word_rows"]}
            assert len(lookup)==len(saved["word_rows"])==saved["words"]
            pages=defaultdict(list)
            for row in members:pages[row["page"]].append(row)
            primary=[];categories=defaultdict(list)
            for p,rows in sorted(pages.items()):
                support=typed_edits.audited_support([w for row in rows for w in row["text"].split(" ")])
                counts=Counter();totals=Counter();pool=[]
                for row in rows:
                    text=row["text"];words=text.split(" ")
                    q=row_path(text,law,counts,totals);raw=np.log2(q)
                    local=scalar_model.filter_counts(text,q,pool,params["onset"],params["persistence"])
                    offset=0
                    for wi,word in enumerate(words):
                        final=wi+1==len(words);stop=offset+len(word)+(not final)
                        ident=p,row["locus"],row["source_word_indices"][wi]
                        archived=lookup.pop(ident)
                        a,b=fsum(raw[offset+1:stop]),fsum(local[offset+1:stop])
                        donor=support[word];unfamiliar=word not in stock
                        matching([*ident,word,unfamiliar,final,donor,a,b],archived)
                        gain=b-a
                        category=("FINAL" if final else "COVERED" if donor is not None else "UNCOVERED")+("_UNFAMILIAR" if unfamiliar else "_FAMILIAR")
                        categories[category].append(gain)
                        if not final and unfamiliar and donor is None:primary.append(gain)
                        offset=stop;nwords+=1
                    assert offset==len(text)
                    pool=(pool+[(c,j+1<len(text)) for j,c in enumerate(text)])[-512:]
                    nrecords+=1
            assert not lookup
            matching(dict(n=len(primary),gain=fsum(primary)),saved["primary"])
            matching({k:dict(n=len(v),gain=fsum(v)) for k,v in sorted(categories.items())},saved["categories"])
            expanded={p:run.previous.target_support([w for row in rows for w in row["text"].split(" ")]+sorted(stock),
                [w for row in rows for w in row["text"].split(" ")],True) for p,rows in sorted(pages.items())}
            donors=[expanded[row[0]][row[3]] for row in saved["word_rows"]]
            assert donors==saved["extended_donors"]
            gains=[];transitions=Counter()
            for row,donor in zip(saved["word_rows"],donors,strict=True):
                assert row[6] is None or donor is not None
                if row[4] and not row[5]:
                    transitions["PREVIOUSLY_COVERED" if row[6] is not None else
                        "NEWLY_COVERED" if donor is not None else "STILL_UNCOVERED"]+=1
                    if donor is None:gains.append(row[8]-row[7])
            matching(dict(n=len(gains),gain=fsum(gains)),saved["extended_primary"])
            assert dict(sorted(transitions.items()))==saved["support_transitions"]
            unit_support={p:run.units_model.direct_donors([w for row in rows for w in row["text"].split(" ")]+sorted(stock),
                [w for row in rows for w in row["text"].split(" ")],palettes[view],True) for p,rows in sorted(pages.items())}
            unit_donors=[unit_support[row[0]][row[3]] for row in saved["word_rows"]]
            assert unit_donors==saved["unit_donors"]
            unit_gains=[];unit_changes=Counter()
            for row,typed,donor in zip(saved["word_rows"],saved["extended_donors"],unit_donors,strict=True):
                assert typed is None or donor is not None
                if row[4] and not row[5]:
                    unit_changes["PREVIOUSLY_TYPED_COVERED" if typed is not None else
                        "NEW_UNIT_COVERED" if donor is not None else "STILL_UNSUPPORTED"]+=1
                    if donor is None:unit_gains.append(row[8]-row[7])
            matching(dict(n=len(unit_gains),gain=fsum(unit_gains)),saved["unit_primary"])
            assert dict(sorted(unit_changes.items()))==saved["unit_transitions"]
        matching(run.previous.assess(data["ledger"],vi,True),data["typed_reference"])
        matching(run.assess(data["ledger"],vi,True),data["assessment"])
        summaries[view]=dict(assessment=data["assessment"],
            categories={k:sum(r["categories"].get(k,{}).get("n",0) for r in data["ledger"].values())
                for k in sorted({k for r in data["ledger"].values() for k in r["categories"]})})
    assert result["outcome"]==run.verdict(result["views"])
    encoded=len(run.encode(result));encoded_tables=len(run.encode(tables))
    package=sum(p.stat().st_size for p in (ROOT/directory).rglob("*") if p.is_file())
    assert encoded<8*1024**2 and encoded_tables<4*1024**2 and package<128*1024**2
    record=dict(status="PASS",outcome=result["outcome"],views=summaries,receipts=receipts,
        independent_records=nrecords,independent_words=nwords,independent_tables=ntables,
        main_uncompressed_bytes=encoded,tables_uncompressed_bytes=encoded_tables,package_bytes=package,
        source_payload_reads=0,protected_payload_reads=0,seconds=time.monotonic()-start)
    run.base.write(directory+"/independent_verification.json",record)
    print(json.dumps({k:v for k,v in record.items() if k not in ("views","receipts")}))

if __name__=="__main__":
    directory=sys.argv[1] if len(sys.argv)>1 else run.OUT
    verify(directory,"/owned/" in directory)
