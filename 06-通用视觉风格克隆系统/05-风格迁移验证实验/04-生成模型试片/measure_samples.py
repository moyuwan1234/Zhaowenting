#!/usr/bin/env python3
"""Reproduce the small local raster samples; no image manipulation or human score."""
from PIL import Image
from pathlib import Path
from statistics import median
import hashlib, math, json, sys

ROOT=Path(__file__).resolve().parent
def intervals(arr):
    runs=[];start=None
    for i,v in enumerate([*arr,False]):
        if v and start is None: start=i
        if not v and start is not None:
            if i-start>20: runs.append([start,i-1])
            start=None
    return runs
def hex_med(im,x,y):
    ps=[im.getpixel((x+i,y+j)) for i in range(-5,6) for j in range(-5,6)]
    return '#'+''.join(f'{int(median([p[k] for p in ps])):02X}' for k in range(3))
def measure(id,p):
    raw=p.read_bytes();im=Image.open(p).convert('RGB');w,h=im.size
    bg=im.getpixel((12,12))
    d=lambda a:math.dist(a,bg)>20
    return {'id':id,'size':[w,h],'sha256':hashlib.sha256(raw).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),'ground_sample_xy':[12,12],'ground_sample':hex_med(im,12,12),'panel_sample_xy':[100,220],'panel_sample':hex_med(im,100,220),'contrast_runs_vertical_x100':intervals([d(im.getpixel((100,y))) for y in range(h)]),'contrast_runs_horizontal_y250':intervals([d(im.getpixel((x,250))) for x in range(w)])}
if __name__=='__main__':
    files=sorted(ROOT.glob('T*.png'))
    print(json.dumps([measure(f.name[:3],f) for f in files],ensure_ascii=False,indent=2))
