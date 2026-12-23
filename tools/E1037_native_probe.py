import os,sys,time
mode=sys.argv[1]
if mode=='normal':os.write(1,b'\0OWNED\xff');os.write(2,b'\0ERR')
elif mode=='failure':os.write(1,b'\0PARTIAL');sys.exit(17)
elif mode=='stdout':os.write(1,b'\0'*100)
elif mode=='stderr':os.write(2,b'\0'*100)
elif mode=='deadline':time.sleep(2)
else:raise ValueError('owned probe mode')
