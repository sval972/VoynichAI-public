from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E401_source_roles import allocate
reg=load('data/metadata/E401_preregistration.json');verify_bindings(reg['bindings']);assert sha(reg['source_path'])==reg['source_sha256']
sys.path.insert(0,str(Path('environments/E400_pyarrow20').resolve()));import pyarrow.parquet as pq
R=Path('results/E401/v1');assert not R.exists();R.mkdir(parents=True)
f=pq.ParquetFile(reg['source_path']);columns=['shelfmark','gen_split'];t=f.read_row_group(0,columns=columns);assert t.column_names==columns
rows=t.to_pylist();assert len(rows)==80;ledger=allocate(rows,reg['source_sha256'],reg['source_path']);dump(R/'source_role_ledger.json',ledger)
train=[x['row_index'] for x in ledger if x['role']=='TRAIN'];selected=train[:32]
dump(R/'pilot_row_selection.json',dict(source_sha256=reg['source_sha256'],row_indices=selected,selection_rule='first up to32 TRAIN rows in unchanged source order',labels_opened=False,images_opened=False))
summary=dict(status='complete_pending_independent_validation',utc=datetime.now(timezone.utc).isoformat(),columns_read=columns,nominal_rows=80,role_counts=dict(Counter(x['role'] for x in ledger)),literal_gen_split_counts=dict(Counter(str(x['raw_gen_split']) for x in ledger)),shelfmark_groups=len(set(x['raw_shelfmark'] for x in ledger if type(x['raw_shelfmark']) is str)),eligible_train_rows=len(train),pilot_rows=len(selected),predictions=dict(P1='PASS',P2='READY' if len(train)>=16 else 'NOT_READY',P3='DOCUMENTED_MANUSCRIPT_GROUP_ONLY_PAGE_WRITER_UNKNOWN',P4='PASS'),labels_or_images_or_native_opened=False)
dump(R/'summary.json',summary);print(summary)
