"""Supply the same local import directory as the frozen E2428 test harness."""
import sys,runpy,hashlib
from pathlib import Path
if __name__=='__main__':
    folder=Path(__file__).resolve().parent
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode and sys.flags.no_site and folder.parent==Path.cwd()):raise RuntimeError
    sys.path.insert(0,str(folder))
    import ue_frame as f
    f.check('pins');f.check('lock')
    if sys.argv[1:]==['test']:
        import ue_audit
        assert Path(ue_audit.__file__).resolve()==folder/'ue_audit.py'
        assert list(ue_audit.legal(dict(a=['a','b'],d=[False])))==[['ab'],['a','b']]
        print('verified local import and both readings')
    elif sys.argv[1:]==['audit']:
        runpy.run_path(str(folder/'ue_audit.py'),run_name='__main__')
    else:raise ValueError
