"""Inert owner design. Both current stage authorizations are absent. No CLI activation."""
import os
import sys
from pathlib import Path


def owner():
    sys.path.insert(0,str(Path(__file__).absolute().parent))
    import binding,guarded
    binding.authorize(guarded.ROOT,binding.MANIFEST,binding.AUTHORIZED_STAGE)
    guarded.need(sys.argv[1:] in ([],['child']))
    guarded.job(binding.AUTHORIZED_STAGE,binding.MANIFEST,bool(sys.argv[1:]),False)


# Intentionally no invocation. A signed-off future entry must fail generically
# under BaseException and exit immediately, as in rehearse.py.
