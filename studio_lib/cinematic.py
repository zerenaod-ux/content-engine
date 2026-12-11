"""Studio-quality renderer for the same tested geometry: real depth, smooth metal, reflections, soft shadows and glow.

Machines keep drawing plain faces into mesh.Scene. This module only changes how those faces become pixels, so every
machine gets the look and no motion, contract or fact changes. CPU only (numba), deterministic, no model and no network."""
import functools,math
import numpy as np
from PIL import Image
try:
 import cv2
 from numba import njit,prange
 AVAILABLE=True
except ImportError:
 AVAILABLE=False
 def njit(*a,**k):return (lambda f:f) if not a or not callable(a[0]) else a[0]
 prange=range
POLICY='cinematic-metal-v1'
SMOOTH=math.cos(math.radians(50))
KEY=np.array([-.50,-.62,.60]);KEY/=np.linalg.norm(KEY)
# material codes: 0 satin, 1 steel, 2 brass, 3 gloss paint, 4 matte, 5 light (motion arrows glow)

def material(rgb):
 """Guess the finish from the colour the machine author chose. rgb: (n,3) 0-1. Returns code per row."""
 mx=rgb.max(1);mn=rgb.min(1);sat=(mx-mn)/np.maximum(mx,1e-6);d=np.maximum(mx-mn,1e-6)
 r,g,b=rgb[:,0],rgb[:,1],rgb[:,2]
 hue=np.where(mx==r,(g-b)/d%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60
 out=np.zeros(len(rgb),np.int64)
 out[(sat<.24)&(mx>.38)]=1
 out[(hue>33)&(hue<55)&(sat>.48)]=2
 out[(sat>=.45)&~((hue>33)&(hue<55))]=3
 out[(hue>30)&(hue<60)&(sat>.24)&(sat<=.48)]=4
 out[(hue>180)&(hue<206)&(sat>.36)&(mx>.55)]=5
 return out

def triangles(solids):
 """solids: [(points, rgb 0-255, bias)] -> corner arrays with smooth normals and blended colour across smooth joins."""
 P=[];C=[];F=[];B=[]
 for i,(p,c,bias) in enumerate(solids):
  p=np.asarray(p,float);n=len(p)
  if n==3:t=p[None]
  elif n==4:t=p[[[0,1,2],[0,2,3]]]
  else:
   m=p.mean(0);t=np.stack([np.broadcast_to(m,(n,3)),p,np.roll(p,-1,0)],1)   # star-shaped polygons (gear faces, discs)
  P.append(t);C+= [c[:3]]*len(t);F+=[i]*len(t);B+=[bias]*len(t)
 P=np.concatenate(P);C=np.clip(np.asarray(C,float)/255,0,1);F=np.asarray(F);B=np.asarray(B,float)
 N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(N,axis=1);ok=A>1e-9
 P,C,F,B,N,A=P[ok],C[ok],F[ok],B[ok],N[ok],A[ok];N/=A[:,None]
 M=material(C);q=np.round(P.reshape(-1,3)*2000).astype(np.int64)
 _,vid=np.unique(q,axis=0,return_inverse=True);vid=vid.reshape(-1)
 order=np.argsort(vid,kind='stable');starts=np.r_[0,np.flatnonzero(np.diff(vid[order]))+1,len(order)]
 VN,VC=_smooth(order,starts,N,A,C,M,SMOOTH)
 return P,VN.reshape(-1,3,3),VC.reshape(-1,3,3),M,B

@njit(cache=True)
def _smooth(order,starts,N,A,C,M,limit):
 n=len(order);VN=np.zeros((n,3));VC=np.zeros((n,3))
 for s in range(len(starts)-1):
  a=starts[s];b=starts[s+1]
  for i in range(a,b):
   ci=order[i];fi=ci//3;wn=np.zeros(3);wc=np.zeros(3);tw=0.
   for j in range(a,b):
    fj=order[j]//3
    d=N[fi,0]*N[fj,0]+N[fi,1]*N[fj,1]+N[fi,2]*N[fj,2]
    if abs(d)<limit or M[fi]!=M[fj]:continue
    sg=1. if d>0 else -1.;w=A[fj]+1e-9
    for k in range(3):
     wn[k]+=sg*w*N[fj,k];wc[k]+=w*C[fj,k]
    tw+=w
   L=math.sqrt(wn[0]**2+wn[1]**2+wn[2]**2)+1e-12
   for k in range(3):
    VN[ci,k]=wn[k]/L;VC[ci,k]=wc[k]/tw
 return VN,VC

@njit(cache=True,parallel=True)
def _raster(S,Z,B,w,h,depth,ident,bu,bv):
 """Perspective-correct z-buffer. S: (n,3,2) pixels, Z: (n,3) view depth. Bands run in parallel; each band owns its rows."""
 bands=16
 for band in prange(bands):
  y0b=h*band//bands;y1b=h*(band+1)//bands
  for i in range(len(S)):
   z0,z1,z2=Z[i,0],Z[i,1],Z[i,2]
   if z0<.2 or z1<.2 or z2<.2:continue
   ax,ay,bx,by,cx,cy=S[i,0,0],S[i,0,1],S[i,1,0],S[i,1,1],S[i,2,0],S[i,2,1]
   area=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
   if abs(area)<1e-9:continue
   x0=max(0,int(math.floor(min(ax,bx,cx))));x1=min(w-1,int(math.ceil(max(ax,bx,cx))))
   y0=max(y0b,int(math.floor(min(ay,by,cy))));y1=min(y1b-1,int(math.ceil(max(ay,by,cy))))
   off=min(B[i],.02)
   for y in range(y0,y1+1):
    py=y+.5
    for x in range(x0,x1+1):
     px=x+.5
     l1=((px-ax)*(cy-ay)-(py-ay)*(cx-ax))/area;l2=((bx-ax)*(py-ay)-(by-ay)*(px-ax))/area;l0=1-l1-l2
     if l0<-1e-9 or l1<-1e-9 or l2<-1e-9:continue
     iz=l0/z0+l1/z1+l2/z2;z=1/iz
     if z-off<depth[y,x]:
      depth[y,x]=z-off;ident[y,x]=i;bu[y,x]=l1/z1*z;bv[y,x]=l2/z2*z

@njit(cache=True)
def _smoothstep(a,b,x):
 t=(x-a)/(b-a);t=0. if t<0 else (1. if t>1 else t);return t*t*(3-2*t)

@njit(cache=True)
def _env(dx,dy,dz,rough,phase,out):
 """Dark photo studio: big overhead softbox, tall cool strip on the left, warm strip on the right, faint floor bounce."""
 s=.03+.22*rough;c,si=math.cos(phase),math.sin(phase);x=dx*c-dy*si;y=dx*si+dy*c
 base=.045+.10*max(0.,dz)
 out[0]=base*.80;out[1]=base*.95;out[2]=base*1.15
 k=_smoothstep(.50-s,.50+s,dz)*_smoothstep(.62+s,.62-s,abs(x+.15))*_smoothstep(.75+s,.75-s,abs(y+.1))
 k*=.62+.38*_smoothstep(-.6,.6,x-y)   # graded panel: even flat faces get a gradient
 out[0]+=2.1*k;out[1]+=2.05*k;out[2]+=1.95*k
 k=_smoothstep(.13+s,.13-s,abs(x+.80))*_smoothstep(.66+s,.66-s,abs(dz-.15))*(1. if y<.35 else 0.35)
 out[0]+=1.25*k;out[1]+=1.75*k;out[2]+=2.3*k
 k=_smoothstep(.10+s,.10-s,abs(x-.86))*_smoothstep(.6+s,.6-s,abs(dz-.1))*(1. if y<.45 else .35)
 out[0]+=2.3*k;out[1]+=1.45*k;out[2]+=.75*k
 k=_smoothstep(.16+s,.16-s,abs(dz+.02))*_smoothstep(.2,.9,-y)*.32   # front card: keeps faces towards the viewer readable
 out[0]+=k;out[1]+=k;out[2]+=k*1.05
 k=max(0.,-dz)*.10
 out[0]+=k*.7;out[1]+=k*.8;out[2]+=k

@njit(cache=True)
def _noise(x,y,z):
 n=math.sin(x*127.1+y*311.7+z*74.7)*43758.5453;return n-math.floor(n)

@njit(cache=True)
def _shadow(px,py,pz,nx,ny,nz,key,LU,LV,lo,size,SM):
 m=SM.shape[0];x=px+nx*.025;y=py+ny*.025;z=pz+nz*.025
 u=((x*LU[0]+y*LU[1]+z*LU[2])-lo[0])/size*m;v=((x*LV[0]+y*LV[1]+z*LV[2])-lo[1])/size*m
 d=-(x*key[0]+y*key[1]+z*key[2])-lo[2]
 # blocker distance widens the penumbra, so contact shadows stay tight and far ones go soft
 bd=0.;bn=0
 for i in range(-2,3):
  for j in range(-2,3):
   a=int(u+i*5);b=int(v+j*5)
   if 0<=a<m and 0<=b<m and SM[b,a]<d-.03:bd+=d-SM[b,a];bn+=1
 if bn==0:return 1.
 r=min(7.,1.+bd/bn*3.2);hit=0.;tot=0.
 for i in range(-3,4):
  for j in range(-3,4):
   a=int(u+i*r*.7);b=int(v+j*r*.7);tot+=1
   if 0<=a<m and 0<=b<m and SM[b,a]<d-.03:hit+=1
 return 1-hit/tot

@njit(cache=True,parallel=True)
def _shade(depth,ident,bu,bv,P,VN,VC,M,eye,key,LU,LV,lo,size,SM,AO,phase,out,simple):
 h,w=depth.shape
 for y in prange(h):
  e=np.zeros(3);e2=np.zeros(3)
  for x in range(w):
   i=ident[y,x]
   if i<0:continue
   b1=bu[y,x];b2=bv[y,x];b0=1-b1-b2
   px=b0*P[i,0,0]+b1*P[i,1,0]+b2*P[i,2,0];py=b0*P[i,0,1]+b1*P[i,1,1]+b2*P[i,2,1];pz=b0*P[i,0,2]+b1*P[i,1,2]+b2*P[i,2,2]
   nx=b0*VN[i,0,0]+b1*VN[i,1,0]+b2*VN[i,2,0];ny=b0*VN[i,0,1]+b1*VN[i,1,1]+b2*VN[i,2,1];nz=b0*VN[i,0,2]+b1*VN[i,1,2]+b2*VN[i,2,2]
   L=math.sqrt(nx*nx+ny*ny+nz*nz)+1e-9;nx/=L;ny/=L;nz/=L
   vx=eye[0]-px;vy=eye[1]-py;vz=eye[2]-pz;L=math.sqrt(vx*vx+vy*vy+vz*vz)+1e-9;vx/=L;vy/=L;vz/=L
   nv=nx*vx+ny*vy+nz*vz
   if nv<0:nx=-nx;ny=-ny;nz=-nz;nv=-nv
   m=M[i]
   if m==1 or m==2:   # fine machining grain: tilts the normal a hair, so highlights look cut rather than plastic
    g=(_noise(math.floor(px*9.),math.floor(py*9.),math.floor(pz*210.))-.5)*.016;nx+=g;nz+=g*.6;L=math.sqrt(nx*nx+ny*ny+nz*nz);nx/=L;ny/=L;nz/=L
   if m<=3:   # very slight waviness of real plate: a flat face picks up a moving gradient instead of one dead tone
    wx=.045*math.sin(px*1.7+pz*1.1+.6);wz=.045*math.sin(pz*1.9-px*.8+1.9);nx+=wx;nz+=wz;L=math.sqrt(nx*nx+ny*ny+nz*nz);nx/=L;ny/=L;nz/=L
   cr=(b0*VC[i,0,0]+b1*VC[i,1,0]+b2*VC[i,2,0])**2.2;cg=(b0*VC[i,0,1]+b1*VC[i,1,1]+b2*VC[i,2,1])**2.2;cb=(b0*VC[i,0,2]+b1*VC[i,1,2]+b2*VC[i,2,2])**2.2
   rx=2*nv*nx-vx;ry=2*nv*ny-vy;rz=2*nv*nz-vz
   rough=.20
   if m==0:rough=.55
   elif m==1:rough=.24
   elif m==2:rough=.20
   elif m==3:rough=.12
   else:rough=1.
   _env(rx,ry,rz,rough,phase,e);_env(nx,ny,nz,1.6,phase,e2)
   nk=max(0.,nx*key[0]+ny*key[1]+nz*key[2]);sh=1.
   if not simple and nk>0:sh=_shadow(px,py,pz,nx,ny,nz,key,LU,LV,lo,size,SM)
   ao=1. if simple else AO[y,x]
   hx=vx+key[0];hy=vy+key[1];hz=vz+key[2];L=math.sqrt(hx*hx+hy*hy+hz*hz)+1e-9;nh=max(0.,(nx*hx+ny*hy+nz*hz)/L)
   fr=(1-nv)**5
   if m==5:
    out[y,x,0]=.18;out[y,x,1]=1.25;out[y,x,2]=2.1
   elif m==1 or m==2:
    gain=.95 if m==1 else 1.05
    kd=.30;sp=nh**90*1.6*nk*sh
    for c in range(3):
     a=cr if c==0 else (cg if c==1 else cb)
     f=min(.95,a*gain+(.10 if m==1 else .03));f=f+(1-f)*fr
     out[y,x,c]=(a*kd*(1.5*nk*sh+.8*e2[c])+f*(e[c]*(.35+.65*ao)+sp))*(.30+.70*ao)
   else:
    f0=.045 if m==3 else .018
    f=f0+(1-f0)*fr*(1. if m==3 else .30)
    sp=nh**(220 if m==3 else 26)*(1.5 if m==3 else .16)*nk*sh
    boost=1.15 if m==3 else 1.
    for c in range(3):
     a=cr if c==0 else (cg if c==1 else cb)
     out[y,x,c]=(a*boost*(1.45*nk*sh+.85*e2[c]+.04)+f*e[c]*(1.1 if m==3 else .7)+sp)*(.25+.75*ao)

@njit(cache=True,parallel=True)
def _ao(depth,ident,P,VN,bu,bv,f,out):
 """Contact darkening from the depth buffer (half resolution)."""
 h,w=depth.shape
 for y in prange(h):
  for x in range(w):
   if ident[y,x]<0:out[y,x]=1.;continue
   z=depth[y,x];occ=0.;n=0;rot=_noise(x*1.,y*1.,3.)*6.283
   for ring in range(1,4):
    r=f*.17*ring/3/z
    if r<1.2:r=1.2*ring
    for k in range(6):
     a=rot+k*1.0472+ring*.5;dx=int(r*math.cos(a));dy=int(r*math.sin(a))
     x1=x+dx;y1=y+dy;x2=x-dx;y2=y-dy
     if x1<0 or y1<0 or x1>=w or y1>=h or x2<0 or y2<0 or x2>=w or y2>=h:n+=1;continue
     # opposite pair around the pixel: a flat slope cancels out, a real corner does not
     d=z-.5*(min(depth[y1,x1],z+.5)+min(depth[y2,x2],z+.5))
     if d>.006:occ+=min(1.,(d-.006)/(.05*ring))*max(0.,1-d/.9)
     n+=1
   out[y,x]=max(0.,1-1.25*occ/n)

class View:
 """Camera numbers shared with mesh.Scene (720x1280 units)."""
 def __init__(self,s,scale):
  self.eye=s.eye;self.R=np.stack([s.right,s.up,s.forward]);self.k=scale;self.w=int(720*scale);self.h=int(1280*scale)
 def project(self,P,eye=None,R=None):
  q=(P-(self.eye if eye is None else eye))@(self.R if R is None else R).T;z=np.maximum(q[...,2],1e-6)
  return np.stack([(360+780*q[...,0]/z)*self.k,(740-780*q[...,1]/z)*self.k],-1),q[...,2]

def buffers(w,h):return np.full((h,w),1e9,np.float64),np.full((h,w),-1,np.int64),np.zeros((h,w)),np.zeros((h,w))

def shadow_map(P,key,m=1400):
 a=np.array([0,0,1.]);U=np.cross(a,key);U/=np.linalg.norm(U);V=np.cross(key,U);q=P.reshape(-1,3)
 u,v,d=q@U,q@V,-(q@key);lo=np.array([u.min()-.2,v.min()-.2,d.min()-.2]);size=float(max(np.ptp(u),np.ptp(v))+.4)
 S=np.stack([((P@U)-lo[0])/size*m,((P@V)-lo[1])/size*m],-1);Z=(-(P@key)-lo[2])+1.   # +1 keeps it in front of the near limit
 dep,idn,bu,bv=buffers(m,m);_raster_flat(S,Z,m,dep)
 return dep-1.,U,V,lo,size

@njit(cache=True,parallel=True)
def _raster_flat(S,Z,m,depth):
 bands=16
 for band in prange(bands):
  y0b=m*band//bands;y1b=m*(band+1)//bands
  for i in range(len(S)):
   ax,ay,bx,by,cx,cy=S[i,0,0],S[i,0,1],S[i,1,0],S[i,1,1],S[i,2,0],S[i,2,1];area=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
   if abs(area)<1e-9:continue
   x0=max(0,int(min(ax,bx,cx)));x1=min(m-1,int(max(ax,bx,cx))+1);y0=max(y0b,int(min(ay,by,cy)));y1=min(y1b-1,int(max(ay,by,cy))+1)
   for y in range(y0,y1+1):
    for x in range(x0,x1+1):
     l1=((x+.5-ax)*(cy-ay)-(y+.5-ay)*(cx-ax))/area;l2=((bx-ax)*(y+.5-ay)-(by-ay)*(x+.5-ax))/area;l0=1-l1-l2
     if l0<0 or l1<0 or l2<0:continue
     z=l0*Z[i,0]+l1*Z[i,1]+l2*Z[i,2]
     if z<depth[y,x]:depth[y,x]=z

@njit(cache=True,parallel=True)
def _floor(ident,eye,R,k,floor,key,LU,LV,lo,size,SM,center,refl,rk,ground,wall,out,phase):
 """Polished floor that melts into the backdrop: soft shadow, spotlight pool and a blurred mirror image of the machine."""
 h,w=ident.shape;zero=np.zeros(3)
 for y in prange(h):
  for x in range(w):
   if ident[y,x]>=0:continue
   a=(x+.5)/k-360;b=740-(y+.5)/k
   dx=a*R[0,0]+b*R[1,0]+780*R[2,0];dy=a*R[0,1]+b*R[1,1]+780*R[2,1];dz=a*R[0,2]+b*R[1,2]+780*R[2,2]
   L=math.sqrt(dx*dx+dy*dy+dz*dz);dx/=L;dy/=L;dz/=L
   vy=(y+.5)/h;vx=(x+.5)/w
   glow=math.exp(-(((vx-.5)/.50)**2+((vy-.47)/.26)**2))
   br=wall[0]*(.80+1.0*glow);bg=wall[1]*(.80+1.0*glow);bb=wall[2]*(.80+1.0*glow)   # 2026-12-11: brighter, even backdrop (was .45+1.5*glow)
   if dz<-1e-4:
    t=(floor-eye[2])/dz;px=eye[0]+t*dx;py=eye[1]+t*dy
    r=math.sqrt((px-center[0])**2+(py-center[1])**2)
    sh=_shadow(px,py,floor,0.,0.,1.,key,LU,LV,lo,size,SM)
    pool=math.exp(-(r/4.2)**2)
    lit=.30+1.25*pool*(.22+.78*sh)
    fr=.10+.75*(1+dz)**4
    ry=min(refl.shape[0]-1,int(y*rk));rx=min(refl.shape[1]-1,int(x*rk))
    fade=_smoothstep(11.,4.,r)   # far floor becomes the wall: no hard horizon line
    for c in range(3):
     g=ground[c]*lit+refl[ry,rx,c]*fr*.75
     bk=br if c==0 else (bg if c==1 else bb)
     out[y,x,c]=g*fade+bk*(1-fade)
   else:
    out[y,x,0]=br;out[y,x,1]=bg;out[y,x,2]=bb

@njit(cache=True,parallel=True)
def _glass(depth,gd,gi,bu,bv,P,VN,tint,alpha,eye,phase,out):
 h,w=depth.shape
 for y in prange(h):
  e=np.zeros(3)
  for x in range(w):
   i=gi[y,x]
   if i<0 or gd[y,x]>depth[y,x]:continue
   b1=bu[y,x];b2=bv[y,x];b0=1-b1-b2
   vx=eye[0]-(b0*P[i,0,0]+b1*P[i,1,0]+b2*P[i,2,0]);vy=eye[1]-(b0*P[i,0,1]+b1*P[i,1,1]+b2*P[i,2,1]);vz=eye[2]-(b0*P[i,0,2]+b1*P[i,1,2]+b2*P[i,2,2])
   L=math.sqrt(vx*vx+vy*vy+vz*vz);vx/=L;vy/=L;vz/=L
   nx=b0*VN[i,0,0]+b1*VN[i,1,0]+b2*VN[i,2,0];ny=b0*VN[i,0,1]+b1*VN[i,1,1]+b2*VN[i,2,1];nz=b0*VN[i,0,2]+b1*VN[i,1,2]+b2*VN[i,2,2]
   L=math.sqrt(nx*nx+ny*ny+nz*nz)+1e-9;nx/=L;ny/=L;nz/=L;nv=nx*vx+ny*vy+nz*vz
   if nv<0:nx=-nx;ny=-ny;nz=-nz;nv=-nv
   _env(2*nv*nx-vx,2*nv*ny-vy,2*nv*nz-vz,.15,phase,e);fr=.06+.94*(1-nv)**4;a=alpha[i]
   for c in range(3):out[y,x,c]=out[y,x,c]*(1-a)+tint[i,c]*a+e[c]*fr*.55

def tonemap(x):
 x=np.maximum(x,0)*.92
 return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2)

