from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from src.corpus.author_line_manifest import index_manifest
from tools.run_positional_inventory import load,dump,sha
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','qualification_freeze','source_code_freeze']:verify_bindings(load('data/metadata/E677_'+n+'.json')['bindings'])
verify_bindings(load('data/metadata/LR082_acquired_output_freeze.json')['bindings']);assert load('results/E677/v1/QUALIFICATION/qualification.json')['all_complete']
old=read('results/E673/v1/SOURCE/german_deciphered_index.jsonl.gz')[0]['index'];aligned=read('results/E674/v1/SOURCE/source_alignment.jsonl.gz')[0];assert aligned['candidate_pairing_ready'];counts=collections.Counter();oldrows=[]
for pair in aligned['candidate_pairs']:
    counts[pair['page_id']]+=1;line=old['lines'][pair['answer_v1_line_index']];text=line['raw_utf8_text'];kind=line['newline_kind'];payload=text[:-2] if kind=='CRLF' else text[:-1] if kind=='LF' else text
    oldrows.append(dict(id_text=pair['page_id']+'-'+str(counts[pair['page_id']]),page_id=pair['page_id'],page_line_ordinal=counts[pair['page_id']],payload_text=payload,source_role='TRUTH_ONLY_DEVELOPMENT',source_pair=pair,answer_source_path='data/raw/authentic_ciphers/LR080_delivery_v2/german_deciphered/hop_0.body',answer_source_sha256=sha('data/raw/authentic_ciphers/LR080_delivery_v2/german_deciphered/hop_0.body'),answer_newline_kind=kind,answer_raw_utf8_text=text))
authorrows=[];indexes=[]
for rec in load('results/LR082/v1/FRAMING/source_byte_frames.json')['records']:
    raw=Path(rec['raw_path']).read_bytes();assert sha(rec['raw_path'])==rec['sha256'];index=index_manifest(raw);indexes.append(dict(source_label=rec['source_label'],source_path=rec['raw_path'],source_sha256=rec['sha256'],index=index))
    for row in index['rows']:authorrows.append(dict(**row,author_split_label=rec['source_label'],source_path=rec['raw_path'],source_sha256=rec['sha256'],source_role='TRUTH_ONLY_DEVELOPMENT'))
assert len(oldrows)==1819 and len(authorrows)==1814
out=Path('results/E677/v1/INPUT');out.mkdir(exist_ok=False);dump(out/'source_inputs.json',dict(old_rows=oldrows,author_rows=authorrows,author_indexes=indexes,no_source_text_repair=True,no_compared_values_yet=True));print(dict(old_rows=len(oldrows),author_rows=len(authorrows)))
