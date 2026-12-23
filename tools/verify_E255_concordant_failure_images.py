from pathlib import Path
from hashlib import sha256
import sys,subprocess
from PIL import Image
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
O=Path('results/E255/v1');reg=load('data/metadata/E255_preregistration.json');freeze=load('data/metadata/E255_case_freeze.json');assert sha(freeze['selection'])==freeze['selection_sha256'] and sha(O/'eligible_frame.jsonl.gz')==freeze['frame_sha256'] and freeze['before_pixel_review']
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
q=subprocess.run([sys.executable,'-m','unittest','tests.test_concordant_image_selection'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 11 tests' in q.stderr,(q.stdout,q.stderr)
allrows=readgz('results/E253/v1/identical_line_token_diagnoses.jsonl.gz');lines=readgz('results/E253/v1/line_concordance.jsonl.gz');cases=load(O/'selection.json');images={r['page']:r for r in load('data/metadata/image_pilot_manifest.json')['images']};split=load('data/metadata/folio_split.json');frame=[]
def ident(r):x=r['left_reference']['input_row'];return x['page']+'|'+x['locus_id']+'|'+str(x['token_index'])
def ranking(r):return sha256(('E255-v1|'+ident(r)).encode('utf-8')).hexdigest()
for r in allrows:
    if r['left_reference']['input_row']['page'] in reg['pages']:frame.append(dict(event_id=ident(r),rank=ranking(r),known_failure=r['diagnoses']['v2']['category'] in ('KNOWN_CHARACTERS_BLOCKED_AT_START','KNOWN_CHARACTERS_DEAD_END'),row=r))
assert frame==readgz(O/'eligible_frame.jsonl.gz');assert [c['page'] for c in cases]==reg['pages'];expected=[]
for page in reg['pages']:
    options=[r for r in frame if r['row']['left_reference']['input_row']['page']==page and r['known_failure']];failure=min(options,key=lambda r:(r['rank'],r['row']['left_reference']['input_row']['locus_id'],r['row']['token_index']))['row'] if options else None;control=None
    if failure is not None:
        loc=failure['left_reference']['input_row']['locus_id'];eligible=[r['row'] for r in frame if r['row']['left_reference']['input_row']['page']==page and r['row']['left_reference']['input_row']['locus_id']==loc and r['row']['diagnoses']['v2']['category']=='SUPPORTED'];control=min(eligible,key=lambda r:(abs(r['token_index']-failure['token_index']),r['token_index'])) if eligible else None
    g=[g for g,v in split.items() if page in v['pages']];assert len(g)==1 and split[g[0]]['split']=='train';expected.append(dict(page=page,folio_group=g[0],image_metadata=images[page],slots=[dict(kind=k,event_id=None if r is None else ident(r),row=r,line=None if r is None else lines[r['line_index']]) for k,r in (('failure',failure),('control',control))]))
assert cases==expected;overviews=load(O/'overviews.json');assert len(overviews)==3
for r in overviews:
    m=images[r['page']];assert sha(r['source'])==r['source_sha256']==m['sha256'];original=Image.open(r['source']);assert list(original.size)==m['dimensions'];saved=Image.open(r['path']);assert sha(r['path'])==r['sha256'];np.testing.assert_array_equal(np.asarray(saved),np.asarray(original.resize(tuple(r['dimensions']),Image.Resampling.LANCZOS)))
crops=load(O/'crop_manifest.json');assert len(crops)==7
for page in reg['pages']:assert sum(r['page']==page for r in crops)<=3
for r in crops:
    m=images[r['page']];assert r['source']==m['local_path'] and sha(r['source'])==r['source_sha256']==m['sha256'] and sha(r['path'])==r['sha256'];original=Image.open(r['source']);saved=Image.open(r['path']);box=r['box_xyxy'];assert 0<=box[0]<box[2]<=original.width and 0<=box[1]<box[3]<=original.height;np.testing.assert_array_equal(np.asarray(saved),np.asarray(original)[box[1]:box[3],box[0]:box[2]])
a=load(O/'visual_annotations.json');assert a['source_guided'] and a['prior_training_image_and_text_exposure'] and a['no_independent_paleographic_or_semantic_adjudication'] and a['no_table_or_transcription_edits'];assert len(a['cases'])==3
for c,r in zip(cases,a['cases']):
    assert r['page']==c['page'] and r['failure_id']==c['slots'][0]['event_id'] and r['control_id']==c['slots'][1]['event_id'];assert r['failure_source_reading']==c['slots'][0]['row']['left_reference']['input_row']['token'] and r['control_source_reading']==c['slots'][1]['row']['left_reference']['input_row']['token']
    assert set(r['evidence_crops']+r.get('failed_localization_crops',[]))=={c['page']+'_'+x['name'] for x in crops if x['page']==c['page']}
operational=sum(r['candidate_localized'] for r in a['cases'])>=2;assert a['operational_target_at_least_two_localized']==operational and a['unresolved_physical_readings_preserved'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=11,independent_selection_frame_rows=len(frame),planned_slots=6,pages=3,exact_original_pixel_crops=7,retained_failed_localization_crops=2,overviews_presentation_only=3,original_images_unchanged=True,operational_source_guided_coverage=operational,visual_judgments_not_independently_validated=True,annotation_sha256=sha(O/'visual_annotations.json'),prior_unique_hash_checks=len(prior)));print(dict(status='audited',cropped_rectangles=7,source_guided_only=True))
