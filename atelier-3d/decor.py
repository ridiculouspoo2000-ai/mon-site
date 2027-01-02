"""Décors : constructeur de maillages, matières usées, arbres, hautes herbes, mobilier."""
import bpy, math, numpy as np
from perso import NT,srgb,mix,simple,cloth_mat,obj,tube,curves
from sdf import rotz,rotx,roty,noise,mesh as sdfmesh,box as sbox,smin,rc,ell,V,nrm
class MB:
    def __init__(s): s.v=[]; s.f=[]; s.n=0
    def add(s,v,f):
        v=np.asarray(v,float); s.v.append(v); s.f+= [[i+s.n for i in q] for q in f]; s.n+=len(v); return s
    def box(s,c,d,R=None):
        x,y,z=np.array(d)/2; v=np.array([(a*x,b*y,e*z) for a in(-1,1) for b in(-1,1) for e in(-1,1)]); v=v@R.T if R is not None else v
        return s.add(v+np.array(c),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    def cyl(s,a,b,r,n=12,r2=None,cap=True):
        a,b=np.array(a,float),np.array(b,float); d=b-a; d/=np.linalg.norm(d); u=np.cross(d,(0,0,1) if abs(d[2])<.9 else (1,0,0)); u/=np.linalg.norm(u); w=np.cross(d,u); t=np.arange(n)/n*2*math.pi; q=np.cos(t)[:,None]*u+np.sin(t)[:,None]*w
        r2=r if r2 is None else r2; f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]; 
        if cap: f+=[tuple(range(n))[::-1],tuple(range(n,2*n))]
        return s.add(np.concatenate([a+q*r,b+q*r2]),f)
    def torus(s,c,ax,R,r,n=40,m=8):
        ax=np.array(ax,float); u=np.cross(ax,(0,0,1) if abs(ax[2])<.9 else (1,0,0)); u/=np.linalg.norm(u); w=np.cross(ax,u); v=[];f=[]
        for i in range(n):
            a=i/n*2*math.pi; e=math.cos(a)*u+math.sin(a)*w
            for j in range(m): b=j/m*2*math.pi; v.append(np.array(c)+e*(R+r*math.cos(b))+ax*r*math.sin(b)); f.append((i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m))
        return s.add(v,f)
    def quad(s,a,b,c,d): return s.add([a,b,c,d],[(0,1,2,3)])
    def out(s,name,mat,bevel=0,smooth=False,par=None):
        v=np.concatenate(s.v); me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],s.f); me.update(); me.validate(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat)
        if smooth:
            me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=.7)
        if bevel: m=o.modifiers.new('b','BEVEL'); m.width=bevel; m.segments=2; m.limit_method='ANGLE'
        if par: o.parent=par
        return o
