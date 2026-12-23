from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/E1048_io.py').read_text(encoding='utf8').replace('E1048','E1049').replace('logical_pair_cap','logical_term_cap').replace("from tools.E1047_io import original as prior","from tools.E1048_io import original as prior")
(R/'tools/E1049_io.py').open('x',encoding='utf8',newline='\n').write(s)
