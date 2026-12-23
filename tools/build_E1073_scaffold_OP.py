from pathlib import Path
R=Path(__file__).resolve().parents[1]
text=(R/'tools/E1069_io.py').read_text().replace('E1069','E1073')
a=text.index('def runtime():');b=text.index('def env():',a)
text=text[:a]+'''def packages():sys.path.insert(0,str(local(read(SPEC)['MuPDF_target'])))
def runtime():
 from tools.E1056_io import runtime as engines
 from tools.E1069_io import runtime as network
 records={v['path']:v['sha256']for v in engines()+network()};return[dict(path=p,sha256=h)for p,h in sorted(records.items())]

'''+text[b:]
text=text.replace("e=dict(os.environ);e.update(","e={k:v for k,v in os.environ.items()if k.upper()not in ['PYTHONPATH','PYTHONHOME']};e.update(")
a=text.index('def public(a):');b=text.index('def exact_return',a)
text=text[:a]+'''def public(a):
 return dict(P0=a['P0'],status=a['status'],container_and_page_contracts_identical=a['container_and_page_contracts_identical'],common=a['common'],text_witnesses=a['text_witnesses'],source_URI=read(SPEC)['url'],physical_text_completeness='NOT_VERIFIED',images_or_unselected_pages_unextracted=True)
def render(a):
 from tools.E1064_selector_B import encode
 value=public(a);payload=json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False);assert payload==encode(value)
 raw=('E1073 BEGIN COMPLETE SELECTED PDF TEXT WITNESSES\\n'+payload+'\\nE1073 END COMPLETE SELECTED PDF TEXT WITNESSES\\n').encode('ascii')
 return raw if len(payload.encode('ascii'))<=read(SPEC)['summary_payload_cap']and len(raw)<=read(SPEC)['view_cap']else None

'''+text[b:]
text=text.replace("('data/raw/external_manuscripts/E1073','*')","('data/raw/external_methods/E1073','*')")
text=text.replace('assert no_partial_backfill()','assert no_partial_backfill();stop=read(\'data/metadata/E1070_image_delivery_stop.json\');assert all(not local(p).exists()for p in stop[\'original_missing_paths\'])')
with(R/'tools/E1073_io.py').open('x',encoding='utf8',newline='\n')as f:f.write(text)
text=(R/'tools/E1069_transport.py').read_text().replace('image/jpeg','application/pdf')
with(R/'tools/E1073_transport.py').open('x',encoding='utf8',newline='\n')as f:f.write(text)
for source in ['tools/E1069_context.py','tools/E1069_capture_return_OP.py','tools/prepare_E1069_context_OP.py','tools/E1069_acquisition_check.py','tools/qualify_E1069_context.py']:
    text=(R/source).read_text().replace('E1069','E1073').replace('JPEG GET','PDF GET').replace('visual views','image views').replace('data/raw/external_manuscripts/E1073','data/raw/external_methods/E1073')
    with(R/source.replace('E1069','E1073')).open('x',encoding='utf8',newline='\n')as f:f.write(text)
(R/'results/E1073').mkdir(parents=True,exist_ok=True);(R/'results/E1073/.gitattributes').open('x',encoding='utf8',newline='\n').write('**/*.pdf binary\n')
print('E1073 exact PDF transport/two-engine/whole-separate-text/context scaffold created; no source request.')
