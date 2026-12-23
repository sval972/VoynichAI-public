"""Reviewer-only invented charts in a disposable directory. No project corpus required."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


if __name__=="__main__":
    code=Path(__file__).resolve().parents[1]
    with TemporaryDirectory(dir=Path.cwd()) as temp:
        root=Path(temp);maps=root/"data/raw/E008_sources";maps.mkdir(parents=True)
        for label in ("EvaT","Eva"):
            (maps/("STA-"+label+"_def.bit")).write_text("##BIT STA1 "+("EvaT" if label=="EvaT" else "Eva-")+
                "\n#=~\n<(comment)>\n#(comment) \nA1 a\nA2 iin\nA3 cth\n")
        (root/"tmp").mkdir();(root/"results/preparation").mkdir(parents=True)
        env={**os.environ,"PYTHONPATH":str(code)}
        subprocess.run([sys.executable,"-B","-m","tools.length_slots_practice"],cwd=root,env=env,check=True)
