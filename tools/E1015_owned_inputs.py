from tools import E1015_io as io
from tools.E1008_owned_inputs import rows as source_rows
from tools.E1008_pairing_A import analyze as A
from tools.E1008_pairing_B import analyze as B
from tools.E1009_selector_A import select as old_select
from tools.E991_ledger_io import Writer
def keys(groups=26,samples=20):return [('Latin','owned_character%02d'%g,'owned_sample%02d'%s) for g in range(groups) for s in range(samples)]
def bind(root,source_keys=None,groups=26,group_size=20):
 io.local(root).mkdir(parents=True,exist_ok=False);original=source_rows(keys(groups,group_size) if source_keys is None else source_keys);problems={}
 for role,analyze in [('A',A),('B',B)]:
  p,ledger=analyze(original);profile=dict(record_counts=p['output_row_counts'],source_counts=p['input_rows_by_slot']);pairs=[r for r in ledger if r['record_type']=='pair'];old,pilot=old_select(pairs);assert old['prediction_pass'] is True
  descs=[]
  for suffix,records,cap in [('input',ledger,16*2**20),('pilot',pilot,16384)]:
   path=root+'/'+role+'_'+suffix+'.jsonl.gz';rp=root+'/'+role+'_'+suffix+'_receipt.json';w=Writer(io.local(path),cap)
   for row in records:w.add(row)
   receipt=w.receipt();io.write(rp,receipt);descs.append(dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp)))
  problems[role]=dict(input=descs[0],profile=profile,pilot=descs[1],pilot_logical_SHA256=io.read(descs[1]['receipt'])['decoded_SHA256'],groups=groups,group_size=group_size)
 return dict(problems=problems)
