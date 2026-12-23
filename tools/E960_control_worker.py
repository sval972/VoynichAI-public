import sys,time
if sys.argv[1]=='failure':raise SystemExit(7)
if sys.argv[1]=='missing':raise SystemExit(0)
assert sys.argv[1]=='deadline';time.sleep(30)
