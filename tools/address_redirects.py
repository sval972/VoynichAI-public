"""Invented cross-version graph. Restricted TEI standOff profile, no external files."""
from xml.etree.ElementTree import Element,SubElement,tostring,fromstring
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from address_envelope import joint
NS='http://www.tei-c.org/ns/1.0'
def validate(rows):
    left=set()
    right=set()
    for action,X,Y in rows:
        a,b=len(X),len(Y)
        assert dict(rename=a==b==1,redirect=a==b==1,insert=a==0 and b==1,
                    delete=a==1 and b==0,split=a==1 and b>=2,merge=a>=2 and b==1)[action]
        assert not (left&set(X) or right&set(Y)) and len(set(X))==a and len(set(Y))==b
        assert all(t and t.isalnum() for t in X+Y)
        left.update(X)
        right.update(Y)

def encode(rows):
    validate(rows)
    root=Element('standOff',xmlns=NS)
    g=SubElement(root,'linkGrp',type='revision')
    for action,X,Y in rows:
        targets=['old.xml#'+x for x in X]+['new.xml#'+x for x in Y]
        if not X:targets.insert(0,'events.xml#created')
        if not Y:targets.append('events.xml#retired')
        SubElement(g,'link',type=action,target=' '.join(targets))
    return tostring(root)

def decode(raw):
    root=fromstring(raw)
    tag='{'+NS+'}'
    assert root.tag==tag+'standOff' and len(root)==1 and root[0].tag==tag+'linkGrp'
    assert root[0].attrib==dict(type='revision')
    rows=[]
    for item in root[0]:
        assert item.tag==tag+'link' and set(item.attrib)=={'type','target'} and not len(item)
        v=item.get('target').split()
        X=tuple(t.split('#')[1] for t in v if t.startswith('old.xml#'))
        Y=tuple(t.split('#')[1] for t in v if t.startswith('new.xml#'))
        rows.append((item.get('type'),X,Y))
    validate(rows)
    assert encode(rows)==raw # Strict canonical serialization, no arbitrary import.
    return rows

def maps(rows):
    return ({x:Y for a,X,Y in rows for x in X},{y:X for a,X,Y in rows for y in Y})

def test():
    edges=[('rename',('p',),('q',)),('redirect',('a',),('b',)),('insert',(),('added',)),
           ('delete',('gone',),()),('split',('whole',),('u','v')),('merge',('c','d'),('e',))]
    raw=encode(edges)
    assert decode(raw)==edges
    f,b=maps(decode(raw))
    assert f['p']==('q',) and b['b']==('a',)
    assert f['gone']==() and b['added']==() and f.get('never') is None
    assert set(b[f['c'][0]])=={'c','d'} and f[b['u'][0]]==('u','v')
    assert f['whole']==('u','v')
    for bad in [raw.replace(b'split',b'redirect'),raw.replace(b'new.xml#u',b'new.xml#v'),
                raw.replace(b'old.xml#c',b'old.xml#d'),raw.replace(b'events.xml#retired',b'new.xml#r')]:
        try:decode(bad)
        except (KeyError,AssertionError):pass
        else:raise AssertionError
    # Achievable rule conflict across two editions with no type disagreement on successes.
    bank={('IT','p'):[(1,'L0'),(4,'P0'),(6,'L0')],('ZL','p'):[(1,'L0'),(4,'P0'),(6,'L0')],
          ('IT','q'):[(2,'L0'),(5,'P0')],('ZL','q'):[(3,'L0'),(5,'P0')]}
    z=joint([('p',4,'s'),('p',2,'s'),('q',1,'t')],bank)
    assert [z['bounds'][k]['common'][0][1] for k in ['global','panel','free']]==[1,2,3]
    # Exact, missed, changed convention effects on a small complete ledger.
    print('TEI fragment round trips, corruption and convention conflict passed')
if __name__=='__main__':test()