def render(s,floor,ground,wall,scale,phase=0.,clear=(),key=None):
 """s: mesh.Scene with .solids. clear: faces to show as clear acrylic. Returns a PIL image of 720*scale x 1280*scale."""
 key=KEY if key is None else key
 v=View(s,scale);P,VN,VC,M,B=triangles(s.solids);S,Z=v.project(P)
 depth,ident,bu,bv=buffers(v.w,v.h);_raster(S,Z,B,v.w,v.h,depth,ident,bu,bv)
 SM,U,V,lo,size=shadow_map(P,key)
 half=(v.w//2,v.h//2);ao=np.ones((half[1],half[0]))
 _ao(depth[::2,::2].copy(),ident[::2,::2].copy(),P,VN,bu,bv,780*scale/2,ao)
 AO=cv2.resize(cv2.GaussianBlur(ao,(0,0),1.6),(v.w,v.h),interpolation=cv2.INTER_LINEAR)
 out=np.zeros((v.h,v.w,3),np.float32)
 _shade(depth,ident,bu,bv,P,VN,VC,M,v.eye,key,U,V,lo,size,SM,AO,phase,out,False)
 # mirror image in the polished floor, at a third of the resolution
 q=3;rw,rh=v.w//q,v.h//q;MP=P.copy();MP[...,2]=2*floor-MP[...,2];MN=VN.copy();MN[...,2]*=-1;r=View(s,scale/q);r.w,r.h=rw,rh
 RS,RZ=r.project(MP);rd,ri,r1,r2=buffers(rw,rh);_raster(RS,RZ,B,rw,rh,rd,ri,r1,r2)
 refl=np.zeros((rh,rw,3),np.float32)
 _shade(rd,ri,r1,r2,MP,MN,VC,M,v.eye,key,U,V,lo,size,SM,np.ones((rh,rw)),phase,refl,True)
 refl=cv2.GaussianBlur(refl,(0,0),2.2*scale/2)
 c=P.reshape(-1,3).mean(0);lin=lambda x:(np.asarray(x,float)/255)**2.2
 _floor(ident,v.eye,v.R,scale,floor,key,U,V,lo,size,SM,c[:2],refl,1/q,lin(ground),lin(wall),out,phase)
 # soft edge between machine and backdrop before glass
 panes=list(clear)+[(p,c_[:3],0.) for p,c_ in s.panes]
 if panes:
  GP,GN,GC,_,GB=triangles(panes);GS,GZ=v.project(GP);gd,gi,g1,g2=buffers(v.w,v.h);_raster(GS,GZ,GB,v.w,v.h,gd,gi,g1,g2)
  _glass(depth,gd,gi,g1,g2,GP,GN,GC.mean(1)**2.2*.9,np.full(len(GP),.16),v.eye,phase,out)
 small=cv2.resize(out,(v.w//4,v.h//4),interpolation=cv2.INTER_AREA);lum=small@np.array([.25,.6,.15]);bright=small*np.clip((lum-1.15)/np.maximum(lum,1e-6),0,1)[...,None]
 bloom=cv2.GaussianBlur(bright,(0,0),3*scale)*.22+cv2.GaussianBlur(bright,(0,0),11*scale)*.14
 out+=cv2.resize(bloom,(v.w,v.h),interpolation=cv2.INTER_LINEAR)
 out*=vignette(v.w,v.h)
 return Image.fromarray((tonemap(out)*255+dither(v.w,v.h)).astype(np.uint8))

@functools.lru_cache(maxsize=4)
def vignette(w,h):
 y,x=np.mgrid[0:h,0:w];return (1-.16*np.clip((((x/w-.5)/.72)**2+((y/h-.5)/.66)**2),0,1)**1.5)[...,None].astype(np.float32)
@functools.lru_cache(maxsize=4)
def dither(w,h):return np.random.default_rng(7).random((h,w,1))*.999   # hides banding in the dark gradient

THEMES={'sky':((92,112,134),(118,160,206)),'mint':((86,112,104),(112,180,164)),'peach':((128,104,94),(214,152,124)),'lilac':((104,98,128),(160,144,206)),'sand':((120,110,92),(196,176,132))}   # 2026-12-11 owner: clear, bright, attractive backdrops (were dark rooms)
def theme(mechanism):
 """Floor and wall colours. Fixed per machine, different between machines, so two videos in a row do not share one blue room."""
 import hashlib
 names=sorted(THEMES);return THEMES[names[int(hashlib.sha256(mechanism.encode()).hexdigest(),16)%len(names)]]
def split_cover(module,make,t,tl,hidden,measure=False):
 """Machine without its cover, plus the cover's faces, to be shown as clear acrylic. measure: also return a fully lit scene for the picture check."""
 def draw(skip,raw):
  s=make();s.raw=raw;module.draw(s,t,tl,skip);return s
 if 'cover' in hidden:bare=draw(hidden,not measure);return bare,bare,[]
 bare=draw(tuple(hidden)+('cover',),True)
 try:gone=float(module.state(t,tl).get('cut',0))>=.99
 except Exception:gone=False
 whole=None if gone and not measure else draw(hidden,not measure)
 if whole is None:return bare,bare,[]
 if not bare.solids:return whole,whole,[]
 known={(p.tobytes(),tuple(c)) for p,c,_ in bare.solids}
 return whole,bare,[f for f in whole.solids if (f[0].tobytes(),tuple(f[1])) not in known]
