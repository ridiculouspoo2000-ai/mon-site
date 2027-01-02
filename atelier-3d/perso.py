"""Personnages stylisés des Hautes Herbes, toujours habillés dès la construction (le corps EST le vêtement)."""
import bpy, numpy as np, math
from mathutils import Matrix, Vector
from sdf import *

def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def mix(a,b,t): return tuple(a[i]*(1-t)+b[i]*t for i in range(3))+(1,)

# ---------- matières ----------
class NT:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear()
        s.out=s.n('ShaderNodeOutputMaterial'); s.b=s.n('ShaderNodeBsdfPrincipled'); s.l(s.b.outputs[0],s.out.inputs[0])
    def n(s,t,**k):
        x=s.t.nodes.new(t)
        for a,v in k.items():
            if a.startswith('i_'): x.inputs[a[2:].replace('_',' ')].default_value=v
            else: setattr(x,a,v)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def set(s,**k):
        for a,v in k.items(): s.b.inputs[a.replace('_',' ')].default_value=v
        return s
    def bump(s,h,st=.2,d=.001):
        b=s.n('ShaderNodeBump',i_Strength=st,i_Distance=d); s.l(h,b.inputs['Height']); s.l(b.outputs[0],s.b.inputs['Normal']); return b
def skin_mat(hexc):
    c=srgb(hexc); x=NT('peau'); L=c[0]*.3+c[1]*.6+c[2]*.1
    at=x.n('ShaderNodeVertexColor',layer_name='Col'); x.l(at.outputs[0],x.b.inputs['Base Color'])
    nz=x.n('ShaderNodeTexNoise',i_Scale=900.); x.bump(nz.outputs[0],.09,.0006)
    x.set(Roughness=.47,Subsurface_Weight=.28 if L>.25 else .12,Subsurface_Scale=.006,Specular_IOR_Level=.42)
    x.b.inputs['Subsurface Radius'].default_value=(1,.35,.2); return x.m
def cloth_mat(hexc,kind='maille',var=.1):
    c=srgb(hexc); x=NT('tissu '+kind); tc=x.n('ShaderNodeTexCoord')
    sc={'maille':(260,260,260),'jean':(700,700,700),'toile':(900,900,900)}[kind]
    n1=x.n('ShaderNodeTexNoise',i_Scale=7.,i_Detail=4.); x.l(tc.outputs['Object'],n1.inputs['Vector'])
    n2=x.n('ShaderNodeTexNoise',i_Scale=float(sc[0])); x.l(tc.outputs['Object'],n2.inputs['Vector'])
    ramp=x.n('ShaderNodeMix',data_type='RGBA'); ramp.inputs[6].default_value=mix(c,(0,0,0),.22+var); ramp.inputs[7].default_value=mix(c,(1,1,1),.05)
    ad=x.n('ShaderNodeMath',operation='MULTIPLY_ADD'); ad.inputs[1].default_value=.55 if kind!='jean' else 1.0; x.l(n2.outputs[0],ad.inputs[0]); x.l(n1.outputs[0],ad.inputs[2])
    sb=x.n('ShaderNodeMath',operation='SUBTRACT'); sb.inputs[1].default_value=.28 if kind!='jean' else .5; x.l(ad.outputs[0],sb.inputs[0]); x.l(sb.outputs[0],ramp.inputs[0]); x.l(ramp.outputs[2],x.b.inputs['Base Color'])
    if kind=='maille':
        w=x.n('ShaderNodeTexWave',i_Scale=70.,i_Distortion=1.2,bands_direction='X'); x.l(tc.outputs['Object'],w.inputs['Vector'])
        m=x.n('ShaderNodeMath',operation='ADD'); x.l(w.outputs[1],m.inputs[0]); x.l(n2.outputs[0],m.inputs[1]); x.bump(m.outputs[0],.28,.0012)
    else: x.bump(n2.outputs[0],.25,.0008)
    fin=[n for n in x.t.nodes if n.type=='BUMP'][0]; mp=x.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.62) if kind!='jean' else (1,1,.85); mp.inputs['Rotation'].default_value=(.35,.55,0); x.l(tc.outputs['Object'],mp.inputs[0])
    pl=x.n('ShaderNodeTexNoise',i_Scale={'maille':8.5,'jean':11.,'toile':10.}[kind],i_Detail=2.2,i_Roughness=.45,i_Distortion=1.1); x.l(mp.outputs[0],pl.inputs['Vector']); rg=x.n('ShaderNodeMath',operation='SUBTRACT'); rg.inputs[1].default_value=.5; x.l(pl.outputs[0],rg.inputs[0]); ab=x.n('ShaderNodeMath',operation='ABSOLUTE'); x.l(rg.outputs[0],ab.inputs[0]); pw=x.n('ShaderNodeMath',operation='POWER'); pw.inputs[1].default_value=.7; x.l(ab.outputs[0],pw.inputs[0])
    gb=x.n('ShaderNodeBump',i_Strength={'maille':.40,'jean':.44,'toile':.40}[kind],i_Distance=.024); x.l(pw.outputs[0],gb.inputs['Height']); x.l(gb.outputs[0],fin.inputs['Normal'])
    # creux des plis un peu plus sombres, arêtes usées
    ds=x.n('ShaderNodeMapRange'); ds.inputs[1].default_value=0; ds.inputs[2].default_value=.16; ds.inputs[3].default_value=.74; ds.inputs[4].default_value=1.06; x.l(ab.outputs[0],ds.inputs[0]); mu=x.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mu.inputs[0].default_value=.75; x.l(ramp.outputs[2],mu.inputs[6]); x.l(ds.outputs[0],mu.inputs[7]); x.l(mu.outputs[2],x.b.inputs['Base Color'])
    x.set(Roughness=.88,Sheen_Weight=.35,Sheen_Roughness=.5,Specular_IOR_Level=.2); x.b.inputs['Sheen Tint'].default_value=mix(c,(1,1,1),.5); return x.m
def simple(name,hexc,rough=.5,metal=0,spec=.5,coat=0,emis=0,bump=0,scale=60.):
    x=NT(name); c=srgb(hexc) if isinstance(hexc,str) else hexc; x.set(Base_Color=c,Roughness=rough,Metallic=metal,Specular_IOR_Level=spec,Coat_Weight=coat)
    if emis: x.set(Emission_Color=c,Emission_Strength=emis)
    if bump: nz=x.n('ShaderNodeTexNoise',i_Scale=scale,i_Detail=6.); x.bump(nz.outputs[0],bump,.002)
    return x.m
def hair_mat(hexc):
    m=bpy.data.materials.new('cheveux'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); h=t.nodes.new('ShaderNodeBsdfHairPrincipled')
    try: h.parametrization='COLOR'
    except Exception: pass
    c=srgb(hexc)
    for k,v in (('Color',c),('Roughness',.36),('Radial Roughness',.55),('Random Roughness',.25),('Random Color',.35)):
        if k in h.inputs: h.inputs[k].default_value=v
    t.links.new(h.outputs[0],o.inputs[0]); return m

def obj(name,v,f,mat,par=None,col=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f.tolist()); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    for x in (mat if isinstance(mat,list) else [mat]): me.materials.append(x)
    if par: o.parent=par
    if col is not None:
        a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([col,np.ones((len(col),1))],1).astype(np.float32).ravel())
    return o
