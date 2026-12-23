from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E140/v1');r=load('data/metadata/E140_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['inputs'].items():assert sha(p)==h
z=load(O/'synthesis.json');p=Path(z['manuscript']);assert sha(p)==z['sha256'];text=p.read_text(encoding='utf-8');tables=load(O/'tables.json');cells=load(O/'numeric_cells.json');assert len(tables)==4 and len(cells)==47
for cell in cells:
 assert sha(cell['source'])==cell['source_sha256'];v=load(cell['source'])
 for k in cell['pointer']:v=v[k]
 expected=f'{v*100:.4f}%' if cell['formatter']=='percent4' else str(v);assert cell['value']==v and cell['rendered']==expected and tables[cell['table_index']]['rows'][cell['row_index']][cell['col_index']]==expected
for t in tables:
 block='|'+'|'.join(t['columns'])+'|\n|'+'|'.join(['---']*len(t['columns']))+'|\n'+'\n'.join('|'+'|'.join(row)+'|' for row in t['rows']);assert block in text
m=load('data/raw/E140_sources/otsu_crossref.json')['message'];assert m['DOI'].lower()=='10.1109/tsmc.1979.4310076' and m['author'][0]['family']=='Otsu' and m['volume']=='9' and m['issue']=='1' and m['page']=='62-66' and m['published']['date-parts']==[[1979,1]];d=load(O/'source_download.json');assert d['success'] and sha(d['local_path'])==d['sha256'] and not d['tls_verification_disabled'] and r['frozen_utc']<d['created_utc']<z['created_utc']
qs=op=0
for q in O.glob('web_*.json'):
 args=load(q)['args'];qs+=len(args.get('search_query',[]));op+=len(args.get('open',[]))+len(args.get('click',[]))
assert qs==2<=r['bounds']['queries'] and op==3<=r['bounds']['open_click'];a=load(O/'access_summary.json');assert a['metadata_downloads']==1<=r['bounds']['downloaded_metadata_records'] and not a['original_paper_read'];assert 'maximizing the variance between two classes' in load(O/'web_002.json')['result'];assert '## Plain-language explanation' in text and z['internal_only'] and z['no_novelty_or_translation'];links=0
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' in link:continue
 assert (p.parent/link.split('#')[0]).resolve().exists(),link;links+=1
assert load('results/E137/v1/summary.json')['old_exact_collisions']==3 and load('results/E137/v1/summary.json')['aspect_exact_collisions']==0
for arm in ['old','aspect']:assert not load('results/E139/v1/summary.json')[arm]['primary_transport_prediction_pass']
prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),tables=4,numeric_cells=47,figure_links=links,citation_metadata_fields=7,queries=qs,open_click=op,prior_manuscripts_unchanged=2,prior_unique_hash_checks=len(prior),no_new_model_or_corpus_statistics=True));print(load(O/'validation.json'))