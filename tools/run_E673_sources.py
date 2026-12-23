from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.corpus.copiale_format import format_index,pair_inventory
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E673_'+n+'.json')['bindings'])
check_guard('E673_INDEPENDENT_FORMAT_QUALIFICATION');assert load('results/E673/v1/QUALIFICATION/independent_audit.json')['all_complete']
p=load('data/metadata/E673_preregistration.json');out=Path('results/E673/v1/SOURCE');out.mkdir(exist_ok=False);docs=[];frames=[];start=time.monotonic()
for source,role in [('cipher_transcription','CIPHER_INPUT_DEVELOPMENT'),('german_deciphered','TRUTH_ONLY_DEVELOPMENT')]:
    path='data/raw/authentic_ciphers/LR080_delivery_v2/'+source+'/hop_0.body';data=Path(path).read_bytes();d=format_index(data,role,should_stop=lambda:Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds']);record=dict(source_path=path,source_sha256=sha(path),index=d);savegz(out/(source+'_index.jsonl.gz'),[record]);docs.append(d);frames.append(dict(source=source,source_role=role,source_path=path,source_sha256=record['source_sha256'],summary=d['summary'],status=d['status']))
    if d['status']!='COMPLETE':break
if len(docs)==2 and all(d['status']=='COMPLETE' for d in docs):pairs=pair_inventory(*docs);dump(out/'page_pair_inventory.json',pairs)
dump(out/'summary.json',dict(status='COMPLETE' if len(docs)==2 and all(d['status']=='COMPLETE' for d in docs) else 'CENSORED',sources=frames,no_exact_alignment_or_decoder_claim=True,seconds=time.monotonic()-start));assert sum(x.stat().st_size for x in out.iterdir())<=p['max_artifact_bytes'];print([dict(source=f['source'],summary=f['summary']) for f in frames])
