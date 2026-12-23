"""Owned finite controller fixtures only."""
import sys,time
assert sys.argv[1]in ['success','failure','timeout']
if sys.argv[1]=='failure':raise SystemExit(7)
if sys.argv[1]=='timeout':time.sleep(5)