# ---------- matières usées ----------
def worn(name,hexc,rough=.8,var=.18,scale=1.2,grain=90,bump=.35,dist=.004,dirt=None,dirt_h=.5,dirt_z=0,stain=.0,spec=.3,crack=0,hex2=None,metal=0,coat=0):
    """Matière avec grandes variations, grain fin, salissure en bas et microfissures (coordonnées du monde, en mètres)."""
    x=NT(name); c=srgb(hexc); g=x.n('ShaderNodeNewGeometry'); P=g.outputs['Position']
    a=x.n('ShaderNodeTexNoise',i_Scale=scale,i_Detail=6.,i_Roughness=.6); b=x.n('ShaderNodeTexNoise',i_Scale=float(grain),i_Detail=3.); x.l(P,a.inputs['Vector']); x.l(P,b.inputs['Vector'])
    r=x.n('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; x.l(a.outputs[0],r.inputs[0])
    m=x.n('ShaderNodeMix',data_type='RGBA'); m.inputs[6].default_value=mix(c,srgb(hex2) if hex2 else (0,0,0),.9 if hex2 else var*1.3); m.inputs[7].default_value=mix(c,(1,1,1),var*.35); x.l(r.outputs[0],m.inputs[0]); col=m.outputs[2]
    m2=x.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); m2.inputs[0].default_value=.5; gr=x.n('ShaderNodeMapRange'); gr.inputs[3].default_value=.55; gr.inputs[4].default_value=1.3; x.l(b.outputs[0],gr.inputs[0]); x.l(col,m2.inputs[6]); x.l(gr.outputs[0],m2.inputs[7]); col=m2.outputs[2]
    h=b.outputs[0]
    if crack:
        vo=x.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',i_Scale=crack); wv=x.n('ShaderNodeVectorMath',operation='ADD'); sc=x.n('ShaderNodeTexNoise',i_Scale=crack*2.2,i_Detail=5.); x.l(P,sc.inputs['Vector']); x.l(P,wv.inputs[0]); x.l(sc.outputs[1],wv.inputs[1]); x.l(wv.outputs[0],vo.inputs['Vector'])
        cr=x.n('ShaderNodeMapRange'); cr.inputs[1].default_value=0; cr.inputs[2].default_value=.010; cr.inputs[3].default_value=.35; x.l(vo.outputs[0],cr.inputs[0]); m3=x.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); m3.inputs[0].default_value=.8; x.l(col,m3.inputs[6]); x.l(cr.outputs[0],m3.inputs[7]); col=m3.outputs[2]
    if dirt:
        sp=x.n('ShaderNodeSeparateXYZ'); x.l(P,sp.inputs[0]); mr=x.n('ShaderNodeMapRange'); mr.inputs[1].default_value=dirt_z; mr.inputs[2].default_value=dirt_z+dirt_h; mr.inputs[3].default_value=1; mr.inputs[4].default_value=0; x.l(sp.outputs[2],mr.inputs[0])
        mu=x.n('ShaderNodeMath',operation='MULTIPLY'); x.l(mr.outputs[0],mu.inputs[0]); dn=x.n('ShaderNodeTexNoise',i_Scale=5.,i_Detail=6.); x.l(P,dn.inputs['Vector']); x.l(dn.outputs[0],mu.inputs[1]); m4=x.n('ShaderNodeMix',data_type='RGBA'); m4.inputs[7].default_value=srgb(dirt); x.l(mu.outputs[0],m4.inputs[0]); x.l(col,m4.inputs[6]); col=m4.outputs[2]
    x.l(col,x.b.inputs['Base Color']); rr=x.n('ShaderNodeMapRange'); rr.inputs[3].default_value=max(0,rough-.15); rr.inputs[4].default_value=min(1,rough+.12); x.l(a.outputs[0],rr.inputs[0]); x.l(rr.outputs[0],x.b.inputs['Roughness']); x.set(Specular_IOR_Level=spec,Metallic=metal,Coat_Weight=coat); x.bump(h,bump,dist); return x.m
def wood(name,h1,h2,axis='X',scale=1.,rough=.5,coat=.0,planks=None):
    x=NT(name); tc=x.n('ShaderNodeTexCoord'); mp=x.n('ShaderNodeMapping'); s={'X':(1.2,14,14),'Y':(14,1.2,14),'Z':(14,14,1.2)}[axis]; mp.inputs['Scale'].default_value=[q*scale for q in s]; x.l(tc.outputs['Object'],mp.inputs[0]); n=x.n('ShaderNodeTexNoise',i_Scale=2.6,i_Detail=8.,i_Roughness=.65,i_Distortion=.6); x.l(mp.outputs[0],n.inputs['Vector'])
    r=x.n('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.33; e[0].color=srgb(h2); e[1].position=.68; e[1].color=srgb(h1); x.l(n.outputs[0],r.inputs[0]); col=r.outputs[0]
    if planks:
        oi=x.n('ShaderNodeVertexColor',layer_name='Col'); m=x.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); m.inputs[0].default_value=1; x.l(col,m.inputs[6]); x.l(oi.outputs[0],m.inputs[7]); col=m.outputs[2]
    x.l(col,x.b.inputs['Base Color']); rg=x.n('ShaderNodeMapRange'); rg.inputs[3].default_value=rough-.12; rg.inputs[4].default_value=rough+.18; x.l(n.outputs[0],rg.inputs[0]); x.l(rg.outputs[0],x.b.inputs['Roughness']); x.set(Coat_Weight=coat,Coat_Roughness=.25); x.bump(n.outputs[0],.12,.002); return x.m
