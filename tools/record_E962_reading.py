from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
i=io.read(io.BASE+'/reading/intent.json');assert i['projection_SHA256']==io.sha(i['projection_path'])and i['one_common_window']is True and i['original_once']is True
io.write(io.BASE+'/reading/return.json',dict(utc=io.now(),status='COMPLETE_WINDOW',original_once=True,intent_SHA256=io.sha(io.BASE+'/reading/intent.json'),projection_SHA256=i['projection_SHA256'],projection_scalars=i['projection_scalars'],source_window_scalars=i['source_window_scalars'],note='One original common projection completely displayed once; only declared raw decoded HTML prefix and metadata, no rendering/assets/links/remainder. Source failures can have zero readable HTML scalars.'));print('E962 original common projection COMPLETE_WINDOW; no reprint.')
