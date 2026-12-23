from pathlib import Path
import py_compile
paths=['tools/run_E165_weighted_empty.py','tools/register_E165_weighted_empty.py','tools/verify_E165_weighted_empty.py','src/imaging/weighted_empty_ctc.py']
for p in paths:py_compile.compile(p,doraise=True)
print({'syntax_checks':len(paths),'model_updates':0})