def glass(tint='#dfe9ea',rough=.03,alpha=.25):
    x=NT('vitre'); x.set(Base_Color=srgb('#1a2226'),Roughness=rough,Specular_IOR_Level=.9); t=x.n('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=srgb(tint); m=x.n('ShaderNodeMixShader'); fr=x.n('ShaderNodeFresnel'); mr=x.n('ShaderNodeMapRange'); mr.inputs[3].default_value=alpha; mr.inputs[4].default_value=1; x.l(fr.outputs[0],mr.inputs[0]); x.l(mr.outputs[0],m.inputs[0]); x.l(t.outputs[0],m.inputs[1]); x.l(x.b.outputs[0],m.inputs[2]); x.l(m.outputs[0],x.out.inputs[0]); return x.m
def leaf_mat(name,trans=.45,rough=.5):
    x=NT(name); c=x.n('ShaderNodeVertexColor',layer_name='Col'); x.l(c.outputs[0],x.b.inputs['Base Color']); x.set(Roughness=rough,Specular_IOR_Level=.35); t=x.n('ShaderNodeBsdfTranslucent'); hs=x.n('ShaderNodeHueSaturation',i_Saturation=1.15,i_Value=1.5); x.l(c.outputs[0],hs.inputs['Color']); x.l(hs.outputs[0],t.inputs[0]); m=x.n('ShaderNodeMixShader'); m.inputs[0].default_value=trans; x.l(x.b.outputs[0],m.inputs[1]); x.l(t.outputs[0],m.inputs[2]); x.l(m.outputs[0],x.out.inputs[0]); return x.m
def raw(name,v,tri,quad,col,mat,smooth=True):
    me=bpy.data.meshes.new(name); nt,nq=len(tri),len(quad); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).ravel()); loops=np.concatenate([tri.ravel(),quad.ravel()]).astype(np.int32) if nt and nq else (tri.ravel() if nt else quad.ravel()).astype(np.int32); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index',loops); me.polygons.add(nt+nq); st=np.concatenate([np.arange(nt)*3,nt*3+np.arange(nq)*4]).astype(np.int32); me.polygons.foreach_set('loop_start',st); me.polygons.foreach_set('use_smooth',[smooth]*(nt+nq)); me.update(calc_edges=True)
    a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([col,np.ones((len(col),1))],1).astype(np.float32).ravel()); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); return o
