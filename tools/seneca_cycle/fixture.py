"""Only invented text, invented widths, test-only draw domain, no operating-study files."""
import sys
if not sys.flags.isolated or not sys.flags.dont_write_bytecode or sys.flags.optimize:
    raise SystemExit("use -I -B")
import inspect
import time
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit
import core
import custodian
import entry
import pipeline
import reader


def fails(task):
    try:
        task()
    except (AssertionError,ValueError,FileExistsError,FileNotFoundError,RuntimeError):
        return
    raise AssertionError("expected a refusal")


def synthetic_layout():
    return dict(fitting={v:[[0,0,n] for n in widths] for v,widths in
                         (("IT",[28]*16+[32]),("ZL",[26]*17+[38]))},
                admission=[[0,0,24,24] for _ in range(6)],
                grade=[[0,0,i,z] for i,z in zip((25,28,46,22,23),(25,28,45,22,24))])


def artificial_reference():
    return {m:[[((pattern if i<12 else pattern[::-1])*100)[i:i+n] for n in (480,144,144)] for i in range(15)]
            for m,pattern in (("L","abcdefghijklmnopqrstuvwxyzaaabbccdde"),
                              ("F","aaabbbbaaacccfdeghijababababba"))}


def fixture_sources():
    xml=('<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body><div type="edition" '
         'n="urn:cts:latinLit:phi1017.phi015.perseus-lat2" xml:lang="lat">'
         '<div subtype="letter" n="1"><p>'+'a'*384+'</p><p>'+'b'*384+'<note>xx</note>'+'c'*200+
         '</p></div><div subtype="letter" n="2"><p>'+'x'*610+'<gap/>'+'y'*200+
         '</p></div></div></body></text></TEI>').encode()
    _,expected=custodian.epistles.inspect(xml)
    assert custodian.seneca(xml,expected)==[([0,0,0],"a"*384+"b"*384)]
    fails(lambda:custodian.seneca(xml,{}))
    fails(lambda:custodian.rotate([1]*144))
    row="<p>"+("abcde "*200)+"</p>"
    body=custodian.italian_body(('<div id="mw-content-text">'+row*6+'</div>').encode())
    assert len(body)==2
    assert custodian.pack(body,20,20,0)[1:]==(2000,1000)
    assert custodian.pack(body,20,20,1)[1:]==(1904,1000)
    assert len(set(custodian.select(list(range(17)))))==12
    fails(lambda:custodian.select(list(range(11))))


def scenario():
    # Alter only fixture stream domains. Never instantiate production streams here.
    custodian.DOMAIN="invented-cycle-test-only"
    audit.DOMAIN=custodian.DOMAIN
    texts=[([i],("abcdefghijklmnopqrstuvwxyzaaabbccdde"*24)[:768]) for i in range(12)]
    offers,gold=custodian.construct(texts,texts)
    for h,s in gold.items():
        audit.check_draw(h,s,offers[h])
    return offers,gold


def refusal_table(offers,gold):
    records={}
    for h,offer in offers.items():
        raw=offer["blocks"][2]
        pairs=reader.controller({v:reader.lines(raw,v) for v in reader.VIEWS})
        leaders=offer["menu"]
        ranks={v:{"L":7,"F":7} for v in reader.VIEWS}
        ad={v:dict(call=None,leaders=leaders,scores={"L":-2,"F":-2},floors={"L":-1,"F":-1},
                   counts={"L":1,"F":1})
            for v in reader.VIEWS}
        base={v:dict(base=False,predictions=[None]*144) for v in reader.VIEWS}
        rows={v:[] for v in reader.VIEWS}
        records[h]=dict(pairs=pairs,admissions=ad,baselines=base,rows=rows,high=ranks,
                        decision=reader.decide(ad,base,pairs,rows))
    report=audit.grade(offers,records,gold)
    assert report["outcome"]=="park" and len(report["rows"])==72
    assert all(d["abstain"]==144 for r in report["rows"] for d in r["views"].values())
    bad=deepcopy(gold)
    bad[next(iter(bad))]["plain"][2][0] ^= 1
    fails(lambda:audit.grade(offers,records,bad))


