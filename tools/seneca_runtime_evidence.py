"""Read only the current isolated runtime. No project inputs other than this manifest."""
import sys
if not sys.flags.isolated or not sys.flags.dont_write_bytecode or sys.flags.optimize:
    raise SystemExit("require -I -B with checks")
from collections import Counter
import ctypes
from ctypes import wintypes
from hashlib import sha256
from importlib import metadata
import json
import os
from pathlib import Path
import stat
import sysconfig
import tempfile
import threading
import zipfile
import numpy as np
import lxml
from lxml import etree,html

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/"results/preparation/phase1/seneca_r01_invented/runtime.json"
PIN="574028dd6fda41d2dc10829d7a3e1a23e92a06de4f120f0655a32439a7f0869a"
BASE=Path(sys.base_prefix).resolve(strict=True)
ENV=Path(sys.prefix).resolve(strict=True)
WINDOWS=Path(os.environ["SystemRoot"]).resolve(strict=True)
LABELS={BASE:"base",WINDOWS:"system"}
if ENV!=BASE:
    LABELS[ENV]="env"


def label(p):
    p=p.resolve()
    for root,name in LABELS.items():
        if p.is_relative_to(root):
            return name+"/"+p.relative_to(root).as_posix()
    raise RuntimeError("runtime component outside permitted roots")


def filehash(p):
    before=p.stat()
    h=sha256()
    with p.open("rb") as f:
        while data:=f.read(1024*1024):
            h.update(data)
    after=p.stat()
    assert (before.st_size,before.st_mtime_ns,before.st_ino)==(after.st_size,after.st_mtime_ns,after.st_ino)
    return h.hexdigest()


