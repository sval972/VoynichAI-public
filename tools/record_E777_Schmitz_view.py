from pathlib import Path
from datetime import datetime,timezone
import json
R=Path(__file__).resolve().parents[1];out=R/'results/E777/v1/manual_notes'
assert (out/'01_Mentz1931.json').exists() and not (R/'results/E777/v1/text').exists()
v=dict(id='Schmitz1893',recorded_utc=datetime.now(timezone.utc).isoformat(),PDF_page=127,image='results/E775/v1/pages/page-127.png',views_in_E777=1,unblinded_repeat=True,source_dimensions=[1058,1790],requested_detail='original',delivered_dimensions=[1058,1790],tool_resized=False,full_page_visible=True,readings={'60':'veritates','64':'veritatis'},literal_local_excerpt='60 veritates; 64 veritatis',visible_table_label='Tab. 2.',uncertainty='Requested labels readable; no complete diplomatic transcription, glyph measurement, blind reader or historical error attribution.',no_text_output_seen=True,source_or_observer_error_attributed=False)
with (out/'02_Schmitz1893.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print('Schmitz repeat view checkpointed before text')
