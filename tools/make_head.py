import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw
SRC='/home/user/work/head2/noel_head_full.png'
def hx(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
SKIN=[hx(c) for c in ['#5e2e24','#8f4a36','#bd6c4c','#de9068','#f2b48c','#ffd9b8']]
HAIR=[hx(c) for c in ['#4f5459','#767d82','#a3aaae','#ccd1d3','#f1f2ee']]
STACHE=[hx(c) for c in ['#463c36','#6a5f58','#8f857e','#b9b0a8']]
OUT=hx('#2a160e'); FRAME=hx('#e2d2ae'); SHINE=hx('#fff6d8'); FRAME2=hx('#b8a27a')
EYEW=hx('#fbf7f0'); IRIS=hx('#4f8293'); PUPIL=hx('#1c1414'); LID=hx('#6b3a2c'); TEMPLE=hx('#8fd0e8'); LIP=hx('#a24a40')
LL=[(173,237),(180,225),(207,220),(250,219),(257,230),(257,260),(250,280),(237,290),(207,292),(190,287),(180,273),(175,253)]
RL=[(282,215),(297,208),(357,208),(370,217),(375,233),(373,263),(365,277),(347,280),(310,280),(297,273),(288,253),(283,233)]
STP=[(223,337),(240,327),(273,320),(300,320),(327,322),(350,328),(357,340),(353,357),(340,353),(327,345),(300,343),(273,345),(247,348),(230,362),(222,353)]
EYES=[((210,243,243,254),(227,248)),((318,231,347,242),(333,237))]
LASTM=[0]
def render(angle=0,H=48,opened=False):
    im=Image.open(SRC).convert('RGBA'); W0,H0=im.size
    pad=40; big=Image.new('RGBA',(W0+2*pad,H0+2*pad)); big.paste(im,(pad,pad))
    cx,cy=big.width/2,big.height/2
    rot=big.rotate(angle,resample=Image.BICUBIC,center=(cx,cy))
    th=math.radians(angle)
    def T(p):  # source point -> rotated big coords (PIL rotate is CCW)
        x,y=p[0]+pad-cx,p[1]+pad-cy
        return (cx+x*math.cos(th)+y*math.sin(th), cy-x*math.sin(th)+y*math.cos(th))
    bb=rot.getbbox(); rot=rot.crop(bb)
    def S(p,scale): q=T(p); return ((q[0]-bb[0])*scale,(q[1]-bb[1])*scale)
    scale=H/rot.height; w=round(rot.width*scale)
    arr=np.array(rot).astype(np.uint8); rgb=arr[:,:,:3].copy(); a=arr[:,:,3]
    for _ in range(3): rgb=cv2.bilateralFilter(rgb,9,30,7)
    sm=cv2.resize(rgb,(w,H),interpolation=cv2.INTER_AREA).astype(np.float32)
    sa=cv2.resize(a,(w,H),interpolation=cv2.INTER_AREA)
    mask=sa>130
    _hsv=cv2.cvtColor(sm.astype(np.uint8),cv2.COLOR_RGB2HSV)
    mask&=~((((_hsv[:,:,2]>225)&(_hsv[:,:,1]<40))|(_hsv[:,:,2]<60))&(np.mgrid[0:H,0:w][0]>H*0.7))
    _n,_lab,_st,_=cv2.connectedComponentsWithStats(mask.astype(np.uint8),connectivity=4)
    mask=_lab==(1+np.argmax(_st[1:,cv2.CC_STAT_AREA]))
    hsv=cv2.cvtColor(sm.astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32)
    hue,sat,val=hsv[:,:,0],hsv[:,:,1],hsv[:,:,2]
    L=(0.3*sm[:,:,0]+0.55*sm[:,:,1]+0.15*sm[:,:,2])
    out=np.zeros((H,w,3),np.uint8)
    # region classes
    ys,xs=np.mgrid[0:H,0:w]
    fc=S((300,290),scale); core=(((xs-fc[0])/(118*scale))**2+((ys-fc[1])/(135*scale))**2)<1
    top=S((300,118),scale)[1]
    hairish=(((sat<85)&(val<190))|((ys<top)&(sat<100)))&(L>70)&~core
    sx=lambda v: v*scale
    m0=S((100,455),scale); m1=S((355,520),scale)
    stache=np.zeros_like(mask); 
    ys,xs=np.mgrid[0:H,0:w]
    # stache box (rotated approx by using corners)
    xmin,xmax=min(m0[0],m1[0]),max(m0[0],m1[0]); ymin,ymax=min(m0[1],m1[1]),max(m0[1],m1[1])
    inbox=(xs>=xmin)&(xs<=xmax)&(ys>=ymin)&(ys<=ymax)
    sm_img=Image.new('L',(w,H),0); ImageDraw.Draw(sm_img).polygon([tuple(S(p,scale)) for p in STP],fill=255)
    stache=(np.array(sm_img)>0)&mask
    skin=mask&~hairish&~stache
    hair=mask&hairish&~stache
    def ramp(sel,pal,qs):
        v=L[sel]; 
        if v.size==0: return
        th=np.percentile(v,qs); idx=np.searchsorted(th,v)
        out[sel]=np.array(pal)[np.clip(idx,0,len(pal)-1)]
    idx=np.zeros((H,w),np.uint8)
    def lev(sel,qs,base):
        v=L[sel]
        if v.size: idx[sel]=base+np.searchsorted(np.percentile(v,qs),v)
    lev(skin,[5,18,42,74,93],10); lev(hair,[12,35,65,88],20); lev(stache,[40,72,92],30)
    med=cv2.medianBlur(idx,3); keep=(med//10)==(idx//10); idx=np.where(keep&mask,med,idx)
    pal={**{10+i:c for i,c in enumerate(SKIN)},**{20+i:c for i,c in enumerate(HAIR)},**{30+i:c for i,c in enumerate(STACHE)}}
    for k,c in pal.items(): out[idx==k]=c
    # cleanup isolated pixels
    for _ in range(1):
        o2=out.copy()
        for y in range(1,H-1):
            for x in range(1,w-1):
                if not mask[y,x]: continue
                n=[tuple(out[y-1,x]),tuple(out[y+1,x]),tuple(out[y,x-1]),tuple(out[y,x+1])]
                c=tuple(out[y,x])
                if n.count(c)==0:
                    best=max(set(n),key=n.count)
                    if n.count(best)>=3: o2[y,x]=best
        out=o2
    img=Image.fromarray(out).convert('RGBA'); A=Image.fromarray((mask*255).astype(np.uint8)); img.putalpha(A)
    d=ImageDraw.Draw(img)
    # eyes
    for (x0,y0,x1,y1),(ix,iy) in EYES:
        p0=S((x0,y0),scale); p1=S((x1,y1),scale); pc=S((ix,iy),scale)
        ex0,ey0,ex1,ey1=round(min(p0[0],p1[0])),round(min(p0[1],p1[1])),round(max(p0[0],p1[0])),round(max(p0[1],p1[1]))
        ey1=max(ey1,ey0+1); ex1=max(ex1,ex0+3)
        d.rectangle((ex0,ey0,ex1,ey1),fill=EYEW)
        d.line((ex0,ey0-1,ex1,ey0-1),fill=LID)
        icx,icy=round(pc[0]),round(pc[1])
        d.rectangle((icx-1,ey0,icx,ey1),fill=IRIS)
        d.point((icx,icy if ey0<=icy<=ey1 else ey0),fill=PUPIL)
    # mouth under the mustache
    m0=tuple(round(v) for v in S((250,352),scale)); m1=tuple(round(v) for v in S((335,350),scale)); d.line((m0,m1),fill=LIP)
    LASTM[0]=round((m0[1]+m1[1])/2)
    if opened:
        xa,xb=min(m0[0],m1[0])+1,max(m0[0],m1[0])-1; cy=round((m0[1]+m1[1])/2)
        rows=[(0,hx('#f4efe6')),(0,hx('#3a0f12')),(1,hx('#3a0f12')),(2,hx('#c85a66')),(3,hx('#a24a40'))]
        for k,(ins,col) in enumerate(rows):
            d.line((xa+ins,cy+k,xb-ins,cy+k),fill=col)
        d.line((xa+2,cy+3,xb-2,cy+3),fill=hx('#3a0f12')); d.line((xa+4,cy+3,xb-4,cy+3),fill=hx('#c85a66'))
    # glasses
    for poly in (LL,RL):
        pts=[tuple(round(v) for v in S(p,scale)) for p in poly]
        d.line(pts+[pts[0]],fill=FRAME,width=1)
        # shine on upper-left
        d.point(pts[1],fill=SHINE); d.point(pts[2],fill=SHINE)
    br0=tuple(round(v) for v in S((257,235),scale)); br1=tuple(round(v) for v in S((283,233),scale)); d.line((br0,br1),fill=FRAME)
    t0=tuple(round(v) for v in S((375,227),scale)); t1=tuple(round(v) for v in S((428,223),scale)); d.line((t0,t1),fill=FRAME2)
    t0=tuple(round(v) for v in S((173,247),scale)); t1=tuple(round(v) for v in S((160,252),scale)); d.line((t0,t1),fill=FRAME2)
    tb0=tuple(round(v) for v in S((207,220),scale)); tb1=tuple(round(v) for v in S((297,209),scale)); d.line((tb0,tb1),fill=FRAME)
    # outline
    return img
if __name__=='__main__':
    H=int(sys.argv[2]) if len(sys.argv)>2 else 48
    MY=[]
    fr=[]
    for a in (6,0,-6):
        fr.append(render(a,H)); MY.append(LASTM[0])
    fw=max(f.width for f in fr); fh=max(f.height for f in fr)
    sheet=Image.new('RGBA',(fw*len(fr),fh))
    for i,f in enumerate(fr): sheet.paste(f,(i*fw+(fw-f.width)//2,fh-f.height))
    a=np.array(sheet)
    for _ in range(2):
        al=a[:,:,3]>0; pp=np.pad(al,1)
        n=pp[:-2,1:-1].astype(int)+pp[2:,1:-1]+pp[1:-1,:-2]+pp[1:-1,2:]
        lum=a[:,:,:3].mean(2)
        a[al&((n<=2)|(((lum<60)|(lum>235))&(n<4))),3]=0
    sheet=Image.fromarray(a)
    sheet.save(sys.argv[1]); print(fw,fh,'mouth rows',[fh-f.height+m for f,m in zip(fr,MY)])
    s=6; pv=Image.new('RGBA',(sheet.width*s+40,sheet.height*s+20),(255,214,227,255)); pv.alpha_composite(sheet.resize((sheet.width*s,sheet.height*s),Image.NEAREST),(10,10))
    flip=fr[1].transpose(Image.FLIP_LEFT_RIGHT)
    pv.save(sys.argv[1].replace('.png','_prev.png'))
