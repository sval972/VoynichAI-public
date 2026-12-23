"""Register one complete native line-process comparison before new implementation."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def main():
    paths=['experiments/E1124_FULL_LINE_PROCESS_PROTOCOL.md','tools/prepare_E1124.py','results/E1122/manifest.json','results/E1123/manifest.json',
        'src/statistics/productive_q_words.py','tools/E1112_word_oracle.py','tools/audit_E1112.py','data/metadata/E1122_code_freeze.json']
    value=dict(utc=datetime.now(timezone.utc).isoformat(),before_new_analysis_code=True,derived_TRAIN_only=True,
        phase_seconds=900,output_cap_bytes=134217728,primary='proper full-line probability, no glyph/length/count oracle',
        bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
    with (R/'data/metadata/E1124_preregistration.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
    print('E1124 registered: stopped-word RESET versus continuous separator line process')
if __name__=='__main__':main()