def curves(name,pts,rad,mat,par=None):
    """pts : (n brins, m points, 3)"""
    n,m,_=pts.shape; c=bpy.data.hair_curves.new(name); c.add_curves([m]*n); c.position_data.foreach_set('vector',pts.astype(np.float32).ravel())
    r=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); r.data.foreach_set('value',np.broadcast_to(rad,(n,m)).astype(np.float32).ravel())
    c.materials.append(mat); o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o)
    if par: o.parent=par
    return o
def tube(name,pts,r,mat,par=None,taper=False,cyc=False):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; s=cu.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=cyc
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=(1-(2*i/(len(pts)-1)-1)**2*.75) if taper else 1
    cu.materials.append(mat); o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o)
    if par: o.parent=par
    return o

# ---------- tête ----------
def head_sdf(A,X):
    """A : morphologie ; X : expression"""
    kid,fem=A['kid'],A['fem']; er=A['er']; E=np.array([.0315,-.0655,.004],np.float32)
    my=-.0905 if not kid else -.0835; mz=-.0565 if not kid else -.0545; mw=.0245*(1+.16*X['smile'])*(.9 if kid else 1); cur=X['smile']*.0075; op=X['open']
    yc=lambda x: my+x*x/(2*.042)
    zc=lambda x: mz+cur*((x/mw)**2-.35)
    def f(P):
        Q=P.copy(); ax=np.abs(Q[:,0]); S=np.stack([ax,Q[:,1],Q[:,2]],-1); x,y,z=ax,Q[:,1],Q[:,2]
        d=ell(Q,(0,.016,.036),(.0785,.094,.083) if not kid else (.081,.094,.086))
        d=smin(d,ell(Q,(0,-.018,-.018),(.064,.071,.082) if not kid else (.067,.07,.072)),.03)
        jw=.030 if fem or kid else .037
        d=smin(d,rc(S,(0,-.056,-.088 if not kid else -.079),(jw,-.028,-.072 if not kid else -.064),.021,.022),.035)          # mâchoire, menton
        d=smin(d,sph(S,(.036,-.052,-.028),.030 if not kid else .034),.028)
        if X['smile']>.3: d=smin(d,sph(S,(.040,-.062,-.026),.019+.004*X['smile']),.02)
        nr=.0375 if kid else (.0405 if fem else .049)
        d=smin(d,rc(Q,(0,.018,-.05),(0,.034,-.22),nr,nr*1.08),.03)
        d=smax(d,-sph(S,(.033,-.108,.006),.029),.02)                                                         # orbites
        d=smin(d,rc(S,(.020,-.079,.0285),(.046,-.068,.027),.0068,.006),.024)                                 # arcade
        nl=1 if not kid else .8
        d=smin(d,rc(Q,(0,-.080,.014),(0,-.083-.0165*nl,-.0225),.0068,.0088),.019)
        d=smin(d,sph(Q,(0,-.084-.0175*nl,-.0255),.0108*A['nose']),.008); d=smin(d,sph(S,(.0098*A['nose'],-.0885,-.0285),.0078*A['nose']),.007)
        d=smax(d,-sph(S,(.0052*A['nose'],-.0965,-.0355),.0032),.003)
        Re=roty(.18)@rotz(-.35); ea=ell(S,(.0805,.008,-.004),(.0085,.0205,.0295),Re); ea=smax(ea,-ell(S,(.0905,.002,-.001),(.0075,.0125,.019),Re),.004); d=smin(d,ea,.007)
        # paupières : coque autour de l'oeil, ouverte en amande
        p=S-E; r=np.linalg.norm(p,axis=-1); lid=r-(er+.0024); d=smin(d,lid,.007)
        w=er*.96; u=np.clip(p[:,0]/w,-1,1); ca=np.sqrt(np.maximum(1-u*u,0))
        hu=(er*.57*X['eye'])*ca**.85*(1-.12*u)+X['lidz']*.0; hl=-(er*(.50-.16*max(X['smile'],0)))*X['eye']*ca**1.1
        mid=-er*.18*(1-X['eye'])
        op_=np.maximum(np.maximum(p[:,2]-(hu+mid),(hl+mid)-p[:,2]),np.abs(p[:,0])-w); op_=np.maximum(op_,p[:,1]+er*.25)
        if X['eye']>.05: d=smax(d,-op_,.0014)
        # lèvres
        t=np.clip(x/mw,0,1); xc=np.minimum(x,mw); tap=np.sqrt(np.maximum(1-t**2.4,.02))
        gap=op*(.0135)*np.sqrt(np.maximum(1-t*t,0)); rl=.0046*A['lip']
        du=np.sqrt((x-xc)**2+(y-yc(xc)-.0010)**2+(z-zc(xc)-rl*.72*tap-gap*.35)**2)-rl*.95*tap
        dl=np.sqrt((x-xc)**2+(y-yc(xc)-.0016)**2+(z-zc(xc)+rl*.95*tap+gap)**2)-rl*1.18*tap
        d=smin(d,np.minimum(du,dl),.0055)
        sl=np.sqrt((x-xc)**2+((y-yc(xc)+.001)*.30)**2+(z-zc(xc)+gap*.33)**2)-(.0007+gap*.72)*np.where(t<1,1,.6)
        d=smax(d,-sl,.0016 if op<.1 else .003)
        if X['smile']>.2: d=smax(d,-sph(S,(mw*1.16,yc(mw)-.0078,zc(mw)+.002),.0062),.007)                      # coins du sourire
        return d
    return f,E,(yc,zc,mw,op)
