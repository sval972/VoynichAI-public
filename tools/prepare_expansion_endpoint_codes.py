"""Full E013 source-shape controls for literal, code-only and colliding expansions."""
from pathlib import Path
import gzip,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import run_expansion_endpoint_codes as study


def build(truth):
    base=Path(study.PREP)/truth;base.mkdir(parents=True,exist_ok=False)
    aligned=base/"aligned.gz";runs=base/"runs.gz"
    changed=used=0
    positive=(11347+1)//2
    planted=positive*(1 if truth=="literal" else 2)
    neutral_changes=21275-planted
    def line(obj):return json.dumps(obj,separators=(",",":")).encode()+b"\n"
    with aligned.open("xb") as af,runs.open("xb") as rf,gzip.GzipFile(fileobj=af,mode="wb",mtime=0) as a,gzip.GzipFile(fileobj=rf,mode="wb",mtime=0) as r:
        for i in range(11347):
            p="inventedpage"+str(i%123);ln="line"+str(i)
            width=5+int(i<59158-5*11347)
            is_pos=i%2==0
            words=["pax","paax"] if is_pos else ["qby","qbby"]
            h="paax" if truth=="literal" else "hidden" if truth=="surrogate" else "hidden"+str((i//2)%3)
            exp=[h,h] if is_pos else words[:]
            for _ in range(width-2):
                words.append("zzzzzzzz")
                exp.append("yyyyyyyy" if neutral_changes else words[-1])
                if neutral_changes:neutral_changes-=1
            ids=[]
            for w,e in zip(words,exp):
                idx=str(used);ids.append(idx);marked=w!=e
                a.write(line(dict(record_id=idx,byte_start=used*3,page_event_path=p,line_event_path=ln,status="accepted",
                    facs=w,dipl=e,**{"class":"marked_changed" if marked else "unchanged"},outside_chunks=["",""] if marked else [w],
                    spans=[dict(facs=dict(text=w),dipl=dict(text=e))] if marked else [])))
                used+=1;changed+=marked
            r.write(line(dict(run_id="run"+str(i),record_ids=ids,page_event_path=p,line_event_path=ln)))
        for k in range(4068):
            a.write(line(dict(record_id="excluded"+str(k),byte_start=(used+k)*3,page_event_path="inventedpage0",
                              line_event_path="excluded",status="excluded",reason="invented barrier")))
    assert used==59158 and changed==21275
    sources={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (aligned,runs)}
    study.save(base/"spec.json",dict(owned=True,out=(base/"output").as_posix(),sources=sources,bindings={},
               expected={"literal":"LITERAL_NINETY","surrogate":"RELABELING_RESTORES_NINETY","crowded":"EVEN_RELABELING_BELOW_NINETY"}[truth]))


if __name__=="__main__":
    for name in ("literal","surrogate","crowded"):build(name)
