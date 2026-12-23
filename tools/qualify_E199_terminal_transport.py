from pathlib import Path
import subprocess,sys
sys.path.insert(0,str(Path.cwd()))
p=subprocess.run([sys.executable,'-X','utf8','tools/verify_E199_terminal_allograph_transport.py','--qualification-only']);sys.exit(p.returncode)
