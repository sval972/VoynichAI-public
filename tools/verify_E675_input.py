from pathlib import Path
import sys,collections,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','input_freeze']:verify_bindings(load('data/metadata/E675_'+n+'.json')['bindings'])
check_guard('E675_AUTHENTIC_COUNT_INPUTS');p=load('data/metadata/E675_preregistration.json');out=Path('results/E675/v1/INPUT');assert load(out/'summary.json')['status']=='COMPLETE';alignment,=read('results/E674/v1/SOURCE/source_alignment.jsonl.gz');pairs=[r for r in alignment['candidate_pairs'] if r['pair_role']=='BODY_FORMAT_CORRESPONDENCE_CANDIDATE'];cipher,answer=[next(iter(read('results/E673/v1/SOURCE/'+name+'_index.jsonl.gz')))['index'] for name in ['cipher_transcription','german_deciphered']]
raw_answer=Path('data/raw/authentic_ciphers/LR080_delivery_v2/german_deciphered/hop_0.body').read_bytes();raw_cipher=Path('data/raw/authentic_ciphers/LR080_delivery_v2/cipher_transcription/hop_0.body').read_bytes();expected=[];chars=0
for i,(pair,row) in enumerate(zip(pairs,read(out/'all_body_pair_count_ledger.jsonl.gz'),strict=True)):
    a=answer['lines'][pair['answer_v1_line_index']];c=cipher['lines'][pair['cipher_v1_line_index']];assert raw_answer[a['start_byte']:a['end_byte']].decode('utf8')==a['raw_utf8_text'];counts={}
    for f in c['candidate_fields']:assert raw_cipher[f['start_byte']:f['end_byte']].decode('utf8')==f['text'];counts[f['text']]=counts.get(f['text'],0)+1
    views={}
    for view in p['answer_views']:
        ledger=[];offset=a['start_byte']
        for j,ch in enumerate(a['raw_utf8_text']):
            end=offset+len(ch.encode('utf8'))
            if view=='NONLAYOUT_LITERAL_V1':value='' if ch.isspace() else ch
            elif not unicodedata.category(ch).startswith('L'):value=''
            elif 'A'<=ch<='Z':value=chr(ord(ch)+32)
            else:value={'Ä':'ä','Ö':'ö','Ü':'ü'}.get(ch,ch)
            ledger.append(dict(codepoint_index=j,start_byte=offset,end_byte=end,raw_character=ch,projected_text=value,action='DELETE' if value=='' else 'KEEP' if value==ch else 'FOLD'));offset=end;chars+=1
        assert offset==a['end_byte'];views[view]=dict(view=view,source_line_index=a['line_index'],source_start_byte=a['start_byte'],source_end_byte=a['end_byte'],projected_text=''.join(r['projected_text'] for r in ledger),character_ledger=ledger)
    e=dict(row_index=i,parent_pair=pair,cipher_code_counts=[[code,counts[code]] for code in sorted(counts)],answer_views=views);assert row==e;expected.append(e)
assert len(expected)==1769;units=sorted({code for r in expected for code,n in r['cipher_code_counts']});A=[[dict(r['cipher_code_counts']).get(code,0) for code in units] for r in expected];answers={}
for v in p['answer_views']:
    alphabet=sorted(set(''.join(r['answer_views'][v]['projected_text'] for r in expected)));answers[v]=dict(alphabet=alphabet,B=[[sum(ch==letter for ch in r['answer_views'][v]['projected_text']) for letter in alphabet] for r in expected])
assert load(out/'count_matrices.json')==dict(source_codes=units,parent_pair_indices=[r['parent_pair']['pair_index'] for r in expected],A=A,answers=answers,unicode_version=unicodedata.unidata_version)
assert load(out/'questions.json')==[dict(question_id=f'Q{i:02}',answer_view=v,prime=prime) for i,(v,prime) in enumerate((v,prime) for v in p['answer_views'] for prime in p['source_primes'])]
dump(out/'independent_audit.json',dict(all_complete=True,body_pairs=1769,source_code_columns=len(units),projected_character_origin_records=chars,questions=4,no_projection_or_elimination_producer_import=True,P3='PASS',all_original_fields_pairs_and_answer_characters_retained=True));print(dict(rows=1769,source_codes=len(units),character_origins=chars))
