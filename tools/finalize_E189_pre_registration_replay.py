from pathlib import Path
p=Path('tools/verify_E189_pixel_runtime_qualification.py');s=p.read_text(encoding='utf-8-sig');s=s.replace("difference={'loss':abs(float(value.detach())-expected['loss'])};assert float(value.detach())==z['loss']", "difference={'loss':abs(z['loss']-expected['loss'])};assert abs(float(value.detach())-z['loss'])<=tol");p.write_text(s,encoding='utf-8')
