from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.E896_common import write,sha,now
write('data/metadata/E1073_text_API_scope_clarification.json',dict(utc=now(),before_qualification_or_source=True,original_protocol='experiments/E1073_HOMUS_PAPER_RECORDING_CONTRACT_PROTOCOL.md',original_protocol_SHA256=sha('experiments/E1073_HOMUS_PAPER_RECORDING_CONTRACT_PROTOCOL.md'),clarification='experiments/E1073_TEXT_API_SCOPE_CLARIFICATION.md',clarification_SHA256=sha('experiments/E1073_TEXT_API_SCOPE_CLARIFICATION.md'),no_target_extent_cap_prediction_or_gate_change=True,internal_library_processing_NOT_TRACED=True))
print('E1073 prospective text-API/internal-processing boundary retained; no source.')
