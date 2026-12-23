from pathlib import Path
import sys,json,copy,io,email.message
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E905_producer import normalize as p
from tools.E905_reference import normalize as q
from tools.E905_request import capture
from tools.E905_seed import URL,CAP
from tools.E905_pipeline import child
from tools.E905_io import local,write,read,sha
root='results/E905/v1/qualification';local(root).mkdir(parents=True,exist_ok=False)
record=dict(identifier='owned_a',title='American medicinal plants',creator='Millspaugh, owned fixture',year=1790,mediatype='texts')
base=dict(responseHeader=dict(status=0,params={}),response=dict(numFound=1,start=0,docs=[record]))
cases=[]
def case(name,change=None,valid=True,selected='owned_a',raw=None):
    x=copy.deepcopy(base)
    if change:change(x)
    b=raw if raw is not None else json.dumps(x,ensure_ascii=True).encode()
    outputs=[]
    for f in [p,q]:
        try:v=f(b)
        except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):v=None
        assert (v is not None)is valid,name
        if valid:assert v['selected_identifier']==selected,name
        outputs.append(v)
    assert outputs[0]==outputs[1],name
    cases.append(dict(name=name,accepted=valid,selected=selected if valid else None))
case('owned_positive')
case('zero_results',lambda x:x.update(response=dict(numFound=0,start=0,docs=[])),selected=None)
case('first_returned_not_resorted',lambda x:x.update(response=dict(numFound=2,start=0,docs=[dict(record,identifier='owned_z'),record])),selected='owned_z')
case('duplicate_identifier',lambda x:x.update(response=dict(numFound=2,start=0,docs=[record,record])))
case('unsafe_identifier',lambda x:x['response']['docs'][0].update(identifier='../escape'),selected=None)
case('missing_year_no_date_inference',lambda x:x['response']['docs'][0].update(year=None,date='1790'),selected=None)
case('boolean_year',lambda x:x['response']['docs'][0].update(year=True),selected=None)
case('string_year',lambda x:x['response']['docs'][0].update(year='1790'))
case('unicode_digit_year_refused',lambda x:x['response']['docs'][0].update(year='１７９０'),selected=None)
case('year_below',lambda x:x['response']['docs'][0].update(year=1699),selected=None)
case('year_above',lambda x:x['response']['docs'][0].update(year=1901),selected=None)
case('lower_year_endpoint',lambda x:x['response']['docs'][0].update(year=1700))
case('upper_year_endpoint',lambda x:x['response']['docs'][0].update(year=1900))
case('wrong_title',lambda x:x['response']['docs'][0].update(title='American medicinal botanists'),selected=None)
case('wrong_creator',lambda x:x['response']['docs'][0].update(creator='Other'),selected=None)
case('wrong_mediatype',lambda x:x['response']['docs'][0].update(mediatype='images'),selected=None)
case('long_title',lambda x:x['response']['docs'][0].update(title='x'*513),selected=None)
case('many_creator_strings',lambda x:x['response']['docs'][0].update(creator=['Millspaugh']*11),selected=None)
case('nonobject_row',lambda x:x['response'].update(docs=[3]),selected=None)
case('bool_status',lambda x:x['responseHeader'].update(status=False),valid=False)
case('bool_count',lambda x:x['response'].update(numFound=True),valid=False)
case('bool_start',lambda x:x['response'].update(start=False),valid=False)
case('more_docs_than_count',lambda x:x['response'].update(numFound=0),valid=False)
case('too_many_docs',lambda x:x.update(response=dict(numFound=11,start=0,docs=[record]*11)),valid=False)
case('duplicate_json_key',raw=b'{"response":{},"response":{}}',valid=False)
case('NaN',raw=b'{"x":NaN}',valid=False)
case('float_overflow',raw=b'{"x":1e999}',valid=False)
case('escaped_surrogate',raw=b'{"x":"\\ud800"}',valid=False)
case('bad_utf8',raw=b'\xff',valid=False)
case('entity_overcap',raw=b' '* (CAP+1),valid=False)
class Response:
    def __init__(self,body,**kw):
        self.status=kw.get('status',200);self.stream=io.BytesIO(body)
        self.headers=email.message.Message();self.headers['Content-Type']=kw.get('mime','application/json')
        if 'length'in kw:self.headers['Content-Length']=str(kw['length'])
        if 'encoding'in kw:self.headers['Content-Encoding']=kw['encoding']
        self.url=kw.get('url',URL)
    def geturl(self):return self.url
    def read(self,n):return self.stream.read(n)
