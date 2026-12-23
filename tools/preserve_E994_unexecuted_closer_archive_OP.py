from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
v=read('data/metadata/E994_stage_mapping_correction.json');source=v['old_unexecuted_closer_archive'];assert sha(source)==v['old_closer_SHA256'];target='results/E994/v1/preparation/close_before_stage_mapping_v2.py';(R/target).parent.mkdir(parents=True,exist_ok=False);(R/target).open('xb').write((R/source).read_bytes());assert sha(target)==sha(source)
write('data/metadata/E994_closer_archive_retention.json',dict(utc=now(),source_local_preparation_archive=source,retained_release_archive=target,SHA256=sha(target),unexecuted_pre_freeze_code_only=True,old_tmp_copy_also_retained=True))
print('E994 unexecuted pre-freeze closer bytes retained in the tracked release archive as well as projectlocal tmp.')
