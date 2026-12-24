import pymupdf as fitz, numpy as np, cv2, json
d=fitz.open('A1.pdf'); p=d[1]
clip=fitz.Rect(1050,1080,1800,1520)
M=0.0264583  # m per pt at 1:75
S=M*100
W,H=int(clip.width*S)+1,int(clip.height*S)+1
mask=np.zeros((H,W),np.uint8)
def tp(q): return (int(round((q.x-clip.x0)*S)),int(round((q.y-clip.y0)*S)))
for x in p.get_drawings():
    if not fitz.Rect(x['rect']).intersects(clip): continue
    if x['type']=='f':
        f=tuple(round(v,2) for v in x['fill'])
        if f[:1]==(0.54,) or f[:2]==(1.0,0.84):
            pts=[]
            for it in x['items']:
                if it[0]=='l': pts+=[it[1],it[2]]
                elif it[0]=='c': pts+=[it[1],it[4]]
                elif it[0]=='re': r=it[1]; pts+=[r.tl,r.tr,r.br,r.bl]
                elif it[0]=='qu': q=it[1]; pts+=[q.ul,q.ur,q.lr,q.ll]
            if len(pts)>=3: cv2.fillPoly(mask,[np.array([tp(q) for q in pts],np.int32)],255)
    elif x['type']=='s':
        k=(tuple(round(v,2) for v in x['color']),round(x['width'],2))
        if k==((0.36,0.36,0.36),0.37):
            for it in x['items']:
                if it[0]=='l': cv2.line(mask,tp(it[1]),tp(it[2]),255,3)
mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
mask=cv2.morphologyEx(mask,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
cv2.imwrite('wallmask.png',mask)
print(W,H,S)
cs,_=cv2.findContours(mask,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
out=[]
for c in cs:
    if cv2.contourArea(c)<30: continue
    c=cv2.approxPolyDP(c,1.5,True)
    out.append([[float(px)/100, float(H-py)/100] for px,py in c[:,0,:]])
json.dump({'walls':out,'W':W/100,'H':H/100},open('walls.json','w'))
print(len(out))
