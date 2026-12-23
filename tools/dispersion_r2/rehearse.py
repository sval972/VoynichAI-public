"""Synthetic runner only. No historical option."""
import os
import sys
from pathlib import Path

if __name__=='__main__':
    try:
        sys.path.insert(0,str(Path(__file__).absolute().parent))
        import guarded
        _,role,stage,pin = sys.argv
        guarded.need(role in ('parent','child'))
        guarded.job(stage,pin,role=='child',True)
    except BaseException:
        os._exit(1)
    os._exit(0)
