from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/LR080_preregistration.json');verify_bindings(p['bindings']);e='results/LR080/v1/web_call_03.json';text=load(e)['result']
requests=[dict(artifact_id='cipher_transcription',role='CIPHER_INPUT_DEVELOPMENT',url='https://www.su.se/download/18.4347052c19c47d1ff802df4/1771944422949/copiale-transcription%20(1).txt'),dict(artifact_id='german_deciphered',role='TRUTH_ONLY_DEVELOPMENT',url='https://www.su.se/download/18.4347052c19c47d1ff802df0/1771943955387/copiale-deciphered.txt'),dict(artifact_id='paper_2011',role='DOCUMENTARY_MECHANISM_DEVELOPMENT',url='https://aclanthology.org/W11-1202.pdf')]
for r in requests:assert r['url'] in text
paths=[e,'data/metadata/LR080_preregistration.json','tools/prepare_LR080_requests.py','tools/fetch_LR080_sources.py'];f=Path('data/metadata/LR080_request_freeze.json');assert not f.exists()
dump(f,dict(utc=datetime.now(timezone.utc).isoformat(),before_ordinary_source_file_requests=True,requests=requests,allowed_redirect_hosts=['www.su.se','su.se','aclanthology.org'],bindings={x:sha(x) for x in paths},all_work_development_not_hidden_validation=True,remaining_three_download_slots_closed=True,no_cipher_decoding_or_source_normalization=True))
