import sys,time
mode=sys.argv[1]
if mode=='failure':raise SystemExit(7)
if mode=='deadline':time.sleep(30)
elif mode!='missing':raise ValueError('control mode')
