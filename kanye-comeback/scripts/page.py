#!/usr/bin/env python3
"""Everything the apology is made of (assets/img). The page is the real one: the printed sheet (The Wall Street Journal, A18, Monday,
January 26, 2026) as a documentary holds it for five seconds, 75 frames fused into a scan three times as large, cut out along its own
edges and lifted to the tone of newsprint. Its round portrait comes from the news footage of the same page. About 45 seconds.
usage: python3 -I scripts/page.py <raw folder of kanye-edit> [out folder]"""
import cv2, numpy as np, os, sys
from concurrent.futures import ThreadPoolExecutor
RAW = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/img")
W = lambda n, im, q=88: cv2.imwrite(os.path.join(OUT, n), im, [cv2.IMWRITE_WEBP_QUALITY, q])


def scan():
    """the sheet, fused: averaged, and sharpened"""
    c=cv2.VideoCapture(os.path.join(RAW,'doc_incredible_story.mp4')); f=c.get(5); c.set(1,round(699.3*f)); F=[]
    for i in range(int(5.0*f)):
        ok,im=c.read()
        if not ok: break
        if i%4==0: F.append(im)
    print(len(F),'frames',f,'fps')
    # find the bright photo panel in each frame; keep the ones where it is whole and still
    sift=cv2.SIFT_create(4000); ref=len(F)//2; g=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in F]
    m0=np.zeros(g[0].shape,np.uint8)
    def panel(x):
        b=(cv2.GaussianBlur(x,(0,0),9)>70).astype(np.uint8); k,l,s,_=cv2.connectedComponentsWithStats(b); j=[i for i in range(1,k) if s[i][2]>400 and s[i][3]>500]; return tuple(s[max(j,key=lambda i:s[i][4])][:4]) if j else None
    P=[panel(x) for x in g]; print('panels',P[0],P[ref],P[-1])
    def kp(i):
        p=P[i]; 
        if p is None: return None
        m=np.zeros(g[i].shape,np.uint8); m[p[1]+4:min(p[1]+p[3],925)-4,p[0]+4:p[0]+p[2]-4]=255; return sift.detectAndCompute(g[i],m)
    with ThreadPoolExecutor(4) as ex: K=list(ex.map(kp,range(len(F))))
    bf=cv2.BFMatcher(); kr,dr=K[ref]; H=[]
    for i,k in enumerate(K):
        if k is None or k[1] is None or len(k[0])<200: H.append(None); continue
        q=[a for a,b in bf.knnMatch(k[1],dr,k=2) if a.distance<.7*b.distance]
        if len(q)<80: H.append(None); continue
        h,mk=cv2.findHomography(np.float32([k[0][a.queryIdx].pt for a in q]),np.float32([kr[a.trainIdx].pt for a in q]),cv2.USAC_MAGSAC,.8); H.append((h,int(mk.sum())))
    ok=[i for i,h in enumerate(H) if h and h[1]>150]; print('aligned',len(ok),'of',len(F),'inliers',[H[i][1] for i in ok][::12])
    x,y,w,h=P[ref]; x-=6; y-=2; S=3; W2,H2=(w+12)*S,(h+4)*S; T=np.array([[S,0,-x*S],[0,S,-y*S],[0,0,1]],float)
    def wr(i): return cv2.warpPerspective(F[i],T@H[i][0],(W2,H2),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    acc=np.zeros((H2,W2,3),np.float32); n=0
    with ThreadPoolExecutor(4) as ex:
        for a in ex.map(wr,ok): acc+=a; n+=1
    acc/=n; raw=np.clip(acc,0,255).astype(np.uint8); print(acc.shape,'origin',(x,y))
    s=acc+1.6*(acc-cv2.GaussianBlur(acc,(0,0),2.6))+.8*(acc-cv2.GaussianBlur(acc,(0,0),1.3)); s=np.clip(s,0,255).astype(np.uint8); return raw,s


def sheet(raw, s):
    """the sheet cut out and lit like newsprint, 1548 x 2688 with alpha"""
    s,raw=s.astype(np.float32),raw.astype(np.float32); H,W=s.shape[:2]
    # the sheet's own edges, traced on the scan (full-size px)
    L=[(336,52),(332,200),(329,420),(326,600),(325,690),(318,702),(318,760),(316,1000),(312,1200),(309,1330),(306,1376),(300,1392),(304,1410),(310,1440),(306,1600),(300,1760),(294,1960),(291,2200),(290,2450),(290,2706)]
    R=[(1786,56),(1792,240),(1800,420),(1808,640),(1818,820),(1828,1010),(1836,1190),(1846,1330),(1858,1392),(1856,1412),(1862,1450),(1870,1500),(1873,1700),(1875,1960),(1877,2300),(1878,2706)]
    T=[(336,52),(470,58),(600,66),(760,76),(900,79),(1040,78),(1200,77),(1330,72),(1450,64),(1600,58),(1786,56)]
    rng=np.random.default_rng(5); B=[(x,2700+rng.normal(0,1.6)) for x in range(290,1880,9)]
    src=np.float32([[334,60],[1788,60],[1878,2704],[290,2704]]); PW,PH=1500,2640; dst=np.float32([[0,8],[PW,8],[PW,PH],[0,PH]]); M=cv2.getPerspectiveTransform(src,dst)
    pad=24; M=np.array([[1,0,pad],[0,1,pad],[0,0,1]],float)@M; OW,OH=PW+2*pad,PH+2*pad
    # snap the traced side edges to the strongest step near them, so the cut follows the paper
    g=cv2.GaussianBlur(raw.mean(2),(0,0),1.5)
    def snap(P,side):
        P=np.array(P,float); ys=np.arange(P[0,1],P[-1,1],6); xs=np.interp(ys,P[:,1],P[:,0]); o=[]
        for y,x in zip(ys,xs):
            q=np.arange(int(x)-9,int(x)+10); d=np.abs(g[int(y),q+3]-g[int(y),q-3])-.35*np.abs(q-x); o.append(q[d.argmax()])
        o=cv2.medianBlur(np.float32(o).reshape(-1,1),5).ravel(); return [(a+(2.5 if side=='L' else -2.5),b) for a,b in zip(o,ys)]
    Ls,Rs=snap(L,'L'),snap(R,'R'); poly=np.array(T+Rs+B[::-1]+Ls[::-1],np.float32); m=np.zeros((H*2,W*2),np.uint8); cv2.fillPoly(m,[np.int32(poly*2)],255); m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA)
    # newsprint tone: most of the room's lighting taken out, the folds' own shading kept, ink dark
    lum=raw.mean(2); inside=m>250; paper=cv2.morphologyEx(np.uint8(np.clip(lum,0,255)),cv2.MORPH_CLOSE,np.ones((31,31),np.uint8)).astype(np.float32); paper[~inside]=np.nan
    f=np.where(inside,paper,0); w=inside.astype(np.float32); big=cv2.GaussianBlur(f,(0,0),110)/(cv2.GaussianBlur(w,(0,0),110)+1e-3); 
    gray=s.mean(2); k=gray/np.maximum(big,30); shade=np.clip(k,0,1.35); x=np.clip((shade-.30)/(1.0-.30),0,1.45); v=26+(222-26)*np.power(np.clip(x,0,1.25),.92); v=np.clip(v,0,246)
    rgb=np.dstack([v*.955,v*.985,v*1.0])   # BGR, a breath warm
    # the little e-mail address at the foot is nobody's business: paper over that line
    fx0,fy0,fx1,fy1=1494,2606,1706,2640; patch=rgb[fy0+40:fy1+40,fx0:fx1]; rgb[fy0:fy1,fx0:fx1]=cv2.GaussianBlur(patch,(0,0),1); 
    o=cv2.warpPerspective(np.dstack([np.clip(rgb,0,255),m.astype(np.float32)]),M,(OW,OH),flags=cv2.INTER_CUBIC,borderValue=(0,0,0,0)); o=np.clip(o,0,255)
    return o.astype(np.uint8)


