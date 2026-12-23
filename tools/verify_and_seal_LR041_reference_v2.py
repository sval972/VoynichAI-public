from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urljoin,urlsplit,urlunsplit
import sys,re,html
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/LR041_scope_registration.json');amend=load('data/metadata/LR041_discovery_amendment.json')
verify_bindings(reg['bindings']);verify_bindings(amend['bindings'])
for tag in ('LR041_advertised_metadata_v1','LR041_base_folio_metadata_v1'):check_guard(tag)
raws=['literature/raw/LR041_web_call'+str(i)+'.json' for i in range(1,8)]
for p in raws:assert isinstance(load(p),str)
assert 'MS M.873' in load(raws[1]) and 'Latin, French, Italian' in load(raws[1])
assert '403' in load(raws[2]) and '/notfound' in load(raws[6])
m1=load('literature/raw/LR041/advertised_thumbnail_metadata_request.json');m2=load('literature/raw/LR041/first_folio_metadata_request.json')
assert m1['status']==m2['status']==200 and m1['image_requests']==m2['image_requests']==0 and m1['retries']==m2['retries']==0
h1='literature/raw/LR041/advertised_thumbnail_metadata.html';h2='literature/raw/LR041/first_folio_metadata.html'
assert sha(h1)==m1['sha256'] and sha(h2)==m2['sha256']
t1=Path(h1).read_text(encoding='utf8');t2=Path(h2).read_text(encoding='utf8')
base=re.search(r'<base href="([^"]+)"',t1).group(1)
anchors=re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(?:<img[^>]*><br>)?\s*M\.873 fol\. 1r\s*</a>',t1)
assert anchors==['../manuscript/page/1/159345'] and base=='http://ica.themorgan.org/manuscript'
resolved=urljoin(base,anchors[0]);assert resolved==m2['base_resolved_url']
parts=urlsplit(resolved);tls=urlunsplit(('https',parts.netloc,parts.path,parts.query,parts.fragment))
assert tls==m2['requested_url']==m2['final_url']=='https://ica.themorgan.org/manuscript/page/1/159345'
base2=re.search(r'<base href="([^"]+)"',t2).group(1)
image=re.search(r"<img src='(icaimages/8/m873\.001r\.jpg)'",t2).group(1)
image_url=urljoin(base2,image);assert image_url=='https://ica.themorgan.org/icaimages/8/m873.001r.jpg'
assert 'HERBA DE Q(UI) FIT ALOEN' in t2 and 'LIGNUM ALOE' in t2 and 'M.873 fol. 1r' in t2
extracted=Path('literature/raw/LR041/first_folio_extracted_text.txt').read_text(encoding='utf8')
assert 'HERBA DE Q(UI) FIT ALOEN' in extracted and 'LIGNUM ALOE' in extracted
R=Path('results/LR041/v1');assert not R.exists();R.mkdir(parents=True)
summaries={
'catalogue_search':'The institution identifies MS M.873 as Compendium Salernitanum, northern Italy, possibly Venice,1350–1375, with Latin/French/Italian content and488drawings. Catalogue metadata has not been verified from handwriting. The direct object page returned403.',
'index':'The accessible institutional manuscript index lists M.873, Italy,1350–1375 and an advertised image route. The thumbnail listing begins with folio1r. Earlier returned MS B.44 had no advertised images.',
'folio':'Folio1r metadata supplies a botanical entry and a separate scene with Latin inscriptions. Parenthetic expansion belongs to catalogue transcription, not certified visible glyphs. The facsimile image route is advertised; no pixels were fetched or inspected.'}
assert all(len(s.split())<=reg['source_summary_word_cap'] for s in summaries.values())
quotes=['HERBA DE Q(UI) FIT ALOEN','LIGNUM ALOE'];assert sum(len(s.split()) for s in quotes)==7<=reg['source_quote_word_cap']
dump(R/'source_summary_accounting.json',dict(summaries={k:dict(text=s,words=len(s.split())) for k,s in summaries.items()},folio_quotes=quotes,folio_quote_words=7,no_modern_taxon_identification=True))
dump(R/'selected_reference.json',dict(item='MS M.873',title='Compendium Salernitanum',catalogue_url='https://www.themorgan.org/manuscript/159345',catalogue_language_metadata=['Latin','French','Italian'],catalogue_date_metadata='1350-1375',folio='M.873 fol. 1r',folio_metadata_url=tls,folio_html_sha256=sha(h2),document_base_href=base2,literal_image_src=image,advertised_primary_image_url=image_url,image_not_requested_or_viewed=True,supplied_inscriptions=quotes,source_metadata_not_ink_truth=True,not_voynich_crib=True))
dump(R/'validation.json',dict(status='pass',predictions=dict(P1='PASS',P2='PASS',P3='PASS'),gate_scope='Advertised institutional source readiness only',actual_budgets=dict(queries=2,web_opens_clicks=4,finds=1,ordinary_metadata_requests=2,image_requests=0,image_views=0),budgets_closed=True,original_failure_and_explicit_amendment_preserved=True,html_base_not_guessed_path=True,no_native_or_dictionary_input=True))
report='reports/LR041_MEDIEVAL_BOTANICAL_REFERENCE_READINESS_REPORT.md'
assert all('**'+x+'.**' in Path(report).read_text(encoding='utf8') for x in ('Question','Approach','Findings','Limitations','Next step'))
bindings={**reg['bindings'],**amend['bindings']}
for p in ('data/metadata/LR041_scope_registration.json','data/metadata/LR041_discovery_amendment.json'):bindings[p]=sha(p)
extras=raws+[p.as_posix() for p in Path('literature/raw/LR041').glob('*') if p.is_file()]+['literature/notes/LR041_medieval_botanical_label_reference_scope.md','literature/notes/LR041_manuscript_discovery_amendment.md']
note='LR041 botanical known-language source:P1–P3PASS at advertised-source metadata level. MorganM.873fol1r/2supplied Latin inscriptions/HTML image route frozen;0pixels/native matches. Initial printed-only discovery retained with frozen final-query amendment; relative-link failure corrected from actual HTMLbase within2queries/4opens/2metadata budgets, nowclosed. Next separately registered known-folio inspection.'
print(dict(status='sealed',paths=seal('LR041',report,note,extras,'Primary known-language botanical source readiness, no original-image inspection',bindings)))
