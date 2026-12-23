"""Capture top-level layer outputs without replacing the standard forward path."""
def capture(network,tensor):
    import torch
    outputs={};hooks=[]
    for name,module in network.named_children():
        def record(module,args,result,name=name):outputs[name]=result[0].detach().cpu().numpy().copy()
        hooks.append(module.register_forward_hook(record))
    try:
        with torch.inference_mode():final,lens=network(tensor,None)
        return outputs,final.detach().cpu().numpy().copy()
    finally:
        for hook in hooks:hook.remove()
