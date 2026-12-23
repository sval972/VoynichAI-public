"""Short local jobs only. Windows peak working set and process CPU sampled watchdog."""
import ctypes
import os
import threading
import time


class Memory(ctypes.Structure):
    _fields_ = [('cb', ctypes.c_uint32), ('faults', ctypes.c_uint32),
                ('peak', ctypes.c_size_t), ('other', ctypes.c_size_t*7)]


def check():
    pm = Memory()
    pm.cb = ctypes.sizeof(pm)
    if not ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1), ctypes.byref(pm), pm.cb):
        raise RuntimeError("monitor")
    cpu = time.process_time()
    if cpu >= 45 or not 0 < pm.peak < 256 * 2**20:
        raise RuntimeError("cap")
    return dict(cpu_s=round(cpu, 4), peak_bytes=pm.peak)


def start():
    check()
    stop = threading.Event()
    t0 = time.monotonic()
    def watch():
        try:
            while not stop.wait(.05):
                check()
                if time.monotonic() - t0 >= 90:
                    raise RuntimeError("wall")
        except BaseException:
            os._exit(90)
    threading.Thread(target=watch, daemon=True).start()
    return stop