# ---------- hautes herbes ----------
def grass(name,root,h,mat,seed=0,wind=(.35,0),width=.0045,seg=6,dry=.35,heads=.35,lean=.28,tint=None):
    rs=np.random.RandomState(seed); n=len(root); root=np.asarray(root,float); h=np.broadcast_to(h,(n,))*rs.uniform(.7,1.12,n); az=rs.rand(n)*6.283; b=rs.gamma(2.,.5,n)*lean; d=np.stack([np.cos(az)*b+wind[0]*.5,np.sin(az)*b+wind[1]*.5],-1); t=np.linspace(0,1,seg+1)
    P=np.zeros((n,seg+1,3)); P[:,:,0]=root[:,0:1]+d[:,0:1]*h[:,None]*t**2.0; P[:,:,1]=root[:,1:2]+d[:,1:2]*h[:,None]*t**2.0; P[:,:,2]=root[:,2:3]+h[:,None]*(t-.28*np.minimum(np.linalg.norm(d,axis=1),1.4)[:,None]*t**2.4)
    fa=rs.rand(n)*6.283; s=np.stack([np.cos(fa),np.sin(fa),0*fa],-1)[:,None]; w=(width*rs.uniform(.6,1.4,n))[:,None]*(1-t**1.7)*(.55+.45*np.minimum(t*6,1)); v=np.stack([P-s*w[...,None],P+s*w[...,None]],2).reshape(-1,3)
    i=np.arange(n)[:,None]*(2*(seg+1)); k=np.arange(seg)[None]*2; q=(i+k)[...,None]+np.array([0,1,3,2]); q=q.reshape(-1,4)
    G=np.array([srgb('#4f6b2a')[:3],srgb('#6d8a35')[:3],srgb('#87964a')[:3],srgb('#3f5f2b')[:3]]); D=np.array([srgb('#c2a564')[:3],srgb('#a98d52')[:3]]); c0=G[rs.randint(0,4,n)]; dr=rs.rand(n)<dry; c0[dr]=D[rs.randint(0,2,dr.sum())]; 
    if tint is not None: c0=c0*np.array(tint)
    c=c0[:,None]*(.42+.75*t[None,:,None]**.7); tip=np.array(srgb('#c9b06c')[:3]); c=c*(1-.35*t[None,:,None]**3)+tip*.35*t[None,:,None]**3; c=np.repeat(c[:,:,None],2,2).reshape(-1,3); V_=[v];Q_=[q];C_=[c]; off=len(v)
    # épis
    hd=np.where(rs.rand(n)<heads)[0]; hd=hd[h[hd]>np.median(h)*.9]
    if len(hd):
        m=26; tip_=P[hd,-1]; dirr=P[hd,-1]-P[hd,-2]; dirr/=np.linalg.norm(dirr,axis=1)[:,None]; L=rs.uniform(.05,.11,len(hd)); a=rs.rand(len(hd),m)*6.283; u=rs.rand(len(hd),m); base=tip_[:,None]-dirr[:,None]*(L[:,None]*(.75-u))[...,None]; sp=np.sin(np.pi*np.clip(u*.9+.06,0,1))*.0085; o=np.stack([np.cos(a),np.sin(a),0*a],-1)*sp[...,None]; p0=base; p1=base+o+dirr[:,None]*.013; si=np.cross(o,dirr[:,None]); si=si/(np.linalg.norm(si,axis=-1)[...,None]+1e-9)*.0024
        vv=np.stack([p0,p0*.45+p1*.55+si,p1,p0*.45+p1*.55-si],2).reshape(-1,3); V_.append(vv); Q_.append(np.arange(len(vv)).reshape(-1,4)+off); hc=np.array([srgb('#b79a62')[:3],srgb('#9a8a58')[:3],srgb('#a5845c')[:3]])[rs.randint(0,3,len(hd))]; C_.append(np.repeat(hc,m*4,0)*rs.uniform(.7,1.25,(len(vv),1)))
    return raw(name,np.concatenate(V_),np.zeros((0,3),int),np.concatenate(Q_),np.concatenate(C_),mat)
def flowers(name,root,h,mat,hexc,seed=0,wind=(.35,0),size=.022):
    rs=np.random.RandomState(seed); V_=[];Q_=[];C_=[];o=0
    for p in root:
        H=h*rs.uniform(.75,1.1); top=np.array(p)+[wind[0]*.4*H+rs.normal(0,.05),rs.normal(0,.05),H]; n=6; c=srgb(hexc)[:3]
        for k in range(n):
            a=k/n*6.283+rs.rand()*.3; e=np.array([math.cos(a),math.sin(a),rs.uniform(.15,.5)]); s=np.array([-math.sin(a),math.cos(a),0]); q=[top,top+e*size*.7+s*size*.5,top+e*size*1.25,top+e*size*.7-s*size*.5]; V_+=q; Q_.append([o,o+1,o+2,o+3]); C_+=[np.array(c)*.5]+[np.array(c)*rs.uniform(.8,1.2)]*3; o+=4
        w=.0016; q=[np.array(p)+[-w,0,0],np.array(p)+[w,0,0],top+[w,0,0],top+[-w,0,0]]; V_+=q; Q_.append([o,o+1,o+2,o+3]); C_+=[np.array(srgb('#4f6b2a')[:3])]*4; o+=4
    return raw(name,np.array(V_),np.zeros((0,3),int),np.array(Q_),np.array(C_),mat,False)
