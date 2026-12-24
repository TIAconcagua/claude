import json
from shapely.geometry import Polygon, mapping
from shapely.ops import unary_union
w=json.load(open('walls.json'))['walls']
polys=[]
for p in w:
    P=Polygon(p)
    if not P.is_valid: P=P.buffer(0)
    if P.area<0.02: continue
    polys.append(P)
U=unary_union(polys)
# drop churrasqueira hollow: make it solid by union already (hole poly 5 merges)
U=U.buffer(0.035,join_style=2).buffer(-0.035,join_style=2)
U=U.buffer(-0.03,join_style=2).buffer(0.03,join_style=2)
U=U.simplify(0.025)
out=[]
geoms=U.geoms if hasattr(U,'geoms') else [U]
for g in geoms:
    if g.area<0.02: continue
    out.append({'ext':list(g.exterior.coords)[:-1],'holes':[list(h.coords)[:-1] for h in g.interiors]})
json.dump(out,open('walls_clean.json','w'))
print(len(out),[len(o['ext']) for o in out])
# preview
from PIL import Image, ImageDraw
im=Image.open('plan_1cm.png').convert('RGB'); dw=ImageDraw.Draw(im,'RGBA')
H=im.size[1]
for o in out:
    dw.polygon([(x*100,H-y*100) for x,y in o['ext']],fill=(255,0,0,110),outline=(255,0,0,255))
im.crop((150,150,1500,1000)).save('walls_overlay.png')