http_cases=[]
for name,body,opts,ok in [
 ('exact',b'{}',dict(length=2),True),('no_length',b'{}',{},True),
 ('non200',b'{}',dict(status=404),False),('redirect_address',b'{}',dict(url='https://invalid.example/'),False),
 ('wrong_mime',b'{}',dict(mime='text/html'),False),('compressed',b'{}',dict(encoding='gzip'),False),
 ('declared_overcap',b'',dict(length=CAP+1),False),('body_overcap',b'x'*(CAP+1),{},False),
 ('short_length',b'{}',dict(length=3),False)]:
    result=dict(success=False,EOF=False);dest=local(root+'/http_'+name+'.bin')
    try:capture(Response(body,**opts),dest,result);accepted=True
    except (ValueError,TimeoutError):accepted=False
    assert accepted is ok and result['success']is ok,name
    if ok:assert dest.read_bytes()==body and result['entity_bytes']==len(body)and result['EOF']
    http_cases.append(dict(name=name,accepted=ok,retained_bytes=dest.stat().st_size if dest.exists()else 0))
fixture=root+'/owned_valid.json';write(fixture,base)
bad=root+'/owned_invalid.bin';local(bad).write_bytes(b'{"x":NaN}')
activation=[]
for role in ['producer','reference']:
    for mode,source,expected in [('valid',fixture,'CATALOGUE_METADATA_ONLY'),('invalid',bad,'NOT_READY')]:
        dest=root+'/'+role+'_'+mode+'.json'
        receipt=child('tools/E905_extract.py',[role,source,dest],15,root+'/'+role+'_'+mode+'_process')
        assert receipt['returncode']==0 and not receipt['timed_out']and receipt['reaped']
        assert read(dest)['status']==expected
        activation.append(dict(role=role,mode=mode,expected_status=expected,receipt=receipt))
assert read(root+'/producer_valid.json')['metadata']==read(root+'/reference_valid.json')['metadata']
controller=[]
for mode,timeout,expected in [('success',3,0),('failure',3,7),('timeout',0.1,None)]:
    receipt=child('tools/E905_owned_child.py',[mode],timeout,root+'/controller_'+mode)
    assert receipt['reaped'] and receipt['timed_out']is(mode=='timeout')
    if expected is not None:assert receipt['returncode']==expected
    controller.append(receipt)
from tools.E905_reader import render
worst=copy.deepcopy(p(json.dumps(base).encode()))
worst['records']=[copy.deepcopy(worst['records'][0])for _ in range(10)]
for i,row in enumerate(worst['records']):
    row['index']=i;row['identifier']='z'*100
    for k in row['metadata']:row['metadata'][k]='\\"'*2048
text=render(dict(P0='PASS_SCOPED_PROVENANCE',P1='CATALOGUE_METADATA_ONLY',prediction_pass=True,
    retained_entity_bytes=CAP,all_owned_children_ended=True,no_book_image_model_or_native_admission=True,metadata=worst))
assert len(text)<=24000 and 'WHOLE_FIELD_RENDER_LIMIT_RAW_RETAINED'in text
write('results/E905/v1/qualification.json',dict(status='PASS',normalizer_cases=cases,
    HTTP_capture_cases=http_cases,fresh_process_activation=activation,controller_cases=controller,
    owned_large_field_renderer_scalars=len(text),source_free_no_network=True,only_owned_synthetic_bytes=True))
print('E905 source-free JSON/retention/full-entry/process checks PASS; no source request.')