EXPR=dict(smile=.55,open=0,eye=1,lidz=0,brow=0,frown=0,look=(0,0))
def head(name,A,X,par,res=.0021,hair=True):
    X={**EXPR,**X}; f,E,(yc,zc,mw,op)=head_sdf(A,X); er=A['er']
    v,fa=mesh(f,(-.1,-.118,-.2),(.1,.122,.13),res)
    sk=np.array(srgb(A['skin'])[:3]); L=sk@[.3,.6,.1]; col=np.repeat(sk[None],len(v),0); ax=np.abs(v[:,0])
    def w(c,r,p=2): return np.exp(-((np.linalg.norm((np.stack([ax,v[:,1],v[:,2]],-1)-c)/r,axis=-1))**p))[:,None]
    red=sk*np.array([1.06,.66,.62]) if L>.2 else sk*np.array([1.25,.78,.72])
    col=col+(red-col)*np.clip(w(V(.042,-.07,-.03),.024)*.55+w(V(0,-.103,-.026),.012)*.42+w(V(.085,.01,-.004),.022)*.5,0,1)
    dk=sk*np.array([.72,.6,.58]); col=col+(dk-col)*w(V(.032,-.085,.004),.0135)*.34
    t=np.clip(ax/mw,0,1); xc=np.minimum(ax,mw); lz=np.abs(v[:,2]-zc(xc)+op*.005); ly=v[:,1]-yc(xc)
    lw=np.exp(-((np.hypot(ax-xc,lz)/(.0074*A['lip']*np.sqrt(np.maximum(1-t**2.4,.03))+op*.010))**6))*(ly<.012)
    lipc=sk*np.array([.98,.60,.60]) if L>.2 else sk*np.array([1.15,.7,.68])
    if A['fem'] and not A['kid']: lipc=lipc*np.array([1.0,.86,.88])
    col=col+(lipc-col)*(lw*.72)[:,None]
    if A.get('freckles'):
        rs=np.random.RandomState(3)
        for _ in range(64):
            a=rs.normal(0,.03); z=rs.normal(-.02,.011); y=-.088+a*a*9
            col-=col*.24*np.exp(-(((v-V(a,y,z))[:,[0,2]]**2).sum(1)/(.0012+.0006*rs.rand())**2))[:,None]*(v[:,1]<-.05)[:,None]
    O=[obj(name+' visage',v,fa,A['m_skin'],par,np.clip(col,0,1))]
    # yeux
    for s in (-1,1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=er); e=bpy.context.object; e.name=name+' oeil'; e.parent=par
        bpy.ops.object.shade_smooth(); e.data.materials.append(A['m_eye']); e.location=(s*E[0],E[1],E[2]); e.rotation_euler=(math.pi/2+X['look'][1],0,X['look'][0]-s*.03); O.append(e)
        if X['eye']>.05:
            p=[]; 
            for u in np.linspace(-.97,.97,15):
                xx=u*er*.97; zz=er*.57*X['eye']*max(1-u*u,0)**.43*(1-.12*u)-er*.18*(1-X['eye']); rr=er+.0026; yy=-math.sqrt(max(rr*rr-xx*xx-zz*zz,0)); p.append((s*(E[0]+xx),E[1]+yy,E[2]+zz))
            O.append(tube(name+' cils',p,.00105 if A['fem'] else .0008,A['m_lash'],par,True))
        else:
            p=[(s*(E[0]+u*er*.95),E[1]-math.sqrt(max((er+.0026)**2-(u*er*.95)**2-(er*.3*(1-u*u))**2,0)),E[2]-er*.3*(1-u*u)-.001) for u in np.linspace(-1,1,13)]
            O.append(tube(name+' cils',p,.0009,A['m_lash'],par,True))
        # sourcils : vrais brins
        rs=np.random.RandomState(5); n=170; u=rs.rand(n); th=(.0052 if not A['fem'] else .0036)*(1 if not A['kid'] else .8); q=[]
        bx=.0125+u*.0345; bz=.0305+X['brow']*.006+.0068*np.sin(u*2.35)-.004*u+ (X['frown']*(.006*(1-u)-.002)) + (rs.rand(n)-.5)*th*(1.2-u*.9)
        by=np.zeros(n)
        for i in range(n):
            ys=np.linspace(-.11,-.03,90); D=f(np.stack([np.full(90,bx[i]),ys,np.full(90,bz[i])],-1).astype(np.float32)); by[i]=ys[np.argmax(D<0)]
        for k in range(4):
            g=k/3; q.append(np.stack([s*(bx+g*.0072),by-.0006-g*.0006+g*.0016*u,bz+g*(.0028-.0042*u)],-1))
        O.append(curves(name+' sourcils',np.stack(q,1),np.linspace(.00042,.0001,4),A['m_hair'],par))
    if op>.05:   # intérieur de la bouche
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1); b=bpy.context.object; b.parent=par; b.scale=(mw*.95,.018,.013*op+.004); b.location=(0,yc(0)+.0275,zc(0)-.004*op); b.data.materials.append(A['m_mouth']); O.append(b)
        a=np.linspace(-1,1,17); tv=[];tf=[]
        for i,x in enumerate(a): 
            xx=x*mw*.80; top=zc(xx)*.7+zc(0)*.3+.0035; tv+= [(xx,yc(xx)+.0040,top),(xx,yc(xx)+.0036,top-.0078*(1-.35*x*x))]
            if i: tf.append((2*i-2,2*i-1,2*i+1,2*i))
        O.append(obj(name+' dents',np.array(tv),np.array(tf),A['m_teeth'],par))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1); b=bpy.context.object; b.parent=par; b.scale=(mw*.55,.012,.0045); b.location=(0,yc(0)+.0165,zc(0)-.0125*op); b.data.materials.append(A['m_tongue']); O.append(b); bpy.ops.object.shade_smooth()
    if hair: O+=hairdo(name,A,f,par)
    return O

