from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E626_independent_literals import read
from tools.E673_independent_format import independent_index
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','source_freeze']:verify_bindings(load('data/metadata/E673_'+n+'.json')['bindings'])
check_guard('E673_AUTHENTIC_SOURCE_FORMAT');out=Path('results/E673/v1/SOURCE');s=load(out/'summary.json');assert s['status']=='COMPLETE';docs=[];frames=[]
for name,role in [('cipher_transcription','CIPHER_INPUT_DEVELOPMENT'),('german_deciphered','TRUTH_ONLY_DEVELOPMENT')]:
    row,=read(out/(name+'_index.jsonl.gz'));path='data/raw/authentic_ciphers/LR080_delivery_v2/'+name+'/hop_0.body';data=Path(path).read_bytes();expected=independent_index(data,role);assert row==dict(source_path=path,source_sha256=sha(path),index=expected);docs.append(expected);frames.append(dict(source=name,source_role=role,source_path=path,source_sha256=sha(path),summary=expected['summary'],status='COMPLETE'))
    for line in expected['lines']:
        assert ''.join(p['text'] for p in line['raw_pieces'])==line['raw_utf8_text']
        for f in line['candidate_fields']:assert data[f['start_byte']:f['end_byte']].decode('utf8')==f['text']
assert frames==s['sources'];ids=sorted({p['page_id'] for d in docs for p in d['pages']});rows=[]
for pid in ids:
    a=[p for p in docs[0]['pages'] if p['page_id']==pid];b=[p for p in docs[1]['pages'] if p['page_id']==pid]
    status='UNIQUE_BOTH' if len(a)==len(b)==1 else 'DUPLICATE_EITHER' if max(len(a),len(b))>1 else 'MISSING_CIPHER' if not a else 'MISSING_ANSWER'
    rows.append(dict(page_id=pid,status=status,cipher_header_occurrences=[p['header_occurrence'] for p in a],answer_header_occurrences=[p['header_occurrence'] for p in b],cipher_body_physical_lines=sum(len(p['body_line_indices']) for p in a),answer_body_physical_lines=sum(len(p['body_line_indices']) for p in b),cipher_candidate_body_fields=sum(p['body_field_count'] for p in a),answer_candidate_body_fields=sum(p['body_field_count'] for p in b)))
ready=bool(rows) and all(r['status']=='UNIQUE_BOTH' for r in rows) and all(not d['summary']['unassigned_body_line_indices'] and not d['summary']['duplicate_page_ids'] for d in docs)
assert load(out/'page_pair_inventory.json')==dict(rows=rows,ready_for_page_scoped_correspondence=ready,not_exact_line_word_or_decoder_alignment=True)
dump(out/'independent_audit.json',dict(all_complete=True,sources=2,source_bytes=sum(d['source_bytes'] for d in docs),physical_lines=sum(len(d['lines']) for d in docs),raw_pieces=sum(len(r['raw_pieces']) for d in docs for r in d['lines']),candidate_fields=sum(d['summary']['candidate_fields'] for d in docs),page_status_counts=dict(collections.Counter(r['status'] for r in rows)),ready_for_page_scoped_correspondence=ready,P1='PASS',P2='PASS',P3='PASS',no_format_or_pair_inventory_producer_import=True,no_Voynich_or_exact_decoder_claim=True));print(dict(page_statuses=dict(collections.Counter(r['status'] for r in rows)),ready=ready))
