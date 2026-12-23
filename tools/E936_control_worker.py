import sys,time
if sys.argv[1]=='failure':raise SystemExit(7)
if sys.argv[1]=='deadline':time.sleep(60)
elif sys.argv[1]!='missing':raise ValueError('owned control')
