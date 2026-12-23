from pathlib import Path
import sys,ast,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1039_owned import document
from tools import E1039_parser_A as A,E1039_parser_B as B
assert read('logs/storage_resume_2026_10_03/OP_E1039_qualification_v1_guard.json')['worker_returncode']==1 and not(R/'results/E1039/v1/run').exists()and not(R/'data/metadata/E1039_qualification.json').exists()
p=copy.deepcopy(read('data/metadata/E1039_input_spec.json'));p.update(TRAIN_writer_declaration=[dict(writer_number=1,site='UJI'),dict(writer_number=2,site='UPV')],expected_records=8,expected_characters=2)
bad=document().replace(b' A ',b'\xc2\xa0 ');good=document().replace(b' A ',b' \xc2\xa0 ');observations=[]
for name,parser in [('A',A),('B',B)]:
 try:list(parser.parse(bad,p));raise RuntimeError('malformed owned fixture accepted')
 except ValueError as e:observations.append(dict(reader=name,bad_fixture_refused=True,reason=getattr(e,'reason',type(e).__name__)))
 assert len(list(parser.parse(good,p)))==8
before={};after={}
old='tools/qualify_E1039.py';new='tools/qualify_E1039_v2.py';before[old]=sha(old);s=(R/old).read_text();needle="base.replace(b' A ',b'\\xc2\\xa0 ')";assert s.count(needle)==1;s=s.replace(needle,"base.replace(b' A ',b' \\xc2\\xa0 ')").replace("io.BASE+'/qualification/v1'","io.BASE+'/qualification/v2'").replace('data/metadata/E1039_qualification.json','data/metadata/E1039_qualification_v2.json');ast.parse(s);(R/new).open('x',encoding='utf8',newline='\n').write(s);after[new]=sha(new)
old='tools/E1039_lifecycle.py';new='tools/E1039_lifecycle_v2.py';before[old]=sha(old);s=(R/old).read_text().replace('data/metadata/E1039_qualification.json','data/metadata/E1039_qualification_v2.json').replace('OP_E1039_qualification_v1','OP_E1039_qualification_v2');ast.parse(s);(R/new).open('x',encoding='utf8',newline='\n').write(s);after[new]=sha(new)
new='tools/freeze_E1039_v2.py';s='from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1039_lifecycle_v2 import freeze\nfreeze()\n';(R/new).open('x',encoding='utf8',newline='\n').write(s);after[new]=sha(new)
assert all(sha(f)==h for f,h in before.items());write('data/metadata/E1039_qualifier_fixture_v2_note.json',dict(utc=now(),original_sources_unchanged=before,new_bindings=after,original_failed_guard='logs/storage_resume_2026_10_03/OP_E1039_qualification_v1_guard.json',original_failed_log_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1039_qualification_v1.log'),original_qualification_result_ABSENT=True,diagnosis=observations,corrected_fixture_records_each=8,only_owned_fixture_and_version_paths_changed=True,actual_TRAIN_decoding=0,scientific_forecasts_and_parsers_unchanged=True))
report='reports/E1039_OWNED_QUALIFIER_FIXTURE_NOTE.md';text='''# E1039 — Owned qualification fixture correction

**Question.** Why did the first qualification stop before release?

**Approach.** Preserve the failed qualifier, log, guard, owned input root and
missing normal qualification-result file. Reconstruct only the known owned
fixture, and compare both parsers on its malformed and corrected forms.

**Findings.** A fixture intended to test a non-breaking-space character label
accidentally deleted the ASCII separator after WORD. Both parsers reject that
malformed header. Restoring that separator gives eight supported owned records
under both parsers. Qualifierv2 changes this fixture and version/output paths;
the original parsers, scientific protocol and forecasts remain unchanged.

**Limitations.** No actual TRAIN source was decoded, no source result exists,
and this owned test says nothing about the manuscript. This is not an original
source-stage P0partial or a repaired missing original. The failed qualifier and
its absent normal result are preserved; no placeholder/backfill was created.

**Next step.** Run the separate qualifierv2root before any freeze, launch or
actual training parse. Its successful result is required by the new active
freeze entry point. No source/cap/encoding/parser/cohort/role rescue or language/
key/decipherment claim follows.
''';(R/report).open('x',encoding='utf8',newline='\n').write(text);print('E1039 failed owned fixture preserved; both readers verify diagnosis, corrected v2 qualifier/first-freeze entry prepared. No actual TRAIN decode.')
