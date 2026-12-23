from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.corpus.copiale_event_alignment import align_events
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E674_'+n+'.json')['bindings'])
check_guard('E674_INDEPENDENT_EVENT_QUALIFICATION');assert load('results/E674/v1/QUALIFICATION/independent_audit.json')['all_complete'];p=load('data/metadata/E674_preregistration.json');out=Path('results/E674/v1/SOURCE');out.mkdir(exist_ok=False);start=time.monotonic()
if Path(p['stop_marker']).exists():dump(out/'summary.json',dict(status='CENSORED_BEFORE_SOURCE'));raise SystemExit(0)
docs=[next(iter(read('results/E673/v1/SOURCE/'+name+'_index.jsonl.gz')))['index'] for name in ['cipher_transcription','german_deciphered']];result=align_events(*docs);savegz(out/'source_alignment.jsonl.gz',[result]);assert time.monotonic()-start<p['phase_seconds'];assert (out/'source_alignment.jsonl.gz').stat().st_size<=p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE',exact_full_signature_agreement=result['exact_full_signature_agreement'],candidate_pairing_ready=result['candidate_pairing_ready'],events=len(result['event_comparisons']),status_counts=dict(collections.Counter(r['status'] for r in result['event_comparisons'])),candidate_pair_roles=dict(collections.Counter(r['pair_role'] for r in result['candidate_pairs'])),headers_each=[len(result[s]['headers']) for s in ['cipher_sidecar','answer_sidecar']],extension_header_line_indices={s:[r['v1_line_index'] for r in result[s]['lines'] if r['header_grammar_extension_applied']] for s in ['cipher_sidecar','answer_sidecar']},seconds=time.monotonic()-start,no_exact_translation_or_decoder_claim=True));print(dict(events=len(result['event_comparisons']),ready=result['candidate_pairing_ready'],pairs=len(result['candidate_pairs'])))