def tiny_decisions():
    rows=[]
    for arm in audit.ARMS:
        for j in range(12):
            passed=arm=="full" and j<9
            rows.append(dict(arm=arm,admitted=arm in ("full","cycle"),base=arm in ("full","cycle"),
                             certificate=passed,accurate=True,material=j<9,paired=j<9))
    assert audit.summarize(rows)["outcome"]=="consider multi-author replication"
    rows[-1]["certificate"]=True
    assert audit.summarize(rows)["outcome"]=="end candidate"
    rows[-1]["certificate"]=False
    rows[8]["certificate"]=False
    assert audit.summarize(rows)["outcome"]=="park"
    assert core.read_ordered([0,1,2],[0,1],{"scores":[1,1],"keys":[[0,1],[1,0]]},True)==[None]*3
    assert core.likelihood([core.np.arange(8)],{"keys":[[0]]},(core.np.zeros((26,1)),None),False)==(None,core.perm(25,7))
    fails(lambda:pipeline.inputs({"test":dict(menu=["F"],blocks=[[26]*480,[0]*144,[0]*144])}))
    assert not any("gold" in inspect.getsource(f) for f in (reader.fit,reader.admit,reader.baseline,reader.batch))


def run(folder):
    entry.LEDGER=folder/"invented"
    entry.ARCHIVE=folder/"absent"
    fails(entry.gate)
    assert entry.prior_stages("custody","test",pipeline)==(0,"test",{})
    entry.LEDGER.mkdir()
    pipeline.save(entry.LEDGER/"custody.start",dict(stage="custody",parent="test"))
    fails(lambda:entry.prior_stages("custody","test",pipeline))
    fails(lambda:entry.prior_stages("fit","test",pipeline))
    code=pipeline.save(entry.LEDGER/"custody.json",dict(stage="custody",parent="test",cpu=1,artifacts={}))
    (entry.LEDGER/"custody.seal").write_text(code)
    assert entry.prior_stages("fit","test",pipeline)[:2]==(1,code)
    fails(lambda:entry.prior_stages("fit","other",pipeline))
    (entry.LEDGER/"custody.json").write_text("{}")
    fails(lambda:entry.prior_stages("fit","test",pipeline))
    fixture_sources()
    tiny_decisions()
    # Worst digit widths in the 26-image registry and generous signed score.
    worst=dict(best=-99999999999,leaders=4,keys=[list(range(26))]*1304,
               scores=[-99999999999]*1304)
    view=dict(order=list(range(26)),banks=dict(F=worst,L=worst))
    bank_bytes=len(pipeline.pack(dict(IT=view,ZL=view)))*72
    assert bank_bytes<=32*1024**2
    print("Upper fixture serialized bank bytes",bank_bytes)
    offers,gold=scenario()
    refusal_table(offers,gold)
    pins=pipeline.isolate(folder,offers,gold)
    fails(lambda:pipeline.isolate(folder,offers,gold))
    fails(lambda:pipeline.read(folder/"first.json",pins["prefix"]))
    geometry=reader.geometry(synthetic_layout())
    refs=core.references(artificial_reference(),[24]*6)
    h=next(h for h in offers if gold[h]["arm"]=="full")
    prefix,first,raw=offers[h]["blocks"]
    lock=pipeline.fit_case(prefix,geometry,refs)
    adm=pipeline.admit_case(first,offers[h]["menu"],geometry,lock,refs)
    assert all(a["call"]=="L" for a in adm.values())
    # A controlled invented continuation with a small nonempty list.
    raw=[i%26 for i in range(144)]
    raw[:18]=[0]*18
    raw[18:31]=[1]*13
    offer=dict(menu=offers[h]["menu"],blocks=[prefix,first,raw])
    bank_pin=pipeline.save(folder/"locks",lock)
    adm_pin=pipeline.save(folder/"adm",adm)
    result=pipeline.forecast_case(folder,prefix,raw,geometry,lock,adm,refs)
    assert result["pairs"]
    pin=pipeline.save(folder/"result",result)
    replay=pipeline.forecast_case(folder,prefix,raw,geometry,pipeline.read(folder/"locks",bank_pin),
                                  pipeline.read(folder/"adm",adm_pin),refs,True)
    assert replay==pipeline.read(folder/"result",pin)
    assert audit.audit_decision(offer,replay)==result["decision"]
    broken=deepcopy(replay)
    broken["rows"]["ZL"].pop()
    fails(lambda:audit.audit_decision(offer,broken))
    empty=[i%26 for i in range(144)]
    assert not reader.controller({v:reader.lines(empty,v) for v in reader.VIEWS})
    print("invented checks passed",len(result["pairs"]),"eligible pairs",sum(p.stat().st_size for p in folder.iterdir()),"bytes")


if __name__=="__main__":
    start=time.process_time()
    monitor=entry.Budget("forecast",start,0)
    with TemporaryDirectory(dir=Path.cwd()) as root:
        run(Path(root))
    print("CPU",time.process_time()-start,monitor.check())

