from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
reg=load('data/metadata/E352_stageA_registration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
source='data/raw/documentation/IVTFF_format_extracted.txt'; lines=Path(source).read_text(encoding='utf-8-sig').splitlines()
O=Path('results/E352/documentation'); assert not O.exists(); O.mkdir(parents=True)
excerpts=[dict(start=a,end=b,lines=lines[a-1:b]) for a,b in ((609,629),(641,660),(446,471))]
search_patterns=[('locator|Locator|inline comment|Inline comment|clock|label|Label|continuation',45),('comment|Comment',16)]
searches=[dict(pattern=pat,max_matches=cap,matches=[dict(line=n,text=t) for n,t in enumerate(lines,1) if re.search(pat,t)][:cap]) for pat,cap in search_patterns]
total=sum(len(e['lines']) for e in excerpts)+sum(len(s['matches']) for s in searches)
assert len(excerpts)<=reg['max_excerpts'] and total<=reg['max_source_lines'],total
dump(O/'excerpts.json',dict(source=source,source_sha256=sha(source),excerpts=excerpts,searches=searches,total_source_lines_returned=total,no_new_native_count=True))
dump(O/'role_findings.json',dict(A1='PASS',A2='FAIL',comments_are_human_interpretation_metadata=True,locator_codes_are_spatial_relations_not_uncertainty_or_required_concatenation=True,Lz_is_zodiac_element_label_not_certified_single_word=True,clock_syntax_not_coordinate_truth=True,old_blanket_veto_preserved=True))
note='Inline textual comments are intended for human interpretation. Locator = means a separate locus on the same line with whitespace; &, ~ and / specify other spatial relationships, not uncertain readings or automatic textual concatenation. L denotes short text, a word or character; Lz identifies a zodiac-element label. Clock-like comment semantics and physical coordinates are not certified by these definitions. E351\'s blanket annotation/spatial-code veto is an operational restriction, not a demonstrated reading defect.'
assert len(note.split())<=180
p=Path('experiments/E352_documentary_roles_note.md'); assert not p.exists(); p.write_text('# E352 Stage A: specification roles\n\n'+note+'\n\nA1 PASS; A2 FAIL. No new native counts yet. These are specification definitions, not manuscript interpretation. Original E351 remains unchanged.\n',encoding='utf-8')
paths=['tools/freeze_E352_documentary_roles.py',p.as_posix(),(O/'excerpts.json').as_posix(),(O/'role_findings.json').as_posix()]
out=Path('data/metadata/E352_documentary_role_freeze.json'); assert not out.exists(); dump(out,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_revised_counts=True,source_summary_words=len(note.split())))
registration_commit('E352_roles',paths+[out.as_posix()],'Freeze specification distinction between spatial locators, comments and reading uncertainty')
print(dict(status='documentary_roles_frozen',source_lines=total))
