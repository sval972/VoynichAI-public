from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/E800_io.py').read_text(encoding='utf8').replace('E800','E803')
s=s.replace("BASE='results/E803/v1/admission'","BASE='results/E803/v1/run'")
# Only project-local I/O and the already checked owned-process helper are used.
with (R/'tools/E803_io.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
print('Derived fresh E803 exclusive I/O and owned-process helper; no source access')
