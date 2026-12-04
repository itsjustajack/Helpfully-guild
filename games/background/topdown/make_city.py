"""Top-down (3/4 RPG view) New York style city, v3. 16px tiles, 116x90 tiles = 1856x1440 art px.
v3: 12 blocks (was 6), floors 2-7 with rare towers, cars and taxis, pedestrians, hot dog carts,
curb trash, graffiti, drop ladders, y-sorted drawing, and a close-camera game screenshot."""
import random, math
from PIL import Image, ImageDraw, ImageFilter
T=16; COLS,ROWS=116,90; W,H=COLS*T,ROWS*T
rnd=random.Random(4)
def hx(s): s=s.lstrip('#'); return tuple(int(s[i:i+2],16) for i in (0,2,4))
def lerp(a,b,t): return tuple(max(0,min(255,int(a[i]+(b[i]-a[i])*t))) for i in range(3))
def hsh(*a): return (hash(a)&0xffff)/65535.0
img=Image.new("RGB",(W,H)); d=ImageDraw.Draw(img); px=img.load()
def R(x0,y0,x1,y1,c): d.rectangle([x0,y0,x1-1,y1-1],fill=c)
def P(x,y,c):
    if 0<=x<W and 0<=y<H: px[x,y]=c
OUT=hx("#1d1a3a")
AVE=[(a,a+8) for a in range(0,COLS,36)]; STR=[(a,a+6) for a in range(0,ROWS,21)]
BLK_C=[(a+8,a+36) for a,_ in AVE[:-1]]; BLK_R=[(a+6,a+21) for a,_ in STR[:-1]]
NORTH={r0 for r0,_ in BLK_R}
def ave_road(c): return any(a+2<=c<a+6 for a,b in AVE)
def str_road(r): return any(a+1<=r<a+5 for a,b in STR)
def in_street_row(r): return any(a<=r<b for a,b in STR)
def in_ave_col(c): return any(a<=c<b for a,b in AVE)
ASP=[hx("#3b3354"),hx("#413760")]; SW=[hx("#8a7eb0"),hx("#7f74a6")]; JOINT=hx("#625890"); CURB=hx("#b4a8d8"); ALLEY=[hx("#4a4264"),hx("#443c5e")]
# ---------------- ground
for r in range(ROWS):
    for c in range(COLS):
        x0,y0=c*T,r*T
        if ave_road(c) or str_road(r):
            for y in range(y0,y0+T):
                for x in range(x0,x0+T): P(x,y,ASP[int(hsh(x//3,y//3)*10)%2] if hsh(x,y)<.97 else lerp(ASP[0],(255,255,255),.08))
        elif in_ave_col(c) or in_street_row(r):
            col=SW[(c+r)%2]
            R(x0,y0,x0+T,y0+T,col); R(x0,y0,x0+T,y0+1,JOINT); R(x0,y0,x0+1,y0+T,JOINT)
        else:
            R(x0,y0,x0+T,y0+T,ALLEY[(c+r)%2])
# curbs
for r in range(ROWS):
    for c in range(COLS):
        if ave_road(c) or str_road(r): continue
        if not(in_ave_col(c) or in_street_row(r)): continue
        x0,y0=c*T,r*T
        if ave_road(c+1) and not str_road(r): R(x0+T-2,y0,x0+T,y0+T,CURB)
        if ave_road(c-1) and not str_road(r): R(x0,y0,x0+2,y0+T,CURB)
        if str_road(r+1) and not ave_road(c): R(x0,y0+T-2,x0+T,y0+T,CURB)
        if str_road(r-1) and not ave_road(c): R(x0,y0,x0+T,y0+2,CURB)
# lane markings
YEL=hx("#f2c14e"); WHT=hx("#e2dce8")
for a,b in AVE:
    for y in range(H):
        if str_road(y//T): continue
        cx=(a+4)*T
        for x in (cx-4,cx-3,cx+2,cx+3): P(x,y,YEL)
        if (y//10)%2==0:
            for x in ((a+3)*T-1,(a+5)*T): P(x,y,WHT)
for a,b in STR:
    for x in range(W):
        if ave_road(x//T): continue
        cy=(a+3)*T
        for y in (cy-4,cy-3,cy+2,cy+3): P(x,y,YEL)
        if (x//10)%2==0:
            for y in ((a+2)*T-1,(a+4)*T): P(x,y,WHT)
# crosswalks
for a,b in AVE:
    for sa,sb in STR:
        for (cx0) in ((a)*T,(a+6)*T):          # across the street road over avenue sidewalk columns
            for k in range(0,4*T,7): R(cx0,(sa+1)*T+k+1,cx0+2*T,(sa+1)*T+k+4,WHT)
        for (ry0) in (sa*T,(sa+5)*T):          # across the avenue road over street sidewalk rows
            for k in range(0,4*T,7): R((a+2)*T+k+1,ry0,(a+2)*T+k+4,ry0+T,WHT)
# manholes
for _ in range(30):
    x=rnd.randint(2,COLS-3)*T+8; y=rnd.randint(2,ROWS-3)*T+8
    if ave_road(x//T) and str_road(y//T) or (not(ave_road(x//T)) and not(str_road(y//T))): continue
    for dy in range(-4,5):
        for dx in range(-4,5):
            if dx*dx+dy*dy<=16: P(x+dx,y+dy,hx("#2a2440") if (dx+dy)%3 else hx("#4a4264"))
# ---------------- building shadows on the ground (light from top-left)
def darken(x0,y0,x1,y1,k):
    for y in range(max(0,y0),min(H,y1)):
        for x in range(max(0,x0),min(W,x1)): px[x,y]=lerp(px[x,y],hx("#14102a"),k)
KINDS=[("brick",hx("#a8404c"),hx("#7a2f4c")),("brown",hx("#8a5a4a"),hx("#5f3a3a")),("orange",hx("#d0782f"),hx("#a04d3a")),
       ("lime",hx("#c8b8a0"),hx("#8e8090")),("blue",hx("#5a6a9a"),hx("#3a4a78")),("dbrick",hx("#7a3040"),hx("#4a2040"))]
BUILD=[]
def plan_row(c0,c1,top_row):
    x=c0; out=[]
    while x<c1:
        w=rnd.choice((4,5,6,7,8))
        if c1-(x+w)<4: w=c1-x
        out.append((x,top_row,w,6,rnd.choice(KINDS))); x+=w
        if x<c1-4 and rnd.random()<.32: x+=rnd.choice((1,2))        # narrow alley between buildings
    return out
for c0,c1 in BLK_C:
    for r0,r1 in BLK_R:
        BUILD+=plan_row(c0,c1,r0); BUILD+=plan_row(c0,c1,r0+9)
def FL(bx,by):
    north=by in NORTH
    if north: return 2+int(hsh(bx,by,5)*3)                        # backs onto a street: kept low so the road stays readable
    n=2+int(hsh(bx,by,5)*4)
    if hsh(bx,by,13)<.18: n+=3                                    # the odd tall walk-up towering over the alley behind it
    return n
NEON=[]; BRECTS=[]
def hidden(x,y): return any(a<=x<c and b<=y<e for a,b,c,e in BRECTS)
for bx,by,bw,bh,k in BUILD:
    n=FL(bx,by); yb=(by+bh)*T
    darken(bx*T+4,yb,(bx+bw)*T+10+n*3,yb+16+n*9,.40)          # taller = longer shadow
    darken((bx+bw)*T,yb-n*20-30,(bx+bw)*T+8+n*2,yb,.30)
    if hsh(bx,by,9)<.42:
        NEON.append((bx*T+bw*T-8,yb+4,rnd.choice((hx("#ff3fa8"),hx("#3fe0ff"),hx("#7aff6a")))))
def glow(cx,cy,col,r=26):
    for rr,k in ((r,.10),(int(r*.7),.12),(int(r*.4),.16)):
        for y in range(max(0,cy-rr),min(H,cy+rr)):
            for x in range(max(0,cx-rr),min(W,cx+rr)):
                if (x-cx)**2+(y-cy)**2<=rr*rr: px[x,y]=lerp(px[x,y],col,k)
for nx,ny,col in NEON: glow(nx,ny+6,col)
# ---------------- draw buildings
NAVY=hx("#2a2858"); LIT=hx("#ffd36b"); CREAM=hx("#e8d8c0"); BLK=hx("#1d1a3a")
def desat(c,t=.38): g=sum(c)//3; return lerp(lerp(c,(g,g,g),t),(0,0,0),.1)
def blend(x,y,col,k):
    if 0<=x<W and 0<=y<H: px[x,y]=lerp(px[x,y],col,k)
def building(bx,by,bw,bh,kind):
    name,lit,shd=kind; lit,shd=desat(lit),desat(shd)
    n=FL(bx,by); x0=bx*T; w=bw*T; yb=(by+bh)*T; fh=20*n+24; rf=28; y0=yb-fh-rf; fy=y0+rf
    r=random.Random(bx*131+by); BRECTS.append((x0,y0-30,x0+w,fy+fh))
    # stepped rooftop tier on some tall buildings
    if n>=3 and r.random()<.35 and w>=64:
        tx0,tx1=x0+12,x0+w-12
        R(tx0,y0-16,tx1,y0+2,lerp(lit,(0,0,0),.25)); R(tx0,y0-16,tx1,y0-14,CREAM)
        for k in range((tx1-tx0)//16):
            R(tx0+5+k*16,y0-11,tx0+11+k*16,y0-4,LIT if r.random()<.3 else NAVY)
        R(tx0,y0-24,tx1,y0-16,hx("#4a4058")); R(tx0,y0-24,tx1,y0-22,hx("#7a6a8a")); d.rectangle([tx0,y0-24,tx1-1,y0-1],outline=OUT)
    # roof
    R(x0,y0,x0+w,y0+rf,hx("#4a4058"))
    for y in range(y0,y0+rf):
        for x in range(x0,x0+w):
            if hsh(x,y)<.12: P(x,y,hx("#5a5068"))
    R(x0,y0,x0+w,y0+2,hx("#7a6a8a")); R(x0,y0,x0+2,y0+rf,hx("#6a5a7a")); R(x0+w-2,y0,x0+w,y0+rf,hx("#3a3048")); R(x0,y0+rf-3,x0+w,y0+rf,hx("#2a2238"))
    for k in range(r.randint(1,3)):
        t=r.random(); cx=x0+6+int(r.random()*(w-26)); cy=y0+5+r.randint(0,9)
        if t<.35: R(cx,cy,cx+10,cy+8,hx("#8a8aa0")); R(cx+2,cy+2,cx+8,cy+6,hx("#5a5a78")); R(cx,cy+8,cx+10,cy+10,hx("#3a3048"))
        elif t<.6: R(cx,cy,cx+12,cy+8,hx("#7ab0d8")); R(cx,cy,cx+12,cy+1,hx("#c8e4f4")); R(cx,cy+8,cx+12,cy+10,hx("#3a3048"))
        elif t<.8: R(cx,cy,cx+14,cy+10,hx("#6a5a7a")); R(cx+5,cy+4,cx+9,cy+10,hx("#2a2238")); R(cx,cy+10,cx+14,cy+12,hx("#2a2238"))   # stair bulkhead
        else: R(cx,cy-6,cx+1,cy+8,hx("#2a2238")); R(cx-3,cy-3,cx+4,cy-2,hx("#2a2238"))                                                 # antenna
    # facade with weathered brick
    R(x0,fy,x0+w,fy+fh,lit)
    for y in range(fy,fy+fh):
        for x in range(x0,x0+w):
            row=(y-fy)//3; off=3 if row%2 else 0; j=hsh(row,(x-x0+off)//6,bx)
            c=lerp(lit,(0,0,0),.06+.12*j) if j<.78 else lerp(lit,(200,170,140),.14)
            if (y-fy)%3==0 or (x-x0+off)%6==0: c=lerp(lit,(0,0,0),.30)
            P(x,y,c)
    R(x0,fy,x0+w,fy+2,desat(CREAM)); R(x0,fy+2,x0+w,fy+4,shd)
    R(x0,fy,x0+3,fy+fh,lerp(lit,(255,225,190),.18)); R(x0+w-3,fy,x0+w,fy+fh,shd)
    cols=max(1,(w-8)//16); sx0=x0+(w-cols*16)//2+4
    for fl in range(n):
        wy=fy+6+20*fl
        for k in range(cols):
            wx=sx0+k*16
            R(wx-1,wy-1,wx+9,wy+15,desat(CREAM))
            on=hsh(bx,by,k,fl)<.38; broken=hsh(bx,by,k,fl,3)<.07
            R(wx,wy,wx+8,wy+14,LIT if on else NAVY)
            if on: R(wx,wy,wx+8,wy+4,hx("#ffe9a0")); R(wx+3,wy,wx+5,wy+14,hx("#c8963a"))
            else:
                R(wx+1,wy+8,wx+7,wy+13,hx("#3a3a78"))
                if broken: R(wx,wy,wx+8,wy+14,hx("#14102a")); R(wx,wy+4,wx+8,wy+10,hx("#6a4a30")); d.line([(wx,wy+4),(wx+8,wy+10)],fill=hx("#3a2418"))   # boarded
            R(wx-2,wy+15,wx+10,wy+17,desat(CREAM)); R(wx-2,wy+17,wx+10,wy+18,shd)
            for _ in range(2):                                     # grime drip under the sill
                dx=wx+r.randint(0,7); L=r.randint(4,14)
                for yy in range(wy+18,wy+18+L): blend(dx,yy,hx("#14102a"),.28)
    # ground floor
    gy=fy+fh-24
    if r.random()<.55:
        ac=r.choice(((hx("#a8404c"),hx("#d8c8b8")),(hx("#3a8a86"),hx("#c8d8d0")),(hx("#b8883a"),hx("#e0d0b0"))))
        for x in range(x0+4,x0+w-4): R(x,gy,x+1,gy+7,ac[0] if ((x-x0)//4)%2==0 else ac[1])
        R(x0+4,gy+7,x0+w-4,gy+9,hx("#14102a"))
        R(x0+6,gy+9,x0+w-6,fy+fh-1,lerp(hx("#5a5aa0"),LIT,.5) if r.random()<.6 else hx("#2a2858"))
        if r.random()<.5: R(x0+8,gy+12,x0+w-8,gy+14,hx("#14102a"))        # shutter bars
    else:
        dx=x0+w//2-5
        R(dx-2,gy+4,dx+12,fy+fh,desat(CREAM)); R(dx,gy+6,dx+10,fy+fh,hx("#4a2a30")); R(dx+1,gy+7,dx+9,gy+11,LIT); R(dx+8,gy+14,dx+9,gy+15,hx("#e8c868"))
        R(dx-4,fy+fh-3,dx+14,fy+fh,hx("#a8a0c0")); R(dx-6,fy+fh-1,dx+16,fy+fh,hx("#7a7298"))
    # graffiti tags low on the wall
    if r.random()<.45:
        for _ in range(r.randint(1,3)):
            gc=r.choice((hx("#ff4fa0"),hx("#4fd0ff"),hx("#b8ff4f"),hx("#ffffff"),hx("#ff8a2a")))
            tx=x0+r.randint(2,max(3,w-30)); ty=fy+fh-r.randint(4,12); pts=[(tx,ty)]
            for _ in range(r.randint(5,9)): tx+=r.randint(2,5); ty=max(fy+fh-16,min(fy+fh-2,ty+r.randint(-4,4))); pts.append((tx,ty))
            d.line(pts,fill=gc,width=1)
    # neon sign on this building (matches glow list)
    for nx,ny,col in NEON:
        if nx==x0+w-8 and ny==yb+4:
            R(nx-1,gy-2,nx+4,gy+18,hx("#14102a")); R(nx,gy-1,nx+3,gy+17,col); R(nx+1,gy,nx+2,gy+16,lerp(col,(255,255,255),.7))
            R(x0+8,gy+2,x0+8+min(26,w//2),gy+4,col)
    # fire escape on every floor
    if name in("brick","brown","dbrick","orange","lime") and r.random()<.8 and cols>=2:
        ex=sx0-4; ex2=sx0+cols*16-4
        for fl in range(n):
            py=fy+6+20*fl+17
            R(ex,py,ex2+2,py+2,BLK)
            for xx in range(ex,ex2+2,3): R(xx,py-5,xx+1,py,BLK)
            R(ex,py-5,ex2+2,py-4,BLK)
            if fl<n-1: d.line([(ex2-2,py+2),(ex+6,py+20)],fill=BLK,width=1); d.line([(ex2,py+2),(ex+8,py+20)],fill=BLK,width=1)
            else:                                                   # drop ladder hanging off the lowest landing
                for yy in range(py+2,py+14,3): R(ex+4,yy,ex+10,yy+1,BLK)
                R(ex+4,py+2,ex+5,py+14,BLK); R(ex+9,py+2,ex+10,py+14,BLK)
    # scaffolding with netting
    if r.random()<.2:
        for k in range(0,w,14): R(x0+k+2,fy+fh-22-20*min(2,n-1),x0+k+4,fy+fh,hx("#8a8a9a"))
        for fl in range(min(3,n)):
            sy=fy+fh-24-20*fl; R(x0,sy,x0+w,sy+3,hx("#a08a5a")); R(x0,sy+3,x0+w,sy+4,hx("#4a3a28"))
        for y in range(fy+fh-24-20*(min(3,n)-1),fy+fh):
            for x in range(x0,x0+w):
                if (x+y)%3==0: blend(x,y,hx("#2a4a3a"),.55)
    # water tower
    if hsh(bx,by,77)<.28 and w>=64:
        tx=x0+w//2-6+r.randint(-8,8); base=y0+18
        for lx in (tx,tx+11): R(lx,base-4,lx+2,base+2,hx("#2a2238"))
        R(tx-2,base-22,tx+16,base-3,hx("#8a5a3a"))
        for yy in (base-20,base-14,base-8): R(tx-2,yy,tx+16,yy+1,hx("#3a2430"))
        for xx in range(tx-2,tx+16,4): R(xx,base-22,xx+1,base-3,hx("#6a4228"))
        R(tx-2,base-22,tx+3,base-3,hx("#a8704a")); R(tx-3,base-26,tx+17,base-22,hx("#4a2e38")); R(tx+4,base-30,tx+10,base-26,hx("#4a2e38"))
    # grime: roof/cornice stains, mold near the ground, peeling flecks
    for _ in range(6):
        sx=x0+r.randint(4,w-6); L=r.randint(14,fh//2)
        for yy in range(fy+4,fy+4+L): blend(sx,yy,hx("#14102a"),.16); blend(sx+1,yy,hx("#14102a"),.10)
    for _ in range(6):
        mx=x0+r.randint(3,w-8); my=fy+fh-r.randint(30,60)
        for yy in range(my,my+r.randint(5,11)):
            for xx in range(mx,mx+r.randint(4,10)): 
                if hsh(xx,yy,bx)<.7: blend(xx,yy,hx("#3a5a48"),.5)
    for _ in range(16):
        fx=x0+r.randint(3,w-6); fy2=fy+r.randint(6,fh-8)
        R(fx,fy2,fx+2,fy2+1,lerp(lit,(230,210,180),.45)); R(fx+1,fy2+1,fx+3,fy2+2,lerp(lit,(0,0,0),.3))
    d.rectangle([x0,y0,x0+w-1,fy+fh-1],outline=OUT)
# ---------------- everything that stands up is y-sorted, so tall buildings hide what is behind them
DRAW=[]
def add(basey,fn): DRAW.append((basey,len(DRAW),fn))
for b in BUILD: add((b[1]+b[3])*T,lambda b=b: building(*b))
def tree(cx,cy):
    for dy in range(-3,5):
        for dx in range(-9,10):
            if (dx/9)**2+(dy/4)**2<=1 and 0<=cx+dx<W and 0<=cy+dy+9<H: px[cx+dx,cy+dy+9]=lerp(px[cx+dx,cy+dy+9],(10,10,30),.35)
    R(cx-1,cy+2,cx+1,cy+9,hx("#4a2f44"))
    G=[hx("#1f5a3a"),hx("#2f8a3a"),hx("#4fb83a"),hx("#8ee04a"),hx("#d0f470")]
    tr=random.Random(cx*7+cy)
    lumps=[(cx+tr.uniform(-1,1)*5,cy+tr.uniform(-1,1)*4,tr.uniform(3,5)) for _ in range(9)]
    for li,(lx,ly,r) in enumerate(sorted(lumps,key=lambda l:l[1]+l[0]*.5)):
        for y in range(int(ly-r)-1,int(ly+r)+2):
            for x in range(int(lx-r)-1,int(lx+r)+2):
                dx,dy=x-lx,y-ly
                if dx*dx+dy*dy>r*r: continue
                t=(-dx*.6-dy*.8)/r; k=0 if t<-.5 else 1 if t<0 else 2 if t<.45 else 3
                P(x,y,G[k])
    for _ in range(3): P(int(cx+tr.uniform(-6,3)),int(cy+tr.uniform(-6,0)),G[4])
def lamp(cx,cy):
    R(cx,cy,cx+2,cy+10,hx("#2a2a48")); R(cx-2,cy-3,cx+4,cy+1,hx("#ffe0a8")); R(cx-1,cy-2,cx+3,cy,hx("#fff4d0"))
def hydrant(cx,cy):
    R(cx,cy,cx+5,cy+7,hx("#d83030")); R(cx-1,cy+2,cx+6,cy+4,hx("#a02020")); R(cx+1,cy-2,cx+4,cy,hx("#d83030"))
for a,b in STR:
    for c in range(1,COLS-1):
        if ave_road(c) or in_ave_col(c): continue
        if c%8==3:
            add(a*T+17,lambda c=c,a=a: tree(c*T+8,a*T+8)); add((a+5)*T+17,lambda c=c,a=a: tree(c*T+8,(a+5)*T+8))
        if c%16==9: add(a*T+13,lambda c=c,a=a: lamp(c*T+3,a*T+3)); add((a+5)*T+13,lambda c=c,a=a: lamp(c*T+11,(a+5)*T+3))
        if c%24==13: add(a*T+12,lambda c=c,a=a: hydrant(c*T+2,a*T+5))
for a,b in AVE:
    for r in range(1,ROWS-1):
        if in_street_row(r) or str_road(r): continue
        if r%8==3 and not in_street_row(r-1) and not in_street_row(r+1):
            add(r*T+17,lambda a=a,r=r: tree(a*T+24,r*T+8)); add(r*T+17,lambda a=a,r=r: tree((a+7)*T+8,r*T+8))
        if r%14==9: add(r*T+10,lambda a=a,r=r: (lamp(a*T+6,r*T),lamp((a+7)*T+6,r*T)))
def bags(x,y,k=3):
    for i in range(k):
        bx,by=x+i*6-(i//3)*15,y-(i//3)*4
        for dy in range(-3,4):
            for dx in range(-4,5):
                if (dx/4)**2+(dy/3)**2<=1: P(bx+dx,by+dy,hx("#14121e") if dx+dy>1 else hx("#3a3a50"))
        P(bx-1,by-2,hx("#6a6a88"))
def clutter(x,y,t):
    if t<.35:
        R(x,y,x+26,y+14,hx("#2f6a4a")); R(x,y,x+26,y+4,hx("#4f9a6a")); R(x,y+14,x+26,y+16,hx("#14102a")); d.rectangle([x,y,x+25,y+13],outline=OUT)
    elif t<.6: bags(x,y)
    elif t<.8:
        R(x,y,x+10,y+10,hx("#8a5a3a")); R(x,y,x+10,y+1,hx("#c08a5a")); R(x,y+5,x+10,y+6,hx("#4a2e1e")); d.rectangle([x,y,x+9,y+9],outline=OUT)
    else:
        for dy in range(-3,4):
            for dx in range(-8,9):
                if (dx/8)**2+(dy/3)**2<=1: P(x+dx,y+dy,hx("#3a4a78") if dx+dy<4 else hx("#5a6aa0"))
for c0,c1 in BLK_C:
    for r0,r1 in BLK_R:
        ay=(r0+6)*T
        for _ in range(9):
            x=rnd.randint(c0*T+10,c1*T-40); y=ay+22+rnd.randint(0,10); t=rnd.random()
            add(y+16,lambda x=x,y=y,t=t: clutter(x,y,t))
for a,b in STR:                                                   # NYC curbside trash piles
    for c in range(2,COLS-3):
        if in_ave_col(c) or in_ave_col(c+1) or rnd.random()>.07: continue
        x=c*T+4; y=a*T+11 if a>0 else (a+5)*T+11
        add(y+4,lambda x=x,y=y: bags(x,y,rnd.randint(3,6)))
# ---------------- sprites: cars and people, drawn into small RGBA images then outlined
def outlined(s):
    dil=s.split()[3].point(lambda v:255 if v else 0).filter(ImageFilter.MaxFilter(3))
    out=Image.new("RGBA",s.size,(0,0,0,0)); out.paste(Image.new("RGBA",s.size,OUT+(255,)),(0,0),dil); out.alpha_composite(s); return out
def place(s,x,y):
    img.paste(s.convert("RGB"),(x,y),s)
def shade(cx,cy,rx,ry,k=.5):
    for y in range(cy-ry,cy+ry+1):
        for x in range(cx-rx,cx+rx+1):
            if ((x-cx)/rx)**2+((y-cy)/max(ry,1))**2<=1: blend(x,y,hx("#0c0a1c"),k)
LIGHTS=[]
GLASS=hx("#26305a"); GLASS_HI=hx("#6a7ab8"); TIRE=hx("#141220"); HEAD=hx("#fff2c0"); TAIL=hx("#ff3a3a")
TAXI=hx("#f6c431")
CAR_COLS=[hx("#c8c8d0"),hx("#2a2a34"),hx("#8a2430"),hx("#3a4a7a"),hx("#e8e4dc"),hx("#5a6a5a"),hx("#6a6a78"),hx("#a85a2a")]
def car_h(x,y,kind,body,right):
    L=48 if kind=="truck" else 34
    s=Image.new("RGBA",(L+2,18),(0,0,0,0)); g=ImageDraw.Draw(s)
    dk=lerp(body,(0,0,0),.38); lt=lerp(body,(255,255,255),.35)
    for wx in (5,L-11): g.rectangle([1+wx,12,1+wx+5,15],fill=TIRE)
    if kind=="truck":
        box=hx("#d8d4cc")
        g.rectangle([1,1,L-14,13],fill=lerp(box,(0,0,0),.3)); g.rectangle([1,1,L-14,9],fill=box)
        for k in range(4,L-16,7): g.line([(1+k,2),(1+k,8)],fill=lerp(box,(0,0,0),.15))
        g.rectangle([L-13,3,L,13],fill=dk); g.rectangle([L-13,3,L,9],fill=body)
        g.rectangle([L-6,4,L-2,8],fill=GLASS); g.rectangle([L-6,10,L-2,11],fill=GLASS_HI)
        g.rectangle([L,4,L,5],fill=HEAD); g.rectangle([1,10,1,12],fill=TAIL)
    else:
        g.rectangle([1,4,L,13],fill=dk); g.rectangle([1,2,L,10],fill=body)
        g.line([(2,2),(L-1,2)],fill=lt)
        g.rectangle([10,1,L-9,9],fill=GLASS); g.rectangle([13,2,L-13,8],fill=lt if kind!="taxi" else body)
        g.line([(L-9,2),(L-9,8)],fill=GLASS_HI)                     # windshield glint
        g.rectangle([11,10,L-10,11],fill=GLASS); g.line([(12,10),(16,10)],fill=GLASS_HI)
        if kind=="taxi":
            g.rectangle([L//2-2,4,L//2+2,6],fill=hx("#fff6d8"))
            for k in range(3,L-2,2): g.point((k,12),fill=hx("#14121e"))
        for p in ((1,2),(L,2),(1,13),(L,13)): s.putpixel(p,(0,0,0,0))
        g.rectangle([L,3,L,4],fill=HEAD); g.rectangle([L,8,L,9],fill=HEAD)
        g.rectangle([1,3,1,4],fill=TAIL); g.rectangle([1,8,1,9],fill=TAIL)
    if not right: s=s.transpose(Image.FLIP_LEFT_RIGHT)
    s=outlined(s); shade(x+L//2,y+15,L//2+1,3,.45); place(s,x-1,y)
    fx=x+L+2 if right else x-2; bx=x if right else x+L
    LIGHTS.append((fx,y+7,hx("#ffe8a0"),12)); LIGHTS.append((bx,y+7,hx("#ff3040"),6))
def car_v(x,y,kind,body,down):
    L=46 if kind=="truck" else 30
    s=Image.new("RGBA",(20,L+4),(0,0,0,0)); g=ImageDraw.Draw(s)
    dk=lerp(body,(0,0,0),.38); lt=lerp(body,(255,255,255),.35)
    for wy in (5,L-9): g.rectangle([1,1+wy,2,1+wy+5],fill=TIRE); g.rectangle([17,1+wy,18,1+wy+5],fill=TIRE)
    if kind=="truck":
        box=hx("#d8d4cc")
        if down:
            g.rectangle([2,1,17,L-15],fill=box); g.rectangle([2,L-15,17,L-13],fill=lerp(box,(0,0,0),.3))
            g.rectangle([3,L-13,16,L],fill=body); g.rectangle([4,L-9,15,L-5],fill=GLASS); g.rectangle([3,L-1,16,L+1],fill=dk)
            g.point((4,L),fill=HEAD); g.point((15,L),fill=HEAD)
        else:
            g.rectangle([3,1,16,13],fill=body); g.rectangle([4,4,15,8],fill=GLASS)
            g.rectangle([2,13,17,L-2],fill=box); g.rectangle([2,L-2,17,L+1],fill=lerp(box,(0,0,0),.3))
            g.point((3,L),fill=TAIL); g.point((16,L),fill=TAIL)
    else:
        g.rectangle([2,1,17,L-1],fill=body); g.rectangle([2,L-1,17,L+1],fill=dk)
        g.line([(3,1),(3,L-2)],fill=lt)
        c0,c1=(9,L-7) if down else (7,L-9)
        g.rectangle([3,c0,16,c1],fill=GLASS); g.rectangle([5,c0+2,14,c1-2],fill=lt if kind!="taxi" else body)
        g.line([(4,c1 if down else c0),(15,c1 if down else c0)],fill=GLASS_HI)
        if kind=="taxi": g.rectangle([8,(c0+c1)//2-1,11,(c0+c1)//2+1],fill=hx("#fff6d8"))
        lc=HEAD if down else TAIL
        g.rectangle([3,L,5,L],fill=lc); g.rectangle([14,L,16,L],fill=lc)
        for p in ((2,1),(17,1),(2,L+1),(17,L+1)): s.putpixel(p,(0,0,0,0))
    s=outlined(s); shade(x+9,y+L+1,10,3,.45); place(s,x-1,y-1)
    if down: LIGHTS.append((x+9,y+L+6,hx("#ffe8a0"),12)); LIGHTS.append((x+9,y-1,hx("#ff3040"),5))
    else: LIGHTS.append((x+9,y+L+2,hx("#ff3040"),6))
def pick_car():
    t=rnd.random()
    if t<.45: return "taxi",TAXI
    if t<.55: return "truck",rnd.choice((hx("#3a5a8a"),hx("#8a2a2a"),hx("#e8e4dc")))
    return "car",rnd.choice(CAR_COLS)
def near_cross_v(y): return any(abs(y-(sa+3)*T)<60 for sa,sb in STR)
def near_cross_h(x): return any(abs(x-(a+4)*T)<80 for a,b in AVE)
for a,b in AVE:                                                    # avenues: two lanes down, two lanes up
    for lane in range(4):
        lx=(a+2)*T+lane*16; down=lane<2; y=rnd.randint(0,60)
        while y<H-50:
            kind,col=pick_car(); L=46 if kind=="truck" else 30
            if not near_cross_v(y) and not near_cross_v(y+L):
                add(y+L+2,lambda lx=lx,y=y,kind=kind,col=col,down=down: car_v(lx,y,kind,col,down))
            y+=L+rnd.choice((6,8,10,40,90,160))
for a,b in STR:                                                    # streets: west on top, east below
    for lane in range(4):
        ly=(a+1)*T+lane*16; right=lane>=2; x=rnd.randint(0,80)
        while x<W-50:
            kind,col=pick_car(); L=48 if kind=="truck" else 34
            if not near_cross_h(x) and not near_cross_h(x+L) and rnd.random()<.75:
                add(ly+16,lambda x=x,ly=ly,kind=kind,col=col,right=right: car_h(x,ly,kind,col,right))
            x+=L+rnd.choice((6,8,12,60,120))
SKIN=[hx("#f0c8a0"),hx("#d8a070"),hx("#a86a40"),hx("#6a4028"),hx("#4a2c1c")]
HAIR=[hx("#1a1420"),hx("#3a2418"),hx("#6a4020"),hx("#c8a050"),hx("#8a8a90"),hx("#a83020")]
COAT=[hx("#3a3a50"),hx("#5a3a2a"),hx("#2a4a3a"),hx("#7a2a30"),hx("#c8b088"),hx("#1e1e2a"),hx("#d8c040"),hx("#3a6a9a"),hx("#a84a8a"),hx("#e86a2a")]
PANTS=[hx("#20203a"),hx("#1a1a22"),hx("#4a4a6a"),hx("#8a7a5a"),hx("#3a4a7a")]
def person(fx,fy,seed,face):
    r=random.Random(seed); sk,hr,ct,pt=r.choice(SKIN),r.choice(HAIR),r.choice(COAT),r.choice(PANTS)
    s=Image.new("RGBA",(12,21),(0,0,0,0)); g=ImageDraw.Draw(s); cd=lerp(ct,(0,0,0),.3)
    step=r.random()<.5
    # legs + shoes
    if face in "LR" and step: g.rectangle([3,14,4,18],fill=pt); g.rectangle([7,14,8,17],fill=lerp(pt,(0,0,0),.3)); g.rectangle([2,18,4,19],fill=TIRE); g.rectangle([7,17,9,18],fill=TIRE)
    else: g.rectangle([4,14,5,18],fill=pt); g.rectangle([6,14,7,18 if not step else 17],fill=lerp(pt,(0,0,0),.25)); g.rectangle([4,19,5,19],fill=TIRE); g.rectangle([6,19 if not step else 18,7,19 if not step else 18],fill=TIRE)
    # body + arms
    long_coat=r.random()<.35
    g.rectangle([3,8,8,14 if long_coat else 13],fill=ct); g.line([(3,8),(3,13)],fill=lerp(ct,(255,255,255),.2))
    g.rectangle([2,9,2,12],fill=cd); g.rectangle([9,9,9,12],fill=cd); g.point((2,13),fill=sk); g.point((9,13),fill=sk)
    if face=="U" and r.random()<.5: g.rectangle([4,9,7,12],fill=r.choice((hx("#2a4a6a"),hx("#6a2a2a"),hx("#3a3a3a"))))   # backpack
    elif r.random()<.25: g.rectangle([9,11,10,14],fill=hx("#4a3020"))                                                    # bag
    # head
    g.rectangle([4,3,7,7],fill=sk); g.rectangle([4,2,7,3],fill=hr)
    if face=="D": g.point((4,4),fill=hr); g.point((7,4),fill=hr); g.point((5,5),fill=TIRE); g.point((6,5),fill=TIRE)
    elif face=="U": g.rectangle([4,2,7,6],fill=hr)
    elif face=="R": g.rectangle([4,2,5,6],fill=hr); g.point((7,5),fill=TIRE)
    else: g.rectangle([6,2,7,6],fill=hr); g.point((4,5),fill=TIRE)
    hat=r.random()
    if hat<.2: g.rectangle([4,1,7,3],fill=r.choice((hx("#c83030"),hx("#2a2a3a"),hx("#e8c040"))))                     # beanie
    elif hat<.3: g.rectangle([3,2,8,2],fill=hx("#1a1a2a")); g.rectangle([4,0,7,2],fill=hx("#1a1a2a"))                # cap
    s=outlined(s); shade(fx,fy,5,2,.45); place(s,fx-6,fy-19)
def cart(x,y):
    shade(x+11,y+18,12,3,.45)
    s=Image.new("RGBA",(24,22),(0,0,0,0)); g=ImageDraw.Draw(s)
    g.rectangle([2,10,21,18],fill=hx("#b8bcc8")); g.rectangle([2,10,21,11],fill=hx("#e8ecf4")); g.rectangle([2,15,21,18],fill=hx("#7a7e8a"))
    g.rectangle([4,19,6,20],fill=TIRE); g.rectangle([17,19,19,20],fill=TIRE); g.line([(11,3),(11,10)],fill=hx("#3a3a48"))
    for k in range(0,20): g.line([(1+k,2+abs(k-10)//4),(1+k,5)],fill=hx("#2a5ab0") if (k//3)%2 else hx("#f0c838"))
    s=outlined(s); place(s,x,y)
    LIGHTS.append((x+11,y+8,hx("#ffd890"),14))
# pedestrians: walkers along every sidewalk, some groups and crossers
for a,b in STR:
    for row,sy in ((a,a*T+13),(a+5,(a+5)*T+13)):
        if row==0: continue
        for x in range(8,W-8,1):
            if in_ave_col(x//T) or rnd.random()>.011: continue
            face=rnd.choice("LRLRD"); add(sy,lambda x=x,sy=sy,face=face: person(x,sy,x*31+sy,face))
for a,b in AVE:
    for col_x in (a*T+10,a*T+24,(a+6)*T+8,(a+6)*T+22):
        if col_x<6 or col_x>W-6: continue
        for y in range(20,H-4):
            if in_street_row(y//T) or rnd.random()>.008: continue
            face=rnd.choice("UDUDL"); add(y,lambda x=col_x,y=y,face=face: person(x,y,x*17+y*3,face))
for i,(a,b) in enumerate(AVE[:-1]):                               # hot dog carts with a vendor and a customer
    for sa,sb in STR[1:]:
        if hsh(a,sa,21)<.55:
            cx,cy=(a+7)*T-14,sa*T-40
            add(cy+20,lambda cx=cx,cy=cy: cart(cx,cy)); add(cy+24,lambda cx=cx,cy=cy: person(cx+12,cy+24,cx+cy,"U"))
            add(cy+16,lambda cx=cx,cy=cy: person(cx-6,cy+18,cx*3+cy,"R"))
        for sx in ((a+2)*T+20,(a+5)*T+4):                          # people on the crosswalks
            if hsh(a,sa,sx)<.5: y=(sa+1)*T+rnd.randint(8,60); add(y,lambda sx=sx,y=y: person(sx,y,sx+y*7,rnd.choice("UD")))
for _,_,f in sorted(DRAW,key=lambda e:(e[0],e[1])): f()
def steam(cx,cy):
    if hidden(cx,cy): return
    for dy in range(0,10):
        w=4+dy//3
        R(cx-w//2,cy+dy,cx+w//2+1,cy+dy+1,hx("#e8782a") if (dy//2)%2==0 else hx("#e8e0d0"))
    R(cx-4,cy+9,cx+5,cy+11,hx("#1d1a3a"))
    pr=random.Random(cx)
    for k in range(7):
        px0=cx+pr.randint(-3,3)+k//2; py0=cy-4-k*6; rr=4+k//2
        for yy in range(py0-rr,py0+rr+1):
            for xx in range(px0-rr,px0+rr+1):
                if (xx-px0)**2+(yy-py0)**2<=rr*rr: blend(xx,yy,hx("#d8d4e8") if (xx+yy)%2==0 or k<4 else hx("#a8a4c0"),.55-.04*k)
for a,b in STR:
    for t in (.28,.7):
        steam(int(W*t)//T*T+8,(a+3)*T-4)
for a,b in AVE:
    steam((a+4)*T+8,int(H*.45)//T*T)
# lamp light pools (warm flat rings) added after props
for a,b in STR:
    for c in range(1,COLS-1):
        if ave_road(c) or in_ave_col(c): continue
        if c%16==9: glow(c*T+3,a*T+12,hx("#ffb860"),22); glow(c*T+11,(a+5)*T+12,hx("#ffb860"),22)
for lx,ly,col,rr in LIGHTS:
    if not hidden(lx,ly): glow(lx,ly,col,rr)
# ---- moody grade: darker, cooler, desaturated; lights stay bright
try:
    import numpy as np
    A=np.asarray(img).astype("float32")/255
    bright=(A[...,0]>.86)&(A[...,1]>.62)
    neon=((A[...,0]>.9)&(A[...,2]>.5))|((A[...,2]>.9)&(A[...,1]>.8))
    keep=(bright|neon)[...,None]
    g=A.mean(axis=2,keepdims=True)
    G=(A*0.62+g*0.38)*np.array([0.78,0.76,0.95])
    A=np.where(keep,A,G)
    yy,xx=np.mgrid[0:A.shape[0],0:A.shape[1]]
    v=1-0.28*np.clip(((xx/A.shape[1]-.5)**2+(yy/A.shape[0]-.5)**2)*2.2,0,1)
    A=A*v[...,None]
    img=Image.fromarray((np.clip(A,0,1)*255).astype("uint8"))
except Exception as e: print("grade skipped",e)
img.save("city_topdown_art.png")
img.crop((0,0,640,480)).resize((1280,960),Image.NEAREST).save("city_topdown_crop_x2.png")
# close game camera: 480x270 view at 4x = 1920x1080, centred on a busy corner
cx,cy=(AVE[1][0]+4)*T,(STR[2][0]+3)*T
img.crop((cx-300,cy-170,cx+180,cy+100)).resize((1920,1080),Image.NEAREST).save("city_topdown_screenshot.png")
img.resize((W//2,H//2),Image.LANCZOS).save("city_topdown_overview.png")
print(img.size,len(img.getcolors(10**6)),"colours,",len(BUILD),"buildings")
