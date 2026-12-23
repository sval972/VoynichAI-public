from pathlib import Path
from fractions import Fraction as F
from math import prod
import sys,time,platform
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E269_control_spec import encode
from tools.E320_hidden_key_reference import OBS,KEYS,PROFILES
from tools.research_checkpoint_helpers import check_guard
from tools.E282_process_memory import memory
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.compact_source_reverse_evidence import CompactSourceReverseEvidence
from src.statistics.literal_map_output_view import LiteralMapOutputView
T=time.perf_counter();R=Path('results/E320/v1');reg=load('data/metadata/E320_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'] and check_guard('E320_hidden_key_inputs_v1')['worker_returncode']==0 and not (R/'candidate_table.json').exists();binding=load(R/'generator_binding.json');assert binding['registration_sha256']==sha('data/metadata/E320_preregistration.json') and binding['blind_sha256']==sha(R/'blind_input.json');blind=load(R/'blind_input.json');table=[]
for si,wc in enumerate(PROFILES):
 for mi,key in enumerate(KEYS):
  view=LiteralMapOutputView('ab',key);units,rules=view.canonical_channel(('x','y'),());d=CompactSourceReverseEvidence(UnicodeEOSWordSource(wc,2,F(1,10)),units,2,background=F(1,5));bins=[d.analyze(view.canonicalize(obs),moments=False)['evidence'] for obs in OBS];total=sum(bins,F());table.append(dict(profile=si,key=mi,word_counts=wc,literal_map=key,provenance=view.provenance(),bins=bins,normalizer=total,conditional=[z/total for z in bins],observable_class=(si%2,1-mi if si>=2 else mi)));dump(R/'progress.json',dict(candidate_profiles=len(table),seconds=time.perf_counter()-T))
dump(R/'candidate_table.json',encode(table));decisions=[]
for world in blind:
 training=world['training'];assert len(training)==64
 for n in (1,8,64):
  likelihoods=[prod((r['conditional'][OBS.index(obs)] for obs in training[:n]),start=F(1)) for r in table];total=sum(likelihoods,F());post=[x/total for x in likelihoods];best=max(likelihoods);ties=[i for i,p in enumerate(likelihoods) if p==best];classes=sorted(set(table[i]['observable_class'] for i in ties));decisions.append(dict(world=world['world'],n=n,likelihoods=likelihoods,posterior=post,tied_candidate_indices=ties,winning_observable_classes=classes,single_label_posterior_max=max(post),equivalent_aliases_retained=True));assert len(ties)>=2 and max(post)<=F(1,2)
 dump(R/'decision_checkpoint.json',encode(decisions))
assert len(decisions)==36;dump(R/'training_decisions.json',encode(decisions));elapsed=time.perf_counter()-T;mem=memory();dump(R/'producer_summary.json',dict(status='complete_ungraded',candidate_profiles=8,bins=120,decisions=36,seconds=elapsed,memory=mem,operational_300seconds_peak512MiB=elapsed<=300 and mem['peak_working_set_bytes']<512*2**20,answers_not_read=True,heldout_not_inspected_or_scored=True,blind_sha256=sha(R/'blind_input.json'),candidate_sha256=sha(R/'candidate_table.json'),decisions_sha256=sha(R/'training_decisions.json')));print('36 decisions frozen without answerfile or heldout evaluation')
