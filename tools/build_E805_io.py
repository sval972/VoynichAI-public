from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/E803_io.py').read_text(encoding='utf8').replace('E803','E805').replace("BASE='results/E805/v1/run'","BASE='results/E805/v1/admission'")
with (R/'tools/E805_io.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
print('Fresh E805 exclusive I/O and owned-process helper')
