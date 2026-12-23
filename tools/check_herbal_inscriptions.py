"""Standalone cross-check of published metadata-only counts and item rights, no images."""
import csv
from collections import Counter
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import re
import unicodedata
import xml.etree.ElementTree as xml
from zipfile import ZipFile

NOTES = Path('literature/notes')
PAPERS = Path('literature/papers')


def pin(p, expected):
    raw = p.read_bytes()
    assert sha256(raw).hexdigest() == expected
    return raw


def rights():
    table = pin(PAPERS/'BnFARMA_Manuscripts.csv',
                '6312010e42805554a92109f3e2d140e7a4e4fb2a661c4ac3425ea101490553ce')
    for ms, ark, h in [
        ('17844', 'btv1b10032359h','6cdc90513f6ae0c2a7a658668655e2c1b77fa526746303640be5af8be0edf87d'),
        ('17848', 'btv1b104651858','628fbbf1b596d54c2d6d653a0547755bab20e0962113d64bdd7646b6ee31f922'),
        ('17848', 'btv1b10036013d','94ca1182f090d990813c8410cee6859c81f5b248ea503949f0e580aa1a30c53c')]:
        row, = [l for l in table.decode('latin1').splitlines() if l.startswith('ark:/12148/'+ark+';')]
        assert row.split(';')[1].endswith('Latin '+ms)
        assert row.endswith('item/9200519/ark__12148_'+ark)
        payload = pin(PAPERS/('Europeana_EDM_'+ark+'_20261218.xml'),h)
        root = xml.fromstring(payload)
        assert any(v.text.endswith('Latin '+ms) for v in root.findall('.//{*}source') if v.text)
        assert 'public domain' in [v.text for v in root.findall('.//{*}rights')]
        assert any('NoC-OKLR' in str(v.attrib) and 'gallica.bnf.fr' in str(v.attrib)
                   for v in root.findall('.//{*}rights'))
        print('rights', ms, ark, root.findtext('.//{*}datestamp'))
    assert b'btv1b8101768n' not in table


def title(node):
    # No shelfmark, locations, key order or notes as lexical cues.
    ps = node.findall('scopecontent/p')
    if not ps:
        return
    first = ' '.join(ps[0].text.split())
    if first.startswith('Inscription :'):
        assert all(x.text.strip().startswith('Notes :') for x in ps[1:])
        words = unicodedata.normalize('NFC', first.split(':',1)[1].lower()).split()
        if words[:1] in (['herba'], ['erba']):
            words.pop(0)
        if not words or not ''.join(words).isalpha():
            return
        if any(x in 'alii alio dicitur dicunt est quam quidam vocant'.split() for x in words):
            return
        return ' '.join(words)


def coords(n):
    num, side = re.fullmatch(r'f\. (\d+)(r|v)', n.findtext('did/unitid')).groups()
    return 2*int(num)+(side=='v')


def audit():
    pin(PAPERS/'BnF_Mandragore_202609_EAD.zip',
        '689b61eef657b3210a2720b8de7d391afaabcc5c31f37ab3e701828099bd6dac')
    with ZipFile(PAPERS/'BnF_Mandragore_202609_EAD.zip') as z:
        books = [xml.fromstring(z.read('Mandragore/Latin/FRBNFEAD0000'+i+'.xml')).findall('.//c/c')[::-1]
                 for i in ('68839','68842')]
    names = [[title(n) for n in b] for b in books]
    distinct = [{s for s in a if s and a.count(s)==1} for a in names]
    common = set.intersection(*distinct)
    assert len(common)==29
    keys = (NOTES/'NEAL98_TITLE_KEYS_20261218.sha256').read_text('ascii').splitlines()
    assert len(keys)==98 and len(set(keys))==96
    one = {s:sha256(s.encode()).hexdigest() for s in set.union(*distinct)}
    numbered = {s for s,h in one.items() if keys.count(h)==1}
    assert len(numbered & common)==13
    with (NOTES/'HERBAL_TITLE_SLOTS_20261218.tsv').open(encoding='ascii') as f:
        slots = list(csv.DictReader(f,delimiter='\t'))
    assert len(slots)==98 and all(r['literal44']==r['prefix44'] and r['literal48']==r['prefix48']
                                  for r in slots)
    # Only now attach object locations.
    def eligible(n, b):
        return (sum(coords(n)==coords(m) for m in b)==1 and
                len(n.findall('scopecontent/p'))==1 and
                ''.join(n.find('did/unittitle').itertext()).strip().startswith('Flore :'))
    clean = [{s:coords(n) for s,n in zip(a,b) if s in d and eligible(n,b)}
             for b,a,d in zip(books,names,distinct)]
    src, qry = clean
    shared = src.keys() & qry.keys()
    assert len(shared)==24 and len(shared & numbered)==10
    assert all(len(set(p[s]//2 for s in shared))==22 for p in clean)
    # Reconstruct both adjacency maps by all ordered pairs of unique direct inscriptions.
    for group, counts in ((common,(4,4,3)),(shared,(3,3,2))):
        maps = [{s:coords(b[a.index(s)]) for s in group} for a,b in zip(names,books)]
        edges = [{(s,t) for s,t in permutations(group,2) if m[t]==m[s]+1} for m in maps]
        assert (*map(len,edges),len(set.intersection(*edges)))==counts
        assert not edges[0] & {(t,s) for s,t in edges[1]}
        paired = [(maps[1][s],maps[0][s]) for s,t in set.intersection(*edges) if maps[1][s]%2==0]
        assert sorted(paired)==[(12,80),(38,106)]
        assert all(all(j in src.values() for j in (i-1,i+2)) for _,i in paired)
        seq = {(keys.index(one[s])+1,keys.index(one[t])+1) for s,t in permutations(group & numbered,2)
               if keys.index(one[s])+1==keys.index(one[t])}
        assert seq==({(84,85)} if group==common else set())
    print('independent adjacency and omission checks passed')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError
    audit()
    rights()
