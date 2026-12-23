from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E952_io as io
from tools.E952_ledger_assembly import assemble
io.permit();ret=io.read(io.BASE+'/reading/return.json');assert ret['status']=='COMPLETE_WINDOW'and ret['original_once']is True
wa=io.BASE+'/window_audit.json';audit=io.read(wa);assert audit['P0']=='PASS_SCOPED_PROVENANCE'and audit['window_ready']is True
paths={x['role']:x['result']for x in audit['actors']};frames={role:io.read(path)['result']for role,path in paths.items()}
decisions='data/metadata/E952_human_reading_decisions.json';ledger=assemble(io.read(decisions),frames,io.sha(io.BASE+'/reading/return.json'));lp=io.BASE+'/human_claim_ledger.json';io.write(lp,ledger)
io.write(io.BASE+'/claim_config.json',dict(window_audit_path=wa,window_audit_SHA256=io.sha(wa),reading_intent_path=io.BASE+'/reading/intent.json',reading_return_path=io.BASE+'/reading/return.json',reading_return_SHA256=io.sha(io.BASE+'/reading/return.json'),frame_paths=paths,ledger_path=lp))
io.write('data/metadata/E952_ledger_construction.json',dict(utc=io.now(),human_decisions_path=decisions,human_decisions_SHA256=io.sha(decisions),writer_SHA256=io.sha('tools/write_E952_human_ledger.py'),assembly_SHA256=io.sha('tools/E952_ledger_assembly.py'),reading_return_SHA256=io.sha(io.BASE+'/reading/return.json'),ledger_SHA256=io.sha(lp),no_claims_inferred_or_semantics_certified=True))
print('E952 unique source-span human ledger/config retained; no source or classification values displayed.')
