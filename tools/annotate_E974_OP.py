from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E974_io as io
io.permit();io.guard('OP_E974_reading_return_v1');w=io.read(io.BASE+'/window_audit.json');p=w['metadata']['projection'];assert p['window_UTF8_SHA256']=='26726966183a2112759468a18948c7caf6020d7bf89fe370211031c0b42452ae'and p['window_scalars']==240 and p['unread_remainder_scalars']==0
io.write('data/metadata/E974_human_decisions.json',dict(assessable=False,claims=[],observations=['The one original common projection contains a tool access-error return and no article content.'],inferences=[],unknowns=['Identity, historical rule/input contract, exact statistic/independent known-answer controls and semantic inverse remain unassessed. No HTTPstatus, entitlement, access cause, workabsence or paper deficiency is established by this managed error.'],public_native_text_example_observed=False));print('E974 source unassessed/zero claims/zero quotedwords; empty source-content observation is not a whole-paper flag.')