# ---------- arbres ----------
def tree(name,pos,H,mat_b,mat_l,seed=0,leaves=26000,spread=.55,hue=('#5d7d33','#7c9440','#48672c'),leaf=.05,trunk=.35):
    rs=np.random.RandomState(seed); M=MB(); tips=[]
    def br(p,d,L,r,lv):
        k=4; 
        for i in range(k):
            d=nrm(d+rs.normal(0,.13,3)+np.array([0,0,.05])); q=p+d*L/k; M.cyl(p,q,r*(1-i*.11),8,r*(1-(i+1)*.11),False); p=q
            if lv>=2: tips.append((p,L*.5))
        r*=.6
        if lv<4:
            for j in range(3 if lv<2 else 2):
                a=rs.rand()*6.283; u=nrm(np.cross(d,[math.cos(a),math.sin(a),.2])); br(p,nrm(d*(1-spread*.5)+u*spread*rs.uniform(.8,1.4)+[0,0,.12]),L*rs.uniform(.66,.82),r*rs.uniform(.75,1),lv+1)
    br(np.array(pos,float),np.array([.03,0,1.]),H*trunk,H*.022,0); M.out(name+' bois',mat_b,smooth=True)
    T=np.array([t[0] for t in tips]); w=rs.randint(0,len(T),leaves); gr=T[w]+np.random.RandomState(seed+9).normal(0,1,(len(T)*6,3))[w*6+rs.randint(0,6,leaves)]*H*.045; c=gr+rs.normal(0,1,(leaves,3))*H*.017; a=rs.normal(size=(leaves,3)); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(a,rs.normal(size=(leaves,3))); b/=np.linalg.norm(b,axis=1)[:,None]; s=leaf*rs.uniform(.6,1.3,(leaves,1)); up=np.array([0,0,.3*leaf]); v=np.stack([c-a*s,c+b*s*.55+up*.3,c+a*s,c-b*s*.55+up*.3],1).reshape(-1,3)
    hc=np.array([srgb(q)[:3] for q in hue])[rs.randint(0,len(hue),leaves)]*rs.uniform(.7,1.25,(leaves,1)); return raw(name+' feuilles',v,np.zeros((0,3),int),np.arange(leaves*4).reshape(-1,4),np.repeat(hc,4,0),mat_l,False)
# ---------- objets de la vie ----------
def text(t,loc,size,mat,rot=(math.pi/2,0,0),depth=.004,align='CENTER',font=None):
    c=bpy.data.curves.new('texte','FONT'); c.body=t; c.size=size; c.extrude=depth; c.align_x=align; c.align_y='CENTER'; c.materials.append(mat)
    if font: c.font=bpy.data.fonts.load(font,check_existing=True)
    o=bpy.data.objects.new('texte',c); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; return o
def bike(name,loc,yaw,hexc,s=1.,lean=.12):
    root=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(root); root.location=loc; root.rotation_euler=(lean,0,yaw); root.scale=(s,)*3
    fr=simple('cadre',hexc,.28,0,.6,.7); rub=simple('pneu','#1c1c1d',.8,bump=.3); met=simple('métal','#b9bcc0',.3,1); blk=simple('selle','#2a2624',.6)
    M=MB(); M.torus((-.48,0,.31),(0,1,0),.285,.022); M.torus((.50,0,.31),(0,1,0),.285,.022); M.out(name+' pneus',rub,smooth=True,par=root)
    M=MB()
    for cx in(-.48,.50):
        M.torus((cx,0,.31),(0,1,0),.262,.008,40,6)
        for k in range(14): a=k/14*6.283; M.cyl((cx,.012*(-1)**k,.31),(cx+.26*math.cos(a),0,.31+.26*math.sin(a)),.0012,4,cap=False)
    M.cyl((.36,-.25,.91),(.36,.25,.91),.011); M.cyl((-.20,0,.72),(-.215,0,.80),.013); M.torus((-.02,.035,.29),(0,1,0),.075,.006,24,6); M.out(name+' métal',met,smooth=True,par=root)
    M=MB(); bb=(-.02,0,.29); hd=(.36,0,.74); st=(-.185,0,.70)
    for a,b,r in((bb,hd,.019),(bb,st,.016),(st,(.355,0,.70),.016),(bb,(-.48,0,.31),.010),(st,(-.48,0,.31),.009),((.37,0,.66),(.345,0,.90),.016),((.37,0,.66),(.50,0,.31),.013)): M.cyl(a,b,r)
    M.out(name+' cadre',fr,smooth=True,par=root); M=MB(); M.cyl((.36,-.27,.91),(.36,-.17,.91),.017); M.cyl((.36,.17,.91),(.36,.27,.91),.017); M.out(name+' poignées',blk,smooth=True,par=root)
    v,f=sdfmesh(lambda P: smin(ell(P,(-.25,0,.82),(.10,.07,.030)),ell(P,(-.13,0,.825),(.10,.025,.022)),.04),(-.4,-.12,.75),(0,.12,.9),.01); obj(name+' selle',v,f,blk,root); return root
