"""Admission of the externally catalogued Welsh ogam stones. No decoder or scores."""
from hashlib import sha256
from pathlib import Path
import json
import re
import unicodedata
import xml.etree.ElementTree as ET

RAW = Path('cache/dec04-source')
RESULT = Path('results/preparation')
CHAPTER_SHA = '1725e0f332c4d15e29ca733eee91ab0d08fadafaa70adee0cd0252fda57ba31c'
UNCERTAIN = {'gap', 'supplied', 'unclear', 'choice', 'app', 'del', 'damage',
             'lost', 'surplus', 'expan', 'corr', 'reg', 'abbr'}
DISCOVERY = {'st dogmaels', 'clydau', 'llanfaelog', 'llywel', 'defynnog'}


def norm(s):
    base = unicodedata.normalize('NFKD', s.casefold())
    return ' '.join(''.join(c for c in base if not unicodedata.combining(c)).split())


def inner(node):
    return ''.join(node.itertext())


def table(root, script):
    editions = root.findall(f'.//div[@type="edition"][@subtype="{script}"]')
    if len(editions) != 1:
        return None
    edition = editions[0]
    # A separate display list and the editorial romanisation of ogam supply no inscription.
    blocks = [ab for ab in edition.iter('ab') if ab.get('type') != 'list']
    names = []
    for ab in blocks:
        for n in ab.iter('name'):
            chars = [c for c in inner(n) if not c.isspace()]
            plain = all(0x1681 <= ord(c) <= 0x169a for c in chars) if script=='ogham' else all(c.isascii() and c.isalpha() for c in chars)
            names.append((n.get('nymRef',''), bool(chars) and plain and not any(e.tag in UNCERTAIN for e in n.iter())))
    return dict(names=names, damage=any(e.tag in UNCERTAIN for ab in blocks for e in ab.iter()),
                explicit_latin=any(e.get('{http://www.w3.org/XML/1998/namespace}lang','').split('-')[0]=='la' for e in edition.iter()))


def records():
    assert sha256((RAW/'ogham-stifter-white.pdf').read_bytes()).hexdigest() == CHAPTER_SHA
    chapter = norm((RAW/'ogham-chapter-text.txt').read_text(encoding='utf8'))
    docs = []
    sources = json.loads((RESULT/'ogam_epidoc_sources.json').read_bytes())
    for entry in sources['files']:
        data = (RAW/'ogham-wales'/entry['name']).read_bytes()
        assert sha256(data).hexdigest() == entry['sha256']
        assert entry['licences'] == ['https://creativecommons.org/licenses/by/4.0/']
        root = ET.fromstring(data)
        for elem in root.iter():
            elem.tag = elem.tag.split('}')[-1]
        site = next(norm(inner(e)).split(' (')[0] for e in root.findall('.//origPlace/placeName')
                    if e.get('type') in ('parish', 'townland'))
        places = [site] + [norm(inner(e)) for e in root.findall('.//origPlace//placeName')
                           if e.get('type') not in ('county','country')]
        aliases = [norm(inner(e)).lstrip('#') for e in root.findall('.//div[@subtype="roman"]//name')]
        exposed = site in DISCOVERY or any(len(n)>=4 and re.search(r'\b'+re.escape(n)+r'\b',chapter)
                                           for n in places+aliases)
        assert root.find('.//objectType[@key="monument"]') is not None
        docs.append(dict(id=entry['name'][:-4], site=site, exposed=exposed,
                         ogham=table(root,'ogham'), roman=table(root,'roman'),
                         apparatus_readings=len(root.findall('.//app/rdg'))))
    exposed_sites = {d['site'] for d in docs if d['exposed']}
    for d in docs:
        digest = sha256(('ogam-20261204/'+d['site']).encode()).digest()
        d['held'] = d['site'] not in exposed_sites and digest[0]%2 == 1
    return docs


def refs(d):
    return {k for script in ('ogham','roman') if d[script] for k,_ in d[script]['names'] if k}


def census():
    docs = records()
    both = [d for d in docs if d['ogham'] and d['roman']]
    fit = [d for d in both if not d['held']]
    held = [d for d in both if d['held']]
    seen = set().union(*(refs(d) for d in fit))
    out = []
    for d in docs:
        row = {key:d[key] for key in ('id','site','held','exposed','apparatus_readings')}
        for script in ('ogham','roman'):
            ed = d[script]
            row[script] = None if ed is None else dict(names=len(ed['names']), clear=sum(ok for _,ok in ed['names']),
                    damage=ed['damage'], keyed=sum(bool(k) for k,_ in ed['names']))
        if d in held:
            other_refs=set().union(*(refs(s) for s in held if s!=d))
            row['shared_reference_with_fit'] = bool(seen & refs(d))
            row['shared_reference_with_other_held'] = bool(other_refs & refs(d))
            roman,ogham=d['roman']['names'],d['ogham']['names']
            row['clean_same_ref_opportunities'] = sum(clear and bool(k) and (k,True) in ogham for k,clear in roman)
            row['uncensored_same_ref_offers'] = sum(bool(k) and k in {v for v,_ in ogham} for k,_ in roman)
            row['same_name_count_wrong_sites'] = sum(s['site']!=d['site'] and not refs(s)&refs(d)
                               and len(s['roman']['names'])==len(roman) for s in held)
        out.append(row)
    return dict(stones=len(docs), two_scripts=len(both), explicit_latin=sum(d['roman']['explicit_latin'] for d in both),
                fit_stones=len(fit), fit_sites=len({d['site'] for d in fit}), held_stones=len(held),
                held_sites=len({d['site'] for d in held}), held_roman_names=sum(len(d['roman']['names']) for d in held),
                held_ogam_names=sum(len(d['ogham']['names']) for d in held),
                clear_held_ogam_names=sum(ok for d in held for _,ok in d['ogham']['names']),
                named_fit_intersections=sum(len({k for k,ok in d['ogham']['names'] if k and ok}
                                               & {k for k,ok in d['roman']['names'] if k and ok}) for d in fit),
                eligible_same_ref=sum(r.get('clean_same_ref_opportunities',0) for r in out), roster=out)


if __name__ == '__main__':
    control = ET.fromstring('''<root><div type="edition" subtype="ogham"><ab>
      <name nymRef="#a">&#x1681;</name><name nymRef="#b"><unclear>&#x1682;</unclear></name>
      </ab><ab type="list"><name>editorial</name></ab></div>
      <div type="edition" subtype="transliteration"><ab><name>AB</name></ab></div></root>''')
    assert table(control,'roman') is None
    assert table(control,'ogham')['names'] == [('#a',True),('#b',False)]
    result=census()
    (RESULT/'ogam_span_admission.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print({k:v for k,v in result.items() if k!='roster'})
