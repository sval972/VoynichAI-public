from pathlib import Path
from datetime import datetime,timezone
import json
R=Path(__file__).resolve().parents[1];out=R/'results/E777/v1/manual_notes';out.mkdir(exist_ok=False)
assert not (R/'results/E777/v1/text').exists()
v=dict(id='Mentz1931',recorded_utc=datetime.now(timezone.utc).isoformat(),PDF_page=11,image='results/E770/v1/pages/page-11.png',views_in_E777=1,unblinded_repeat=True,source_dimensions=[3232,5170],requested_detail='original',delivered_dimensions=[2520,4032],tool_resized=True,full_page_visible=True,readings={'60':'veritatis'},literal_local_excerpt='dann 60 veritatis, 61 veritatem',visible_printed_page='378',uncertainty='Readable at delivered full-page scale; same observer, expected alternatives already known, no independent reader or glyph measurement.',no_text_output_seen=True,source_or_observer_error_attributed=False)
with (out/'01_Mentz1931.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print('Mentz repeat view checkpointed before second view/text')
