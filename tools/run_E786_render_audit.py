from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.E786_io import verify,supervise
verify();supervise('tools/audit_E786_render.py',60,'logs/E786_render_audit_supervisor.json')
