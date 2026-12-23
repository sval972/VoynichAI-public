from pathlib import Path
from email.message import Message
import sys,re,urllib.parse
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for path in ['data/metadata/E568_preregistration.json','data/metadata/E568_header_output_freeze.json']:verify_bindings(load(path)['bindings'])
check_guard('E568_TWO_FIXED_PREFIX_REQUESTS');check_guard('E568_QUALIFIED_PREFIX_METADATA');p=load('data/metadata/E568_preregistration.json');summary=load('results/E568/prefix_request_summary.json');o=load('results/E568/header_readiness.json');assert len(summary['requests'])==len(o['rows'])==2;count=0
names={256:'width',257:'height',258:'bits_per_sample',259:'compression',262:'photometric',273:'strip_offsets',274:'orientation',277:'samples_per_pixel',278:'rows_per_strip',279:'strip_byte_counts',284:'planar_configuration',317:'predictor',330:'sub_IFDs',339:'sample_format'}
for q,r,m in zip(p['requests'],summary['requests'],o['rows']):
    assert q['identity']==r['identity']==m['identity'] and q['doc_id']==r['doc_id']==m['doc_id'] and q['URL']==r['URL'] and r['verified_TLS'] and r['no_retry']
    if m['admission']!='QUALIFIED_DECLARED_IDENTITY_AND_LAYOUT_ONLY':continue
    headers=r['response_headers'];match=re.fullmatch(r'bytes 0-65535/([0-9]+)',headers['Content-Range']);assert r['HTTP_status']==206 and match and int(match[1])==m['total_bytes']<=134217728 and int(headers['Content-Length'])==65536 and headers['Last-Modified']==m['last_modified'];msg=Message();msg['Content-Disposition']=headers['Content-Disposition'];assert msg.get_filename()==q['expected_filename'];u=urllib.parse.urlsplit(r['final_URL']);assert u.scheme=='https' and u.hostname=='drive.usercontent.google.com' and urllib.parse.parse_qs(u.query)=={'id':[q['doc_id']],'export':['download']};data=Path(r['raw_path']).read_bytes();assert len(data)==65536 and sha(r['raw_path'])==r['sha256']==m['prefix_SHA256'];order='little' if data[:2]==b'II' else 'big';get=lambda at,n:int.from_bytes(data[at:at+n],order);off=get(4,4);n=get(off,2);assert get(2,2)==42 and off==m['first_directory']['IFD_offset'] and n==m['first_directory']['entry_count'];fields={}
    for i in range(n):
        at=off+2+12*i;tag=get(at,2);kind=get(at+2,2);length=get(at+4,4)
        if tag in names:
            size={1:1,3:2,4:4}[kind];pos=at+8 if size*length<=4 else get(at+8,4);fields[names[tag]]=[get(pos+j*size,size) for j in range(length)]
    assert fields==m['first_directory']['fields'];assert fields['width']==[8176] and fields['height']==[6132] and fields['bits_per_sample']==[16] and fields['samples_per_pixel']==[1] and fields['compression']==[1] and fields['orientation']==[1] and fields['strip_offsets'][0]+fields['strip_byte_counts'][0]==m['total_bytes'];assert get(off+2+12*n,4)==0
    for text in m['technical_text']['fields']:
        if text['status']=='LITERAL_UTF8_TEXT_METADATA':
            value=data[text['byte_offset']:text['byte_offset']+text['count']];assert value.hex()==text['exact_field_hex'] and value.rstrip(b'\x00').decode('utf8')==text['text']
    position=0
    for index,chunk in enumerate(m['range_plan']):assert chunk['index']==index and chunk['start']==position and 0<chunk['end']-chunk['start']+1<=8388608;position=chunk['end']+1
    assert position==m['total_bytes'];count+=1
assert o['P1']==(count==2);dump(Path('results/E568/independent_header_audit.json'),dict(status='pass_scoped_two_label_header_integrity',P1=o['P1'],qualified_sources=count,logical_prefix_requests=2,independent_integer_scalar_text_range_and_plan_checks=True,no_pixels_or_full_transfer=True));print(dict(status='pass',P1=o['P1'],qualified=count))