def backpack(name,loc,yaw,hexc,s=1.,tilt=-.18,pocket=None):
    root=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(root); root.location=loc; root.rotation_euler=(tilt,0,yaw); root.scale=(s,)*3
    f=lambda P: smin(sbox(P,(0,0,.19),(.135,.075,.19),.06)+.003*noise(P,24,3)+.010*np.maximum(.1-P[:,2],0)*np.sin(P[:,0]*40),sbox(P,(0,-.085,.12),(.105,.040,.095),.03),.008)
    v,fa=sdfmesh(f,(-.2,-.18,-.03),(.2,.13,.42),.008); obj(name,v,fa,cloth_mat(hexc,'toile'),root); z=simple('zip','#2b2b2e',.5)
    tube(name+' zip',[(-.115,-.066,.06+.0),(-.118,-.070,.25),(-.07,-.072,.345),(0,-.073,.362),(.07,-.072,.345),(.118,-.070,.25),(.115,-.066,.06)],.0035,z,root); tube(name+' zip2',[(-.085,-.127,.185),(0,-.131,.190),(.085,-.127,.185)],.003,z,root); tube(name+' poignée',[(-.035,.03,.375),(-.02,.03,.415),(.02,.03,.415),(.035,.03,.375)],.008,z,root)
    for g in(-1,1): tube(name+' bretelle',[(g*.06,.07,.36),(g*.085,.14,.28),(g*.10,.13,.12),(g*.11,.07,.05)],.011,z,root)
    return root
