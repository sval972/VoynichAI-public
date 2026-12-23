from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E157/v1');r=load('data/metadata/E157_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['inputs'].items():assert sha(p)==h
P=Path('papers/image_controls/v0.3/manuscript.md');text=P.read_text(encoding='utf-8');assert '## Plain-language explanation' in text and 'Internal methods note, version 0.3' in text and 'Unpublished' in text;cells=load(O/'numeric_cells.json');tables=load(O/'tables.json');assert len(cells)==92 and len(tables)==4
for c in cells:
 assert sha(c['source'])==c['source_sha256'];v=load(c['source'])
 for k in c['selector']:v=v[k]
 assert c['value']==v;display=f'{v:.2%}' if c['format']=='percent' else str(v);assert c['display']==display;table=next(t for t in tables if t['table']==c['table']);lines=table['block'].splitlines();headers=lines[2].strip('| ').split(' | ');column=headers.index(c['column']);row=next(line for line in lines if line.startswith('| '+c['row']+' |'));assert row.strip('| ').split(' | ')[column]==display
for t in tables:assert t['block'] in text
links=re.findall(r'\]\(([^)]+)\)',text);local=0
for target in links:
 if '://' in target:continue
 assert (P.parent/target).resolve().is_file();local+=1
# Independently check selected provenance and scope claims against frozen records.
m153=load('results/E153/v1/summary.json');m154=load('results/E154/v1/summary.json');m156=load('results/E156/v1/summary.json');ex=load('data/metadata/E153_exposure.json');assert m153['paired_source_fit_beam32']['edit_errors']==141 and m153['paired_source_fit_beam32']['target_codepoints']==671 and len(ex['fit_indices'])==42 and len(ex['old_development_indices'])==23;assert m154['paired_beam32']['edit_errors']==554 and m154['paired_beam32']['target_codepoints']==681 and m154['ready_rows']==34 and m154['excluded_rows']==16 and not m154['stronger_readiness_marker_pass'] and not m154['source2_used_for_training'];assert m156['unique_pixel_hashes']==52 and m156['white_nonempty_outputs']==0 and not m156['primary_refusal_prediction_pass'];assert 'CER <= 50% readiness' in text and 'computationally closed' in text and 'no source2label influenced training' in text.lower() and 'not historically pristine text validation' in text and 'CER is undefined' in text and 'No statistical population confidence' in text
freeze=load('results/E153/v1/final_model_freeze.json');acq=load('results/E154/v1/acquisition.json');assert freeze['created_utc']<load('data/metadata/E154_preregistration.json')['frozen_utc']<acq['started_utc'];assert r['frozen_utc']<load(O/'synthesis.json')['created_utc'] and sha(P)==load(O/'synthesis.json')['sha256'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),numeric_cells_verified=92,table_blocks_verified=4,local_links_verified=local,earlier_manuscripts_pinned_unchanged=5,source1FIT_role_expansion_and_source2_freeze_chronology_checked=True,failed_endpoints_retained=True,prior_unique_hash_checks=len(prior),new_native_data=False,model_fitted=False,internal_unpublished=True));print(load(O/'validation.json'))
