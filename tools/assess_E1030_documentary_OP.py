from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1030_io as io
io.source();io.guard('OP_E1030_source_prepare_v1');a=io.read(io.BASE+'/mechanical_audit.json');p=a['projection'];assert p['omitted_scalars']==0 and p['complete_admitted_representation'] and not p['explicit_tool_or_service_error'];s=p['window']
anchors={
 'recording_device':('The data was captured using a WACOM tablet.',False,'The primary repository description explicitly identifies physical pen acquisition with a WACOM tablet. This is a source assertion, not verification of actual hardware or recording accuracy.'),
 'stored_signal_semantics':('3-dimensional pen tip velocity trajectory.',True,'The repository explicitly describes stored samples as velocity trajectories, distinguishing them from unprocessed positional coordinate lists. The source also names acquired channels; this does not authenticate common physical units or the interpretation of every transformed channel.'),
 'processing_or_selection':('numerically differentiated and Gaussian smoothed,',False,'The repository explicitly describes differentiation and Gaussian smoothing. Concrete signal processing is disclosed; its numerical correctness, full details and information loss have not been validated.')}
e={}
for name,(literal,last,paraphrase) in anchors.items():
 start=s.rfind(literal) if last else s.find(literal);assert start>=0 and (last or s.count(literal)==1);e[name]=dict(start=start,end=start+len(literal),paraphrase=paraphrase)
assert sum(len(s[v['start']:v['end']].split()) for v in e.values())<=25
io.write(io.BASE+'/documentary_assessment.json',dict(documentary_window_available=True,availability_reason='The complete query return includes a named Character Trajectories entry at the proposed primary UCI repository dataset175 namespace (returned literal uses character%2Btrajectories). Its main dataset information and additional variable information explicitly supply all three source assertions. Browse-result copies are same-provider context, not independent evidence; listed adjacent datasets are not this target. Repository identity/content/version remain source assertions rather than raw provider authentication. Dataset payload, units/calibration, processing correctness, licensing ownership and native membership not verified.',support={n:True for n in anchors},evidence=e))
print('E1030 one-observer all-three explicit source assertion assessment anchored within25source words; no source prose redisplayed or data admitted.')
