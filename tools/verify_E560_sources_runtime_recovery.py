from pathlib import Path
import sys,struct,io,urllib.parse,re
sys.path.insert(0,str(Path.cwd()))
from pypdf import PdfReader
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for s in ['data/metadata/E560_preregistration.json','data/metadata/E560_output_freeze.json']:verify_bindings(load(s)['bindings'])
check_guard('E560_THREE_BOUNDED_SOURCE_REQUESTS');check_guard('E560_QUALIFIED_FIRST_HEADERS_RUNTIME_RECOVERY');p=load('data/metadata/E560_preregistration.json');requests=load('results/E560/request_summary.json')['requests'];o=load('results/E560/first_headers_and_document_text.json');assert len(requests)==len(o['source_metadata'])==3;fields_checked=0
names={256:'width',257:'height',258:'bits_per_sample',259:'compression',262:'photometric',273:'strip_offsets',274:'orientation',277:'samples_per_pixel',278:'rows_per_strip',279:'strip_byte_counts',284:'planar_configuration',317:'predictor',330:'sub_IFDs',339:'sample_format'}
for q,r,m in zip(p['requests'],requests,o['source_metadata']):
    assert q['identity']==r['identity']==m['identity'] and q['URL']==r['URL'] and r['verified_TLS'] and r['no_retry']
    if r['status']!='SAVED_BOUNDED_SOURCE_BYTES_NOT_CONTENT_ADMITTED':continue
    data=Path(r['raw_path']).read_bytes();assert len(data)==r['bytes']<=q['cap'] and sha(r['raw_path'])==r['sha256'];u=urllib.parse.urlsplit(r['final_URL']);assert u.scheme=='https' and u.hostname=='drive.usercontent.google.com' and u.path in {'/uc','/download'} and urllib.parse.parse_qs(u.query)=={'id':[q['doc_id']],'export':['download']}
    if q['identity']=='README':
        if m['status']=='COMPLETE_SMALL_INSTRUCTIONS_PDF_TEXT_ONLY':
            assert data.startswith(b'%PDF-') and b'%%EOF' in data[-1024:];reader=PdfReader(io.BytesIO(data));assert [dict(PDF_page=i+1,text=page.extract_text()) for i,page in enumerate(reader.pages)]==o['document_pages']
        continue
    if 'header' not in m:continue
    h=m['header'];order='little' if data[:2]==b'II' else 'big';get=lambda pos,n:int.from_bytes(data[pos:pos+n],order);assert get(2,2)==42 and get(4,4)==h['IFD_offset'];offset=get(4,4)
    if h['status']!='FIRST_DIRECTORY_METADATA_PARSED':continue
    count=get(offset,2);assert count==h['entry_count'];actual={}
    for i in range(count):
        at=offset+2+12*i;tag=get(at,2);kind=get(at+2,2);n=get(at+4,4)
        if tag not in names:continue
        size={1:1,3:2,4:4}[kind];loc=at+8 if size*n<=4 else get(at+8,4);assert loc+size*n<=len(data);actual[names[tag]]=[get(loc+j*size,size) for j in range(n)];fields_checked+=1
    assert actual==h['fields'] and get(offset+2+12*count,4)==h['next_IFD_offset']
    if r['HTTP_status']==206:
        content=r['response_headers'].get('Content-Range','');match=re.fullmatch(r'bytes 0-([0-9]+)/([0-9]+)',content);assert match and int(match[1])+1==len(data)
dump(Path('results/E560/independent_source_metadata_audit.json'),dict(status='pass_scoped_header_and_documentary_reproduction',logical_requests=3,raw_hashes_and_bounds_checked=True,first_directory_scalar_fields_checked=fields_checked,independent_integer_byte_reader=True,PDF_same_library_reproduction_not_independent_software=True,no_pixel_or_figure_decode=True));print(dict(status='pass',fields_checked=fields_checked))
