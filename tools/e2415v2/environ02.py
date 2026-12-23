"""Isolated runtime receipt. No filesystem locations in the exported record."""
import sys,hashlib,json,subprocess
from pathlib import Path

def require(ok):
    if not ok:raise ValueError('guard refusal')

def flags():
    if (not __debug__ or sys.flags.optimize!=0 or sys.flags.isolated!=1
        or not sys.dont_write_bytecode or sys.gettrace() is not None or sys.getprofile() is not None):
        raise RuntimeError('unsafe interpreter')

def sha(b):return hashlib.sha256(b).hexdigest()
def runtime():
    flags()
    import numpy,PIL,PIL.Image,PIL.features as features,PIL.JpegImagePlugin
    import numpy._core._multiarray_umath,numpy.linalg._umath_linalg
    exe=Path(sys.executable)
    locs={'python':exe,'dll':exe.parent/('python%d%d.dll'%sys.version_info[:2]),
          'pillow-core':Path(PIL.Image.core.__file__),'numpy-core':Path(numpy._core._multiarray_umath.__file__),
          'numpy-linear':Path(numpy.linalg._umath_linalg.__file__),'jpeg-plugin':Path(PIL.JpegImagePlugin.__file__),
          'pil-image':Path(PIL.Image.__file__)}
    for lib in sorted((Path(numpy.__file__).resolve().parents[1]/'numpy.libs').glob('*.dll')):
        locs['numpy-'+lib.name]=lib
    require(features.check('jpg') and features.check('libjpeg_turbo'))
    return dict(python=sys.version,flags=str(sys.flags),debug=__debug__,numpy=numpy.__version__,
                Pillow=PIL.__version__,JPEG=features.version('jpg'),libjpeg_turbo=features.version('libjpeg_turbo'),
                binaries={k:sha(p.read_bytes()) for k,p in locs.items()})

def checks(directory):
    flags()
    output=[]
    for suffix in (['check_blue_measure.py'],['-c',"import sys;sys.path.insert(0,'.');import blue_channels as c;c.check()"]):
        argv=['-I','-B',*suffix]
        p=subprocess.run([sys.executable,*argv],cwd=directory,capture_output=True,timeout=90)
        require(p.returncode==0 and not p.stderr)
        output.append(dict(command=['python',*argv],exit=p.returncode,stdout=p.stdout.decode('ascii'),stderr=p.stderr.decode('ascii')))
    require(not output[1]['stdout'] and 'PASS independent' in output[0]['stdout'])
    return dict(runtime=runtime(),checks=output)
