def role(index,original_cribs,extra_anchors):
    if type(index) is not int or index<0:
        raise ValueError('Nonnegative exact source index required')
    if set(original_cribs)&set(extra_anchors):
        raise ValueError('Original and additional source anchors must be disjoint')
    if index in original_cribs:return 'ORIGINAL_CRIB'
    if index in extra_anchors:return 'ADDITIONAL_ANCHOR'
    return 'NON_ANCHOR'