# ---------- cheveux ----------
def hairdo(name,A,f,par):
    st=A['hair']; rs=np.random.RandomState(11); O=[]; kid=A['kid']
    cr=np.array((0,.016,.036)); R=np.array((.0785,.094,.083) if not kid else (.081,.094,.086))
    def line(p,lo=(.014 if A['hair'] in('chignon','tresses') else 0)):   # limite des cheveux (z minimal selon l'azimut)
        a=np.arctan2(np.abs(p[:,0]),-(p[:,1]-.016)); return np.interp(a,[0,.55,1.0,1.35,1.6,1.95,2.3,3.14],[.088,.085,.062,.030,.012,.016,-.045,-.062])-lo*np.clip(1-a/1.5,0,1)+(0 if A['fem'] else .002)
    # calotte
    def cap(P):
        q=P.copy(); d=ell(q,cr+[0,.002,.0],R+A.get('capt',.004)); return smax(d,(line(q)-.002-q[:,2])*.7,.008)
    v,fa=mesh(cap,(-.1,-.095,-.08),(.1,.13,.14),.0035); O.append(obj(name+' calotte',v,fa,A['m_cap'],par))
    def roots(n):
        u=rs.normal(size=(n*3,3)); u/=np.linalg.norm(u,axis=1)[:,None]; p=cr+u*R*1.01; k=p[:,2]>line(p)+rs.normal(0,.0025,len(p)); p=p[k][:n]; nn=(p-cr)/(R*R); nn/=np.linalg.norm(nn,axis=1)[:,None]; return p,nn
    def grow(p,nn,dirf,L,m=8,lift=.35,grav=0,clear=.002,wav=0):
        pts=[p]; c=p.copy(); n=len(p); L=np.broadcast_to(L,(n,)); ph=rs.rand(n)*6.28
        for i in range(1,m):
            g=i/(m-1); d=dirf(c,g); d=d+nn*lift*(1-g)**1.5; d[:,2]-=grav*g; d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; c=c+d*(L/(m-1))[:,None]
            if wav: c=c+np.stack([np.sin(ph+g*9),np.cos(ph+g*9),0*g+np.sin(ph*2)],-1)*wav
            e=(c-cr)/(R+clear); k=np.linalg.norm(e,axis=1); ins=k<1; c[ins]=cr+(c[ins]-cr)/k[ins][:,None]; pts.append(c.copy())
        return np.stack(pts,1)
    rad=lambda m,r0: np.linspace(1,.25,m)*r0
    clump=lambda s,c: s
    if st=='court':
        p,nn=roots(15000); side=A.get('sweep',1)
        nx=noise(p.astype(np.float32),60,2)*.35
        def df(c,g):
            a=np.arctan2(c[:,0],-(c[:,1]-.03)); top=np.clip((c[:,2]-.07)/.05,0,1)
            d=np.stack([side*(.42*top)+nx*.7+np.sign(c[:,0])*.16*(1-top),-.85*top+.22*(1-top),-.95*(1-top)-.02*top],-1); return d
        L=np.interp(p[:,2],[-.06,.02,.06,.11],[.012,.018,.036,.060])*(1+rs.normal(0,.13,len(p)))*A.get('hlen',1); s=grow(p,nn,df,L,8,.95,.25,.004)
        # mèches
        q=np.floor((p+noise(p.astype(np.float32),35,4)[:,None]*.006)/.011).astype(int); key=(q*[73856093,19349663,83492791]).sum(1); _,inv=np.unique(key,return_inverse=True); cnt=np.bincount(inv)
        cen=np.stack([np.bincount(inv,s[:,-1,i])/cnt for i in range(3)],-1)[inv]; 
        for k in range(8): s[:,k]+=(cen-s[:,-1])*.42*(k/7)**2
        O.append(curves(name+' cheveux',s,rad(8,.00052),A['m_hair'],par))
    elif st=='chignon':
        B=np.array((0,.060,.147)); p,nn=roots(9000)
        s=grow(p,nn,lambda c,g:(B-[0,0,.022]-c)/np.linalg.norm(B-c,axis=1)[:,None]*1.0,np.linalg.norm(p-(B-[0,0,.02]),axis=1)*1.12,14,.05,0,.0045); O.append(curves(name+' cheveux',s,rad(14,.00062)*.6+.0003,A['m_hair'],par))
        n=5200; T=[]; u=rs.rand(n); a0=rs.rand(n)*6.28; rr=.043
        for k in range(16):
            g=k/15; a=a0+g*3.6; th=np.arccos(np.clip(1-2*u,-1,1))*.96+.05*np.sin(a*2+u*9); rb=rr*(1+.05*np.sin(a*3+u*14))
            T.append(B+np.stack([np.sin(th)*np.cos(a)*rb,np.sin(th)*np.sin(a)*rb,np.cos(th)*rb*.82+.006*np.sin(a+u*8)],-1))
        O.append(curves(name+' chignon',np.stack(T,1),np.full(16,.0006),A['m_hair'],par))
        v,fa=mesh(lambda P: ell(P,B,(.041,.041,.034)),B-.055,B+.055,.004); O.append(obj(name+' chignon fond',v,fa,A['m_cap'],par))
        n=900; a=rs.uniform(-1.25,1.25,n); O.append(None); O.pop()   # petits cheveux du front
    elif st=='carre':
        p,nn=roots(17000); px=.018
        def df(c,g):
            sd=np.where(p[:,0]>px,1.,-1.); top=np.clip((c[:,2]-.02)/.09,0,1); fr=np.clip(-(c[:,1]+.01)/.07,0,1)
            d=np.stack([sd*(.95*top+.02)-sd*.95*np.clip((g-.66)/.34,0,1),.14*top+.38*fr*(1-g)+0*sd,-.78*top-1.0*(1-top)],-1); return d
        L=(p[:,2]+.098+np.abs(p[:,0]-px)*-.25)*1.20+.010+rs.normal(0,.009,len(p)); s=grow(p,nn,df,np.maximum(L,.03),18,.16,.55,.011,.0004); rr_=np.hypot(s[...,0],s[...,1]-.012); kk=np.minimum(1,(.0925+.0075*np.clip((.03-s[...,2])/.1,0,1)+rs.rand(len(p))[:,None]*.004)/rr_); s[...,0]*=kk; s[...,1]=.012+(s[...,1]-.012)*kk
        q=np.floor(p/.013).astype(int); key=(q*[73856093,19349663,83492791]).sum(1); _,inv=np.unique(key,return_inverse=True); cnt=np.bincount(inv)
        for k in range(4,18):
            cen=np.stack([np.bincount(inv,s[:,k,i])/cnt for i in range(3)],-1)[inv]; s[:,k]+=(cen-s[:,k])*.5*((k-3)/14)
        O.append(curves(name+' cheveux',s,rad(18,.0006)*.7+.0002,A['m_hair'],par))
        sm=A.get('bow')
        if sm:
            for g in (-1,1):
                v,fa=mesh(lambda P: ell(P,(.066+g*.011,-.052,.082),(.013,.006,.009),roty(g*.5)),(.03,-.08,.05),(.11,-.02,.12),.002); O.append(obj(name+' noeud',v,fa,sm,par))
            v,fa=mesh(lambda P: sph(P,(.066,-.056,.082),.0055),(.05,-.07,.07),(.08,-.04,.1),.0015); O.append(obj(name+' noeud',v,fa,sm,par))
    elif st=='tresses':
        p,nn=roots(11000); sd=np.where(p[:,0]>0,1.,-1.); T=np.stack([sd*.088,np.full(len(p),.022),np.full(len(p),-.020)],-1)
        s=grow(p,nn,lambda c,g:(T-c)/(np.linalg.norm(T-c,axis=1)[:,None]+1e-4),np.linalg.norm(T-p,axis=1)*1.16,16,.05,0,.005); O.append(curves(name+' cheveux',s,rad(16,.0006)*.6+.0003,A['m_hair'],par))
        for g in (-1,1):   # nattes à trois mèches
            n=520; m=70; LL=.185; 
            for j in range(3):
                tt=np.linspace(0,1,m); ph=tt*2*math.pi*6.5+j*2*math.pi/3; w=.0115*(1-.35*tt)
                cx=g*.089+g*.010*np.sin(tt*2.2)+w*np.sin(ph); cy=.022-.055*tt**1.3+w*.55*np.sin(2*ph); cz=-.018-LL*tt
                o1=rs.normal(size=(n,1,3)); o1/=np.linalg.norm(o1,axis=2)[...,None]; o1*=rs.rand(n,1,1)**.4*.0072; C=np.stack([cx,cy,cz],-1)[None]+o1*(1-.35*tt)[None,:,None]; O.append(curves(name+' natte',C,np.full(m,.00055),A['m_hair'],par))
            e=np.array((g*.097+.0,-.030,-.206)); v,fa=mesh(lambda P: ell(P,e,(.0085,.0085,.0055)),e-.015,e+.015,.0015); O.append(obj(name+' élastique',v,fa,A['m_tie'],par))
            n=260; o=rs.normal(size=(n,3))*[.0035,.0035,0]; TT=[e+o*(1+k*.6)+[0,0,-.0045*k] for k in range(7)]; O.append(curves(name+' bout',np.stack(TT,1),rad(7,.0006),A['m_hair'],par))
    elif st=='herisse':
        p,nn=roots(5000); pk=[]
        for i in range(len(p)):   # espacement régulier des vanilles
            if p[i,2]>line(p[i:i+1])[0]+.004 and all(np.linalg.norm(p[i]-q0)>.0135 for q0,_ in pk): pk.append((p[i],nn[i]))
        S=[]; n=46; m=26
        for r0,nr_ in pk:
            L=(.026+.014*np.clip((r0[2]-.03)/.08,0,1))*(1+rs.normal(0,.12)); d=nrm(nr_+[0,0,.28]+rs.normal(0,.14,3)); u=nrm(np.cross(d,[.3,.2,1])); w=np.cross(d,u); be=rs.normal(0,.006,3)
            tt=np.linspace(0,1,m); a=rs.rand(n)*6.28; q=np.sqrt(rs.rand(n)); tw=tt*12; rr=.0047*(1-.45*tt**2)
            S.append(r0+d*(tt[None,:,None]*L)+be*(tt**2)[None,:,None]+(np.cos(a[:,None]+tw)[...,None]*u+np.sin(a[:,None]+tw)[...,None]*w)*(q[:,None]*rr*(1+.18*np.sin(a[:,None]*2+0*tw)))[...,None])
        O.append(curves(name+' vanilles',np.concatenate(S),np.full(m,.00058),A['m_hair'],par))
    return O

