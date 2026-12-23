from pathlib import Path
import sys,time,collections,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.answer_count_projection import project_answer_line
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E675_'+n+'.json')['bindings'])
check_guard('E675_INDEPENDENT_MODULAR_QUALIFICATION');assert load('results/E675/v1/QUALIFICATION/independent_audit.json')['all_complete'];p=load('data/metadata/E675_preregistration.json');out=Path('results/E675/v1/INPUT');out.mkdir(exist_ok=False);start=time.monotonic()
alignment,=read('results/E674/v1/SOURCE/source_alignment.jsonl.gz');assert alignment['candidate_pairing_ready'];pairs=[r for r in alignment['candidate_pairs'] if r['pair_role']=='BODY_FORMAT_CORRESPONDENCE_CANDIDATE'];assert len(pairs)==1769
cipher,answer=[next(iter(read('results/E673/v1/SOURCE/'+name+'_index.jsonl.gz')))['index'] for name in ['cipher_transcription','german_deciphered']]
units=sorted({f['text'] for pair in pairs for f in cipher['lines'][pair['cipher_v1_line_index']]['candidate_fields']});rows=[];complete=True
for i,pair in enumerate(pairs):
    if Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds']:complete=False;break
    c=cipher['lines'][pair['cipher_v1_line_index']];a=answer['lines'][pair['answer_v1_line_index']];assert c['line_kind']==a['line_kind']=='BODY'
    counts=collections.Counter(f['text'] for f in c['candidate_fields']);rows.append(dict(row_index=i,parent_pair=pair,cipher_code_counts=[[code,counts[code]] for code in sorted(counts)],answer_views={v:project_answer_line(a,v) for v in p['answer_views']}))
savegz(out/'all_body_pair_count_ledger.jsonl.gz',rows)
if complete:
    A=[[dict(row['cipher_code_counts']).get(code,0) for code in units] for row in rows];answers={}
    for view in p['answer_views']:
        alphabet=sorted({c for row in rows for c in row['answer_views'][view]['projected_text']});answers[view]=dict(alphabet=alphabet,B=[[row['answer_views'][view]['projected_text'].count(c) for c in alphabet] for row in rows])
    dump(out/'count_matrices.json',dict(source_codes=units,parent_pair_indices=[r['parent_pair']['pair_index'] for r in rows],A=A,answers=answers,unicode_version=unicodedata.unidata_version))
    dump(out/'questions.json',[dict(question_id=f'Q{i:02}',answer_view=view,prime=prime) for i,(view,prime) in enumerate((v,prime) for v in p['answer_views'] for prime in p['source_primes'])])
dump(out/'summary.json',dict(status='COMPLETE' if complete else 'CENSORED',body_pair_rows=len(rows),source_code_columns=len(units),all_catchwords_retained_in_parent_but_not_fit=True,no_native_or_holdout_exposure=True,seconds=time.monotonic()-start));assert sum(x.stat().st_size for x in out.iterdir())<=p['max_artifact_bytes'];print(dict(rows=len(rows),columns=len(units)))
