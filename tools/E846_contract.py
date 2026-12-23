from tools.E839_contract_v3 import pixels,observation as prior_observation
from tools import E846_io as io
PAGES=[31,32]
def schedule(pages,dpi):
 if type(pages) is not list or pages!=PAGES or any(type(x)is not int for x in pages) or type(dpi)is not int or dpi!=144:raise ValueError('fixed two pages144dpi')
 return True
def aggregate(rows):
 n=sum(x['pixels'][0]*x['pixels'][1]*3 for x in rows)
 if n>32*1024**2:raise ValueError('RGB cap')
 return n
def observation(value,intent,keys):
 io.scalar(value)
 if not prior_observation(value,intent):return False
 if type(value.get('public_native_or_model_examples')) is not list or any(type(x)is not str for x in value['public_native_or_model_examples']):return False
 return all(x.get('basis') in ['DIRECT_PROSE','LABELLED_DIAGRAM','DISPLAYED_EQUATION'] and x['role'] in keys+['GENERATION_RULE','OTHER'] for x in value['visible_literals'])
