from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/E1061_lifecycle.py').read_text().replace('E1061','E1062').replace('SOURCE-FREE TWO-READER CALIBRATION DESIGN ONLY.','SOURCE-FREE THIRD-READER CALIBRATION DESIGN ONLY.').replace("a['projection']['candidate_count']==19800","a['projection']['candidate_count']==3645")
with(R/'tools/E1062_lifecycle.py').open('x',encoding='utf8',newline='\n')as f:f.write(s)
print('E1062 prospective lifecycle prepared; no actual grid.')
