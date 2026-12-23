"""One frozen global anisotropic resize; no crop, mask or label alteration."""
def widths(w,h):
    if not isinstance(w,int) or not isinstance(h,int) or w<=0 or h<=0:raise ValueError('positive integer source geometry required')
    baseline=int(w*120/h);stretched=baseline*5//4
    if baseline<1:raise ValueError('zero content width')
    return baseline,stretched
def resized(image):
    from PIL import Image
    old,new=widths(*image.size)
    return image.convert('L').resize((new,120),Image.Resampling.LANCZOS),dict(baseline_content_width=old,stretched_content_width=new,pad_each_side=16,height=120,expected_output_T=(new+32)//8)