def portrait():
    """the round portrait beside \"By Ye\", five times as large"""
    c=cv2.VideoCapture(os.path.join(RAW,'wsj_apology.mp4')); f=c.get(5); F=[]
    for i in range(int(6.55*f)):
        ok,im=c.read()
        if i>=int(3.0*f) and i%3==0: F.append(im[0:880,560:1420])
    print(len(F),f); sift=cv2.SIFT_create(3000); g=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in F]
    with ThreadPoolExecutor(4) as ex: K=list(ex.map(lambda x:sift.detectAndCompute(x[:800],None),g))
    kr,dr=K[-1]; bf=cv2.BFMatcher(); S=5
    cir=cv2.HoughCircles(cv2.GaussianBlur(g[-1][:420],(0,0),1.2),cv2.HOUGH_GRADIENT,1.5,200,param1=120,param2=28,minRadius=26,maxRadius=48); x,y,r=cir[0][0]; print('disc in last frame',x,y,r)
    h0=int(r*1.35); T=np.array([[S,0,-(x-h0)*S],[0,S,-(y-h0)*S],[0,0,1]],float); n=0; A=0
    for i,(k,d) in enumerate(K):
        q=[a for a,b in bf.knnMatch(d,dr,k=2) if a.distance<.7*b.distance]
        if len(q)<60: continue
        h,m=cv2.findHomography(np.float32([k[a.queryIdx].pt for a in q]),np.float32([kr[a.trainIdx].pt for a in q]),cv2.USAC_MAGSAC,.8)
        if h is None or m.sum()<50: continue
        A=A+cv2.warpPerspective(F[i],T@h,(2*h0*S,2*h0*S),flags=cv2.INTER_LANCZOS4).astype(np.float32); n+=1
    A/=n; A=np.clip(A+1.5*(A-cv2.GaussianBlur(A,(0,0),4)),0,255); return cv2.cvtColor(A.astype(np.uint8),cv2.COLOR_BGR2GRAY)


