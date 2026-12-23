from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E981_io as io
i=io.read(io.BASE+'/reading/intent.json');assert io.sha(i['projection_path'])==i['projection_SHA256']and i['original_once']is True;io.write(io.BASE+'/reading/return.json',dict(utc=io.now(),status='COMPLETE_WINDOW',original_once=True,intent_SHA256=io.sha(io.BASE+'/reading/intent.json'),projection_SHA256=i['projection_SHA256'],projection_scalars=i['projection_scalars'],raw_headers_private_errors_unadmitted_fields_not_human_read=True));print('E981 original safe metadata projection COMPLETE once; pinned metadata table only; no participant transcription archive or raw header read.')
