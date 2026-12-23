"""Moving holdouts for the approved two-pass H3 takes, in original 1248 x 704 coordinates."""
import cv2 as cv
import numpy as np
import math

def smooth(v):
    u=np.clip(v,0.,1.)
    return u*u*(3.-2.*u)
def tween(keys,k):
    a=max(i for i in keys if i<=k)
    b=min(i for i in keys if i>=k)
    return np.array(keys[a])+(np.array(keys[b])-keys[a])*(k-a)/max(1,b-a)
def stroke(out,p,v=255):
    cv.fillPoly(out,[np.int32(np.round(np.array(p)*16))],v,lineType=cv.LINE_AA,shift=4)
def feather(m,sigma):
    return cv.GaussianBlur(m,(0,0),sigma).astype('f')/255

# Lower source frame. Top left, top right, slope along each edge, finger tips.
poses={
8:(234,78,482,76,.01,.01,[(191,236),(193,302),(198,366),(206,430)]),
9:(236,81,485,78,.01,.015,[(193,239),(196,304),(200,369),(208,431)]),
10:(240,89,488,86,.012,.016,[(197,248),(200,312),(205,375),(213,436)]),
11:(244,98,489,94,.018,.022,[(202,256),(206,320),(212,383),(218,444)]),
12:(251,122,487,118,.024,.02,[(211,277),(215,339),(220,402),(229,461)]),
13:(255,147,485,140,.034,.037,[(221,299),(226,360),(230,420),(240,480)]),
14:(260,192,484,177,.062,.061,[(233,337),(243,400),(248,452),(263,504)]),
15:(267,224,480,206,.104,.101,[(250,371),(258,429),(263,482)]),
16:(280,282,481,255,.156,.166,[(270,428),(279,479)]),
17:(290,334,477,290,.204,.26,[(294,465)]),
18:(315,409,479,343,.36,.35,[]),
19:(333,460,480,383,.345,.38,[])}
def phone(f):
    out=np.zeros((640,688),np.uint8)
    if f not in poses:return out
    x,y,u,v,m,n,tips=poses[f]
    def arc(a,b,p):
        t=np.linspace(0,1,14)[:,None]
        return ((1-t)**2*np.array(a)+2*(1-t)*t*np.array(b)+t*t*np.array(p)).tolist()
    slope=(v-y)/(u-x)
    radius=34 if f<17 else 27
    left=arc((x+radius*m,y+radius),(x,y),(x+radius,y+radius*slope))
    right=arc((u-radius,v-radius*slope),(u,v),(u+radius*n,v+radius))
    stroke(out,left+right+[(u+(618-v)*n,618),(x+(618-y)*m,618)])
    if f<=12:
        stroke(out,[(x-4,y+70),(x+6,y+66),(x+7,y+148),(x-4,y+141)])
    for j,(a,b) in enumerate(tips):
        stem=x+(b-y)*m+2
        height=[61,69,61,46][j]-(f-8)*.85
        reach=stem-a
        pts=[(0.0,.39),(.06,.24),(.21,.08),(.38,.01),(.54,0),(.70,.035),(1.1,.3),(1.35,1.04),(.90,1),(.58,.84),(.14,.63),(.02,.54)]
        if j==3:pts=[(0,.53),(.10,.24),(.46,.02),(1.1,.12),(1.3,1.03),(.43,.98),(.10,.83)]
        stroke(out,[(a+p*reach,b+q*height) for p,q in pts])
    if f<=14:
        tx,ty=tween({8:(495,268),10:(498,277),12:(502,305),14:(508,354)},f)
        stroke(out,[(tx-24,ty+21),(tx-10,ty+3),(tx,ty-1),(tx+8,ty+3),
                    (tx+20,ty+78),(tx,ty+170),(tx-35,ty+160)])
    return cv.dilate(out,np.ones((5,5),np.uint8))

def side(f,lower,img,base):
    # Curved pillar and beltline. The cabin drifts a little in the Lower take.
    if lower and f<56:
        x=tween({8:[554,540,527,516,504,494,485,477,470,466,586,435],
                 17:[561,546,533,521,510,500,492,486,481,476,581,433],
                 25:[569,553,539,527,516,506,498,491,484,481,579,432],
                 36:[576,562,548,535,522,512,504,496,490,484,576,430],
                 55:[576,562,548,534,523,513,505,498,491,486,575,429]},f)
    else:
        x=np.array([576,562,549,536,525,515,506,498,492,488,579,430])
    top=list(zip(x[:10],range(0,450,50)))
    out=np.zeros((640,688),np.uint8)
    stroke(out,[(0,0)]+top+[(x[9]-3,x[11]-6),(x[9]-10,x[11]),(0,x[10])])
    if lower:
        out=cv.min(out,255-phone(f))
    elif f>=53:
        # The original static background gives a clean difference matte for fine flyaways.
        diff=np.max(cv.absdiff(base[294:476,308:510],img[294:476,308:510]),axis=2)
        protect=smooth((cv.GaussianBlur(diff,(3,3),0).astype('f')-14)/24)
        region=np.zeros_like(diff)
        stroke(region,[(0,182),(0,119),(64,52),(160,17),(201,6),(201,182)])
        protect*=region/255
        protect=cv.morphologyEx(protect,cv.MORPH_CLOSE,np.ones((4,4),np.uint8))
        protect=cv.dilate(protect,np.ones((2,2),np.uint8))
        out[294:476,308:510]=(out[294:476,308:510]*(1-protect)).astype(np.uint8)
    return feather(out,1.55 if lower else 1.27)

def rear(f,lower):
    out=np.zeros((280,384),np.uint8)
    if lower:
        # Local X starts at 900. Follow both headrests and avoid the bow.
        l,t,r,u,h,v=tween({8:(84,2,199,259,124,142),15:(75,6,189,249,131,147),
                       22:(51,16,176,233,139,155),31:(28,30,161,214,147,162),
                       45:(23,34,151,204,151,167),55:(23,34,151,204,151,167),112:(23,34,151,204,151,167)},f)
        stroke(out,[(l+1,h),(l+4,t+86),(l+13,t+60),(l+36,t+37),(l+65,t+24),
                    (l+150,t+11),(348,t-3),(348,v),(u+42,v+3),(u+21,v+9),
                    (u+9,v+21),(u+1,v+55),(u+1,234),(r+4,234),(r-1,h+65),
                    (r-13,h+25),(r-23,h+10),(r-43,h+3)])
        if f<18:
            stroke(out,[(0,0),(l-7,0),(l+19,113),(l+21,170),(0,170)],0)
        if f>=56:
            a,b=tween({56:(0,0),63:(1,30),70:(24,48),73:(48,72),88:(51,75),
                       93:(60,86),97:(77,101),104:(92,119),112:(91,117)},f)
            stroke(out,[(0,0),(a,0),(a,80),(b,145),(b,190),(0,190)],0)
    else:
        a,b,c,d=tween({2:(75,109,146,154),49:(75,109,146,154),
            53:(87,115,150,161),56:(104,134,173,184),
            58:(138,167,200,211),61:(150,184,214,231),70:(154,190,211,225),
            87:(160,190,212,221)},f)
        stroke(out,[(0,65),(170,43),(348,30),(348,163),(251,166),(228,171),(216,182),
                    (204,208),(202,245),(0,245)])
        stroke(out,[(0,0),(a+6,0),(a+6,62),(b+6,122),(c+6,184),(d+7,249),(0,252)],0)
    return feather(cv.erode(out,np.ones((7,7),np.uint8)),3.2)[:,:348]
