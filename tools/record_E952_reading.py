from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E952_io as io
i=io.read(io.BASE+'/reading/intent.json');assert io.sha(i['projection_path'])==i['projection_SHA256'];io.write(io.BASE+'/reading/return.json',dict(utc=io.now(),status='COMPLETE_WINDOW'if i['whole_both_windows']else'COMPLETE_METADATA',intent_SHA256=io.sha(io.BASE+'/reading/intent.json'),projection_SHA256=i['projection_SHA256'],projection_scalars=i['projection_scalars'],original_once=True,no_other_section_body_figure_or_source_followup=True));print('E952 original paired reading complete once; no subsequent source window.')
