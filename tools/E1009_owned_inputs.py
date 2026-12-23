from tools import E1009_io as io
from tools.E1008_owned_inputs import rows as source_rows
from tools.E1008_pairing_A import analyze as A
from tools.E1008_pairing_B import analyze as B
from tools.E991_ledger_io import Writer
def default_keys():return [('Latin','character%02d'%g,'sample%02d'%s)for g in range(4)for s in range(2)]
def bind(root,keys=None,records=None):
 assert io.local(root).is_relative_to(io.local(io.BASE+'/qualification'));io.local(root).mkdir(parents=True,exist_ok=False)
 source=source_rows(default_keys()if keys is None else keys)if records is None else records;ds={};profile=None
 for role,analyze in [('A',A),('B',B)]:
  p,ledger=analyze(source);pr=dict(record_counts=p['output_row_counts'],source_counts=p['input_rows_by_slot'])
  if profile is None:profile=pr
  else:assert profile==pr
  path=root+'/'+role+'.jsonl.gz';receipt=root+'/'+role+'_receipt.json';w=Writer(io.local(path),16*2**20)
  for row in ledger:w.add(row)
  io.write(receipt,w.receipt());ds[role]=dict(path=path,receipt=receipt,path_SHA256=io.sha(path),receipt_SHA256=io.sha(receipt))
 return ds,profile
