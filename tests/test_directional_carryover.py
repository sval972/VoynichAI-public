"""Checks on invented editions and lines. They open no native records."""
import json
import sqlite3
from xml.etree.ElementTree import fromstring

from tools.carryover_calibration import Association, french_lines, observations, split_lines, stats
from tools.carryover_layout import project


def test_true_and_reverse_distances_survive_translation():
    lines=[list(range(i,i+5)) for i in range(0,20,5)]
    _,_,_,q,w=next(observations({"p":[lines]}))
    assert q==(9,10,14,5) and w==(11,12,16,7)
    assert tuple(y-x for x,y in zip(q,w))==(2,2,2,2)


def test_reversal_and_unseen_symbols():
    model=Association([["a","b","c"]]*12)
    assert model.score("new","x")==0
    q=("a","b","c","a")
    a=stats([("p",1,0,q,None)],model)
    b=stats([("p",1,0,q[2:]+q[:2],None)],model)
    assert a["cross"]==-b["cross"] and a["cross"]>0 and not a["paired_n"]


def test_agreed_edge_projection_only():
    db=sqlite3.connect(":memory:")
    db.execute("create table loci (locus_id,source_id,locus_type,alphabet,record_json,page,folio_group,split)")
    db.create_function("plain",1,lambda w:isinstance(w,str) and w.isalpha())
    for v,s in [("IT","alpha"),("ZL","beta")]:
        data=dict(segments=[s,"gamma"],boundaries=["certain"],locus_number=2,source_line_start=2)
        db.execute("insert into loci values (?,?,?,?,?,?,?,?)",
                   ("demo.2",v,"P0","Eva-",json.dumps(data),"demo","g","train"))
    rows=list(project(db,"demo","g","train"))
    assert len(rows)==2 and all(tuple(r[-4:])==(1,0,1,1) for r in rows)
    assert all("alpha" not in str(r) and "gamma" not in str(r) for r in rows)
    assert not list(project(db,"demo","g","validation"))


def test_physical_barriers_and_exact_split():
    ab=fromstring("<ab>first-<lb/>part<lb/>plain<gap/><lb/>clear</ab>")
    assert french_lines(ab)==[None,None,None,[tuple("clear")]]
    xml="""<body><p><pb ed="ms" n="1r"/><lb ed="ms" n="1"/>
    <w><facs>ab</facs></w><lb ed="ms" n="2"/><w><facs>x</facs></w>
    <w><facs>be<lb ed="ms" n="3"/>ta</facs></w><w><facs>y</facs></w>
    <lb ed="ms" n="4"/><w><facs>cd</facs></w><lb ed="ms" n="5"/></p></body>"""
    rows,n=split_lines(fromstring(xml),"facs")
    assert n==1 and len(rows)==1
    assert rows[0][3]==tuple(map(tuple,("be","ta","y","x")))
