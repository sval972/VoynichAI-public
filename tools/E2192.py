"""Select and assess one bounded f105r physical gap panel."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import gzip
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1146_io as files

OUT="results/E2192"
REG="data/metadata/E2192_registration.json"
PROTOCOL="experiments/E2192_F105R_PHYSICAL_SPACING_PROTOCOL.md"
CODE="tools/E2192.py"
CORPUS="results/E008/v1/converted_loci.jsonl.gz"
DIGEST="b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8"
SOURCE={CORPUS:DIGEST}
URL="https://collections.library.yale.edu/iiif/2/1006258/full/full/0/default.jpg"
IMAGE="data/images/E2192_f105r_1006258_original.jpg"
SOURCE_PAGE,SOURCE_GROUP="f105r","f105"
DIMENSIONS=(2662,3771)
POLICIES=("strict-v1","uncertain-split-v1","uncertain-join-v1")
base=files


def save(path,value):
    files.save(path,value)


def offsets(words,audit):
    assert len(words)>=1 and all(isinstance(w,str) and w for w in words)
    if audit:
        n=len("".join(words))
        return frozenset(i for i in range(1,n) if i in {len("".join(words[:j])) for j in range(1,len(words))})
    cuts=[]
    total=0
    for word in words[:-1]:
        total+=len(word)
        cuts.append(total)
    return frozenset(cuts)


def project(raw,audit,owned=False):
    rows={p:{} for p in POLICIES}
    scanned=0
    for text in raw.splitlines():
        if not text.strip():
            continue
        scanned+=1
        if not re.search(br'"locus_id"\s*:\s*"f105r\.',text):
            continue
        r=json.loads(text)
        if r["source"]!="ZL":
            continue
        assert r["folio_group"]=="f105" and r["split"]=="train"
        assert r["alphabet"]=="Eva-" and r["source_sha256"]=="bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
        src,policy=r["view"].split("|")
        assert src=="ZL" and policy in POLICIES
        key=r["locus_id"]
        assert key not in rows[policy] and key.rsplit(".",1)[0]=="f105r"
        assert type(r["source_line_start"]) is int and 0<r["source_line_start"]<=r["source_line_end"]
        rows[policy][key]=r
    split,join=rows["uncertain-split-v1"],rows["uncertain-join-v1"]
    shared=sorted(split.keys()&join.keys(),key=lambda l:(split[l]["source_line_start"],l))
    panel_lines={}
    proposed=[]
    for locus in shared:
        a,b=split[locus],join[locus]
        identity=("locus_id","folio_group","fold","source_line_start","source_line_end","source_sha256")
        assert all(a[k]==b[k] for k in identity)
        wa,wb=a["tokens"],b["tokens"]
        merged="".join(wa)
        assert merged=="".join(wb)
        ca,cb=offsets(wa,audit),offsets(wb,audit)
        assert cb<=ca
        optional=sorted(ca-cb)
        if optional:
            panel_lines[locus]=dict(source_index=a["source_line_start"],tape=merged,
                split_words=wa,join_words=wb,consensus=sorted(cb),
                within=[i for i in range(1,len(merged)) if i not in ca])
            proposed.extend((a["source_line_start"],i,locus) for i in optional)
    proposed.sort()
    targets=[]
    used={"space":set(),"within":set()}
    for number,(_,i,locus) in enumerate(proposed[:8],1):
        row=panel_lines[locus]
        controls={}
        for kind,available in (("space",row["consensus"]),("within",row["within"])):
            candidates=[x for x in available if (locus,x) not in used[kind]]
            point=min(candidates,key=lambda x:(abs(x-i),x)) if candidates else None
            controls[kind]=point
            if point is not None:
                used[kind].add((locus,point))
        targets.append(dict(id=f"T{number}",locus=locus,offset=i,space_control=controls["space"],
                            within_control=controls["within"]))
    selected={r["locus"] for r in targets}
    lines={l:panel_lines[l] for l in shared if l in selected}
    support=sum(r["space_control"] is not None and r["within_control"] is not None for r in targets)
    counts=dict(scanned_rows=scanned,source_page_rows={p:len(r) for p,r in rows.items()},
                matched_policy_lines=len(shared),split_only=sorted(split.keys()-join.keys()),
                join_only=sorted(join.keys()-split.keys()),optional_seams=len(proposed),
                selected=len(targets),complete_controls=support)
    return dict(outcome="PANEL_READY" if len(targets)==8 and support>=6 else "UNASSESSABLE_SELECTION",
                page="f105r",group="f105",role="DERIVED_E008_TRAIN_F105R_ZL_ONLY",
                prior_text_priming=True,independent_physical_observer=False,
                counts=counts,targets=targets,lines=lines)


def text_once(audit,freeze,owned_path=None):
    phase="auditor" if audit else "producer"
    directory=OUT if owned_path is None else owned_path
    started=directory+f"/{phase}_started.json"
    assert not (ROOT/started).exists()
    save(started,dict(freeze=freeze,owned=owned_path is not None))
    source=CORPUS if owned_path is None else directory+"/invented.jsonl.gz"
    expected=DIGEST if owned_path is None else files.sha(source)
    save(directory+f"/{phase}_source_journal.json",dict(path=source,sha256=expected,role="DERIVED_E008_TRAIN_F105R_ZL_ONLY" if owned_path is None else "OWNED_INVENTED"))
    begin=time.monotonic()
    try:
        packed=(ROOT/source).read_bytes()
        assert sha256(packed).hexdigest()==expected
        raw=gzip.decompress(packed)
        assert len(raw)<=128*1024**2
        result=project(raw,audit,owned_path is not None)
        if audit:
            prior=files.load(directory+"/producer_result.json")
            assert prior==result
        else:
            save(directory+"/producer_result.json",result)
        path=directory+f"/{phase}_panel.json"
        save(path,result)
        assert time.monotonic()-begin<30 and (ROOT/path).stat().st_size<1024**2
        receipt=dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                     source=source,sha256=expected,freeze=freeze,seconds=time.monotonic()-begin,
                     output={path:files.sha(path)},source_passes_consumed=1)
        save(directory+f"/{phase}_complete.json",receipt)
        return receipt
    except BaseException as error:
        save(directory+f"/{phase}_original_failure.json",dict(error_type=type(error).__name__,
             error=str(error),source_pass_consumed=1,unused_phase_retired=True))
        raise


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        raise urllib.error.HTTPError(req.full_url,code,"Unfollowed redirect",headers,fp)


def attempt_allowed(number,previous,received):
    assert number in (1,2) and not received
    if number==1:
        assert previous is None
    else:
        assert previous["success"] is False and previous["bytes_read"]==0 and previous["retry_eligible"] is True


def capture(attempt,freeze):
    a=files.load(OUT+"/auditor_complete.json")
    assert a["status"]=="AUDIT_PASS" and a["outcome"]=="PANEL_READY" and a["freeze"]==freeze
    assert files.load(OUT+"/producer_panel.json")==files.load(OUT+"/auditor_panel.json")
    previous=files.load(OUT+"/requests/attempt1_result.json") if attempt==2 else None
    attempt_allowed(attempt,previous,(ROOT/OUT/"source_received.json").exists())
    p=OUT+f"/requests/attempt{attempt}"
    save(p+"_started.json",dict(url=URL,freeze=freeze,attempt=attempt))
    data=bytearray()
    headers={}
    start=time.monotonic()
    error=None
    success=retry=False
    try:
        req=urllib.request.Request(URL,headers={"User-Agent":"VoynichAI bounded local research"})
        with urllib.request.build_opener(NoRedirect).open(req,timeout=30) as r:
            assert r.geturl()==URL
            headers=dict(r.headers.items())
            declared=r.headers.get("Content-Length")
            declared=int(declared) if declared else None
            assert declared is None or declared<=8*1024**2
            while True:
                assert time.monotonic()-start<30
                left=8*1024**2-len(data)
                assert left>0
                block=r.read(min(left,65536))
                if not block:
                    break
                data.extend(block)
            assert declared is None or declared==len(data)
        assert data[:2]==b"\xff\xd8" and time.monotonic()-start<30
        target=ROOT/IMAGE
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as stream:
            stream.write(data)
        save(OUT+"/source_received.json",dict(url=URL,page=SOURCE_PAGE,group=SOURCE_GROUP,path=IMAGE,
             sha256=sha256(data).hexdigest(),bytes=len(data),headers=headers,attempt=attempt,
             freeze=freeze,pixels_viewed=False,expected_dimensions=DIMENSIONS))
        success=True
    except BaseException as exc:
        error=dict(type=type(exc).__name__,message=str(exc))
        retry=not data and isinstance(exc,(urllib.error.URLError,TimeoutError,ConnectionError)) and not isinstance(exc,urllib.error.HTTPError)
        if data:
            with (ROOT/(p+"_original_partial.bin")).open("xb") as stream:
                stream.write(data)
    outcome=dict(success=success,retry_eligible=bool(retry),bytes_read=len(data),
                 sha256=sha256(data).hexdigest(),seconds=time.monotonic()-start,headers=headers,error=error)
    save(p+"_result.json",outcome)
    assert success,outcome
    return outcome


def blank_interval(observation):
    assert observation["status"]=="MEASURED"
    left,right=observation["left_right_edge"],observation["right_left_edge"]
    assert len(left)==len(right)==2 and all(type(x) is int and 0<=x<DIMENSIONS[0] for x in (*left,*right))
    assert left[0]<=left[1] and right[0]<=right[1]
    return max(0,right[0]-left[1]-1),max(0,right[1]-left[0]-1)


def compare_gaps(target,space,within):
    overlap=lambda a,b:max(a[0],b[0])<=min(a[1],b[1])
    if target[0]>within[1] and overlap(target,space):
        return "SPACE_LIKE"
    if target[1]<space[0] and overlap(target,within):
        return "WITHIN_WORD_LIKE"
    return "OVERLAP_OR_OPEN"


def physical(mode,args):
    from PIL import Image

    source=files.load(OUT+"/source_received.json")
    ready=files.load(OUT+"/received_history_review.json")
    assert ready["physical_access_ready"] is True and ready["sha256"]==source["sha256"]
    assert files.sha(IMAGE)==source["sha256"]
    with Image.open(ROOT/IMAGE) as im:
        assert im.format=="JPEG" and im.size==DIMENSIONS
        im=im.convert("RGB")
        if mode=="navigation":
            path=OUT+"/physical/navigation.png"
            assert not (ROOT/path).exists()
            (ROOT/path).parent.mkdir(parents=True,exist_ok=True)
            size=(1800,round(im.height*1800/im.width))
            im.resize(size,Image.Resampling.LANCZOS).save(ROOT/path)
            save(OUT+"/physical/navigation_receipt.json",dict(path=path,size=size,
                source_sha256=source["sha256"],sha256=files.sha(path),view_budget_consumed=1))
        else:
            locus=args[0]
            assert locus in files.load(OUT+"/producer_panel.json")["lines"]
            previous=list((ROOT/OUT/"physical").glob("strip_*_receipt.json"))
            assert len(previous)<8
            number=len(previous)+1
            box=list(map(int,args[1:]))
            assert len(box)==4 and box[0]==0 and box[2]==DIMENSIONS[0]
            assert 0<=box[1]<box[3]<=DIMENSIONS[1] and box[3]-box[1]<=240
            assert not any(files.load(p.relative_to(ROOT).as_posix())["locus"]==locus for p in previous)
            path=OUT+f"/physical/strip_{number:02d}.png"
            im.crop(tuple(box)).save(ROOT/path)
            save(OUT+f"/physical/strip_{number:02d}_receipt.json",dict(locus=locus,box=box,path=path,
                 source_sha256=source["sha256"],sha256=files.sha(path),view_budget_consumed=1))
    return path


def measure(directory=OUT):
    source=files.load(directory+"/source_received.json")
    panel=files.load(directory+"/producer_panel.json")
    path=directory+"/physical/observations.json"
    observation=files.load(path)
    assert observation["source_sha256"]==source["sha256"]
    save(directory+"/physical/measure_started.json",dict(observations_sha256=files.sha(path),source_sha256=source["sha256"]))
    cases=[]
    statuses={"MEASURED","UNLOCATED","AMBIGUOUS_OFFSET","CONNECTED_OR_OBSCURED"}
    for target in panel["targets"]:
        record=observation["targets"][target["id"]]
        assert set(record)=={"target","space_control","within_control","notes"}
        values=[]
        strips=set()
        for kind in ("target","space_control","within_control"):
            r=record[kind]
            assert r["status"] in statuses
            if r["status"]=="MEASURED":
                number=r["strip_number"]
                assert type(number) is int and 1<=number<=8
                receipt=files.load(directory+f"/physical/strip_{number:02d}_receipt.json")
                assert receipt["locus"]==target["locus"] and receipt["source_sha256"]==source["sha256"]
                assert files.sha(receipt["path"])==receipt["sha256"]
                lo,hi=r["row_band"]
                assert type(lo) is int and type(hi) is int and receipt["box"][1]<=lo<hi<=receipt["box"][3]
                strips.add(number)
                values.append(blank_interval(r))
            else:
                values.append(None)
        assert len(strips)<=1
        outcome=compare_gaps(*values) if all(x is not None for x in values) else "UNASSESSABLE_ITEM"
        cases.append(dict(id=target["id"],locus=target["locus"],offset=target["offset"],
                          intervals=values,outcome=outcome,notes=record["notes"]))
    counts=Counter(x["outcome"] for x in cases)
    usable=len(cases)-counts["UNASSESSABLE_ITEM"]
    summary=dict(status="DESCRIPTIVE_PANEL" if usable>=6 else "UNASSESSABLE_PHYSICAL_PANEL",
        source_sha256=source["sha256"],cases=cases,counts=dict(counts),usable=usable,
        observer="One primed assistant observer",independent_physical_truth=False)
    save(directory+"/physical/measurement_result.json",summary)
    return summary


def qualification():
    from PIL import Image

    r=[]
    for j in range(1,5):
        split=["aa","bb","cc","dd","ee","ff"]
        join=["aabb","ccdd","ee","ff"]
        for policy,words in (("strict-v1",join),("uncertain-split-v1",split),("uncertain-join-v1",join)):
            r.append(dict(source="ZL",view="ZL|"+policy,tokens=words,locus_id=f"f105r.{j}",
                folio_group="f105",split="train",fold=0,source_line_start=j,source_line_end=j,
                alphabet="Eva-",source_sha256="bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"))
    raw=b"\n".join(json.dumps(x,sort_keys=True).encode() for x in r)+b"\n"
    a,b=project(raw,False,True),project(raw,True,True)
    assert a==b and a["outcome"]=="PANEL_READY" and len(a["targets"])==8
    assert [z["locus"] for z in a["targets"]]==[f"f105r.{i}" for i in (1,1,2,2,3,3,4,4)]
    reversed_rows=b"\n".join(json.dumps(x).encode() for x in r[::-1])+b"\n"
    assert project(reversed_rows,True,True)==a
    broken=[x | dict(tokens=["".join(x["tokens"])]) if x["view"].endswith("uncertain-join-v1") else x for x in r]
    missing=project(b"\n".join(json.dumps(x).encode() for x in broken),False,True)
    assert missing["outcome"]=="UNASSESSABLE_SELECTION" and missing["counts"]["selected"]==8
    bad=[x | dict(source_line_end=999) if x["view"].endswith("uncertain-join-v1") else x for x in r]
    try:
        project(b"\n".join(json.dumps(x).encode() for x in bad),False,True)
    except AssertionError:
        pass
    else:
        raise AssertionError("mismatched identity")
    for kind in ("space_control","within_control"):
        identities=[(z["locus"],z[kind]) for z in a["targets"]]
        assert len(identities)==len(set(identities))
    assert compare_gaps((20,25),(22,27),(2,5))=="SPACE_LIKE"
    assert compare_gaps((2,5),(20,25),(3,7))=="WITHIN_WORD_LIKE"
    assert compare_gaps((3,25),(20,25),(3,7))=="OVERLAP_OR_OPEN"
    for lo in range(8):
        for hi in range(lo,8):
            for rlo in range(hi,10):
                for rhi in range(rlo,10):
                    o=dict(status="MEASURED",left_right_edge=(lo,hi),right_left_edge=(rlo,rhi))
                    expected=[max(0,b-a-1) for a in range(lo,hi+1) for b in range(rlo,rhi+1)]
                    assert blank_interval(o)==(min(expected),max(expected))
    attempt_allowed(1,None,False)
    attempt_allowed(2,dict(success=False,bytes_read=0,retry_eligible=True),False)
    for bad in (dict(success=True,bytes_read=0,retry_eligible=True),
                dict(success=False,bytes_read=2,retry_eligible=True),
                dict(success=False,bytes_read=0,retry_eligible=False)):
        try:
            attempt_allowed(2,bad,False)
        except AssertionError:
            pass
        else:
            raise AssertionError("unsafe retry")
    image=Image.new("RGB",DIMENSIONS,(255,255,255))
    assert image.crop((0,100,DIMENSIONS[0],220)).size==(2662,120)
    return raw


def owned():
    directory=OUT+"/owned/"+str(time.time_ns())
    save(directory+"/started.json",dict(source_payload_reads=0,image_payload_reads=0))
    try:
        raw=qualification()
        dest=ROOT/directory/"invented.jsonl.gz"
        with gzip.open(dest,"xb") as f:
            f.write(raw)
        producer=text_once(False,"0"*40,directory)
        auditor=text_once(True,"0"*40,directory)
        assert auditor["status"]=="AUDIT_PASS"
        from PIL import Image
        physical_dir=ROOT/directory/"physical"
        physical_dir.mkdir()
        original=directory+"/invented_image.jpg"
        im=Image.new("RGB",DIMENSIONS,(255,255,255))
        im.save(ROOT/original)
        checksum=files.sha(original)
        save(directory+"/source_received.json",dict(path=original,sha256=checksum,role="OWNED_INVENTED"))
        panel=files.load(directory+"/producer_panel.json")
        observation=dict(source_sha256=checksum,targets={})
        numbers={}
        for number,locus in enumerate(panel["lines"],1):
            path=directory+f"/physical/strip_{number:02d}.png"
            im.crop((0,100,DIMENSIONS[0],220)).save(ROOT/path)
            save(directory+f"/physical/strip_{number:02d}_receipt.json",
                 dict(locus=locus,box=[0,100,DIMENSIONS[0],220],path=path,
                      source_sha256=checksum,sha256=files.sha(path)))
            numbers[locus]=number
        for i,target in enumerate(panel["targets"]):
            def item(interval):
                lo,hi=interval
                return dict(status="MEASURED",left_right_edge=[100,100],
                            right_left_edge=[101+lo,101+hi],
                            strip_number=numbers[target["locus"]],row_band=[110,180])
            observation["targets"][target["id"]]=dict(
                target=item((22,25) if i%2==0 else (3,5)),
                space_control=item((20,27)),within_control=item((2,7)),notes="OWNED INVENTED")
        save(directory+"/physical/observations.json",observation)
        result=measure(directory)
        assert result["status"]=="DESCRIPTIVE_PANEL" and result["usable"]==8
        assert result["counts"]==dict(SPACE_LIKE=4,WITHIN_WORD_LIKE=4)
    except BaseException as error:
        save(directory+"/original_owned_failure.json",dict(type=type(error).__name__,error=str(error)))
        raise
    save(directory+"/qualification.json",dict(status="PASS",source_payload_reads=0,image_payload_reads=0,
        producer=producer,auditor=auditor,checks=["two independent mask/control enumerations",
            "opposite physical interval classes and exhaustive endpoint bounds",
            "exact-URL retry guard and original-pixel crop containment",
            "complete invented physical receipt, source-strip linkage and measurement finalizer"]))
    print(directory+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=files.load(REG)
    assert reg["source"]==SOURCE
    assert all(files.sha(p)==h for p,h in reg["bindings"].items())
    assert files.load(reg["qualification"])["status"]=="PASS"
    assert subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==files.sha(p)
    assert files.load("data/metadata/folio_split.json")["f105"]["split"]=="train"
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(source_started=False,image_started=False)))
    elif "--capture" in sys.argv:
        number=int(sys.argv[sys.argv.index("--capture")+1])
        print(json.dumps(capture(number,freeze)))
    elif "--navigation" in sys.argv:
        print(physical("navigation",[]))
    elif "--strip" in sys.argv:
        i=sys.argv.index("--strip")
        print(physical("strip",sys.argv[i+1:i+6]))
    elif "--measure" in sys.argv:
        print(json.dumps(measure()))
    else:
        print(json.dumps(text_once("--audit" in sys.argv,freeze)))


if __name__=="__main__":
    main()
