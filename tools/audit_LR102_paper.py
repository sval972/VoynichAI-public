"""Independent mechanical source/readability/scope audit, not proof certification."""
from pathlib import Path
from datetime import datetime,timezone
import sys,re,hashlib,struct
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump

def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
checks=0
for name in ['preregistration','code_freeze','source_freeze','code_v2_freeze','code_v3_freeze','render_code_freeze','output_freeze_v2','audit_code_freeze_v2']:
    for p,h in load('data/metadata/LR102_'+name+'.json')['bindings'].items():
        assert digest(p)==h,p
        checks+=1
a=load('results/LR102/v1/acquisition_receipt.json')
assert a['get_attempts']==1 and a['status']==200 and a['PDF_admitted'] and not a['redirects_allowed']
raw=Path(a['body_path']).read_bytes();pdf=Path('literature/raw/LR102/tagger_author_v1.pdf').read_bytes()
assert raw==pdf and len(pdf)==389230 and pdf.startswith(b'%PDF-') and pdf.rstrip().endswith(b'%%EOF')
assert hashlib.sha256(pdf).hexdigest()=='47b849c99dd59dea87b0ba86db48bcbe37d08f7203d8a16ab2f772c790dedf55'
e=load('results/LR102/v1/extraction_receipt_v3.json');assert e['PDF_pages']==41 and len(e['pages'])==41
for n,row in enumerate(e['pages'],1):
    assert row['PDF_page_one_based']==n and digest(row['path'])==row['sha256']
    original=Path(row['path']).read_text(encoding='utf8')
    derived=Path(f'data/processed/LR102_paper_readability/page_{n:03d}.txt').read_text(encoding='utf8')
    assert derived=='\n'.join(re.sub(r'[ \t]+',' ',s).strip() for s in original.splitlines())+'\n'
    assert len(original.splitlines())==row['lines'] and sum(bool(s.strip()) for s in original.splitlines())==row['nonempty_lines']
v=load('results/LR102/v1/visual_view_receipt.json');renders=load('results/LR102/v1/render_receipt.json')
assert v['actual_view_calls']==6 and v['call_batches']==[[1,4],[20,21,30,39]]
assert [r['page'] for r in v['selected_pages']]==[1,4,20,21,30,39]
for r,s in zip(renders['pages'],v['selected_pages']):
    assert r['path']==s['path'] and digest(r['path'])==r['sha256']==s['sha256'] and s['views']==1
    png=Path(r['path']).read_bytes();assert png[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',png[16:24])==(1275,1650)
    assert r['command'][r['command'].index('-r')+1]=='150' and '-singlefile' in r['command']
read=load('results/LR102/v1/read_scope.json')
assert [r['page'] for r in read['text_read']]==[1,2,4]+list(range(19,41))
for r in read['text_read']:
    assert digest(r['path'])==r['sha256']
    assert r['nonempty_line_indices']==[i for i,s in enumerate(Path(r['path']).read_text(encoding='utf8').splitlines(),1) if s.strip()]
assert not read['whole_paper_read'] and not read['full_proof_verified'] and read['DCS_flag_semantics']=='UNKNOWN'
claims=load('results/LR102/v1/source_claims.json')['claims'];assert len(claims)==16
for c in claims:
    lines=Path(f"data/processed/LR102_paper_readability/page_{c['page']:03d}.txt").read_text(encoding='utf8').splitlines()
    assert c['line_indices']==[i for i,s in enumerate(lines,1) if c['anchor'] in s]
guards=sorted(Path('logs/storage_resume_2026_10_03').glob('LR102*_guard.json'))
for p in guards:
    g=load(p);assert g['stop_reason'] is None and not g['storage_events'],p
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,binding_checks=checks,PDF_bytes=len(pdf),extracted_pages=41,read_pages=25,visual_views=6,anchored_claims=16,guard_records=len(guards),scope='Independent mechanical recomputation of exact bytes, all 41 readability transforms, page anchors, PNG dimensions and bounded reading/view records. Manual reading attestations are not machine-verifiable, linguistic interpretation and proof are not certified. Selection deviation and failed tooling preserved.',no_new_GET_views_or_corpus=True)
dest=Path('results/LR102/v1/independent_audit.json');assert not dest.exists();dump(dest,out)
print(out)
