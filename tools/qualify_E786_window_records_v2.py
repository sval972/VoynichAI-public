"""Preserve tuple-vs-list identity lost by the original fixture JSON encoding."""
from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E786_contract import closed_window
from tools.E786_reference import reference_window
from tools.E786_io import write,now
q=json.loads((R/'results/E786/v1/qualification.json').read_text());assert len(q['invalid_windows'])==8 and q['invalid_windows'][6]==q['valid_window']
typed=[]
for index,value in enumerate(q['invalid_windows']):
    actual=tuple(value) if index==6 else value
    for fn in [closed_window,reference_window]:
        try:fn(actual)
        except ValueError:pass
        else:raise AssertionError('typed invalid window')
    typed.append(dict(kind='tuple' if index==6 else 'JSON_value',value=value))
write('results/E786/v1/window_fixture_records_v2.json',dict(utc=now(),status='PASS',before_historical_selected_geometry_or_pixels=True,source_free=True,original_qualification='results/E786/v1/qualification.json',original_sha256=hashlib.sha256((R/'results/E786/v1/qualification.json').read_bytes()).hexdigest(),original_tuple_case_index=6,original_JSON_type_loss_preserved=True,scientific_window_gate_unchanged=True,typed_invalid_windows=typed))
print('PASS:8typed invalid-window controls; original tuple-to-JSON-list record retained, corrected before source pixels')