# ---------- mains ----------
def hand(w,d,n,th,s,curl=(.35,.4,.45,.5),spread=.1,tcurl=.25):
    d=nrm(d); n=nrm(n-d*float(np.dot(n,d))); u=np.cross(d,n)*th; fs=[]
    def F(P):
        R=np.stack([u,n,d],-1); D=ell(P,w+d*.044*s,(.037*s,.0155*s,.046*s),R); D=smin(D,rc(P,w-d*.03*s,w+d*.02*s,.0235*s,.024*s),.02*s)
        for i in range(4):
            o=(.0265,.009,-.009,-.0255)[i]; b=w+d*(.080-.004*abs(i-1.2))*s+u*o*s; a=curl[i]; dd=nrm(d+u*spread*(1.4-i)*.9)
            for k,(l,r) in enumerate(((.034,.0092),(.024,.0083),(.019,.0075))):
                a_=a*(k+.6); v=dd*math.cos(a_)+n*math.sin(a_); e=b+v*l*s*(1 if i!=3 else .84); D=smin(D,rc(P,b,e,r*s,r*.92*s),.0055*s); b=e
        b=w+d*.022*s+u*.027*s
        for k,(l,r) in enumerate(((.036,.0125),(.027,.0105),(.019,.0092))):
            a_=tcurl*(k*.7+.5); v=nrm(u*.72*(1-a_*.5)+d*.75+n*(.18+a_*.6)); e=b+v*l*s; D=smin(D,rc(P,b,e,r*s,r*.92*s),.008*s); b=e
        return D
    return F

