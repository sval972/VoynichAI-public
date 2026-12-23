"""Stable and destructive line-break interventions on two source-free streams."""
from pathlib import Path
from hashlib import sha256
from unittest.mock import patch
from tools import prepare_hidden_word_context as layout_builder

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"results/preparation/20261123_reflow/fixtures"


def generate():
    class LayoutPath:
        def __truediv__(self,name):
            assert name=="results/preparation/20261123_hidden_context"
            class TagRoot:
                def __truediv__(self,name):
                    assert name=="uninformative"
                    return BASE/"layout"
            return TagRoot()
    with patch.object(layout_builder,"ROOT",LayoutPath()):
        layout_builder.prepare("uninformative")
    words=["w"+c+c+"z" for c in "abcdefghijklmnop"]
    for label,shift in (("Latin",0),("Gothic",2)):
        directory=BASE/label
        directory.mkdir(parents=True,exist_ok=False)
        stream=[]
        for _ in range(32):
            for j,w in enumerate(words):
                stream.extend(["head","l"*(j+2),w,"r"*(j+2)])
        if shift:stream=stream[shift:]+stream[:shift]
        lines=[]
        sid=0
        for i,w in enumerate(stream):
            if i==0 or (i+shift)%4==0:
                if lines:lines.append("")
                sid+=1
                k=0
                lines.append("# sent_id = layout-"+str(sid))
            k+=1
            lines.append("\t".join([str(k),w,w,"NOUN","_","_","0","dep","_","_"]))
        raw=("\n".join(lines)+"\n\n").encode()
        (directory/"fixture.conllu").write_bytes(raw)
        (directory/"hash.txt").write_text(sha256(raw).hexdigest())


if __name__=="__main__":generate()
