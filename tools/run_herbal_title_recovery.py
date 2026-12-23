"""Sealed anonymous predictions before access to bounded FIT heading bytes."""
import argparse
from collections import defaultdict
import gzip
import hashlib
import html
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import herbal_title_recovery as study
from src.corpus.readiness_structure import html_headings
from src.corpus.source_control_views import assign_groups,spans
from tools.run_triple_rank_substitutions import encode,write,install_guard

SPEC="experiments/E2352_HERBAL_TITLE_RECOVERY.md"
LAYOUT=("results/E087/v1/groups.json","ee1a48758a696b0cf6cfbe0186783ece4f3fb98b6eeafc3fbd51eddfc15f1a3f")
BODY=("results/E087/v1/EN/paragraph_spans.jsonl.gz","db537b0033dd2c04eabde24e96886e4ed6885740c2a561f04ceb0266785f727f")
SOURCE="data/raw/E085_sources/culpeper.html"
SOURCE_SHA="9a7fcd0de3c08fe50eb15c50a10ce44ae4923562e939ac913494685c93cb3ca1"


def one_heading(file,start,stop,audit):
    file.seek(start)
    # Unbuffered stream. Stop on the closing tag itself and read no body byte.
    buff=bytearray()
    for _ in range(min(4096,stop-start)):
        c=file.read(1)
        if not c:break
        buff.extend(c)
        if c==b">":
            if not re.match(rb"<h[123]\b",buff,re.I):
                raise ValueError("heading start missing")
            if re.search(rb"</h[123]\s*>$",buff,re.I):break
    raw=bytes(buff)
    match=re.fullmatch(rb"<(h[123])\b[^>]*>(.*?)</\1\s*>",raw,re.I|re.S)
    if not match:raise ValueError("bounded heading not complete")
    if audit:
        text=html.unescape(re.sub(r"<[^>]+>","",match[2].decode()))
        label=" ".join(text.split())
    else:
        row,=html_headings(raw.decode())
        assert row["char_start"]==0 and row["char_end"]==len(raw.decode())
        label=row["label"]
    words=[s["target"] for s in spans(label,"EN") if s["kind"]=="word" and s["eligible"]]
    return words,dict(start=start,end=start+len(raw),sha256=hashlib.sha256(raw).hexdigest(),words=words)


def run(phase,freeze):
    for f in (SPEC,"tools/run_herbal_title_recovery.py","src/statistics/herbal_title_recovery.py",
              "src/corpus/source_control_views.py","src/corpus/readiness_structure.py","tools/profile_cell_runner.py","tools/run_triple_rank_substitutions.py"):
        assert (ROOT/f).read_bytes()==subprocess.check_output(["git","show",freeze+":"+f])
    audit=phase=="auditor"
    out=ROOT/"results/E2352"
    out.mkdir(exist_ok=True)
    start=time.monotonic()
    allow=set()
    install_guard(SPEC,out,allow,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    def save(key,obj):
        data=encode(obj)
        with (out/(phase+"_"+key+".json.gz")).open("xb") as f:f.write(gzip.compress(data,mtime=0))
        if audit:assert gzip.decompress((out/("producer_"+key+".json.gz")).read_bytes())==data
        return hashlib.sha256(data).hexdigest()
    with (out/(phase+"_admissions.jsonl")).open("xb") as journal:
        def log(item):
            journal.write(encode(item)+b"\n")
            journal.flush()
        def read(pair):
            path,h=pair
            log([path,h])
            allow.add(ROOT/path)
            try:raw=(ROOT/path).read_bytes()
            finally:allow.remove(ROOT/path)
            assert hashlib.sha256(raw).hexdigest()==h
            return raw
        layout=[r for r in json.loads(read(LAYOUT)) if r["language"]=="EN"]
        ids=[f"entry:{i:03}" for i in range(6,332)]
        roles=assign_groups("EN",ids,ids[:2])
        assert [r["group"] for r in layout]==ids and all(r["usage"]==roles[r["group"]] for r in layout)
        assert all(a["byte_end"]==b["byte_start"] for a,b in zip(layout,layout[1:]))
        fits={r["group"]:r for r in layout if r["usage"]=="fit"}
        bodies=defaultdict(list)
        paragraphs=set()
        for line in gzip.decompress(read(BODY)).splitlines():
            r=json.loads(line)
            g=r["group"]
            assert r["language"]=="EN" and r["view"]=="EN_E086_ASCII26" and r["usage"]=="fit" and g in fits and r["paragraph_id"] not in paragraphs
            paragraphs.add(r["paragraph_id"])
            bodies[g].extend(s["target"] for s in r["spans"] if s["kind"]=="word" and s["eligible"])
        assert len(paragraphs)==807 and sum(map(len,bodies.values()))==75618 and set(bodies)==set(fits) and len(fits)==196
        queries=study.windows(bodies)
        ranks=study.rankings(queries,audit)
        prediction=save("blind_lock",{g:{v:study.best(ranks[g,v]) for v in ("OPEN","LATE")} for g in sorted(queries)})
        if not (ROOT/SOURCE).exists():raise FileNotFoundError("original absent")
        log([SOURCE,SOURCE_SHA,"inherited original SHA; FIT heading intervals only",prediction])
        allow.add(ROOT/SOURCE)
        try:file=(ROOT/SOURCE).open("rb",buffering=0)
        finally:allow.remove(ROOT/SOURCE)
        headings={}
        manifest={}
        with file:
            for g,r in fits.items():
                a,b=r["byte_start"],r["byte_end"]
                log([g,a,min(a+4096,b),"maximum permitted heading interval"])
                headings[g],manifest[g]=one_heading(file,a,b,audit)
                if time.monotonic()-start>300:raise TimeoutError("phase cap")
        save("heading_receipts",manifest)
    result,rows=study.evaluate(queries,ranks,headings)
    save("predictions",rows)
    write(out/(phase+"_summary.json"),result)
    if audit:assert encode(result)==(out/"producer_summary.json").read_bytes()
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,blind_lock=prediction,
           seconds=round(time.monotonic()-start,2),sha256=hashlib.sha256(encode(result)).hexdigest()))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=["producer","auditor"])
    p.add_argument("freeze")
    a=p.parse_args()
    run(a.phase,a.freeze)
