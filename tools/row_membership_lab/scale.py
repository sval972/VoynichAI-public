"""One artificial scale check. No fixture files. Launch with the isolated command in the note."""
import ctypes
import hashlib
import os
import threading
import time

started = time.monotonic()
stop = threading.Event()


class Memory(ctypes.Structure):
    _fields_ = [('size', ctypes.c_uint32), ('faults', ctypes.c_uint32),
                ('peak', ctypes.c_size_t), ('rest', ctypes.c_size_t*7)]


def meter():
    m = Memory()
    m.size = ctypes.sizeof(m)
    if not ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(m),m.size):
        os._exit(75)
    cpu, elapsed = time.process_time(), time.monotonic()-started
    if cpu >= 30 or elapsed >= 60 or not 0 < m.peak < 256*2**20:
        os._exit(76)
    return cpu, elapsed, m.peak


def guard():
    while not stop.wait(.05):
        meter()


def run():
    import invented as i
    from proof import Commitment, check
    total = 22223
    approved = tuple(100000+j*103 for j in range(209))
    whole = hashlib.sha256()
    size = 0
    for k in range(100000,100000+total):
        line = i.raw(i.row(k))+b'\r\n'
        whole.update(line)
        size += len(line)
    pin = Commitment(whole.digest(),total)
    assert 28000000 <= size <= 32000000

    def chunks():
        pending = bytearray()
        for k in range(total):
            pending.extend(i.raw(i.row(100000+k)))
            pending.extend(b'\r\n')
            if len(pending) >= 65521:
                yield bytes(pending[:65521])
                del pending[:65521]
        if pending:
            yield bytes(pending)

    roster = tuple(map(i.address, approved))
    candidates = tuple(map(i.proposed, reversed(approved)))
    before = time.process_time()
    if check(pin,roster,i.CONSTANTS,candidates,chunks()) is not True:
        raise ValueError
    cpu, wall, peak = meter()
    print("PASS",size,whole.hexdigest(),before,cpu-before,cpu,round(wall,4),peak)


def main():
    if not __debug__:
        raise SystemExit(1)
    threading.Thread(target=guard,daemon=True).start()
    try:
        run()
    except Exception:
        raise SystemExit(1) from None
    finally:
        stop.set()