def ball(loc,r,hexc,hex2=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=48,ring_count=24,location=loc,rotation=rot); o=bpy.context.object; bpy.ops.object.shade_smooth(); x=NT('ballon'); tc=x.n('ShaderNodeTexCoord'); v=x.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',i_Scale=2.6); x.l(tc.outputs['Normal'],v.inputs['Vector']); v2=x.n('ShaderNodeTexVoronoi',i_Scale=2.6); x.l(tc.outputs['Normal'],v2.inputs['Vector']); mr=x.n('ShaderNodeMapRange'); mr.inputs[1].default_value=.01; mr.inputs[2].default_value=.05; x.l(v.outputs[0],mr.inputs[0]); m=x.n('ShaderNodeMix',data_type='RGBA'); m.inputs[6].default_value=srgb('#3a3632'); sp=x.n('ShaderNodeSeparateColor'); x.l(v2.outputs[1],sp.inputs[0]); gt=x.n('ShaderNodeMath',operation='GREATER_THAN'); gt.inputs[1].default_value=.62; x.l(sp.outputs[0],gt.inputs[0]); m2=x.n('ShaderNodeMix',data_type='RGBA'); m2.inputs[6].default_value=srgb(hexc); m2.inputs[7].default_value=srgb(hex2 or hexc); x.l(gt.outputs[0],m2.inputs[0]); x.l(m2.outputs[2],m.inputs[7]); x.l(mr.outputs[0],m.inputs[0]); x.l(m.outputs[2],x.b.inputs['Base Color']); x.set(Roughness=.45); x.bump(mr.outputs[0],.4,.003); o.data.materials.append(x.m); return o
def drawing(name,c,w,h,R,seed,tape=True,paper='#f4f1e8'):
    """Dessin d'enfant à plat : papier un peu gondolé, soleil, maison, fleurs, bonshommes en traits de feutre. c : centre, R : colonnes (droite, haut, vers nous)."""
    rs=np.random.RandomState(seed); R=np.array(R,float); g=7; v=[]; cv=rs.normal(0,.5,2)
    P=lambda x,y,z=0: np.array(c)+R[0]*x*w/2+R[1]*y*h/2+R[2]*(z+.002+.006*(cv[0]*x*x+cv[1]*x*y+abs(y)**3*(y<0))*.8)
    xs=np.linspace(-1,1,g); v=[P(a,b) for b in xs for a in xs]; f=[(j*g+i,j*g+i+1,(j+1)*g+i+1,(j+1)*g+i) for j in range(g-1) for i in range(g-1)]; obj(name,np.array(v),np.array(f),simple('papier',paper,.85))
    pens=['#d8432f','#2f6fc4','#e6a51e','#3b8f4a','#7b4fb0','#e2702a','#29323c','#d65a90']; pm=lambda: simple('feutre',pens[rs.randint(8)],.6)
    def line(q,r,m): tube(name+' trait',[P(a,b,.0016) for a,b in q],r*w,m)
    def blob(x,y,r,m,n=14): M=MB(); M.add([P(x+r*math.cos(a)*h/w*rs.uniform(.92,1.08),y+r*math.sin(a),.0012) for a in np.linspace(0,6.283,n,False)],[tuple(range(n))]); M.out(name+' tache',m)
    k=rs.randint(4); line([(a,-.72+.05*math.sin(a*7)) for a in np.linspace(-.9,.9,12)],.014,simple('feutre','#3b8f4a',.6))
    if k in(0,2):
        m=pm(); line([(-.5,-.7),(-.5,0),(-.1,.42),(.3,0),(.3,-.7)],.014,m); line([(-.5,0),(.3,0)],.012,m); blob(-.1,-.35,.16,pm()); blob(.62,.62,.20,simple('feutre','#f0b92c',.6))
        for a in np.linspace(0,6,7): line([(.62+.26*math.cos(a)*h/w,.62+.26*math.sin(a)),(.62+.38*math.cos(a)*h/w,.62+.38*math.sin(a))],.010,simple('feutre','#f0b92c',.6))
    elif k==1:
        for j in range(3):
            x=-.6+.6*j; m=pm(); line([(x,-.7),(x+.05,0)],.012,simple('feutre','#3b8f4a',.6)); [blob(x+.05+.14*math.cos(a)*h/w,.10+.14*math.sin(a),.085,m) for a in np.linspace(0,6.283,6)[:-1]]; blob(x+.05,.10,.07,simple('feutre','#f0b92c',.6))
    else:
        for j in range(2):   # deux bonshommes qui se tiennent par la main
            x=-.38+.76*j; m=pm(); blob(x,.28,.17,simple('feutre','#e9b48c',.7)); M=MB(); M.add([P(x-.08,.1,.0011),P(x-.22,-.35,.0011),P(x+.22,-.35,.0011),P(x+.08,.1,.0011)],[(0,1,2,3)]); M.out(name+' robe',m); line([(x-.09,-.35),(x-.10,-.7)],.011,m); line([(x+.09,-.35),(x+.10,-.7)],.011,m); line([(x,0),(x+(.38 if j==0 else -.38),-.08)],.011,m)
        blob(-.72,.70,.15,pm())
    if tape:
        t=simple('ruban','#e8dfb8',.35)
        for a,b in((-.9,.97),(.9,.97)): M=MB(); q=P(a,b,.003); M.box(q,(1,1,1),None); v=M.v[0]-q; M.v[0]=q+v[:,0:1]*R[0]*.035+v[:,1:2]*R[1]*.022+v[:,2:3]*R[2]*.0008; M.out(name+' ruban',t)
def sun(az,el,strength,color,size=.9):
    """az : d'où vient le soleil (degrés, 0 = derrière la scène (+Y), 90 = droite (+X))"""
    l=bpy.data.lights.new('soleil','SUN'); l.energy=strength; l.color=color; l.angle=math.radians(size); o=bpy.data.objects.new('soleil',l); bpy.context.scene.collection.objects.link(o); a,e=math.radians(az),math.radians(el); from mathutils import Vector; o.rotation_euler=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler(); return o
def sky(az,el,strength=.12,cloud=.35,tint=None,haze='#f2e3cf'):
    w=bpy.context.scene.world; t=w.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new; o=N('ShaderNodeOutputWorld'); b=N('ShaderNodeBackground'); s=N('ShaderNodeTexSky'); s.sky_type='MULTIPLE_SCATTERING'; s.sun_disc=False; s.sun_elevation=math.radians(el); s.sun_rotation=math.radians(az); s.air_density=1.; s.aerosol_density=1.2
    b.inputs[1].default_value=strength; tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2,1.2,4.5); L(tc.outputs['Generated'],mp.inputs[0]); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.1; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.58; n.inputs['Distortion'].default_value=.25; L(mp.outputs[0],n.inputs['Vector']); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.50; r.inputs[2].default_value=.74; r.inputs[4].default_value=cloud; L(n.outputs[0],r.inputs[0]); m=N('ShaderNodeMix'); m.data_type='RGBA'; L(r.outputs[0],m.inputs[0]); L(s.outputs[0],m.inputs[6]); c=srgb(haze); m.inputs[7].default_value=tuple(q*(tint or 9) for q in c[:3])+(1,); L(m.outputs[2],b.inputs[0]); L(b.outputs[0],o.inputs[0]); return b
