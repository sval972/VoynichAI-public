"""Synthetic capacity harness only. No study inputs, live ledger, gate, or authorization."""
import sys
if not sys.flags.isolated or not sys.flags.dont_write_bytecode or sys.flags.optimize:
    raise SystemExit("require -I -B and assertions")
import os
import time
START=time.process_time()
import json
import threading
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from seneca_invented_contract_check import REPO, setup, sha, PACKET

TEST="artificial-seneca-pressure-v1"
AREA=REPO/"tmp"/TEST
STAGES=("prepare","fit","admit","forecast","audit")
VIEWS=("IT","ZL")


def bound():
    # Unit vertices meet all edges to the rest, residual edges need two half vertices.
    values={p: max(sum(i<p or j<p or p<=i<p+q and p<=j<p+q
                       for i,j in combinations(range(26),2))
                   for q in range(10-2*p)) for p in range(5)}
    assert values=={p:25*p-p*(p-1)//2+(9-2*p)*(8-2*p)//2 for p in range(5)}
    assert max(values.values())==94
    return list(values.values())


def template():
    geometry=fixture.synthetic_layout()
    geometry["admission"][0][3]+=2
    geometry["admission"][1][3]-=2
    refs=fixture.artificial_reference()
    # 25 exchangeable non-leading images create tied optima with large neighborhoods.
    refs["F"]=[["a"*480,"a"*144,"a"*144] for i in range(15)]
    return geometry,refs


def example(i):
    assert 0<=i<12
    pattern="abcdefghijklmnopqrstuvwxyzaaabbccdde"
    first=(pattern*22)[i:i+624]
    if i==0:
        raw=["a"]*144
        indices=[j for j in range(144) if j not in {0,1,25,26,53,54,98,99,120,121}]
        assert len(indices)==134
        for k,ch in zip(indices,"abcd"*29+"efghijklmnopqrstuv",strict=True):
            raw[k]=ch
        raw[97],raw[indices[0]]=raw[indices[0]],raw[97]
        raw[143],raw[indices[4]]=raw[indices[4]],raw[143]
        assert raw[97]==raw[143]
    else:
        raw="a"*18+"b"*13+("abcdefghijklmnopqrstuvwxyz"*5)[i:i+113]
        if i in (1,2):
            # Remove two or three identities only from the fitting block.
            drop="yz" if i==1 else "xyz"
            first=first[:480].translate(str.maketrans(drop,"a"*len(drop)))+first[480:]
    text=first+"".join(raw)
    assert len(text)==768
    return text


def case_info(prefix,raw,locked,admitted,forecast):
    result={}
    paired={v:reader.lines(raw,v) for v in VIEWS}
    rivals=reader.controller(paired)
    assert len(rivals)<=94
    for v in VIEWS:
        data=[h for row in paired[v] for h in row]
        unseen=len(set(data)-set(prefix))
        call=admitted[v]["call"]
        assert len(forecast["rows"][v])==(len(rivals) if call else 0)
        result[v]=dict(unseen=unseen,admit=bool(call),call=call,
                       bank={m:len(b["keys"]) for m,b in locked[v]["banks"].items()},
                       completion_max=max([0,*forecast["baselines"][v].get("counts",{}).values(),
                                           *(r[3] for r in forecast["rows"][v])]))
    assert forecast["pairs"]==rivals
    return dict(views=result,pairs=len(rivals),joint=forecast["decision"]["admitted"])


def evaluate(records):
    paired=[x for x in records if x["joint"]]
    sizes=[u for r in records for v in VIEWS for u in r["views"][v]["bank"].values()]
    return dict(offers=len(records),joint=len(paired),max_keys=max(sizes),at_1304=sizes.count(1304),
                at_least_1290=sum(x>=1290 for x in sizes),
                paired_max_lists=sum(x["pairs"]==94 for x in paired),
                paired_unseen={k:sum(all(x["views"][v]["unseen"]==k for v in VIEWS)
                                     for x in paired) for k in (2,3)})


def pilot(home):
    geometry,reference=template()
    layout=reader.geometry(geometry)
    refs=core.references(reference,layout["IT"][1])
    output=[]
    for i in range(3):
        # Test only the three coverage patterns. No 72-case bank or production stream.
        plain=example(i)
        data=[(ord(ch)-97+3*i)%26 for ch in plain]
        prefix,first,raw=data[:480],data[480:624],data[624:]
        times={}
        root=home/("pilot"+str(i))
        root.mkdir()
        def timed(name,task):
            start=time.process_time()
            result=task()
            times[name]=time.process_time()-start
            return result
        lock=timed("fit",lambda:pipeline.fit_case(prefix,layout,refs))
        code=pipeline.save(root/"bank",lock)
        admission=timed("admit",lambda:pipeline.admit_case(first,["F","L"],layout,lock,refs))
        digest=pipeline.save(root/"admission",admission)
        result=timed("forecast",lambda:pipeline.forecast_case(root,prefix,raw,layout,lock,admission,refs))
        seal=pipeline.save(root/"record",result)
        def replay():
            again=pipeline.fit_case(prefix,layout,refs)
            assert pipeline.pack(again)==pipeline.pack(pipeline.read(root/"bank",code))
            calls=pipeline.admit_case(first,["F","L"],layout,again,refs)
            assert calls==pipeline.read(root/"admission",digest)
            later=pipeline.forecast_case(root,prefix,raw,layout,again,calls,refs,True)
            assert pipeline.pack(later)==pipeline.pack(pipeline.read(root/"record",seal))
            audit.audit_decision(dict(blocks=[prefix,first,raw],menu=["F","L"]),later)
        timed("audit",replay)
        info=case_info(prefix,raw,lock,admission,result)
        info.update(cpu=times,bank_bytes=(root/"bank").stat().st_size,
                    forecast_bytes=sum(p.stat().st_size for p in root.iterdir() if p.name not in ("bank","admission")))
        output.append(info)
    return dict(cover_maxima=bound(),rows=output,summary=evaluate(output))


def start_watch(phase,previous):
    b=entry.Budget(phase,START,previous)
    t=threading.Thread(target=b.watch,daemon=True)
    t.start()
    return b,t


def finish_watch(b,t):
    stats=b.check()
    b.stop.set()
    t.join()
    return stats

def guarded(path):
    assert path.resolve().is_relative_to(AREA)
    assert not path.is_symlink() and not path.is_junction()
    return path


def headers(phase,signature):
    # New test-only paths and exclusive markers. Nothing from a production ledger.
    assert AREA.resolve()==AREA and not AREA.is_symlink() and not AREA.is_junction()
    i=STAGES.index(phase)
    if i==0:
        AREA.mkdir()
    chain=signature
    used=0
    previous=None
    for before in STAGES[:i]:
        with guarded(AREA/(before+".seal")).open("rb") as f:
            digest=f.read().decode("ascii")
        row=pipeline.read(guarded(AREA/(before+".json")),digest)
        assert row["parent"]==chain and row["stage"]==before
        assert entry.load(guarded(AREA/(before+".start")))==dict(stage=before,parent=chain)
        used+=row["cpu"]
        chain=digest
        previous=row
    assert all(not (AREA/(n+tail)).exists() for n in STAGES[i:] for tail in (".start",".json",".seal"))
    pipeline.save(AREA/(phase+".start"),dict(stage=phase,parent=chain))
    return previous,used,chain


class Timings:
    """Per-offer wall/process CPU and running process peak at the pipeline callbacks."""
    def __init__(self,b,phase):
        self.b=b
        self.phase=phase
        self.times=[]
        self.start=time.process_time()
        self.wall=time.monotonic()

    def begin_case(self):
        self.b.begin_case()
        self.start=time.process_time()
        self.wall=time.monotonic()

    def check(self):
        stats=self.b.check()
        self.times.append(dict(cpu=time.process_time()-self.start,wall=time.monotonic()-self.wall,
                               peak=stats["peak_working_set_bytes"]))
        assert self.times[-1]["cpu"]<=90 and len(self.times)<=72
        print(self.phase,len(self.times),self.times[-1]["cpu"],stats["peak_working_set_bytes"],flush=True)
        self.start=time.process_time()
        self.wall=time.monotonic()

    def end_case(self):
        self.b.end_case()
        self.check()


class ReturnCheck:
    """Additional exact serialization comparison on the audit's own returns, without replacing any function."""
    def __init__(self,folder,tags,ops):
        self.folder=folder
        self.tags=tags
        self.ops=ops
        self.count=0
        self.tool=sys.monitoring.PROFILER_ID

    def __enter__(self):
        m=sys.monitoring
        m.use_tool_id(self.tool,"test-return-check")
        m.register_callback(self.tool,m.events.PY_RETURN,self.compare)
        for fn,_ in self.ops:
            m.set_local_events(self.tool,fn.__code__,m.events.PY_RETURN)
        return self

    def compare(self,code,offset,value):
        i,j=divmod(self.count,len(self.ops))
        fn,suffix=self.ops[j]
        assert code is fn.__code__
        p=self.folder/(self.tags[i]+suffix+".json")
        assert p.read_bytes()==pipeline.pack(value)
        self.count+=1

    def __exit__(self,kind,value,tb):
        m=sys.monitoring
        for fn,_ in self.ops:
            m.set_local_events(self.tool,fn.__code__,0)
        m.register_callback(self.tool,m.events.PY_RETURN,None)
        m.free_tool_id(self.tool)
        if kind is None:
            assert self.count==len(self.ops)*len(self.tags)


def test_returns(folder):
    def demo(v):
        return dict(case=v)
    folder.mkdir()
    for i in range(3):
        pipeline.save(folder/(str(i)+"test.json"),dict(case=i))
    with ReturnCheck(folder,["0","1","2"],[(demo,"test")]):
        for i in range(3):
            demo(i)
    try:
        with ReturnCheck(folder,["0"],[(demo,"test")]):
            demo(1)
    except AssertionError:
        pass
    else:
        raise AssertionError("missing mismatch")


def inventory(folder,links,tags):
    def get(n):
        return pipeline.read(guarded(folder/(n+".json")),links[n])
    pre,raw=get("prefix"),get("raw")
    rows=[]
    for tag in tags:
        lock,adm,record=[get(tag+suffix) for suffix in ("fit","adm","record")]
        info=case_info(pre[tag]["prefix"],raw[tag]["raw"],lock,adm,record)
        info["bank_bytes"]=(folder/(tag+"fit.json")).stat().st_size
        info["forecast_bytes"]=sum(p.stat().st_size for p in (folder/tag).iterdir())+(folder/(tag+"record.json")).stat().st_size
        assert info["forecast_bytes"]<=3*2**20
        rows.append(info)
    assert sum(x["bank_bytes"] for x in rows)<=32*2**20
    return dict(cases=rows,coverage=evaluate(rows))


def full(phase,pins,target):
    assert TEST==custodian.DOMAIN==audit.DOMAIN
    signature=sha(pipeline.pack([TEST,PACKET,entry.digest(Path(__file__)),
                                entry.digest(Path(__file__).with_name("seneca_invented_contract_check.py"))]))
    before,used,chain=headers(phase,signature)
    folder=guarded(AREA/"invented")
    b,t=start_watch("custody" if phase=="prepare" else phase,used)
    metrics={}
    layout,refs=template()
    inputs=sha(pipeline.pack([layout,refs]))
    if phase=="prepare":
        folder.mkdir()
        examples=[([TEST,i],example(i)) for i in range(12)]
        negatives=[([TEST+"-outside",i],example(11-i)[::-1]) for i in range(12)]
        offers,answers=custodian.construct(examples,negatives)
        assert len(offers)==len(answers)==72
        outputs=pipeline.isolate(folder,offers,answers)
    else:
        assert before["templates"]==inputs
        tags=sorted(pipeline.read(folder/"prefix.json",before["artifacts"]["prefix"]))
        assert len(tags)==72
        watch=Timings(b,phase)
        if phase=="audit":
            ops=[(pipeline.fit_case,"fit"),(pipeline.admit_case,"adm"),(pipeline.forecast_case,"record")]
            with ReturnCheck(folder,tags,ops) as extra:
                outputs=pipeline.execute(phase,folder,before,layout,refs,watch)
            assert extra.count==216
            metrics.update(replayed=extra.count)
            metrics.update(inventory(folder,before["artifacts"],tags))
            assert outputs["summary"]["admitted_genuine"]<=metrics["coverage"]["joint"]
        else:
            outputs=pipeline.execute(phase,folder,before,layout,refs,watch)
        assert len(watch.times)==72
        metrics["timing"]=watch.times
    assert all(entry.digest(target/n)==v for n,v in pins.items() if n.endswith(".py"))
    metrics["files"]=sum(p.is_file() for p in AREA.rglob("*"))
    metrics["bytes"]=sum(p.stat().st_size for p in AREA.rglob("*") if p.is_file())
    row=dict(stage=phase,parent=chain,templates=inputs,metrics=metrics,artifacts=outputs,
             cpu=time.process_time()-START,resources=b.check())
    seal=pipeline.save(AREA/(phase+".json"),row)
    finish_watch(b,t)
    assert used+time.process_time()-START<=7200
    with (AREA/(phase+".seal")).open("xb") as f:
        f.write(seal.encode("ascii"))
        f.flush()
        os.fsync(f.fileno())
    print(phase,seal,row["cpu"],metrics["bytes"],row["resources"]["peak_working_set_bytes"],
          metrics.get("coverage"),flush=True)

def emergency():
    while time.process_time()<55:
        time.sleep(.025)
    os._exit(95)


def main():
    global entry,pipeline,core,audit,reader,custodian,fixture
    assert Path.cwd().resolve()==REPO
    tiny=sys.argv[1:] in (["pilot"],["callback-test"])
    if tiny:
        threading.Thread(target=emergency,daemon=True).start()
    else:
        assert len(sys.argv)==3 and sys.argv[1]=="--invented-72" and sys.argv[2] in STAGES
    assert AREA.parent.resolve()==(REPO/"tmp").resolve()
    with TemporaryDirectory(dir=REPO/"tmp",prefix="invented-cycle-modules-") as temp:
        home=Path(temp).resolve()
        target,pins=setup(home)
        os.chdir(home)
        try:
            import entry,pipeline,core,audit,reader,custodian,fixture
            import lxml,numpy
            assert sys.version_info[:3]==(3,12,16) and (numpy.__version__,lxml.__version__)==("2.3.5","6.1.1")
            assert entry.digest(Path(sys.executable))=="574028dd6fda41d2dc10829d7a3e1a23e92a06de4f120f0655a32439a7f0869a"
            assert entry.ROOT==home and entry.LEDGER.is_relative_to(home) and entry.ARCHIVE.is_relative_to(home)
            assert all(Path(m.__file__).parent==target for m in (entry,pipeline,core,audit,reader,custodian,fixture))
            custodian.DOMAIN=audit.DOMAIN=TEST
            if sys.argv[1:]==["callback-test"]:
                test_returns(home/"synthetic-callback")
                print("synthetic audit observer accepted exact bytes and rejected altered bytes")
            elif tiny:
                b,t=start_watch("forecast",0)
                result=pilot(home)
                result["resources"]=finish_watch(b,t)
                result["cpu"]=time.process_time()-START
                assert result["cpu"]<60
                print(json.dumps(result,sort_keys=True))
            else:
                full(sys.argv[2],pins,target)
            assert all(entry.digest(target/n)==v for n,v in pins.items() if n.endswith(".py"))
            assert not entry.ARCHIVE.exists() and not entry.LEDGER.exists()
        finally:
            os.chdir(REPO)


if __name__=="__main__":
    main()
