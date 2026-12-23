"""Read-only dark grid-line positions in a frozen paper-image window."""
def grid_geometry(image,box,min_horizontal,min_vertical):
    x0,y0,x1,y1=box
    if not 0<=x0<x1<=image.width or not 0<=y0<y1<=image.height or min(min_horizontal,min_vertical)<1:raise ValueError('In-image positive grid search window required')
    def dark(pixel):return max(pixel[:3])<80
    rgb=image.convert('RGB');pixels=rgb.load()
    rows=[y for y in range(y0,y1) if sum(dark(pixels[x,y]) for x in range(x0,x1))>=min_horizontal]
    cols=[x for x in range(x0,x1) if sum(dark(pixels[x,y]) for y in range(y0,y1))>=min_vertical]
    def group(values):
        groups=[]
        for value in values:
            if groups and value==groups[-1][-1]+1:groups[-1].append(value)
            else:groups.append([value])
        return [dict(start=g[0],end=g[-1]+1,center=(g[0]+g[-1])/2) for g in groups]
    return dict(search_window=list(box),dark_threshold_strict_less_than=80,min_horizontal_dark_pixels=min_horizontal,min_vertical_dark_pixels=min_vertical,horizontal_lines=group(rows),vertical_lines=group(cols),no_resampling_or_pixel_change=True)
