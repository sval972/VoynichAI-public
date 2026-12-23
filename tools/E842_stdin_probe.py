"""Synthetic-only stdin fixture worker; never call an original source recorder."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
mode=sys.argv[1]
if mode=='legacy':value=json.load(sys.stdin)
elif mode=='fixed':
 from tools.E842_contract import load
 value=load(sys.stdin.buffer.read(),scalar=True)
else:raise ValueError('mode')
print(json.dumps(dict(value=value,stdin_encoding=sys.stdin.encoding,stdin_errors=sys.stdin.errors,utf8_mode=sys.flags.utf8_mode),ensure_ascii=True))