# ---------- corps habillé ----------
def person(name,A,P,loc=(0,0),yaw=0,z0=0,X={},res=.0055,voit=None):
    """A : fiche ; P : pose (directions des segments). Renvoie dict(root,head_pivot,objs)"""
    if voit is not None:   # regarde un point : la tête fait l'essentiel, les yeux finissent le mouvement
        dx,dy=voit[0]-loc[0],voit[1]-loc[1]; w_=(math.atan2(dx,-dy)-yaw+math.pi)%(2*math.pi)-math.pi; h0=P.get('head',(0,0,0)); hy=max(-.95,min(.95,w_*.72)); dz=z0+A['H']*.93+P.get('drop',0)-voit[2]; pt=math.atan2(dz,math.hypot(dx,dy)); P=dict(P,head=(h0[0]+pt*.55,h0[1],hy)); X=dict(X,look=(max(-.42,min(.42,w_-hy)),max(-.3,min(.3,pt*.4))))
    H=A['H']; kid=A['kid']; fem=A['fem']; root=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(root); root.location=(*loc,z0); root.rotation_euler[2]=yaw
    hs=A['hs']; hip=.475*H if kid else .505*H; sh=.755*H if kid else .808*H; shw=(.084 if kid else .086 if fem else .094)*H; hpw=(.037 if kid else .035)*H
    ua,fa_=(.152*H,.135*H) if kid else (.168*H,.145*H); tl=hip*.49; sl=hip*.44; lean=P.get('lean',(0,0)); body=[]; 
    pel=V(0,0,hip+P.get('drop',0)); up=nrm((lean[0],lean[1],1)); che=pel+up*(sh-hip); k=A.get('fat',1)
    J={}
    for s,i in ((-1,'L'),(1,'R')):
        a=P['arm'+i]; S=che+V(s*shw,0,-.024*H+P.get('shrug',0)); e=S+nrm(a[0])*ua; w=e+nrm(a[1])*fa_; J['S'+i],J['E'+i],J['W'+i]=S,e,w
        g=P['leg'+i]; h=pel+V(s*hpw,0,-.02*H); kn=h+nrm(g[0])*tl; an=kn+nrm(g[1])*sl; J['H'+i],J['K'+i],J['A'+i]=h,kn,an
    def obj_(n,f,lo,hi,mat,r=res): v,fc=mesh(f,lo,hi,r); o=obj(name+' '+n,v,fc,mat,root); body.append(o); return o
    allp=np.array(list(J.values())+[pel,che]); lo=allp.min(0)-.13; hi=allp.max(0)+.13
    cw,cd=(.098,.072) if kid else ((.100,.076) if fem else (.113,.084)); cw*=H/ (1.28 if kid else 1.72)*(1.0 if not kid else .98)*k; cd*=H/(1.28 if kid else 1.72)*k
    lr=(.0385 if kid else .0375 if fem else .0385)*H; hwd=(hpw+lr*1.13+.010)/.90
    hemz=pel[2]+(-.045*H if A['cut'] not in('tee','chemise') else -.055*H); thick=.0 
    def torso(Q,g=0):
        mid=pel+(che-pel)*.52; bc=che+V(0,.004,-.070*H)
        d=ell(Q,bc,(cw+g,cd+g,.125*H+g)); d=smin(d,ell(Q,mid-V(0,.004,.03*H),((.88 if fem else .94)*cw+g,cd*.98+g,.13*H+g)),.09*H); d=smin(d,ell(Q,pel+V(0,0,-.02*H),(hwd+g,max(cd*1.10,lr*1.45+.01)+g,.115*H+g)),.07*H)
        d=smin(d,np.minimum(rc(Q,che+V(0,0,-.006*H),che+V(-shw*.8,0,-.026*H),.030*H+g,.026*H+g),rc(Q,che+V(0,0,-.006*H),che+V(shw*.8,0,-.026*H),.030*H+g,.026*H+g)),.035*H)
        if fem and not kid: d=smin(d,ell(Q*[1,1,1],bc+V(0,-cd*.55,-.006*H),(cw*.72+g,cd*.62+g,.05*H+g)),.05*H)
        return smin(d,rc(Q,che+V(0,.006,-.02*H),che+V(0,.012,.018*H),.040*H,.032*H+g),.04*H)
    sr=(.0262 if kid else .0238 if fem else .0272)*H*A.get('sleeve',1); tee=A['cut']=='tee'
    def sleeve(Q,i,g=0,short=False):
        S,e,w=J['S'+i],J['E'+i],J['W'+i]; 
        if short: e2=S+(e-S)*.72; d=rc(Q,S,e2,sr*1.10+g,sr*1.12+g); return smax(d,(Q-e2)@nrm(e-S),.004)
        d=rc(Q,S,e,sr*1.16+g,sr*.96+g); w2=w-nrm(w-e)*.004; d=np.minimum(d,rc(Q,e,w2,sr*.96+g,sr*.80+g))
        t=(Q-e)@nrm(w-e); m_=.55+.45*noise(Q,31,(3 if i=='L' else 9)); fd=(np.exp(-(t/.055)**2)*.0036+np.exp(-((t-fa_*.84)/.04)**2)*.0034+np.exp(-((Q-S)@nrm(e-S)/.06)**2)*.0012)*m_
        d=d+fd*np.sin(t*165/(H**.5)+noise(Q,24,4)*3.0+Q[:,0]*(60 if i=='L' else -60)); return smax(d,(Q-w2)@nrm(w-e),.005)
    def top(Q,g=0):
        d=torso(Q,g); q=(Q-pel); s_=np.abs(q[:,0])*9-q[:,2]*15+noise(Q,9,6)*1.3; fold=.0034*noise(Q*V(1,1,.55),34,3)*np.clip(1.15-(q[:,2])/(.34*H),0,1)+.0030*np.sin(s_*3.1)*np.clip(np.abs(q[:,0])/(.06*H),0,1)*np.exp(-((q[:,2]-.17*H)/(.10*H))**2)+.0022*np.sin(q[:,2]*95+noise(Q,18,5)*2.5)*np.exp(-((q[:,2]+.0*H)/(.06*H))**2)
        d=d+fold
        for i in 'LR': d=smin(d,sleeve(Q,i,g,tee),.020*H)
        d=smax(d,hemz+.004*np.sin(Q[:,0]*30)-Q[:,2],.006); return smax(d,(Q-(che+V(0,0,(.014 if A['cut'] in('tee','pull','sweat') else .024)*H)))@nrm(V(0,-.45,1)),.004)
    lo2=V(lo[0],lo[1]-.02,hemz-.03); hi2=V(hi[0],hi[1]+.02,hi[2]+.03)
    if A['cut']=='cardigan':
        def card(Q):
            d=top(Q,.004); q=Q-che; t=np.clip(-(q[:,2]+.02*H)/(.25*H),0,1.3); gap=.040*H*(1-t*.42)*(t<1.31)+.004; 
            slot=np.maximum(np.abs(q[:,0])-gap,Q[:,1]-pel[1]+.01); return smax(d,-slot,.007)
        obj_('gilet',card,lo2,hi2,A['m_top']); obj_('haut',lambda Q: smax(smax(torso(Q,-.001)+.007*np.clip((pel[2]+.07*H-Q[:,2])/(.06*H),0,1)+.0016*noise(Q,30,8),hemz+.045*H-Q[:,2],.004),(Q-(che+V(0,0,.006*H)))@nrm(V(0,.75,1)),.003),lo2,hi2,A['m_under'])
    else: obj_('haut',top,lo2,hi2,A['m_top'])
    if tee:
        for i in 'LR':
            S,e,w=J['S'+i],J['E'+i],J['W'+i]; obj_('bras',lambda Q: smin(rc(Q,S,e,sr*.80,sr*.72),rc(Q,e,w,sr*.73,sr*.56),.02),np.minimum(np.minimum(S,e),w)-.07,np.maximum(np.maximum(S,e),w)+.07,A['m_arm'])
    if A['cut'] in('tee','chemise','pull','sweat'):
        cz=hemz+.011; an_=np.linspace(0,2*math.pi,44,endpoint=False); pts=[]
        for a_ in an_:
            rr=np.linspace(.26,.02,120); Q=np.stack([np.sin(a_)*rr+pel[0],-np.cos(a_)*rr+pel[1],0*rr+cz+.004*np.sin(np.sin(a_)*rr*30)],-1).astype(np.float32); D=top(Q); k_=np.argmax(D<0); pts.append(tuple(Q[k_]))
        body.append(tube(name+' ourlet',pts,.0016 if A['cut'] in('tee','chemise') else .0030,A['m_rib'],root,cyc=True))
    # col : bord-côte, capuche ou col de chemise
    nb=che+V(0,.008,(.008 if A['cut'] in('tee','pull') else .014)*H); Rn=(.046 if kid else .043 if fem else .047)*H
    def ring(Q,rz,rt): q=(Q-nb)@rotx(-.30); return np.hypot(np.hypot(q[:,0],q[:,1]*1.06)-Rn*rz,q[:,2]*.75)-rt
    if A['cut'] in('tee','pull','cardigan'): obj_('col',lambda Q: ring(Q,.94 if A['cut']!='cardigan' else .90,.0072),nb-.11,nb+.11,A['m_under'] if A['cut']=='cardigan' else A['m_rib'],.0035)
    if A['cut']=='sweat':
        def hood(Q):
            q=(Q-nb-V(0,.018,.004)); a=np.arctan2(q[:,0],-q[:,1]); r=np.hypot(q[:,0],q[:,1]); h=.020*H+.012*H*np.clip(1-np.cos(a),0,2); return np.hypot(r-Rn*1.18-.006*np.sin(a*5+1),(q[:,2]-.004*(1-np.cos(a)))*.62)-h*.62+.002*noise(Q,45,9)
        obj_('capuche',hood,nb-.17,nb+.19,A['m_top'],.0045)
        for s in (-1,1): body.append(tube(name+' cordon',[nb+V(s*.020,-Rn*1.32,-.010),nb+V(s*.024,-Rn*1.62,-.045),nb+V(s*.023,-Rn*1.60-.006,-.10*H/1.5-.02)],.0026,A['m_cord'],root))
        obj_('poche',lambda Q: smax(top(Q,.0065),-(-np.maximum(np.maximum(np.abs(Q[:,0])-(.062*H-.28*np.maximum(Q[:,2]-pel[2]-.03*H,0)),np.abs(Q[:,2]-pel[2]-.035*H)-.043*H),Q[:,1]-pel[1]+.02)),.004),V(-.13,-.2,pel[2]-.06),V(.13,.0,pel[2]+.16),A['m_top'])
    if A['cut']=='chemise':
        def coll(Q):
            q=(Q-nb)@rotx(-.34); a=np.arctan2(q[:,0],-q[:,1]); r=np.hypot(q[:,0],q[:,1]*1.05); h=np.where(np.abs(a)<.16,-.01,.0165+.012*np.exp(-((np.abs(a)-.32)/.22)**2)); return np.maximum(np.abs(r-Rn*(1.00)-(.016-q[:,2])*.42)-.0028,np.abs(q[:,2]-.006)-h)
        obj_('col',coll,nb-.11,nb+.11,A['m_top'],.0026)
        for z in np.linspace(-.05,-.27,5):
            q=nb+V(0,0,z*H/1.0); ys=np.linspace(-.2,0,80); D=top(np.stack([0*ys,ys,0*ys+q[2]],-1).astype(np.float32)); y=ys[np.argmax(D<0)]; c=V(0,y-.001,q[2]); obj_('bouton',lambda Q: ell(Q,c,(.0052,.002,.0052)),c-.01,c+.01,A['m_cord'],.0012)
    # bas
    lr=(.0385 if kid else .0375 if fem else .0385)*H; 
    def pants(Q):
        d=ell(Q,pel+V(0,.003,-.018*H),(hwd*.80,cd*.90,.080*H)); q=None
        for i in 'LR':
            h,kn,an=J['H'+i],J['K'+i],J['A'+i]; l=np.minimum(rc(Q,h,kn,lr*1.13,lr*.93),rc(Q,kn,an+V(0,0,.005),lr*.95,lr*.80))
            t=(Q-kn)@nrm(an-kn); l=l+(np.exp(-(t/.05)**2)*.0026+np.exp(-((t-sl*.93)/.05)**2)*.0042)*(.55+.45*noise(Q,28,2))*np.sin(t*125+noise(Q,20,3)*3.2+Q[:,0]*45)+.0014*noise(Q,26,6); l=smax(l,(Q-an-V(0,0,-.012))@nrm(an-kn),.004)
            q=l if q is None else smin(q,l,.012)
        return smin(d,q,.035*H)
    obj_('pantalon',pants,V(lo[0],lo[1],min(J['AL'][2],J['AR'][2])-.03),V(hi[0],hi[1]+.03,pel[2]+.10*H),A['m_bot'])
    ys=np.linspace(-.3,.02,110)
    for s in (-1,1):   # entrée des poches, puis surpiqûre
        pts=[]
        for t in np.linspace(0,1,9):
            xx,zz=s*(.030*H+.034*H*t),pel[2]-.060*H-.030*H*t**2.2; D=pants(np.stack([0*ys+xx,ys,0*ys+zz],-1).astype(np.float32)); pts.append((xx,ys[np.argmax(D<0)]-.0006,zz))
        body.append(tube(name+' poche',pts,.0017,A['m_bot'],root))
    if A.get('skirt'):
        def sk(Q):
            q=Q-pel; t=np.clip((.03*H-q[:,2])/(.20*H),0,1); a=np.arctan2(q[:,0],q[:,1]); r=np.hypot(q[:,0]/1.25,q[:,1]); R_=cd*1.10+t*.060*H+t*.010*np.sin(a*11); return np.maximum(np.abs(r-R_)-.004,np.abs(q[:,2]+.075*H)-.11*H)
        obj_('jupe',sk,V(-.3,-.3,pel[2]-.22*H),V(.3,.3,pel[2]+.06*H),A['m_skirt'])
    # chaussures
    for i in 'LR':
        an=J['A'+i]; fd=nrm(np.array(P.get('foot'+i,(0,-1,0)),np.float32)); sd=np.cross(fd,(0,0,1)); R=np.stack([sd,fd,V(0,0,1)],-1); fl=(.118 if kid else .108)*H*.5; gz=an[2]-.040*H*(1.05 if kid else .95)
        c=V(an[0],an[1],0)+fd*fl*.52
        def up_(Q):
            d=rc(Q,an+V(0,0,-.012*H),V(an[0],an[1],gz+.030)-fd*.006,.031*H*(1.1 if kid else 1),.031*H); d=smin(d,ell(Q,V(c[0],c[1],gz+.030)+fd*fl*.30,(.040,fl*.70,.029),R),.03); d=smin(d,ell(Q,V(an[0],an[1],gz+.034),(.036,.046,.034),R),.02); return smax(d,gz+.016-Q[:,2],.004)
        def so(Q): return np.maximum(box(Q,V(c[0],c[1],gz+.0125),(.041,fl*1.06,.0125),.012,R),-1)
        b0=V(c[0],c[1],gz)-V(.17,.17,.02); b1=V(c[0],c[1],gz)+V(.17,.17,.16); obj_('chaussure',up_,b0,b1,A['m_shoe'],.004); obj_('semelle',so,b0,b1,A['m_sole'],.004)
        for k_ in range(3):
            q=V(c[0],c[1],gz+.057-.007*k_)+fd*(fl*(-.10+.17*k_)); body.append(tube(name+' lacet',[q-sd*.017,q+V(0,0,.006),q+sd*.017],.0024,A['m_cord'],root))
    # mains
    for i,s in (('L',-1),('R',1)):
        w=J['W'+i]; d=nrm(w-J['E'+i]); h=P.get('hand'+i,{}); n=np.array(h.get('n',(-s*.6,.5,0)),np.float32); dd=nrm(np.array(h.get('d',d),np.float32)); hz=(.72 if kid else .90 if fem else .98)*(H/1.72)**.5*(1.06 if kid else 1)
        F=hand(w+dd*.004,dd,n,h.get('th',-s),hz,h.get('curl',(.30,.36,.42,.48)),h.get('spread',.10),h.get('tcurl',.3)); obj_('main',F,w-.17*hz-.02,w+.19*hz+.02,A['m_arm'],.0032)
    # badge
    if A.get('staff'):
        ys=np.linspace(-.3,.0,140); fy=lambda x,z: ys[np.argmax(top(np.stack([0*ys+x,ys,0*ys+z],-1).astype(np.float32),.004)<0)]-.004
        zb=che[2]-.155*H
        for s in (-1,1): body.append(tube(name+' cordon',[(s*(.042*H*(1-t)**.8),fy(s*.042*H*(1-t)**.8,che[2]+.012*H-t*(.155*H))-.001,che[2]+.012*H-t*.155*H) for t in np.linspace(0,1,12)],.0034,A['m_lan'],root))
        c=V(.002,fy(0,zb-.03)-.006,zb-.045); obj_('badge',lambda Q: box(Q,c,(.030,.0022,.041),.002,roty(.06)),c-.05,c+.05,A['m_badge'],.0022); c2=c+V(0,-.0012,.024); obj_('badge haut',lambda Q: box(Q,c2,(.0285,.0022,.013),.001,roty(.06)),c2-.04,c2+.04,A['m_bto'],.0018)
    if A.get('boucle'): pass
    # sac à dos
    if A.get('bag'):
        bm=A['m_bag']; c=che+V(0,cd+.055*H+.01,-.105*H)
        obj_('sac',lambda Q: smin(box(Q,c,(.088*H,.050*H,.125*H),.035*H)+.002*noise(Q,30,2),box(Q,c+V(0,.045*H,-.05*H),(.070*H,.030*H,.058*H),.022*H),.006),c-.25*H,c+.25*H,bm)
        for s in (-1,1):
            pts=[]; 
            for t in np.linspace(0,1,16):
                zz=che[2]+.018*H-t*.21*H; xx=s*(.064*H+.020*H*math.sin(t*3.1)); ys=np.linspace(-.25,.1,120); D=top(np.stack([0*ys+xx,ys,0*ys+zz],-1).astype(np.float32)); y=ys[np.argmax(D<0)] if (D<0).any() else -.02; pts.append((xx,y-.003,zz))
            pts=[(pts[0][0],.06*H,pts[0][2]+.012),(pts[0][0],.01,pts[0][2]+.022)]+pts+[(s*.095*H,.03*H,pts[-1][2]-.01)]
            q=np.array(pts); tg=np.gradient(q,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; wd=np.cross(tg,np.cross(np.array([[1.,0,0]]),tg)); wd/=np.linalg.norm(wd,axis=1)[:,None]; nn_=np.cross(tg,wd); nn_*=np.sign(nn_[:,1:2]*-1+1e-6)
            vv=[];ff=[]; hw=.013*H/1.3
            for k_ in range(len(q)):
                for a_,b_ in ((-1,.000),(-.8,.006),(.8,.006),(1,.000)): vv.append(q[k_]+wd[k_]*hw*a_+nn_[k_]*b_)
                if k_:
                    for m_ in range(3): ff.append((4*k_-4+m_,4*k_-3+m_,4*k_+1+m_,4*k_+m_))
            body.append(obj(name+' bretelle',np.array(vv),np.array(ff),bm,root))
    # tête
    piv=bpy.data.objects.new(name+' pivot tête',None); bpy.context.scene.collection.objects.link(piv); piv.parent=root; nk=che+V(0,.014,.020*H); piv.location=nk.tolist()
    hr=P.get('head',(0,0,0)); piv.rotation_euler=(hr[0],hr[1],hr[2]); piv.scale=(hs,)*3
    ho=bpy.data.objects.new(name+' tête',None); bpy.context.scene.collection.objects.link(ho); ho.parent=piv; ho.location=(0,-.018+P.get('fwd',-.006),.139+A.get('neckup',0))
    # cou du corps, juste sous la peau de la tête : jamais de trou sombre au col quand la tête bouge
    nr=(.0375 if kid else .0405 if fem else .049)*hs*.965; c0=nk+V(0,.016,-.05); c1=nk+V(0,.006,.055*hs); obj_('cou',lambda Q: rc(Q,c0,c1,nr*1.05,nr*.97),np.minimum(c0,c1)-.09,np.maximum(c0,c1)+.09,A['m_arm'],.005)
    hd=head(name,A,X,ho)
    return dict(name=name,root=root,body=body,head=hd,hobj=ho,A=A,J=J,piv=piv)

def sheet(H,skin,hair,hc,top,bot,shoe,cut,fem=False,kid=False,staff=False,bag=None,**k):
    A=dict(H=H,skin=skin,hair=hair,cut=cut,fem=fem,kid=kid,staff=staff,bag=bag,er=.0166 if not kid else .0192,nose=1.0,lip=1.0,hs=(1.15 if not kid else 1.12)); A.update(k)
    A['m_skin']=skin_mat(skin); sk=srgb(skin); A['m_arm']=simple('peau mains',sk,.5,0,.4); 
    b=A['m_arm'].node_tree.nodes['Principled BSDF'] if 'Principled BSDF' in A['m_arm'].node_tree.nodes else None
    if b: b.inputs['Subsurface Weight'].default_value=.15; b.inputs['Subsurface Scale'].default_value=.005
    A['m_hair']=hair_mat(hc); A['m_cap']=simple('calotte',mix(srgb(hc),(0,0,0),.45),.8); A['m_lash']=simple('cils','#1d1410',.6)
    A['m_mouth']=simple('bouche','#4a1518',.5); A['m_teeth']=simple('dents','#f0ece2',.25); A['m_tongue']=simple('langue','#b2504f',.4)
    x=NT('oeil'); tc=x.n('ShaderNodeTexCoord'); sp=x.n('ShaderNodeSeparateXYZ'); x.l(tc.outputs['Normal'],sp.inputs[0]); r=x.n('ShaderNodeValToRGB'); x.l(sp.outputs[2],r.inputs[0]); cr=r.color_ramp; er=A['er']
    iris=srgb(A.get('iris','#4a2c18')); cr.elements[0].position=0; cr.elements[0].color=srgb('#e9e4dc'); cr.elements[1].position=1; cr.elements[1].color=(.004,.004,.005,1)
    for p,c in ((.800,srgb('#ece8e1')),(.816,mix(iris,(0,0,0),.72)),(.86,mix(iris,(0,0,0),.1)),(.925,tuple(min(1,q*1.75) for q in iris[:3])+(1,)),(.938,(.004,.004,.005,1))): e=cr.elements.new(p); e.color=c
    x.l(r.outputs[0],x.b.inputs['Base Color']); x.set(Roughness=.12,Coat_Weight=1.,Coat_Roughness=.02,Specular_IOR_Level=.5); A['m_eye']=x.m
    kind='maille' if cut in('pull','cardigan','sweat') else 'toile'; A['m_top']=cloth_mat(top,kind); A['m_rib']=cloth_mat(A.get('rib',top),'maille',.16); A['m_bot']=cloth_mat(bot,'jean'); A['m_under']=cloth_mat(A.get('under','#F1ECE4'),'toile')
    A['m_skirt']=cloth_mat(A.get('skirt') or '#6B4E9A','toile'); A['m_shoe']=simple('chaussure',shoe,.62,bump=.25,scale=180.); A['m_sole']=simple('semelle','#e6e1d8',.7,bump=.2); A['m_cord']=simple('cordon','#efeae0',.8)
    A['m_lan']=simple('tour de cou','#0B4F84',.7); A['m_badge']=simple('badge','#f4f2ee',.3,coat=.6); A['m_bto']=simple('badge orange','#E2702A',.35,coat=.6); A['m_tie']=simple('élastique','#E2702A',.6)
    if A.get('bow'): A['bow']=simple('noeud',A['bow'],.7)
    if bag: A['m_bag']=cloth_mat(bag,'toile')
    return A
CAST=dict(
 nour=lambda **k: sheet(1.70,'#8E5A3B','chignon','#1d1613','#D9992E','#38465C','#7A4E32','cardigan',fem=True,staff=True,lip=1.18,nose=1.06,**k),
 bastien=lambda **k: sheet(1.80,'#EDC3A4','court','#6b4426','#E4DFD4','#3A4A64','#ECE9E3','sweat',staff=True,iris='#4f6a58',hlen=1.25,**k),
 jade=lambda **k: sheet(1.67,'#EFC6AC','carre','#9a4420','#7fb6de','#4A5A78','#C2413A','pull',fem=True,staff=True,bow='#E2702A',freckles=True,iris='#5b7a4a',**k),
 parent=lambda **k: sheet(1.79,'#EDC3A4','court','#6a6663','#7A8D9E','#3b4150','#3A3F48','chemise',iris='#5b7186',sweep=-1,**k),
 sacha=lambda **k: sheet(1.46,'#C98E63','court','#3b261a','#2f62ad','#2F4058','#5A6470','tee',kid=True,er=.0182,hlen=1.1,**k),
 theo=lambda **k: sheet(1.29,'#EFC3A6','court','#b8742c','#DC6722','#3D5A80','#2F8A5B','sweat',kid=True,freckles=True,iris='#5c7f99',sweep=-1,**k),
 zoe=lambda **k: sheet(1.28,'#8E5A3B','tresses','#1d1613','#DE5C80','#4b4560','#D75A8A','tee',fem=True,kid=True,lip=1.12,nose=1.05,**k),
 malo=lambda **k: sheet(1.24,'#A86C46','herisse','#1b1411','#E8B62F','#3D5A80','#E2702A','tee',kid=True,lip=1.08,nose=1.08,**k),
)
STAND=dict(armL=((-.20,.02,-1),(-.10,-.22,-1)),armR=((.20,.02,-1),(.10,-.22,-1)),legL=((-.05,0,-1),(-.01,.03,-1)),legR=((.05,0,-1),(.01,.03,-1)),footL=(-.25,-1,0),footR=(.25,-1,0))
def bras(A,S,T,hint):
    """coude par triangle : épaule S, main T, coude tiré vers hint"""
    H=A['H']; a,b=(.152*H,.135*H) if A['kid'] else (.168*H,.145*H); S,T=np.array(S,float),np.array(T,float); d=T-S; L=min(np.linalg.norm(d),(a+b)*.995); u=d/np.linalg.norm(d); x=(a*a-b*b+L*L)/(2*L); h=math.sqrt(max(a*a-x*x,0)); w=np.array(hint,float); w-=u*(w@u); w/=np.linalg.norm(w); E=S+u*x+w*h; return (tuple((E-S)/a),tuple((S+u*L-E)/b))
def epaule(A,P,s):
    H,kid,fem=A['H'],A['kid'],A['fem']; hip=.475*H if kid else .505*H; sh=.755*H if kid else .808*H; shw=(.084 if kid else .086 if fem else .094)*H; lx,ly=P.get('lean',(0,0)); up=np.array([lx,ly,1.]); up/=np.linalg.norm(up); return np.array([0,0,hip+P.get('drop',0)])+up*(sh-hip)+np.array([s*shw,0,-.024*H])
