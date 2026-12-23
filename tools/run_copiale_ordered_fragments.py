"""Authenticate only 1–60 TRAIN body-line byte intervals before analyzing literal order."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.run_copiale_count_key import TRAIN,LEDGER,HASHES,install_guard,encode,write
from src.statistics.copiale_count_key import authenticated_prefix,VIEW
from src.statistics.copiale_ordered_fragments import fragments,score,disputed

SPEC="experiments/E2347_COPIALE_ORDERED_FRAGMENTS.md"
RAW="data/raw/authentic_ciphers/LR080_delivery_v2/cipher_transcription/hop_0.body"
RAW_ID="10a1d03ae1c85bf06ef1aa7c7ace604bb45e0011263b80b9a4b2333ec0c9f537"
FITS={(0,"LINE"):("results/E2333/producer_fit_0_LINE.json","06f01c6623d93e8c27180ab38edb088b6131d7a5c781b17cc16bf7229a5eaa62"),
      (1,"LINE"):("results/E2333/producer_fit_1_LINE.json","f137ce861f6cec23209fea0af5467f8dead0f27079edeb1ab07ca3314f54a930"),
      (0,"PAGE"):("results/E2342/producer_fit_0_TOTAL.json","8f92d71b0f9989548aaba6f929097f1b94af347f98d40a4a92d9ff5b84d02126"),
      (1,"PAGE"):("results/E2342/producer_fit_1_TOTAL.json","bbb6f91ea4002d04ccfc9fca35e406cbe103a684bd04bae94dc66f637d4de6ab")}


def run(phase,freeze):
    assert phase in ("producer","auditor")
    audit=phase=="auditor"
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    for name in (SPEC,"tools/run_copiale_ordered_fragments.py","src/statistics/copiale_ordered_fragments.py",
                 "tools/run_copiale_count_key.py","src/statistics/copiale_count_key.py","tools/profile_cell_runner.py"):
        assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
    out=ROOT/"results/E2347"
    out.mkdir(parents=True,exist_ok=True)
    permitted=set()
    install_guard(SPEC,out,permitted,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    seal=hashlib.sha256()
    def save(name,obj):
        raw=encode(obj)
        write(out/(phase+"_"+name+".json"),obj)
        if audit:
            assert (out/("producer_"+name+".json")).read_bytes()==raw
        seal.update(raw)
    with (out/(phase+"_admissions.jsonl")).open("xb") as journal:
        def opening(name,h,role):
            journal.write(encode([name,h,role])+b"\n")
            journal.flush()
            f=ROOT/name
            permitted.add(f)
            try:
                return f.open("rb",buffering=0)
            finally:
                permitted.remove(f)
        def complete(name,h,gz=False):
            with opening(name,h,"whole authorized TRAIN artifact") as f:
                raw=f.read()
            assert hashlib.sha256(raw).hexdigest()==h
            return gzip.decompress(raw) if gz else raw
        mappings={k:json.loads(complete(*v))["mapping"] for k,v in FITS.items()}
        meta=[json.loads(s) for s in complete(TRAIN,HASHES[TRAIN],True).splitlines()]
        assert len(meta)==1238 and {r["page_id"] for r in meta}==set(range(1,74))
        chosen=[r for r in meta if r["page_id"]<=60]
        del meta
        assert [r["row_index"] for r in chosen]==list(range(1017))
        prefix={}
        rows=[]
        intervals=[]
        prev=0
        digests=[r["target_row_blob_sha256"] for r in chosen]
        with opening(LEDGER,HASHES[LEDGER],"authenticated bounded prefix") as xs, opening(RAW,RAW_ID,"exact TRAIN intervals only") as raw:
            for rec,blob in zip(chosen,authenticated_prefix(xs,digests,prefix),strict=True):
                r=json.loads(blob)
                pair=rec["parent_pair"]
                assert r["parent_pair"]==pair and rec["row_index"]==r["row_index"] and rec["view"]==VIEW
                assert pair["pair_role"]=="BODY_FORMAT_CORRESPONDENCE_CANDIDATE" and int(pair["page_id"])==rec["page_id"]
                a,b=pair["cipher_raw_byte_interval"]
                assert prev<=a<b and b-a<65536
                prev=b
                raw.seek(a)
                line=raw.read(b-a)
                assert len(line)==b-a and len(line.splitlines())==1 and not line.lstrip().startswith(b"#")
                codes=line.decode("utf8").split()
                assert list(range(len(codes)))==pair["cipher_field_indices"] and Counter(codes)==dict(r["cipher_code_counts"])
                intervals.append([a,b,hashlib.sha256(line).hexdigest()])
                rows.append((rec["page_id"],codes))
        save("source",dict(prefix=prefix,intervals=intervals,raw_historical_identity=RAW_ID,whole_raw_read=False))
        forecasts={tag:[fragments(c,mappings[1-p%2,tag]) for p,c in rows] for tag in ("PAGE","LINE")}
        save("frozen_fragments",forecasts)
        answers=[rec["projected_training_text"] for rec in chosen]
        results={tag:score(rows,pred,answers,audit) for tag,pred in forecasts.items()}
        for tag,value in results.items():
            save(tag,value)
        comparisons=disputed(rows,mappings,answers)
        save("disputed",comparisons)
        print({k:v["held"] for k,v in results.items()})
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=seal.hexdigest(),rows=len(rows)))


if __name__=="__main__":
    run(*sys.argv[1:])
