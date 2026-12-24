import json, math
from shapely.geometry import Polygon, LineString
E=lambda x: 1.97+0.168*(x-7)
# glazing openings (centerline A->B), from R08 vector extraction
open_={
 'PJ1':{'a':(8.21,3.25),'b':(12.82,3.99),'t':0.15,'sill':0.0,'head':2.20,'leaves':4},
 'J02':{'a':(5.70,2.82),'b':(7.86,3.19),'t':0.15,'sill':1.00,'head':2.20,'leaves':2},
 'PJ2':{'a':(3.045,2.73),'b':(3.045,5.31),'t':0.15,'sill':0.0,'head':2.20,'leaves':2},
}
interior=Polygon([(3.03,2.47),(5.70,2.89),(7.86,3.26),(8.21,3.30),(12.82,4.04),(13.45,4.10),(13.45,11.6),(3.03,11.6)])
interior=interior.union(Polygon([(3.03,2.40),(3.13,2.40),(3.13,5.4),(3.03,5.4)]))
sacada=Polygon([(5.45,2.76),(6.70,1.95),(12.85,E(12.85)),(13.32,E(13.32)),(13.32,3.13),(12.85,3.95),(8.21,3.22),(7.86,3.16),(5.70,2.79)])
strips=[]
def strip(a,b,inward,w=0.15):
    ax,ay=a; bx,by=b; dx,dy=bx-ax,by-ay; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L
    if inward<0: nx,ny=-nx,-ny
    off=0.075
    p=[(ax+nx*off,ay+ny*off),(bx+nx*off,by+ny*off),(bx+nx*(off+w),by+ny*(off+w)),(ax+nx*(off+w),ay+ny*(off+w))]
    return Polygon(p)
strips=[strip(open_['PJ1']['a'],open_['PJ1']['b'],1),strip(open_['J02']['a'],open_['J02']['b'],1),strip(open_['PJ2']['a'],open_['PJ2']['b'],-1)]
ceil=interior
for s in strips: ceil=ceil.difference(s)
def P(g): 
    gs=g.geoms if hasattr(g,'geoms') else [g]
    return [{'ext':list(x.exterior.coords)[:-1],'holes':[list(h.coords)[:-1] for h in x.interiors]} for x in gs]
json.dump({'open':open_,'interior':P(interior),'sacada':P(sacada),'ceil':P(ceil),'strips':[P(s)[0] for s in strips],
           'walls':json.load(open('walls_clean.json')),
           'edge':[(5.45,2.76),(6.70,1.95),(12.85,E(12.85)),(13.32,E(13.32))]},open('scene.json','w'))
print('ok', interior.area, sacada.area)
