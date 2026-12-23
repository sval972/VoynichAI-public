"""Pure bounded worker process. Receives only one spelling counter on stdin."""
from collections import Counter
import gzip
import json
import sys
from tools.three_stock_bounds import fit

if __name__=="__main__":
    cert=fit(Counter(json.load(sys.stdin)))
    sys.stdout.buffer.write(gzip.compress(json.dumps(cert,separators=(",",":")).encode(),mtime=0))
