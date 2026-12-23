"""Invent two works and a held biblical-book analogue, keeping all source schemas separate."""
import gzip
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import run_genre_line_calibration as runner


def main(tag):
    base=ROOT/runner.PREP/tag
    base.mkdir(parents=True,exist_ok=False)
    hashes={}
    def save(name,content):
        p=base/(name+".gz")
        raw=gzip.compress(content,mtime=0)
        p.write_bytes(raw)
        hashes[p.relative_to(ROOT).as_posix()]=hashlib.sha256(raw).hexdigest()
    for name in ("MED","GEN","EXO"):
        rows=[]
        for i in range(1440):
            w="word"+str(i if tag=="same" or name=="MED" else i%2)
            if name=="MED":
                rows.append(dict(projection=dict(status="ACCEPTED",projected_word=w,raw_text=w,source_start_byte=20*i,
                                     source_end_byte=20*i+len(w)),accepted_sequence_index=i,source_span_index=i*2))
            else:
                if i%12==0:
                    rows.append(dict(candidate="Arabic",book=name,role="fit",verse_id=str(i),tokens=[]))
                rows[-1]["tokens"].append(dict(eligible=True,outputs=dict(AR_LETTERS=w)))
        save(name,b"".join(runner.encode(r)+b"\n" for r in rows))
    for view in runner.VIEWS:
        save(view,runner.encode([[5,0,0]]*20))
    runner.write(base/"hashes.json",hashes)


if __name__=="__main__":
    for tag in ("same","distinct"):
        main(tag)
