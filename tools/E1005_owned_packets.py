import json,copy
from tools import E1005_io as io
from tools.E1005_request import acquire_one
from tools.E1003_owned_packets import Opener
def defaults():return [copy.deepcopy(io.read(io.BASE+'/qualification/default_tree.json'))]
def pair(root,values=None,bodies=None,error_slot=None,status_slot=None):
 assert io.local(root).is_relative_to(io.local(io.BASE+'/qualification'));io.local(root).mkdir(parents=True,exist_ok=False);values=defaults()if values is None else values;body=bodies[0]if bodies is not None else json.dumps(values[0],ensure_ascii=False,separators=(',',':')).encode('utf8');opener=Opener(body,404 if status_slot==0 else 200,error_slot==0);acquire_one(0,root+'/0',opener);assert opener.calls==1;return [root+'/0/packet.json']