def loaded():
    # Only this interpreter process, never other processes.
    kernel=ctypes.WinDLL("kernel32",use_last_error=True)
    kernel.GetCurrentProcess.restype=wintypes.HANDLE
    modules=(wintypes.HMODULE*1024)()
    size=wintypes.DWORD()
    enum=ctypes.WinDLL("psapi",use_last_error=True).EnumProcessModules
    enum.argtypes=[wintypes.HANDLE,ctypes.POINTER(wintypes.HMODULE),wintypes.DWORD,ctypes.POINTER(wintypes.DWORD)]
    assert enum(kernel.GetCurrentProcess(),modules,ctypes.sizeof(modules),ctypes.byref(size))
    assert 0<size.value<ctypes.sizeof(modules)
    kernel.GetModuleFileNameW.argtypes=[wintypes.HMODULE,wintypes.LPWSTR,wintypes.DWORD]
    paths=set()
    for module in modules[:size.value//ctypes.sizeof(wintypes.HMODULE)]:
        buf=ctypes.create_unicode_buffer(32768)
        assert 0<kernel.GetModuleFileNameW(module,buf,len(buf))<len(buf)-1
        p=Path(buf.value).resolve(strict=True)
        label(p)
        paths.add(p)
    return paths


def secure(p):
    if p.is_symlink() or p.is_junction() or p.stat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise RuntimeError("unexpected reparse point")
    return p


def use(p):
    if "__pycache__" not in p.parts:
        return True
    # -B still allows loading pre-compiled modules for the current tag.
    tag="."+sys.implementation.cache_tag+".pyc"
    return p.name.endswith(tag) and (p.parent.parent/(p.name[:-len(tag)]+".py")).is_file()


def tree(root,skip=None):
    for p in secure(root).iterdir():
        if p==skip:
            continue
        if secure(p).is_dir():
            yield from tree(p)
        else:
            assert p.is_file()
            if use(p):
                yield p


def inventory():
    assert os.name=="nt" and sys.version_info[:3]==(3,12,16)
    assert (np.__version__,lxml.__version__)==("2.3.5","6.1.1")
    assert filehash(Path(sys.executable))==PIN and sys.pycache_prefix is None
    assert sys.flags.no_user_site==1 and sys.flags.ignore_environment==1
    # Exercise native imports without data files or network.
    assert np.dot(np.array([1.0,2.0]),np.array([1.0,3.0]))==7
    assert etree.fromstring(b"<root/>").tag=="root" and html.fromstring("<p>x</p>").text=="x"
    roots={ENV,BASE,Path(sys.exec_prefix).resolve(),Path(sys.base_exec_prefix).resolve()}
    assert roots<={ENV,BASE}
    files={Path(sys.executable),Path(sys._base_executable)}
    permitted=set()
    for root in roots:
        assert not root.is_relative_to(ROOT)
        lib=root/"Lib"
        site=lib/"site-packages"
        permitted.update([root,lib,site,root/"DLLs",root/"python312.zip"])
        for p in root.iterdir():
            if p.is_file():
                files.add(secure(p))
        if (root/"DLLs").is_dir():
            files.update(tree(root/"DLLs"))
        if lib.is_dir():
            files.update(tree(lib,skip=site))
        if site.is_dir():
            for p in site.iterdir():
                if p.is_file():
                    files.add(secure(p))
                elif p.name.lower().startswith(("numpy","lxml","_distutils_hack","sitecustomize","usercustomize")) or p.name=="__pycache__":
                    files.update(tree(p))
    assert all(Path(p).resolve() in permitted for p in sys.path)
    for name in ("stdlib","platstdlib","purelib","platlib"):
        assert Path(sysconfig.get_path(name)).resolve() in permitted
    wheels={}
    for package in ("numpy","lxml"):
        dist=metadata.distribution(package)
        assert dist.version=={"numpy":"2.3.5","lxml":"6.1.1"}[package]
        assert dist.files
        wheels[package]=dist.version
        for f in dist.files:
            p=dist.locate_file(f).resolve()
            assert p.is_relative_to(BASE) or p.is_relative_to(ENV)
            if "__pycache__" not in p.parts:
                assert p.is_file()
                files.add(secure(p))
    for module in tuple(sys.modules.values()):
        path=getattr(module,"__file__",None)
        if path:
            p=Path(path).resolve()
            if p!=Path(__file__).resolve():
                assert p in files, "unbound imported module"
    images=loaded()
    assert (BASE/"python312.dll") in images and (BASE/"python3.dll") in files
    assert any("numpy.libs" in p.parts and p.suffix.lower()==".dll" for p in files)
    files.update(images)
    items={}
    for p in files:
        name=label(p)
        assert name not in items
        items[name]=filehash(p)
    assert loaded()==images
    return dict(format=1,python=sys.version,launcher=label(Path(sys.executable)),base_equals_env=BASE==ENV,
                packages=wheels,search=[label(Path(p)) for p in sys.path],
                images=sorted(map(label,images)),files=items)


def differences(a,b):
    x,y=a["files"],b["files"]
    return dict(missing=len(x.keys()-y.keys()),extra=len(y.keys()-x.keys()),
                changed=sum(x[k]!=y[k] for k in x.keys()&y.keys()),
                metadata_differs={k:v for k,v in a.items() if k!="files"}!={k:v for k,v in b.items() if k!="files"})


def checks():
    a=dict(files={"a":"1","b":"2"},z=1)
    b=dict(files={"b":"3","c":"1"},z=2)
    assert differences(a,b)==dict(missing=1,extra=1,changed=1,metadata_differs=True)
    assert not any(differences(a,a).values())


def main():
    checks()
    assert sys.argv[1:] in (["build"],["verify"])
    item=inventory()
    raw=(json.dumps(item,sort_keys=True,indent=1)+"\n").encode()
    if sys.argv[1]=="build":
        MANIFEST.parent.mkdir(parents=True,exist_ok=True)
        with MANIFEST.open("xb") as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
    frozen=MANIFEST.read_bytes()
    if raw!=frozen:
        print(differences(json.loads(frozen),item))
        raise SystemExit("HOLD: runtime mismatch")
    print(sys.argv[1],sha256(raw).hexdigest(),len(item["files"]),len(item["images"]),len(raw),
          Counter(Path(p).suffix.lower() for p in item["files"]).most_common(7))


if __name__=="__main__":
    main()
