from pathlib import Path
import sys,re,hashlib,xml.sax,unicodedata
from xml.sax.handler import ContentHandler,feature_namespaces
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E467_preregistration.json');f=load('data/metadata/E467_acquired_source_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E467_STRUCTURED_ACQUISITION');o=Path('results/E467/v1');assert not (o/'independent_structured_audit.json').exists();ledger=load('results/E466/v2/complete_metadata_ledger.json');selected=[r for r in ledger if re.search(r'\bIndia\b|\bNepal\b',r['origin_text'],re.I)][:3];assert p['selected']==selected;receipts=load(o/'receipts.json');cases=load(o/'structured_cases.json');assert len(receipts)==len(cases)==len(selected)==3
class Extract(ContentHandler):
    def __init__(self):self.path=[];self.active=[];self.fields={k:[] for k in ['identifiers','institutions','dates','scripts','languages','availability']}
    def startElementNS(self,name,qname,attrs):
        assert name[0]=='http://www.tei-c.org/ns/1.0';self.path.append(name[1]);tag=name[1];parent=self.path[-2] if len(self.path)>1 else None;key=None
        if parent=='msIdentifier' and tag=='idno':key='identifiers'
        elif parent=='msIdentifier' and tag=='institution':key='institutions'
        elif parent=='origin' and tag=='origDate':key='dates'
        elif tag=='scriptDesc':key='scripts'
        elif tag=='textLang':key='languages'
        elif parent=='publicationStmt' and tag=='availability':key='availability'
        if key is not None:
            r=dict(text='',attributes={(('{'+uri+'}'+local) if uri else local):attrs[(uri,local)] for uri,local in attrs.getNames()});self.fields[key].append(r);self.active.append((len(self.path),r))
    def characters(self,content):
        for depth,r in self.active:r['text']+=content
    def endElementNS(self,name,qname):self.active=[v for v in self.active if v[0]!=len(self.path)];self.path.pop()
def independent_fields(data):
    assert b'<!DOCTYPE' not in data.upper() and b'<!ENTITY' not in data.upper();data.decode('utf8');handler=Extract();parser=xml.sax.make_parser();parser.setFeature(feature_namespaces,True);parser.setContentHandler(handler);import io;parser.parse(io.BytesIO(data));return handler.fields
ready=[];total=0
for i,(source,r,c) in enumerate(zip(selected,receipts,cases)):
    assert r['case']==c['case']==i and r['url']==source['tei_url'] and r['source_ordinal']==c['source_ordinal']==source['source_ordinal'] and r['item_id']==c['item_id']==source['item_id_text'];assert r['redirects']<=2;passed=r['status']=='pass_source';path=Path(r['raw_path']) if passed else Path(r['partial_path']);data=path.read_bytes() if path.exists() else b'';assert len(data)==r['received_bytes'] and len(data)<=p['maximum_each_bytes']+4096;total+=len(data);digest=hashlib.sha256(data).hexdigest();assert digest==(r['sha256'] if passed else r['partial_sha256']) if path.exists() else r['partial_sha256'] is None
    if not passed:assert 'error' in r and c['metadata'] is None;continue
    assert r['HTTP_status']==200;fields=independent_fields(data);m=c['metadata'];assert fields==m['fields'];intervals=[]
    for row in fields['dates']:
        a=row['attributes'];span=None
        if a.get('calendar','') in ['', '#gregorian','#julian','gregorian','julian','CE']:
            if len(a.get('when',''))==4 and a['when'].isdigit():span=[int(a['when']),int(a['when'])]
            else:
                for left,right in [('notBefore','notAfter'),('from','to')]:
                    if all(len(a.get(k,''))==4 and a[k].isdigit() for k in [left,right]):span=[int(a[left]),int(a[right])];break
        intervals.append(span if span and span[0]<=span[1] else None)
    assert intervals==m['normalized_date_intervals'];date_ok=bool(intervals) and all(v is not None and v[0]>=1250 and v[1]<=1650 for v in intervals);joined=' '.join(r['text'] for key in ['scripts','languages'] for r in fields[key]);normalized=''.join(ch for ch in unicodedata.normalize('NFD',joined) if unicodedata.combining(ch)==0).casefold();words=set(re.findall(r'\w+',normalized));names=[s for s in ['devanagari','nagari','bangla','bengali','gurmukhi','sharada','sarada'] if s in words];assert names==m['source_indic_script_names'] and date_ok==m['date_ready'] and bool(names)==m['explicit_script_ready'] and (date_ok and bool(names))==m['metadata_comparator_ready']
    if m['metadata_comparator_ready']:ready.append(i)
s=load(o/'summary.json');assert s['selected_cases']==3 and s['metadata_ready_cases']==ready and s['available_sources']==sum(r['status']=='pass_source' for r in receipts) and s['received_bytes']==total and s['P2']==('SUPPORTED_METADATA_COMPARATOR_AVAILABLE' if ready else 'NOT_READY');assert 'Ran 9 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8');verify_bindings(f['bindings']);dump(o/'independent_structured_audit.json',dict(status='pass',selected_cases=3,available_sources=s['available_sources'],metadata_ready_cases=ready,bytes=total,independent_sha256_and_SAX_whitelist_date_script_checks=True,shared_XML_grammar_Unicode_library_explicit=True,no_images_native_values_or_physical_script_truth=True));print(load(o/'independent_structured_audit.json'))
