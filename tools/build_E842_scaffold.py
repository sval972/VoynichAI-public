from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/E836_io.py').read_text().replace('E836','E842').replace('def owned(command,stem,timeout):','def owned(command,stem,timeout,input_bytes=None):').replace('stderr=subprocess.PIPE,env=env)','stderr=subprocess.PIPE,stdin=subprocess.PIPE if input_bytes is not None else subprocess.DEVNULL,env=env)').replace('p.communicate(timeout=timeout)','p.communicate(input=input_bytes,timeout=timeout)')
s=s.replace('utc_is_before_Popen=True','utc_is_before_Popen=True,input_bytes=len(input_bytes) if input_bytes is not None else None,input_sha256=hashlib.sha256(input_bytes).hexdigest() if input_bytes is not None else None')
(R/'tools/E842_io.py').open('x',encoding='utf8').write(s)
s=(R/'tools/E836_preflight.py').read_text().replace('E836','E842');(R/'tools/E842_preflight.py').open('x',encoding='utf8').write(s)
print('E842 guarded byte-input scaffold created; no14pair audit.')