def tiles(name,x0,x1,y0,z0,run,rise,mat,tw=.21,tl=.36,seed=0):
    """Pan de toit en tuiles canal. Le pan monte vers +Y."""
    rs=np.random.RandomState(seed); ln=math.hypot(run,rise); d=np.array([0,run/ln,rise/ln]); nn=np.array([0,-rise/ln,run/ln]); nx=int((x1-x0)/tw); ny=int(ln/tl); V_=[];Q_=[];C_=[];o=0; a=np.linspace(0,math.pi,7); base=[srgb(h)[:3] for h in('#b5683f','#c67a4b','#a3583a','#bf8a5e','#94543c')]
    for j in range(ny+1):
        for i in range(nx):
            x=x0+(i+.5)*tw+rs.normal(0,.004); p=np.array([x,y0,z0])+d*(j*tl)+nn*(.02+rs.normal(0,.003)); q=p+d*tl*1.15-nn*.018; r1=tw*.50; r2=tw*.42; e=np.stack([np.cos(a),0*a,0*a],-1); u=np.sin(a)[:,None]*nn
            V_.append(np.concatenate([p+e*r1+u*r1*.62,q+e*r2+u*r2*.62])); k=np.arange(6); Q_.append(np.stack([k,k+1,k+8,k+7],-1)+o); C_.append(np.repeat([np.array(base[rs.randint(5)])*rs.uniform(.75,1.15)],14,0)); o+=14
    return raw(name,np.concatenate(V_),np.zeros((0,3),int),np.concatenate(Q_),np.concatenate(C_),mat)
def tile_mat():
    x=NT('tuiles'); c=x.n('ShaderNodeVertexColor',layer_name='Col'); g=x.n('ShaderNodeNewGeometry'); n=x.n('ShaderNodeTexNoise',i_Scale=14.,i_Detail=6.); x.l(g.outputs['Position'],n.inputs['Vector']); r=x.n('ShaderNodeMapRange'); r.inputs[1].default_value=.56; r.inputs[2].default_value=.72; x.l(n.outputs[0],r.inputs[0]); m=x.n('ShaderNodeMix',data_type='RGBA'); m.inputs[7].default_value=srgb('#6b6a4e'); mu=x.n('ShaderNodeMath',operation='MULTIPLY'); mu.inputs[1].default_value=.6; x.l(r.outputs[0],mu.inputs[0]); x.l(mu.outputs[0],m.inputs[0]); x.l(c.outputs[0],m.inputs[6]); x.l(m.outputs[2],x.b.inputs['Base Color']); x.set(Roughness=.9); x.bump(n.outputs[0],.3,.006); return x.m

def affiche(cle,c,w,h,R,dossier):
    """Affiche du jeu, cliquable : le nom de l'objet sert à calculer la zone (voir calques.export)."""
    x=NT('affiche '+cle); im=x.n('ShaderNodeTexImage'); im.image=bpy.data.images.load(dossier+'/jeu/affiches/'+cle+'.jpg',check_existing=True); tc=x.n('ShaderNodeTexCoord'); x.l(tc.outputs['UV'],im.inputs[0]); x.l(im.outputs[0],x.b.inputs['Base Color']); x.set(Roughness=.42)
    R=np.array(R,float); c=np.array(c,float); v=[c+R[0]*a*w/2+R[1]*b*h/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; me=bpy.data.meshes.new('affiche'); me.from_pydata([tuple(q) for q in v],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='UV'); [setattr(uv.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; me.materials.append(x.m); o=bpy.data.objects.new('affiche:'+cle,me); bpy.context.scene.collection.objects.link(o); return o
