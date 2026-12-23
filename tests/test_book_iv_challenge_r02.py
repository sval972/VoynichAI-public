"""Offline r02 method rehearsal. Uses synthetic messages, a disposable Git repo and a public toy seed."""
from copy import deepcopy
from itertools import permutations
import json
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch
import numpy as np
import pytest

from experiments.E2388_r02 import operate
from experiments.E2388_r02.core import ALPHABET, ALLOWED, Passage, TABLE
from experiments.E2388_r02.generator import build, choose, encoded
from experiments.E2388_r02.ledger import Ledger, ORDER, checksum
from experiments.E2388_r02.reader import acceptance, fixed_prefix, free_prefix
from experiments.E2388_r02.worker import parse_catalog


def materials():
    def letters(n):
        return "".join(ALPHABET[(n//(23**i))%23] for i in range(4))
    pool=[]
    for i in range(640):
        w=("GEN","EXO","LEV")[i%3]
        ch=1 if i<400 else 18
        pool.append(Passage(w,f"{w}.{ch}.{i}",["aab",letters(i),"cq","eeddeeca"]))
    rows=[[p.witness,p.witness,p.address,p.words] for p in pool if p.witness!="LEV"]
    train=[dict(split="train",mask="111101111")]*127
    prior=[dict(mask=dict(mask="011111101",start=1,length=6),family="present_gen",address=f"old{i}") for i in range(24)]
    tables=[np.log2(np.ones((23,)*k)/23).tolist() for k in (1,2,3)]
    return pool,rows,train,prior,tables


def test_generator_and_physical_location():
    pool,rows,train,prior,tables=materials()
    seed=bytes(range(32))
    phases=build(seed,pool,prior,train,["u","x"],np.exp2(tables[2]),parse_catalog(rows))
    assert len(phases["train"])==2
    all_addresses=set()
    for b,g in phases["truth"].items():
        assert len(g)==96 and len(phases["train"][b])==127
        for oid,t in g.items():
            if t["kind"]!="artificial":
                w,a,o=t["location"]
                p=next(p for p in pool if p.witness==w and w+"/"+p.address==a)
                assert a not in all_addresses
                all_addresses.add(a)
                assert p.body[o:o+len(t["plaintext_stretch"])]==t["plaintext_stretch"]
            assert set(phases["prefix"][b][oid])=={"prefix","future_slots"}
            if t["kind"]=="wrong":
                abc={c for col in TABLE["iii"] for c in col}
                assert all(phases["oracle"][b][s] in abc for s in phases["future"][b][oid])
    short=Passage("GEN","short",["at"])
    assert choose(seed,[short,pool[0]],set(),[dict(mask="111")],"test")==[pool[0]]
    with pytest.raises(ValueError):
        choose(seed,[short],set(),[dict(mask="111")],"test")


def test_readers_veto_mapping_false_origin_and_distinctness():
    ident=dict(zip(ALPHABET,ALPHABET))
    fixed=fixed_prefix([Passage("GEN","GEN/a",["at","sca"])],"at",ident,3)
    assert acceptance(fixed,"sca")["accepted"]
    assert not acceptance(fixed,"saa")["accepted"]
    for source in ("PS","GEN"):
        # Real last unit ends at the prefix. Every continuation is vetoed.
        lib=[Passage("BNF774",source+"/1",["at"]),Passage("BNF765",source+"/1",["at","sca"])]
        r=fixed_prefix(lib,"at",ident,3)
        assert r["address"]==source+"/1" and r["candidates"]==2 and r["letters"]==[None]*3
    missing=fixed_prefix(lib,"ac",{"a":"a"},3)
    assert missing["missing_fit"] and acceptance(missing,"ccc")["unmapped_future"]
    p=Passage("GEN","GEN/a",["fba"])
    free=free_prefix([p],"xu",1)
    assignments=[(i,a,b) for i in range(2) for a,b in permutations(ALPHABET,2)
                 if a in ALLOWED[p.body[i]] and b in ALLOWED[p.body[i+1]]]
    assert free["candidates"]==len({i for i,_,_ in assignments})
    assert set(free["possible_rows"]["x"])=={c for _,a,_ in assignments for c in ALPHABET if a in ALLOWED[c]}
    assert set(free["possible_rows"]["z"])=={c for _,a,b in assignments for c in ALPHABET if set(ALLOWED[c])-{a,b}}


def git(repo,*args):
    return subprocess.run(["git","-c","user.name=E2388 toy","-c","user.email=toy@invalid","-c","commit.gpgsign=false",*args],cwd=repo,check=True,capture_output=True)


def test_order_and_full_toy_challenge(tmp_path):
    pool,rows,train,prior,tables=materials()
    # The portable pipeline only sees generated examples. Use shorter catalog for gate speed.
    rows=rows[:12]
    phases=build(bytes(32),pool,prior,train,["u","x"],np.exp2(tables[2]),parse_catalog(rows))
    private=dict(phases=phases)
    sealed={}
    def seal(k,data):
        sealed[k]=encoded(data)
        return checksum(sealed[k])
    def reopen(k,d):
        if checksum(sealed[k])!=d:
            raise ValueError("Wrong private commitment")
        return json.loads(sealed[k])
    private.update(seal=seal,open=reopen)
    git(tmp_path,"init")
    ledger=Ledger(tmp_path,tmp_path/"stage","toy-a")
    with pytest.raises((ValueError,subprocess.CalledProcessError)):
        ledger.before("prefix")
    for i,phase in enumerate(ORDER):
        history,parent=ledger.before(phase)
        if phase=="oracle_decision_lock":
            wrong=deepcopy(history)
            wrong["oracle_lock"]="0"*64
            with pytest.raises(ValueError):
                operate.transition(phase,wrong,{},rows,private)
        with patch.object(operate,"input_json",return_value=tables):
            value=operate.transition(phase,history,{},rows,private if phase in operate.CUSTODIAN else None)
        if phase.startswith("oracle_"):
            assert isinstance(value,str) and len(value)==64
        if phase=="fit":
            assert all(set(v)<=set(ALPHABET) for v in value.values())
        if phase=="grade":
            assert all(len(b["detail"]["fitted"])==96 for b in value.values())
        with pytest.raises(ValueError):
            ledger.publish(phase,"wrong",value)
        ledger.publish(phase,parent,value)
        with pytest.raises(ValueError):
            ledger.before(phase)
        if i+1<len(ORDER):
            with pytest.raises((ValueError,subprocess.CalledProcessError)):
                ledger.before(ORDER[i+1])
        git(tmp_path,"add","stage")
        git(tmp_path,"commit","-m",phase)
        if phase=="train":
            orig=(tmp_path/"stage/train.json").read_bytes()
            (tmp_path/"stage/train.json").write_bytes(orig+b" ")
            with pytest.raises(ValueError):
                ledger.before("fit")
            (tmp_path/"stage/train.json").write_bytes(orig)
            with pytest.raises(ValueError):
                Ledger(tmp_path,tmp_path/"stage","toy-b").before("fit")

def test_seed_reservation_is_recoverable_only_when_binding_matches(tmp_path):
    from experiments.E2388_r02 import vault
    toy=bytes(range(32))
    path=tmp_path/"toy-sealed"
    with patch.object(vault,"dpapi",side_effect=lambda data,protect:data), patch.object(vault.secrets,"token_bytes",return_value=toy) as source:
        assert vault.seed_record(path,"toy-r02",True)==toy
        assert vault.seed_record(path,"toy-r02",False)==toy
        with pytest.raises(ValueError):
            vault.seed_record(path,"wrong",True)
        path.write_bytes(b"")
        with pytest.raises(ValueError):
            vault.seed_record(path,"toy-r02",True)
        assert source.call_count==1


def test_outside_reference_width_and_shared_psalm_address():
    ident=dict(zip(ALPHABET,ALPHABET))
    lib=[Passage("BNF774","PS/101:2",["ab","sca"]),Passage("BNF765","PS/101:2",["ab","sca"])]
    r=fixed_prefix(lib,"ab",ident,3)
    assert r["address"]=="PS/101:2" and r["work"]=="PS" and r["location"] is None
    del ident["s"]
    m=fixed_prefix(lib,"aas",ident,3)
    assert m["unmapped_prefix_signs"]==["s"] and acceptance(m,"sca")["unmapped_future_signs"]==["s"]


def test_reference_fit_known_synthetic_replay():
    from experiments.E2388_r02.core import keyfit
    rng=np.random.default_rng(342)
    tables=[]
    for k in (1,2,3):
        a=rng.integers(1,100,(23,)*k)
        tables.append(np.log2(a/a.sum(axis=-1,keepdims=True)))
    lines=[list(x) for x in ["aaacde", "eeedfc","aceae","acdcfa","dedda"]]
    mapping=keyfit(lines,tables)
    assert mapping=={'a': 'd', 'c': 'b', 'd': 'n', 'e': 't', 'f': 'a'}
