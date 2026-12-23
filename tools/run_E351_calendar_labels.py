from pathlib import Path
import sys,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.run_anchor_transcription import select_pages
from tools.E351_label_readiness import paired_inventory
from src.corpus.ivtff import parse_ivtff,folio_group
reg=load('data/metadata/E351_preregistration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
suite=unittest.defaultTestLoader.discover('tests',pattern='test_E351_label_readiness.py'); tested=unittest.TextTestRunner(verbosity=1).run(suite); assert tested.wasSuccessful() and tested.testsRun==12
O=Path('results/E351/v1'); assert not O.exists(); O.mkdir(parents=True)
dump(O/'fixtures.json',dict(tests=tested.testsRun,failures=len(tested.failures),errors=len(tested.errors)))
split=load('data/metadata/folio_split.json'); ledger=[]
for source,path in (('ZL','data/raw/transcriptions/ZL3b-n.txt'),('IT','data/raw/transcriptions/IT2a-n.txt')):
    chosen=select_pages(Path(path).read_text(encoding='utf-8-sig'),reg['allowed_pages'])
    for page in reg['allowed_pages']:
        assert split[folio_group(page)]['split']=='train'
        text,pos=chosen[page]; rows,_=parse_ivtff(text,source,sha(path))
        for r in rows:
            assert r['split']=='train' and r['page']==page
            r['source_line_start']=pos[r['source_line_start']-1]; r['source_line_end']=pos[r['source_line_end']-1]; ledger.append(r)
expected=load('results/E349/v1/shared_locus_records.json'); assert len(expected)==reg['expected_shared_records']
pairs=paired_inventory(ledger,expected); assert len(pairs)==reg['expected_shared_Lz']
dump(O/'selected_page_line_ledger.json',ledger); dump(O/'paired_label_ledger.json',pairs)
by_page={p:dict(labels=sum(r['page']==p for r in pairs),both_clear_single=sum(r['page']==p and r['both_clear_single'] for r in pairs),clear_equal=sum(r['page']==p and r['clear_equal'] for r in pairs),categories=dict(collections.Counter(r['category'] for r in pairs if r['page']==p))) for p in reg['allowed_pages']}
n=len(pairs); clear=sum(r['both_clear_single'] for r in pairs); equal=sum(r['clear_equal'] for r in pairs)
g3=clear*10>=9*n; g4=equal*5>=4*n
summary=dict(shared_Lz=n,selected_raw_records=len(ledger),physical_groups=['f71','f72'],pages=by_page,both_clear_single=clear,clear_equal=equal,categories=dict(collections.Counter(r['category'] for r in pairs)),gates=dict(G1='PASS',G2='PASS',G3='PASS' if g3 else 'FAIL',G4='PASS' if g4 else 'FAIL'),joint_readiness=g3 and g4,alphabets_separate=['Eva-','EvaT'],no_physical_or_semantic_identity=True,protected_content_not_parsed=True)
dump(O/'summary.json',summary); print({k:summary[k] for k in ('shared_Lz','both_clear_single','clear_equal','gates')})
