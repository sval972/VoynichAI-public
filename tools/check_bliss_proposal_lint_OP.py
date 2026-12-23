"""Private staged-text check for the source-exception proposal; no exceptions."""
from pathlib import Path
import sys
import subprocess
import base64
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools.E896_common import write, sha, now

result = subprocess.run(['git', 'diff', '--cached', '--check'], cwd=R, capture_output=True)
path = 'data/metadata/PROPOSAL_BLISS_P3_text_lint_capture.json'
write(path, dict(utc=now(), stdout_base64=base64.b64encode(result.stdout).decode('ascii'),
    stderr_base64=base64.b64encode(result.stderr).decode('ascii'), returncode=result.returncode,
    human_closed_diagnostics=True))
assert result.returncode == 0 and not result.stdout
write('data/metadata/PROPOSAL_BLISS_P3_text_lint_note.json', dict(utc=now(), status='PASS',
    exceptions=0, capture_SHA256=sha(path), checker_SHA256=sha('tools/check_bliss_proposal_lint_OP.py')))
print('Source-exception proposal private staged lint PASS; zero exceptions.')
