"""Petite boîte à outils de modelage : volumes lisses (distances signées) puis maillage."""
import numpy as np
from skimage.measure import marching_cubes
V=lambda *a: np.array(a,dtype=np.float32)
def nrm(v): v=np.asarray(v,dtype=np.float32); return v/(np.linalg.norm(v)+1e-9)
def smin(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k): return -smin(-a,-b,k)
def sph(P,c,r): return np.linalg.norm(P-np.asarray(c,np.float32),axis=-1)-r
def ell(P,c,r,R=None):
    q=P-np.asarray(c,np.float32)
    if R is not None: q=q@np.asarray(R,np.float32)
    r=np.asarray(r,np.float32); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1)+1e-9
    return k0*(k0-1)/k1
def rc(P,a,b,ra,rb,sq=None):
    a=np.asarray(a,np.float32); b=np.asarray(b,np.float32); q=P-a; ba=b-a
    t=np.clip((q@ba)/max(float(ba@ba),1e-9),0,1); e=q-t[...,None]*ba
    if sq is not None: e=e/np.asarray(sq,np.float32)
    return np.linalg.norm(e,axis=-1)-(ra+(rb-ra)*t)
def box(P,c,h,r,R=None):
    q=P-np.asarray(c,np.float32)
    if R is not None: q=q@np.asarray(R,np.float32)
    d=np.abs(q)-(np.asarray(h,np.float32)-r)
    return np.linalg.norm(np.maximum(d,0),axis=-1)+np.minimum(d.max(-1),0)-r
def noise(P,f,seed=0):
    rs=np.random.RandomState(seed); o=0
    for i in range(7):
        k=rs.normal(size=3); k=k/np.linalg.norm(k)*f*rs.uniform(.6,1.5); o=o+np.sin(P@k.astype(np.float32)+rs.uniform(0,6.28))
    return o/3.5
def rotz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]],np.float32)
def rotx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]],np.float32)
def roty(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]],np.float32)
def mesh(f,lo,hi,res):
    lo=np.asarray(lo,np.float32); hi=np.asarray(hi,np.float32); n=np.ceil((hi-lo)/res).astype(int)+1
    ax=[lo[i]+np.arange(n[i],dtype=np.float32)*res for i in range(3)]
    G=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
    D=np.concatenate([f(g.reshape(-1,3)).reshape(g.shape[:-1]) for g in np.array_split(G,max(1,n[0]//24),axis=0)],0)
    v,fa,_,_=marching_cubes(D,0,spacing=(res,)*3)
    return v.astype(np.float32)+lo,fa[:,::-1]
