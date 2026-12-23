import sys,time
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
mode=sys.argv[1]
if mode=='FAIL':raise SystemExit(3)
if mode=='TIMEOUT':time.sleep(2)
print('OWNED_CONTROLLER_FIXTURE_ONLY')