def build(o, d):
    """page, falling sheets, the halftone o, macro newsprint and the ink's pin holes"""
    o=o.astype(np.float32); rgb,a=o[...,:3].copy(),o[...,3:]; H,WW=rgb.shape[:2]; rng=np.random.default_rng(3)
    def paper(x0,y0,x1,y1,sy):    # lay clean newsprint (taken sy px lower) over a box, feathered
        p=rgb[y0+sy:y1+sy,x0:x1].copy(); t=rgb[y0-6:y0-2,x0:x1].mean((0,1)); p=p-p.mean((0,1))+t; m=np.zeros((y1-y0,x1-x0),np.float32); m[4:-4,6:-6]=1; m=cv2.GaussianBlur(m,(0,0),2.5)[...,None]; rgb[y0:y1,x0:x1]=rgb[y0:y1,x0:x1]*(1-m)+p*m
    small=rgb.copy()              # the falling sheets keep the printed top line as it is
    paper(1096,2550,1400,2612,-90); small[2550:2612,1096:1400]=rgb[2550:2612,1096:1400]
    paper(104,132,404,182,-52)    # the date is set again by the scene, sharp at any size
    # the round portrait: the page's own is nearly black, the news footage's is not
    d=d.astype(np.float32); d=cv2.GaussianBlur(d,(0,0),1.2); lo,hi=np.percentile(d[90:400,90:400],1),np.percentile(d[90:400,90:400],97); d=np.clip((d-lo)/(hi-lo),0,1); d=np.power(d,.72)
    c=(628.5,600.9); r=57; S=490; k=r/183.25; M=np.float32([[k,0,c[0]-245*k],[0,k,c[1]-243*k]]); dd=cv2.warpAffine(cv2.GaussianBlur(d,(0,0),1.4),M,(WW,H),flags=cv2.INTER_AREA); yy,xx=np.mgrid[:H,:WW]; m=np.clip(r-1-np.hypot(xx-c[0],yy-c[1]),0,1)[...,None].astype(np.float32)
    for t in (rgb,small): t[:]=t*(1-m)+(24+190*dd[...,None])*m
    full=np.dstack([np.clip(rgb,0,255),a]).astype(np.uint8); W('page.webp',full,86); print('page',full.shape)
    s=cv2.resize(np.dstack([np.clip(small,0,255)*(a/255),a]),(620,round(620*H/WW)),interpolation=cv2.INTER_AREA); al=np.maximum(s[...,3:],1e-3); s=np.dstack([np.clip(s[...,:3]*255/al,0,255),s[...,3]]).astype(np.uint8); W('sheet_front.webp',s,84)
    b=s.astype(np.float32); g=b[...,:3].mean(2); low=cv2.GaussianBlur(g,(0,0),14); print_=np.clip((low-g)/255,0,1); b[...,:3]=(low*.98-print_*34)[...,None]*np.float32([.955,.985,1.]); W('sheet_back.webp',np.clip(b,0,255).astype(np.uint8)[:, ::-1],84); print('sheet',s.shape)
    # the o of "apology": the same portrait as a coarse newspaper halftone (45 degree dots), 720 px across
    N=720; big=cv2.resize(d,(int(490*N/2/183.25),)*2,interpolation=cv2.INTER_CUBIC); cx,cy=245*N/2/183.25,243*N/2/183.25; x0,y0=int(cx-N/2),int(cy-N/2); big=np.pad(big,((40,40),(40,40)),mode='edge')[y0+40:y0+40+N,x0+40:x0+40+N]
    yy,xx=np.mgrid[:N*2,:N*2].astype(np.float32)/2; p=14.6; u=(xx+yy)*np.pi*2/p/np.sqrt(2); v=(xx-yy)*np.pi*2/p/np.sqrt(2); scr=.5+.25*(np.cos(u)+np.cos(v)); t=cv2.resize(np.clip(big*1.04-.02,0,1),(N*2,N*2),interpolation=cv2.INTER_CUBIC); ink=1/(1+np.exp((t-(1-scr))*30)); ink=cv2.resize(ink,(N,N),interpolation=cv2.INTER_AREA)
    yy,xx=np.mgrid[:N,:N]; edge=np.clip(N/2-2-np.hypot(xx-N/2+.5,yy-N/2+.5),0,1); col=np.zeros((N,N,3),np.float32); paperc=np.float32([222,229,232]); inkc=np.float32([27,24,27]); col=paperc*(1-ink[...,None])+inkc*ink[...,None]; W('disc.webp',np.dstack([col,edge*255]).astype(np.uint8),92)
    # macro newsprint: soft clouds, fibres and specks, repeating every 1024 px; and the ink's pin holes
    def noise(sd,n=1024): q=np.fft.fft2(rng.normal(0,1,(n,n))); f=np.hypot(*np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n))); q=np.fft.ifft2(q*np.exp(-2*(np.pi*f*sd)**2)).real; return q/q.std()
    n=1024; fib=np.zeros((n*2,n*2),np.float32)
    for _ in range(5200):
        x,y=rng.uniform(0,n,2); th=rng.normal(0,.9); L=rng.uniform(14,70); q=rng.uniform(-.5,.5); pts=[(x+np.cos(th+q*t)*L*t,y+np.sin(th+q*t)*L*t) for t in np.linspace(0,1,9)]; v=float(rng.choice([-1,1],p=[.6,.4])*rng.uniform(.3,1)); 
        for ox in (0,n):
            for oy in (0,n): cv2.polylines(fib,[np.int32((np.array(pts)+[ox,oy])*8)],False,v,1,cv2.LINE_AA,3)
    fib=fib[n//2:n//2+n,n//2:n//2+n]*0+np.roll(fib[:n,:n],0); fib=cv2.GaussianBlur(np.pad(fib,8,mode='wrap'),(0,0),.8)[8:-8,8:-8]
    t=226+noise(60)*3.2+noise(14)*2.4+noise(2.2)*2.6+noise(.8)*2.2+fib*13; sp=(noise(1.6)>3.3).astype(np.float32); t-=cv2.GaussianBlur(sp,(0,0),.8)*60; W('newsprint.webp',np.clip(np.dstack([t*.955,t*.985,t]),0,255).astype(np.uint8),90)
    h=np.clip((noise(1.5)*.62+noise(5)*.55+fib*.35-1.62)*1.5,0,1); W('pinholes.webp',np.dstack([np.full((n,n,3),255,np.uint8),(h*255).astype(np.uint8)]),90); print('pinholes cover %.3f'%h.mean())


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); raw, s = scan(); build(sheet(raw, s), portrait())
