from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1034_io as io
io.source();io.guard('OP_E1034_source_prepare_v1');a=io.read(io.BASE+'/mechanical_audit.json');p=a['projection'];assert p['omitted_scalars']==0 and p['complete_admitted_representation'] and not p['explicit_tool_or_service_error'];s=p['window']
anchors={
 'positional_point_channels':('Only X and Y coordinate information was recorded along the strokes','The named Version2 primary entry explicitly identifies stored positional X/Y coordinates, with origins/directions and site-dependent ink units. These are documentary assertions, not authentication of actual data or physical accuracy.'),
 'explicit_file_format':("the word 'NUMSTROKES' and an unsigned integer representing the number of strokes",'The primary entry explicitly describes a UTF-8 text record schema with a sample header, stroke count and per-stroke coordinate-point records. A schema assertion is not verification of any actual file.')}
e={n:None for n in ['positional_point_channels','pen_contact_boundary_semantics','explicit_file_format']}
for n,(literal,paraphrase) in anchors.items():
 assert s.count(literal)==1;start=s.index(literal);e[n]=dict(start=start,end=start+len(literal),paraphrase=paraphrase)
assert sum(len(s[v['start']:v['end']].split()) for v in e.values() if v is not None)<=25
io.write(io.BASE+'/documentary_assessment.json',dict(documentary_window_available=True,availability_reason='The complete query return supplies the exact named UJI Pen Characters (Version 2) primary repository entry at dataset177. It defines stored X/Y points and a text schema. It describes stroke sequences and absence of between-stroke information, but does not explicitly tie stored markers/boundaries to physical pen-up/down/contact. Under the prospective strict definition that condition is False, rather than inferred from stroke terminology. This is a missing statement in this returned representation, not proof that the dataset lacks contact boundaries. Browse snippets are same-provider context. Site-dependent scale, repeated points, self-accepted exemplars and lack of pressure/time information are source assertions, not verified measurement truth. No actual data/provider test/native admission.',support=dict(positional_point_channels=True,pen_contact_boundary_semantics=False,explicit_file_format=True),evidence=e))
print('E1034 explicit position/format True, strict physical-contact-boundary support False; one observer, no source prose redisplayed.')
