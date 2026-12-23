"""BnF Mandragore, historical catalogues only. See experiments/HERBAL_INSCRIPTION_CENSUS.md."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from unicodedata import normalize
from xml.etree import ElementTree as ET
import csv
import io
import re
import sys
import zipfile

NOTES = Path('literature/notes')
META = Path('literature/papers/BnF_Mandragore_202609_EAD.zip')
SPECS = [('17844','68839','4806',292,288,'btv1b8101768n'),
         ('17848','68842','4722',198,196,'btv1b104651858')]
CUES = set('alii alio dicitur dicunt est quam quidam vocant'.split())
ARMS = ('literal', 'prefix', 'direct')


def digest(s):
    return sha256(s.encode()).hexdigest()


def pinned(p, h):
    raw = p.read_bytes().replace(b'\r\n', b'\n')
    assert sha256(raw).hexdigest() == h
    return raw.decode('ascii')


def analyze(paragraphs, allowed):
    """No ordinal, shelfmark, location, or counterpart. Return candidate sets."""
    if not paragraphs or not paragraphs[0].startswith('Inscription :'):
        return 'missing' if not paragraphs else 'other', set(), set(), set()
    if any(not s.startswith('Notes :') for s in paragraphs[1:]):
        return 'conflict', set(), set(), set()
    raw = paragraphs[0].partition(':')[2]
    t = normalize('NFC', normalize('NFC', raw).casefold()).split()
    if t[:1] in (['herba'], ['erba']):
        t = t[1:]
    parts = set()
    for j in range(1, len(t)):
        if not all(x.isalpha() for x in t[:j]):
            break
        tail = ' '.join(t[j:])
        if tail == '...' or (t[j] in CUES and
                             all(x.isalpha() for x in tail.removesuffix('...').split())):
            parts.add(digest(' '.join(t[:j])))
    desc = ' '.join(t)
    if not desc:
        status = 'empty'
    elif any(k in desc for k in '?[]()'):
        status = 'doubt'
    elif '/' in desc:
        status = 'multiple'
    elif '...' in desc:
        status = 'ellipsis'
    elif not all(k.isalpha() for k in t):
        status = 'punctuation'
    elif set(t) & CUES:
        status = 'discourse'
    else:
        status = 'complete'
    direct = {digest(desc)} if status == 'complete' else set()
    full = direct & allowed
    return status, full, full | (parts & allowed), direct


def audit_parse(p, allowed):
    """Independent regex parse with string equality for the direct audit."""
    if (not p or not p[0].startswith('Inscription :') or
            any(not s.startswith('Notes :') for s in p[1:])):
        return set(), set(), set()
    s = normalize('NFC', normalize('NFC', p[0][13:]).casefold())
    s = re.sub(r'^(herba|erba)(?: |$)', '', ' '.join(s.split()))
    word = r'[^\W\d_]+'
    clause = r'\b(?:alii|alio|dicitur|dicunt|est|quam|quidam|vocant)\b'
    direct = {s} if re.fullmatch(word+r'(?: '+word+r')*', s) and not re.search(clause, s) else set()
    primary = {digest(x) for x in direct} & allowed
    extra = set()
    for m in re.finditer(' ', s):
        head, tail = s[:m.start()], s[m.end():]
        if (re.fullmatch(word+r'(?: '+word+r')*', head) and
            (tail == '...' or re.fullmatch(clause+r'(?: '+word+r')*(?:\.\.\.)?', tail))):
            extra.add(digest(head))
    return primary, primary | (extra & allowed), direct


def tests():
    h = {digest(s) for s in ('test minor','test','é')}
    for s, expect in [('herba test minor',(1,1,1)), ('Erba Test major',(0,0,1)),
                      ('test...',(0,0,0)), ('test ...',(0,1,0)),
                      ('test est bina...',(0,1,0)), ('test (?)',(0,0,0)),
                      ('herba herba test',(0,0,1)), ('test / minor',(0,0,0)),
                      ('E\u0301',(1,1,1))]:
        p = ['Inscription : '+s]
        a, b, c = analyze(p, h)[1:]
        assert tuple(map(len, (a,b,c))) == expect
        d, e, f = audit_parse(p,h)
        assert (a,b,c) == (d,e,set(map(digest,f)))


def decisions(keys):
    assert sha256(META.read_bytes()).hexdigest() == '689b61eef657b3210a2720b8de7d391afaabcc5c31f37ab3e701828099bd6dac'
    with zipfile.ZipFile(META) as z:
        nodes, raw = [], []
        for _, fid, te, count, expected, _ in SPECS:
            tree = ET.fromstring(z.read('Mandragore/Latin/FRBNFEAD0000'+fid+'.xml'))
            block, = tree.findall(".//c[@id='mdgte"+te+"']")
            book = block.findall('c')
            assert len(book) == count
            para = []
            for n in book:
                assert len(n.findall('scopecontent')) <= 1
                assert not n.findall('scopecontent/p/*')
                para.append([' '.join(s.text.split()) for s in n.findall('scopecontent/p')])
            assert sum(bool(p) and p[0].startswith('Inscription :') for p in para) == expected
            nodes.append(book)
            raw.append(para)
    allowed = set(keys)
    out = [[analyze(p, allowed) for p in b] for b in raw]
    ref = [[audit_parse(p, allowed) for p in b] for b in raw]
    for i, b in enumerate(out):
        for j, (_,a,c,d) in enumerate(b):
            x,y,z = ref[i][j]
            assert (a,c,d) == (x,y,set(map(digest,z)))
    links = {}
    freq = Counter(keys)
    for k, arm in enumerate(ARMS):
        hits = [defaultdict(list),defaultdict(list)]
        for b in (0,1):
            for j, row in enumerate(out[b]):
                for h in row[k+1]:
                    hits[b][h].append(j)
        accepted = []
        for b in (0,1):
            unique = {h:jj[0] for h,jj in hits[b].items()
                      if len(jj)==1 and len(out[b][jj[0]][k+1])==1 and (k==2 or freq[h]==1)}
            other = {}
            for j, row in enumerate(ref[b]):
                if len(row[k]) == 1:
                    value, = row[k]
                    if (k==2 or keys.count(value)==1) and sum(value in v[k] for v in ref[b])==1:
                        other[value if k<2 else digest(value)] = j
            assert unique == other
            accepted.append(unique)
        links[arm] = hits, accepted
    return nodes, raw, out, links


def locate(nodes, raw):
    table = pinned(NOTES/'BNF_HERBAL_LOCATORS_20261218.tsv',
                   'de8ba435967893b88f6a377489fb2907c1bd37d5d91cfee4a66308e76013c67e')
    rows = list(csv.DictReader(io.StringIO(table), delimiter='\t'))
    loc = []
    for b, (ms, _, _, count, _, scan) in enumerate(SPECS):
        lookup = {}
        for r in rows:
            if r['shelfmark'] != 'Latin '+ms:
                continue
            for side,field in enumerate(('recto_UD','verso_UD')):
                for ark in r[field].split(','):
                    if ark == '-':
                        continue
                    uid = re.fullmatch(r'ark:/12148/cgfbt(\d+)[a-z0-9]',ark)[1]
                    assert uid not in lookup
                    lookup[uid] = 2*int(r['leaf'])+side
        assert len(lookup)==count
        book = []
        for j, n in enumerate(nodes[b]):
            i = lookup.pop(n.get('id').removeprefix('mdgud'))
            assert n.findtext('did/unitid')=='f. '+face(i)
            assert n.find('dao').get('href').split('/')[2] == scan
            plant = ''.join(n.find('did/unittitle').itertext()).strip().startswith('Flore :')
            book.append((i, plant, any(p.startswith('Notes :') for p in raw[b][j]),n.get('id')))
        assert not lookup
        loc.append(book)
    return loc


def face(i):
    return str(i//2) + 'rv'[i%2]


def clean(book):
    width = Counter(v[0] for v in book)
    return {v[0] for v in book if width[v[0]]==1 and v[1] and not v[2]}


def opportunities(arm, keys, links, loc, out):
    hits, accepted = links[arm]
    common = accepted[0].keys() & accepted[1].keys()
    masks = list(map(clean,loc))
    positions = [{h: loc[b][j][0] for h,j in a.items()} for b,a in enumerate(accepted)]
    good = [{h for h,i in pos.items() if i in masks[b]} for b,pos in enumerate(positions)]
    both = good[0] & good[1]
    print(arm, 'common before/after geometry',len(common),len(both))
    for b in (0,1):
        tally = Counter(map(len, hits[b].values()))
        print(SPECS[b][0], 'hit records, hit keys, repeated keys, unique, clean, added-prefix candidates, ambiguous',
              sum(bool(r[ARMS.index(arm)+1]) for r in out[b]),len(hits[b]),
              sum(tally.values())-tally[1],len(accepted[b]),len(good[b]),
              sum(bool(r[2]-r[1]) for r in out[b]) if arm=='prefix' else 0,
              sum(len(r[ARMS.index(arm)+1])>1 for r in out[b]))
    if arm!='direct':
        for group in (common,both,*good):
            starts = [(x,y) for x,y in zip(keys,keys[1:]) if x in group and y in group]
            print('adjacent slots, per-book +1,-1,abs>1',len(starts),
                  [tuple(sum(pred(pos[y]-pos[x]) for x,y in starts)
                         for pred in (lambda n:n==1,lambda n:n==-1,lambda n:abs(n)>1))
                   if group <= set(pos) else '-' for pos in positions])
        universe = list(zip(keys, keys[1:]))
    else:
        by_face = {i:h for h,i in positions[1].items() if h in both}
        universe = [(h,by_face[i+1]) for i,h in by_face.items() if i+1 in by_face]
    source, target = positions
    edges = [(x,y) for x,y in universe if x in both and y in both]
    adjacent = [(x,y) for x,y in edges if target[y]-target[x]==1]
    actual = [(x,y) for x,y in adjacent if target[x]%2==0]
    gaps = Counter()
    for x,y in actual:
        delta = source[y]-source[x]
        gaps['rv' if delta==1 and not source[x]%2 else 'turn' if delta==1 else
             'reverse' if delta==-1 else 'gap+' if delta>1 else 'gap-'] += 1
    print('query next, actual rv, source breakdown',len(adjacent),len(actual),sorted(gaps.items()))
    if arm=='direct':
        for b, pos in enumerate(positions):
            print('shared clean next edges on side',b,sum(pos[h]+1 in {pos[q] for q in both} for h in both))
    blocks = {(target[x],source[x]) for x,y in actual if source[y]==source[x]+1}
    # Independent reverse lookup from each physical verso, with no list adjacency assumed.
    inverse = [{p[h]:h for h in both} for p in positions]
    audit = set()
    for t,y in inverse[1].items():
        if t%2 and t-1 in inverse[1]:
            x = inverse[1][t-1]
            if arm!='direct' and keys.index(x)+1!=keys.index(y):
                continue
            if inverse[0].get(source[y]-1)==x:
                audit.add((t-1,source[y]-1))
    assert audit == blocks
    named = {source[x] for x in good[0]}
    leaves = lambda q: {(b,i//2) for b in range(2) for i in (q[b],q[b]+1)}
    assert len(blocks)<=18, 'cap on subset enumeration'
    import itertools
    disjoint = max(len(ss) for j in range(len(blocks)+1) for ss in itertools.combinations(blocks,j)
                   if sum(len(leaves(q)) for q in ss)==len(set().union(*map(leaves,ss))))
    controls = Counter((i-1 in masks[0],i+2 in masks[0],i-1 in named,i+2 in named) for _,i in blocks)
    print('blocks (17848 front,17844 start)',[(face(t),face(s)) for t,s in sorted(blocks)],
          'leaves query/source',len(blocks),len({k//2 for _,i in blocks for k in (i,i+1)}),
          'disjoint',disjoint,'minus1/plus2 clean then named',sorted(controls.items()))
    return both,blocks


def main():
    if not __debug__ or sys.argv[1:] not in ([], ['--write']):
        raise ValueError
    tests()
    keys = pinned(NOTES/'NEAL98_TITLE_KEYS_20261218.sha256',
                  '4d1b6a9252fc10e791f74e6ae74fc1c5eb44907f4bb0a36f5bea08b5949fe3b1').splitlines()
    assert len(keys)==98
    print('list distinct',len(set(keys)))
    nodes, raw, out, links = decisions(keys)
    loc = locate(nodes, raw)
    masks = list(map(clean,loc))
    for b, book in enumerate(loc):
        print(SPECS[b][0],sorted(Counter(r[0] for r in out[b]).items()),
              'note, clean sides',sum(v[2] for v in book),len(masks[b]))
    data = {arm:opportunities(arm,keys,links,loc,out) for arm in ARMS}

    def describe(h, arm, b):
        hits, accept = links[arm]
        if h not in hits[b]:
            return '-'
        if h not in accept[b]:
            return 'ambiguous'
        i = loc[b][accept[b][h]][0]
        return face(i) + ('' if i in masks[b] else '!')

    slots = ['slot\tliteral44\tliteral48\tprefix44\tprefix48']
    for n,h in enumerate(keys,1):
        slots.append('\t'.join([str(n)]+[describe(h,a,b) for a in ARMS[:2] for b in (0,1)]))
    rows = ['ms\tface\tunit\tstatus\tnote\tclean_side\tliteral_slots\tprefix_slots\tdirect_count_here\tdirect_other_face']
    for b,book in enumerate(loc):
        for i,_,note,uid,j in sorted(v+(j,) for j,v in enumerate(book)):
            status,lit,pre,direct = out[b][j]
            def ids(hs):
                return ','.join(str(k) for k,h in enumerate(keys,1) if h in hs) or '-'
            hits,accept = links['direct']
            h = next(iter(direct),None)
            other = describe(h,'direct',1-b) if h in accept[b] else '-'
            rows.append('\t'.join([SPECS[b][0],face(i),uid,status,str(int(note)),str(int(i in masks[b])),
                                   ids(lit),ids(pre),str(len(hits[b].get(h,()))),other]))
    for name, lines in [('SLOTS',slots),('RECORDS',rows)]:
        p = NOTES/('HERBAL_TITLE_'+name+'_20261218.tsv')
        payload = ('\n'.join(lines)+'\n').encode('ascii')
        if sys.argv[1:]:
            with p.open('xb') as f:
                f.write(payload)
        assert p.read_bytes().replace(b'\r\n',b'\n')==payload
        print(name,sha256(payload).hexdigest())


if __name__ == '__main__':
    main()
