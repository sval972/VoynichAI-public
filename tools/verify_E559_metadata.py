from pathlib import Path
import sys,re,html,json,urllib.parse
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for path in ['data/metadata/E559_preregistration.json','data/metadata/E559_request_binding.json','data/metadata/E559_observation_freeze.json']:verify_bindings(load(path)['bindings'])
check_guard('E559_THREE_PUBLIC_FILE_METADATA_PAGES');fields=load('results/E559/literal_column_labels.json');count=0
for g in fields['groups']:
    text=Path(g['raw_path']).read_text(encoding='utf8');assert sha(g['raw_path'])==g['sha256'];source_rows=re.findall(r'<tr\b[^>]*\bdata-target="doc"[^>]*>.*?</tr>',text,re.S);assert len(source_rows)==len(g['rows'])
    for source,r in zip(source_rows,g['rows']):
        start=source.split('>',1)[0]+'>';assert start==r['raw_row_tag'] and re.search(r'\bdata-id="([^"]+)"',start)[1]==r['doc_id'];columns=re.findall(r'<td\b[^>]*>.*?</td>',source,re.S);assert len(columns)==len(r['columns'])
        for raw,c in zip(columns,r['columns']):
            tag=raw.split('>',1)[0]+'>';assert tag==c['raw_column_tag'] and re.search(r'\bdata-column-id="([^"]+)"',tag)[1]==c['column_id'];labels=[html.unescape(x) for x in re.findall(r'\baria-label="([^"]*)"',raw)];assert labels==[x['value'] for x in c['labels']]
            for label in c['labels']:assert label['raw_tag'] in raw
        count+=1
b=load('data/metadata/E559_request_binding.json');summary=load('results/E559/request_summary.json');obs=load('results/E559/public_file_metadata_observations.json');assert len(summary['requests'])==len(obs['public_file_pages'])==len(b['requests'])==3;links=0
for q,r,o in zip(b['requests'],summary['requests'],obs['public_file_pages']):
    assert q['identity']==r['identity']==o['identity'] and q['URL']==r['URL'] and r['verified_TLS'] and r['no_retry']
    if r['status']=='METADATA_RETAINED_NO_PAYLOAD':
        assert r['final_URL'] in q['allowed_redirect_URLs'] and r['content_type']=='text/html' and Path(r['raw_path']).stat().st_size==r['bytes']<=4194304 and sha(r['raw_path'])==r['sha256'];text=Path(r['raw_path']).read_text(encoding='utf8')
        for link in o['observed_public_download_URL_strings']:
            assert link['raw_JSON_string'] in text and json.loads(link['raw_JSON_string'])==link['decoded_URL'];url=urllib.parse.urlsplit(link['decoded_URL']);assert url.hostname in {'drive.google.com','drive.usercontent.google.com'} and q['doc_id'] in link['decoded_URL'] and not url.username and not url.password;links+=1
children=[r for g in fields['groups'][1:] for r in g['rows']];P1=len(children)==42 and all(any(c['column_id']=='1' and any(x['value'].startswith('Size: ') for x in c['labels']) for c in r['columns']) for r in children);assert obs['P1']==P1 and obs['P2']==(links>0);dump(Path('results/E559/independent_metadata_audit.json'),dict(status='pass_scoped_size_and_public_view_metadata',source_rows=count,logical_requests=3,download_URL_strings_checked=links,independent_raw_regex_attribute_checks=True,shared_HTML_entity_and_JSON_decode_disclosed=True,no_URL_followed_or_payload_opened=True));print(dict(status='pass',rows=count,links=links))
