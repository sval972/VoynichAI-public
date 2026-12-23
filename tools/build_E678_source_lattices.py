from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from src.corpus.supplied_context_lattice import build_lattice,source_projection_summary
from src.statistics.answer_count_projection import project_string
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','source_code_freeze']:verify_bindings(load('data/metadata/E678_'+n+'.json')['bindings'])
assert load('results/E678/v1/QUALIFICATION/summary.json')['all_complete'];check_guard('E678_SUPPLIED_READER_QUALIFICATION');cfg=load('data/metadata/E678_preregistration.json');bridge=load('results/E676/v1/ASSOCIATION_V2/supplied_bridge.json');key={}
for entry in bridge['entries']:
    if entry['status']!='RECONSTRUCTED_SUPPLIED_VALUES':continue
    code=entry['source_pair']['code_label'];assert code and code not in key;key[code]=entry['supplied_values']
assert len(key)==76;alignment,=read('results/E674/v1/SOURCE/source_alignment.jsonl.gz');pairs=[p for p in alignment['candidate_pairs'] if p['pair_role']=='BODY_FORMAT_CORRESPONDENCE_CANDIDATE'];assert len(pairs)==1769;cipher,=read('results/E673/v1/SOURCE/cipher_transcription_index.jsonl.gz');lines=cipher['index']['lines'];rows=[];unknown=collections.Counter();allcodes=collections.Counter();started=time.monotonic();complete=True
def fold(s):return project_string(s,'LETTER_LITERAL_FOLD_V1')
for i,pair in enumerate(pairs):
    if Path(cfg['stop_marker']).exists() or time.monotonic()-started>cfg['phase_seconds']:complete=False;break
    source=lines[pair['cipher_v1_line_index']];fields=source['candidate_fields'];codes=[f['text'] for f in fields];allcodes.update(codes);unknown.update(c for c in codes if c not in key);lattice=build_lattice(codes,key);summary=source_projection_summary(lattice,fold)
    rows.append(dict(row_index=i,parent_pair=pair,cipher_line_index=source['line_index'],cipher_source_bytes=[source['start_byte'],source['end_byte']],cipher_raw_utf8_text=source['raw_utf8_text'],source_fields=fields,lattice=lattice,source_projected_summary=summary))
out=Path('results/E678/v1/SOURCE');out.mkdir(exist_ok=False);dump(out/'supplied_code_relation.json',key);savegz(out/'all_body_line_lattices.jsonl.gz',rows);dump(out/'summary.json',dict(status='COMPLETE' if complete else 'CENSORED',body_rows=len(rows),source_code_types=len(allcodes),source_code_occurrences=sum(allcodes.values()),key_codes=len(key),unknown_source_code_counts=dict(sorted(unknown.items())),source_status_counts=dict(collections.Counter(r['source_projected_summary']['status'] for r in rows)),source_projected_uniqueness=dict(collections.Counter(r['source_projected_summary']['projected_uniqueness'] for r in rows if not r['lattice']['any_reachable_unknown'])),seconds=time.monotonic()-started,no_target_values_opened=True,all_source_alternatives_preserved=True));assert sum(p.stat().st_size for p in out.iterdir())<=cfg['max_artifact_bytes'];print(dict(rows=len(rows),complete=complete,statuses=dict(collections.Counter(r['source_projected_summary']['status'] for r in rows))))
