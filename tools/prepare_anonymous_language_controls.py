"""Fully invented same-style and language-separated controls."""
from pathlib import Path
import gzip
import hashlib
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import run_anonymous_language_controls as runner


def make(tag):
    base=ROOT/runner.PREP/tag
    base.mkdir(parents=True,exist_ok=False)
    hashes={}
    for name in runner.SOURCES:
        distinct=tag=="distinct"
        def word(i):
            if distinct and (name=="ITTB" or name.startswith("Latin_")):
                return ("pax","lux")[i%2]
            if distinct and name=="GOTHIC":
                return "unum"
            return "invent"+"".join(chr(97+(i//p)%26) for p in (676,26,1))
        if name=="LAYOUT":
            data=gzip.compress(runner.encode({"IT_EVA":[[["g","p",str(i)],5] for i in range(20)]}),mtime=0)
        elif name in ("ITTB","GOTHIC"):
            rows=[]
            for n in range(120):
                rows.append("# sent_id = s"+str(n))
                for j in range(12):
                    w=word(n*12+j)
                    rows.append("\t".join((str(j+1),w,w,"X","_","_","0","dep","_","_")))
                rows.append("")
            data=("\n".join(rows)+"\n").encode()
        else:
            rows=[]
            for i in range(1440):
                w=word(i)
                if name=="MED":
                    rows.append(dict(accepted_sequence_index=i,source_span_index=i*2,
                             projection=dict(status="ACCEPTED",projected_word=w,raw_text=w,source_start_byte=i*20,source_end_byte=i*20+len(w))))
                else:
                    lang,b=name.split("_")
                    if i%12==0:
                        rows.append(dict(candidate=lang,book=b,role="fit",verse_id=str(i),tokens=[]))
                    rows[-1]["tokens"].append(dict(eligible=True,outputs={("LA_EXPANDED" if lang=="Latin" else "AR_LETTERS"):w}))
            data=gzip.compress(b"".join(runner.encode(r)+b"\n" for r in rows),mtime=0)
        p=base/(name+".bin")
        p.write_bytes(data)
        hashes[p.relative_to(ROOT).as_posix()]=hashlib.sha256(data).hexdigest()
    runner.write(base/"hashes.json",hashes)


if __name__=="__main__":
    for tag in ("same","distinct"):
        make(tag)
