"""Windows CurrentUser DPAPI. A torn initial seed reservation stops the one draw."""
import base64
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import secrets
from .generator import encoded as serialize
from .ledger import checksum, once
BASE=Path("tmp")
def load(path):
    return json.loads(path.read_bytes())

class Blob(ctypes.Structure):
    _fields_=[("size",wintypes.DWORD),("data",ctypes.POINTER(ctypes.c_ubyte))]


def dpapi(data, protect):
    raw=(ctypes.c_ubyte*len(data)).from_buffer_copy(data)
    source=Blob(len(data),raw)
    dest=Blob()
    crypt=ctypes.WinDLL("crypt32",use_last_error=True)
    api=crypt.CryptProtectData if protect else crypt.CryptUnprotectData
    ok=api(ctypes.byref(source),None,None,None,None,1,ctypes.byref(dest))  # CRYPTPROTECT_UI_FORBIDDEN
    if not ok:
        raise OSError("Custodian principal cannot open or create this DPAPI record")
    try:
        return ctypes.string_at(dest.data,dest.size)
    finally:
        ctypes.WinDLL("kernel32").LocalFree(ctypes.cast(dest.data,ctypes.c_void_p))


def require_custodian():
    # The public digest verifies a disposable, random, already sealed synthetic
    # sentinel. Ordinary inference was observed to fail this operation.
    original=(BASE/"synthetic_custody_dpapi.json").read_bytes()
    if checksum(original)!="196ae1536f31d38b79fe57fe619a21db8bc35b9e11dce69a027aaf6fb99ca738":
        raise ValueError("Original principal-test sentinel is unavailable")
    sentinel=json.loads(original)
    if checksum(dpapi(base64.b64decode(sentinel["ciphertext"],validate=True),False))!=sentinel["sha256"]:
        raise ValueError("Custodian role preflight failed")


def seed_record(path, binding, allow_creation):
    if allow_creation and not path.exists():
        # Exclusive create reserves this transaction BEFORE obtaining system randomness.
        with path.open("xb") as f:
            f.flush()
            os.fsync(f.fileno())
            seed=secrets.token_bytes(32)
            blob=dpapi(serialize({"seed":seed.hex(),"binding":binding}),True)
            f.write(serialize({"sealed":base64.b64encode(blob).decode(),"version":1}))
            f.flush()
            os.fsync(f.fileno())
    record=load(path)  # empty, malformatted, unrecoverable or misbound => do not reroll
    clear=json.loads(dpapi(base64.b64decode(record["sealed"],validate=True),False))
    if record["version"]!=1 or clear["binding"]!=binding:
        raise ValueError("Seed record mismatch; stop")
    seed=bytes.fromhex(clear["seed"])
    if len(seed)!=32:
        raise ValueError("Invalid seed length; stop")
    return seed



def unseal(path,binding):
    obj=json.loads(dpapi(path.read_bytes(),False))
    if obj["binding"]!=binding or obj["record"]!=path.name:
        raise ValueError("Misbound private artifact")
    return obj["value"]


def seal(path,binding,value):
    if not path.exists():
        once(path,dpapi(serialize(dict(binding=binding,record=path.name,value=value)),True))
    if serialize(unseal(path,binding))!=serialize(value):
        raise ValueError("Private record cannot be replaced")
    return checksum(serialize(value))


def reopen(path,binding,digest):
    value=unseal(path,binding)
    if checksum(serialize(value))!=digest:
        raise ValueError("Private record differs from committed digest")
    return value
