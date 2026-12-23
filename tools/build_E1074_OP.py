"""Fresh namespace, unchanged PDF science, stage-specific prospective runtime checks."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]

def put(name,text):
    with (R/name).open('x',encoding='utf8',newline='\n')as f:f.write(text)

for name in ['io','driver','worker','context','acquisition_check','lifecycle']:
    text=(R/('tools/E1073_'+name+'.py')).read_text().replace('E1073','E1074')
    if name=='worker':text=text.replace("'tools.E1074_pdf_'","'tools.E1073_pdf_'")
    if name=='io':
        a=text.index('def runtime():');b=text.index('def env():',a)
        text=text[:a]+'''def network_runtime():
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
 verify();f=read(FREEZE);assert stage_runtime(stage)==f[stage+'_runtime_files']

'''+text[b:]
        text=text.replace("stop=read('data/metadata/E1070_image_delivery_stop.json');assert all(not local(p).exists()for p in stop['original_missing_paths'])","\n for name in ['data/metadata/E1070_image_delivery_stop.json','data/metadata/E1073_pre_request_runtime_stop.json']:\n  assert all(not local(p).exists()for p in read(name)['original_missing_paths'])")
    if name=='lifecycle':
        text=text.replace("q=io.read('data/metadata/E1074_qualification.json');", "from tools.E1074_preflight import validate_evidence\n    validate_evidence();q=io.read('data/metadata/E1074_qualification.json');")
        text=text.replace("runtime_files=io.runtime(),runtime_version", "runtime_files=io.runtime(),network_runtime_files=io.network_runtime(),decoder_runtime_files=io.decoder_runtime(),runtime_version")
        text=text.replace("io.read(io.FREEZE)['runtime_files']==io.runtime();io.storage()", "io.read(io.FREEZE)['network_runtime_files']==io.network_runtime();io.storage()")
        text=text.replace("io.verify();proof=check()", "io.verify_stage('decoder');proof=check()")
        text=text.replace("'tools/E1069_io.py'", "'tools/E1069_io.py','tools/E1067_io.py','tools/E1073_io.py','tools/E1073_pdf_A.py','tools/E1073_pdf_B.py','tools/E1073_assessment.py'")
    put('tools/E1074_'+name+'.py',text)

# Unchanged transport and capture grammar are imported directly, not copied science.
put('tools/E1074_transport.py','from tools.E1073_transport import *\n')
for name in ['qualify_E1073.py','qualify_E1073_context.py','E1073_owned_factory.py','prepare_E1073_context_OP.py']:
    text=(R/('tools/'+name)).read_text().replace('E1073','E1074')
    text=text.replace('from tools.E1074_assessment import','from tools.E1073_assessment import')
    if name=='qualify_E1073.py':text=text.replace("runtime=io.runtime();", "from tools.E1074_preflight import qualify_capsules\nqualify_capsules();runtime=io.runtime();")
    put('tools/'+name.replace('E1073','E1074'),text)
for method,name in [('freeze','freeze'),('launch','launch'),('source','source'),('actual','final'),('prepare','prepare'),('record','record')]:
    put('tools/run_E1074_'+name+'_OP.py',"from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1074_lifecycle import "+method+'\n'+method+'()\n')
(R/'results/E1074').mkdir(parents=True,exist_ok=True)
put('results/E1074/.gitattributes','**/*.pdf binary\n')
print('E1074 fresh lifecycle, unchanged imported PDF science, and prospective stage-specific checks created; no source.')
