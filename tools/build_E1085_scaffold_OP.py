from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
def put(path,text):
    with(R/path).open('x',encoding='utf8',newline='\n')as f:f.write(text)
t=(R/'tools/E1084_io.py').read_text().replace('E1084','E1085')
a=t.index('def runtime():');b=t.index('def env():',a)
t=t[:a]+'''def packages():sys.path.insert(0,str(local(read(SPEC)['MuPDF_target'])))

def network_runtime():
 from tools.E1067_io import runtime as network
 return network()

def decoder_runtime():
 from tools.E1073_io import runtime as full
 return full()

def runtime():return decoder_runtime()

def stage_runtime(stage):
 assert stage in ['network','decoder']
 return network_runtime()if stage=='network'else decoder_runtime()

def verify_stage(stage):
 verify();assert stage_runtime(stage)==read(FREEZE)[stage+'_runtime_files']

'''+t[b:]
a=t.index('def public(a):');b=t.index('def render(a):',a)
t=t[:a]+'''def public(a):
 return dict(P0=a['P0'],status=a['status'],primary=a['primary'],origin_status=a['origin_status'],origin_verified=a['origin_verified'],derived_URI=read(SPEC)['url']if a['origin_verified']else None,URI_kind='DERIVED_FROM_LITERAL_ROOT_RELATIVE_REFERENCE',network_source_requests=a['network_source_requests'],container_common=a['common'],complete_common_contracts_identical=a['complete_common_contracts_identical'],page_inventory_counts=a['page_inventory_counts'],source_entity=a['source_entity'],document_text_extractions=0,document_image_views=0,document_identity_or_version='UNVERIFIED',encoder_or_native_admission=False)

'''+t[b:]
t=t.replace('EXACT INDEX / LITERAL HREF METADATA ONLY.','ORIGIN-GATED PDF / CONTAINER AND PAGE METADATA ONLY.').replace('No rules-document reading, diagram, encoder or Voynich meaning established.','No document text or diagram read; no version, encoder or Voynich meaning established.')
t=t.replace("e=dict(os.environ);", "e={k:v for k,v in os.environ.items()if k.upper()not in ['PYTHONPATH','PYTHONHOME']};")
put('tools/E1085_io.py',t)
t=(R/'tools/E1069_transport.py').read_text().replace('image/jpeg','application/pdf');put('tools/E1085_transport.py',t)
put('tools/E1085_context.py',(R/'tools/E1067_context.py').read_text())
t=(R/'tools/E1069_acquisition_check.py').read_text().replace('E1069','E1085');put('tools/E1085_acquisition_check.py',t)
t=(R/'tools/E1074_worker.py').read_text().replace('E1074','E1085').replace('tools.E1073_pdf_','tools.E1085_pdf_')
t=t.replace("if fault=='disagreement'and common is not None:","if fault=='private_inventory_mutation'and private is not None:\n private=__import__('copy').deepcopy(private);private['pages'][0]['physical_PDF_page']=999\nif fault=='disagreement'and common is not None:")
put('tools/E1085_worker.py',t)
for p in(R/'tools').glob('*E1085*.py'):ast.parse(p.read_text())
print('E1085 fresh stage-specific IO/PDF transport/context/metadata-worker scaffold syntax checked; no source resolution/GET/PDF parse.')
