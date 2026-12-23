from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/E803_io.py').read_text(encoding='utf8').replace('E803','E804')
with (R/'tools/E804_io.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
print('Fresh E804 I/O namespace; exact E803 owned-process implementation reused')
