from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E803_io as io
from tools.run_E803 import main
io.write('data/metadata/E803_network_permission.json',dict(utc=io.now(),sandbox_permissions='require_escalated',trusted_tool_call_not_independent_cryptographic_or_human_proof=True))
main()
