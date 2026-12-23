"""Independent output construction from nearest earlier literal source unit."""
def decode(units,key,eligible,initial=None):
    pieces=[];last=initial
    for i,u in enumerate(units):
        if key[u] is not None:
            pieces.append(key[u]);last=key[u][-1]
        else:
            earlier=[j for j in range(i) if key[units[j]] is not None]
            previous=key[units[earlier[-1]]][-1] if earlier else initial
            if previous not in eligible:return dict(status='UNDEFINED_COPY_CONTEXT',text=None,failed_position=i,final_memory=last)
            pieces.append(previous);last=previous
    return dict(status='DEFINED',text=''.join(pieces),failed_position=None,final_memory=last)
