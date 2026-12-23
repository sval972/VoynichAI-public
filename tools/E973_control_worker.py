import sys,time
kind=sys.argv[1];assert kind in ['failure','missing','deadline']
if kind=='failure':raise SystemExit(7)
if kind=='deadline':time.sleep(10)
