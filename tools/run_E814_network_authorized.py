from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E814_io as io
from tools.run_E814 import main
io.write('data/metadata/E814_network_permission.json',dict(utc=io.now(),sandbox_permissions='require_escalated',trusted_tool_call_not_independent_cryptographic_or_human_proof=True))
main()
