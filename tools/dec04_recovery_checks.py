"""Replay checks on released historical grades and identity-blind wheel counts."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re

from tools.cross_book_pair_keys import controls
from tools.scanian_chapter_sensitivity import donor_index
from tools.scanian_copy_control import call
from tools.wheel_page_candidate import floor
from tools.wheel_page_survival import fixtures

RESULTS = Path('results/preparation')


def read(name):
    return json.loads((RESULTS / (name + '.json')).read_text(encoding='utf8'))


def check_wheel():
    fixtures()
    # Exhaust exceptions by individual observed positions on an invented
    # side. One exceptional introduction can supply later copies for free.
    names = [0, 1, 1, 2, 3]
    bounds = [2, 2, 1, 1, 0]
    rows = [['page', 1, i, 'sheet', h] for i,h in enumerate(bounds)]
    values = {tuple(r[:3]): v for r,v in zip(rows,names)}
    for c in (0,1,2):
        charges = []
        for fresh in combinations(set(names),c):
            for k in range(5):
                for introduced in combinations(set(names)-set(fresh),k):
                    if all(len(set(names[i:])-set(fresh)-set(introduced))<=h
                           for i,h in enumerate(bounds)):
                        charges.append(k)
        assert min(charges)==floor({'page':rows}, values, c)


def check_historical():
    controls()
    pilot,full = (read('cross_book_keys_'+s) for s in ('pilot','all'))
    assert all(full['known'][k]==v for k,v in pilot['known'].items())
    for v in full['known'].values():
        assert sum(v['bags']['tokens'].values())==4000
        assert sum(v['bags']['unseen_types'].values())<=sum(v['bags']['types'].values())
    for edition in ('simancas_cells','simancas_cells_geometry_corrected'):
        result = read(edition)
        assert len(result['rows'])==19
        for component in ('base','vowel','combined','atomic'):
            observed = Counter()
            for r in result['rows']:
                goal = r['gold']
                if component in ('base','vowel'):
                    goal = goal[int(component=='vowel')]
                value = r['proposed' if component=='combined' else component]
                observed['abstain' if value is None else 'correct' if value==goal else 'wrong']+=1
            assert observed==result['counts'][component]
    assert donor_index([1,2,3],[1,4,3],1)==1
    assert donor_index([1,2,3],[1,2,2,3],1) is None
    assert not call([1,None,3], [('a',[1,4,3]),('b',[1,2,3])])[2]
    chapter = read('scanian_census')
    for counts in [d['counts'] for d in chapter['windows'].values()]+[chapter['whole_line']]:
        assert sum(n for k,n in counts.items() if not k.startswith('absent_') and k!='right_and_refusal')==chapter['centers']
        assert sum(n for k,n in counts.items() if k.startswith('absent_'))+counts.get('unavailable',0)==chapter['centers']


def receipts():
    cache = Path('cache/dec04-source')
    archive = 'https://www.cultura.gob.es'
    urls = {
        'simancas.html':archive+'/cultura/areas/archivos/mc/archivos/ags/destacados/2022/clave-carta-cifrada-bib-stanislas-nancy.html',
        'loria.pdf':'https://www.loria.fr/wp-content/uploads/DOSSIER-DE-PRESSE_LETTRE-CHARLES-QUINT_VF.pdf',
        'danielsen.pdf':'https://tidsskrift.dk/danskestudier/article/download/146933/190100/322651',
        'runicus.xml':'https://clarino.uib.no/korpuskel-api/rest?command=download-document&session-id=null&no-login=true&corpus=menota&document-id=AM-28-8vo',
    }
    for url in re.findall(r'href="(/dam/[^"]+\.jpg)"',(cache/'simancas.html').read_text(encoding='utf8')):
        urls[url.rsplit('/',1)[1]]=archive+url
    assert len(urls)==9
    items=[]
    for filename,url in sorted(urls.items()):
        path=cache/filename
        items.append(dict(path=path.as_posix(),url=url,bytes=path.stat().st_size,
                          sha256=sha256(path.read_bytes()).hexdigest(),accessed='2026-12-04',
                          terms='CC BY-SA 4.0, v1.0' if filename=='runicus.xml' else
                                'Public institutional publication, local examination. No image redistribution.'))
    for edition in ('Arabic','English','Hebrew','Latin'):
        for book in ('GEN','LEV','NUM','DEU'):
            path=Path(f'results/E055/v1/{edition}_{book}_tokens.jsonl.gz')
            items.append(dict(path=path.as_posix(),sha256=sha256(path.read_bytes()).hexdigest(),
                              inherited_source='results/E053/v1/source_inventory.json'))
    path=RESULTS/'dec04_recovery_sources.json'
    path.write_text(json.dumps(items,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    check_wheel()
    check_historical()
    receipts()
    print('Historical, synthetic and source checks passed')
