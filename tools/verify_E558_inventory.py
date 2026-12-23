from pathlib import Path
from html.parser import HTMLParser
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
class Tree(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.root=dict(tag='ROOT',attrs=[],children=[],text=[]);self.stack=[self.root]
    def handle_starttag(self,tag,attrs):
        n=dict(tag=tag,attrs=attrs,children=[],text=[],raw=self.get_starttag_text());self.stack[-1]['children'].append(n)
        if tag not in {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}:self.stack.append(n)
    def handle_endtag(self,tag):
        if len(self.stack)>1 and self.stack[-1]['tag']==tag:self.stack.pop()
    def handle_data(self,text):self.stack[-1]['text'].append(text)

def walk(n):
    yield n
    for c in n['children']:yield from walk(c)

def observed(path):
    parser=Tree();parser.feed(Path(path).read_text(encoding='utf8'));parser.close();out=[]
    for node in walk(parser.root):
        a=dict(node['attrs'])
        if a.get('role')!='row' or a.get('data-target')!='doc':continue
        descendants=list(walk(node));ids={v for n in descendants for k,v in n['attrs'] if k=='data-id'};cells=[n for n in descendants if dict(n['attrs']).get('data-column-id')=='16'];names=[n for c in cells for n in walk(c) if 'JxSEve' in dict(n['attrs']).get('class','').split()];out.append((node['raw'],ids,names))
    return out

def independent_pages(value):
    # Split on punctuation/whitespace, then parse complete folio-like tokens manually.
    pages=set()
    for token in re.split(r'[^A-Za-z0-9]+',value):
        s=token.lower()
        if s.startswith('folio'):s=s[5:]
        elif s.startswith('f'):s=s[1:]
        m=re.fullmatch(r'([0-9]+)(r|v)([1-9][0-9]*)?',s)
        if m and int(m[1])>0:pages.add('f'+str(int(m[1]))+m[2]+(m[3] or ''))
    return pages

def audit(path,rows):
    native=observed(path);assert len(native)==len(rows)
    for (tag,ids,names),r in zip(native,rows):
        assert tag==r['source_row_start_tag'] and sorted(ids,key=str)==r['explicit_id_values']
        if r['status']!='SAFE_OBSERVED_DOCUMENT_METADATA':continue
        assert len(ids)==len(names)==1 and r['doc_id'] in ids;n=names[0];label=dict(n['attrs'])['aria-label'];text=''.join(t for d in walk(n) for t in d['text']);assert label==r['raw_aria_label'] and text==r['raw_name_text'];pages=sorted(independent_pages(label)|independent_pages(text));assert pages==r['derived_pages'] and r['f1r_identity_candidate']==(pages==['f1r'])
    return len(rows)
p=load('data/metadata/E558_preregistration.json');b=load('data/metadata/E558_request_binding.json');f=load('data/metadata/E558_observation_freeze.json')
for a in [p,b,f]:verify_bindings(a['bindings'])
check_guard('E558_TWO_F1R_METADATA_LISTINGS');summary=load('results/E558/request_summary.json');obs=load('results/E558/observed_child_metadata.json');assert len(b['requests'])==len(summary['requests'])==len(obs['groups'])==2;count=0
for q,r,g in zip(b['requests'],summary['requests'],obs['groups']):
    assert q['identity']==r['identity']==g['identity'] and q['URL']==r['URL'] and r['no_retry'] and r['verified_TLS']
    source=[x for x in load('results/E557/observed_child_metadata.json')['f1r_metadata_candidates'] if x['row']['doc_id']==q['doc_id']];assert len(source)==1 and source[0]['row']['f1r_identity_candidate'] and source[0]['row']['kind']=='FOLDER_LABEL'
    if r['status']=='METADATA_RETAINED_NO_PAYLOAD':
        assert r['HTTP_status']==200 and r['final_URL'] in q['allowed_redirect_URLs'] and r['content_type']=='text/html' and r['bytes']==Path(r['raw_path']).stat().st_size<=4194304 and sha(r['raw_path'])==r['sha256'];count+=audit(r['raw_path'],g['observed_rows'])
matches=[dict(folder=g['identity'],row=r) for g in obs['groups'] for r in g['observed_rows'] if r.get('f1r_identity_candidate')];assert obs['f1r_metadata_candidates']==matches;dump(Path('results/E558/independent_metadata_audit.json'),dict(status='pass_scoped_f1r_metadata_audit',child_rows=count,logical_requests=2,f1r_candidates=len(matches),independent_tree_and_folio_token_checks=True,unchanged_frozen_E557_audit_definitions=True,shared_HTML_tokenization_disclosed=True,no_native_payload=True,no_directory_completeness_claim=True));print(dict(status='pass',child_rows=count,candidates=len(matches)))
