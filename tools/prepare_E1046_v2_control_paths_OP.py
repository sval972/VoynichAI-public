from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
source='tools/qualify_E1046_v2.py';saved='tools/qualify_E1046_v2_before_control_path_fix.py';raw=(R/source).read_bytes();(R/saved).open('xb').write(raw);s=raw.decode();assert "io.BASE+'/source_free_controls.json'"in s;s=s.replace("io.BASE+'/source_free_controls.json'","io.BASE+'/source_free_controls_v2.json'");(R/source).write_bytes(s.encode())
write('data/metadata/E1046_v2_control_path_preparation_note.json',dict(utc=now(),before_any_v2_qualification=True,reason='The successful original qualifier already owns source_free_controls.json; v2 needs a separate immutable output path.',initial_v2_qualifier_preserved=saved,initial_v2_qualifier_SHA256=sha(saved),active_v2_qualifier=source,active_v2_qualifier_SHA256=sha(source),original_controls_unchanged=True,scientific_tests_and_algorithms_unchanged=True))
print('E1046 v2 qualifier gets separate control-result path before execution; original and initial draft preserved.')
