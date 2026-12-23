"""Invented fragments for two versioned layout vocabularies. No external parser/data."""
from xml.etree.ElementTree import Element,SubElement as add,tostring,fromstring
from itertools import product
from hashlib import sha256
import json

P="http://schema.primaresearch.org/PAGE/gts/pagecontent/2024-07-15"
A="http://www.loc.gov/standards/alto/ns-v4#"
parts={'u':(1,4),'v':(9,12)}

def encode(ns,order,state):
    assert sorted(order)==['u','v'] and state in ('join','separate','unknown')
    claims=dict(pair='uv',obstacle='art',state=state)
    if ns==P:
        root=Element('Page',xmlns=P)
        group=add(add(root,'ReadingOrder'),'OrderedGroup',id='g')
        for i,k in enumerate(order):
            add(group,'RegionRefIndexed',regionRef='r'+k,index=str(i))
        r=add(root,'ImageRegion',id='art')
        add(r,'Coords',points='5,1 8,1 8,9 5,9')
        for k,(x,y) in parts.items():
            reg=add(root,'TextRegion',id='r'+k)
            poly=f'{x},2 {y},2 {y},6 {x},6'
            add(reg,'Coords',points=poly)
            line=add(reg,'TextLine',id=k,custom=json.dumps(claims,sort_keys=True))
            add(line,'Coords',points=poly)
            add(line,'Baseline',points=f'{x},5 {y},5')
        return tostring(root),None
    assert ns==A
    root=Element('alto',xmlns=A)
    group=add(add(root,'ReadingOrder'),'OrderedGroup',ID='g')
    for k in order:add(group,'ElementRef',ID='ref'+k,REF=k)
    space=add(add(add(root,'Layout'),'Page',ID='p',PHYSICAL_IMG_NR='1'),'PrintSpace')
    add(space,'Illustration',ID='art',HPOS='5',VPOS='1',HEIGHT='8',WIDTH='3')
    for k,(x,y) in parts.items():
        rect=dict(HPOS=str(x),VPOS='2',HEIGHT='4',WIDTH=str(y-x))
        block=add(space,'TextBlock',ID='r'+k,**rect)
        line=add(block,'TextLine',ID=k,BASELINE=f'{x},5 {y},5',**rect)
        add(line,'String',CONTENT='X',**rect)
    xml=tostring(root)
    return xml,json.dumps(dict(claims,digest=sha256(xml).hexdigest()))

def decode(xml,ledger=None):
    root=fromstring(xml)
    if root.tag=='{'+P+'}Page':
        refs=sorted(root.findall('.//{*}RegionRefIndexed'),key=lambda r:int(r.get('index')))
        assert [int(r.get('index')) for r in refs]==[0,1]
        order=''.join(r.get('regionRef')[1:] for r in refs)
        assert root.find('{*}ImageRegion').get('id')=='art'
        lines=root.findall('.//{*}TextLine')
        assert all(r.find('{*}TextLine').get('id')==r.get('id')[1:] for r in root.findall('{*}TextRegion'))
        pos={r.get('id'):r.find('{*}Baseline').get('points') for r in lines}
        assert len({r.get('custom') for r in lines})==1
        claim=json.loads(lines[0].get('custom','null'))
    else:
        assert root.tag=='{'+A+'}alto'
        refs=root.findall('.//{*}ElementRef')
        order=''.join(r.get('REF') for r in refs)
        assert root.find('.//{*}Illustration').get('ID')=='art'
        pos={r.get('ID'):r.get('BASELINE') for r in root.findall('.//{*}TextLine')}
        claim=json.loads(ledger) if ledger else None
        if claim:assert claim['digest']==sha256(xml).hexdigest()
    assert sorted(order)==sorted(pos)==['u','v']
    if claim:
        assert claim['pair']=='uv' and claim['obstacle']=='art'
        assert claim['state'] in ('join','separate','unknown')
    state=claim['state'] if claim else 'unrecorded'
    direction=None
    if state=='join':
        x,y=[int(pos[k].split(',')[0]) for k in order]
        assert x!=y
        direction=1 if y>x else -1
    return order,state,direction

def test():
    for ns,order,state in product((P,A),('uv','vu'),('join','separate','unknown')):
        xml,extra=encode(ns,order,state)
        assert decode(xml,extra)==(order,state,(1 if order=='uv' else -1) if state=='join' else None)
        if ns==A:
            assert decode(xml)==(order,'unrecorded',None)
            assert len({encode(ns,order,t)[0] for t in ('join','separate','unknown')})==1
            try:decode(xml+b' ',extra)
            except AssertionError:pass
            else:raise AssertionError
        else:
            root=fromstring(xml)
            for node in root.findall('.//{*}TextLine'):del node.attrib['custom']
            assert decode(tostring(root))==(order,'unrecorded',None)
    print('12 round trips, losses and stale binding checked')
if __name__=='__main__':test()
