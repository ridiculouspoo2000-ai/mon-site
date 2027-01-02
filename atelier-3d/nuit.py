"""Scène 3 : mercredi, 20 h 30, la nuitée. La salle des 6-11 ans est devenue un dortoir. Usage : nuit.py apercu|plans <dossier>"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rendu import *; from perso import *; from decor import *; from calques import *
import salle, numpy as np, math
from portail import pose_nour
OEIL=(-2.55,-2.75,1.48); X1=4.7; Y1=3.7
def bras(A,S,T,hint):
    """coude par triangle : épaule S, main T, coude tiré vers hint"""
    H=A['H']; a,b=(.152*H,.135*H) if A['kid'] else (.168*H,.145*H); S,T=np.array(S,float),np.array(T,float); d=T-S; L=min(np.linalg.norm(d),(a+b)*.995); u=d/np.linalg.norm(d); x=(a*a-b*b+L*L)/(2*L); h=math.sqrt(max(a*a-x*x,0)); w=np.array(hint,float); w-=u*(w@u); w/=np.linalg.norm(w); E=S+u*x+w*h; return (tuple((E-S)/a),tuple((S+u*L-E)/b))
def epaule(A,P,s):
    H,kid,fem=A['H'],A['kid'],A['fem']; hip=.475*H if kid else .505*H; sh=.755*H if kid else .808*H; shw=(.084 if kid else .086 if fem else .094)*H; lx,ly=P.get('lean',(0,0)); up=np.array([lx,ly,1.]); up/=np.linalg.norm(up); return np.array([0,0,hip+P.get('drop',0)])+up*(sh-hip)+np.array([s*shw,0,-.024*H])
GC=np.array([-.05,-.245,.665]); GD=np.array([.90,-.12,.42]); GD=GD/np.linalg.norm(GD)
def guitare(root):
    u=GD; n=np.array([.06,-.985,.16]); n-=u*(n@u); n/=np.linalg.norm(n); w=np.cross(n,u); R=np.stack([u,w,n],-1).astype(np.float32); c=GC
    f=lambda P: (lambda q: np.maximum(smin(np.hypot(q[:,0]+.125,q[:,1])-.155,np.hypot(q[:,0]-.085,q[:,1])-.118,.10),np.abs(q[:,2])-.042))((P-c)@R)
    lo,hi=c-.36,c+.36; v,fa=sdfmesh(f,lo,hi,.008); obj('guitare caisse',v,fa,wood('épicéa','#d8954a','#a8642a','X',1.,.25,.5),root)
    q=lambda a,b,z: c+u*a+w*b+n*z; M=MB(); M.cyl(q(.0,0,.0425),q(.0,0,.0445),.047,32); M.out('rosace',simple('rosace','#1a0f08',.9),par=root); M=MB(); M.torus(q(.0,0,.043),n,.053,.004,40,6); M.out('filet',simple('filet','#5a3115',.4),smooth=True,par=root)
    br=wood('manche','#6b4426','#432818','X',1.,.4); M=MB(); M.box(q(.36,0,.034),(.38,.052,.026),R.astype(float)); M.box(q(.60,0,.028),(.12,.068,.018),R.astype(float)); M.box(q(-.17,0,.046),(.022,.13,.010),R.astype(float)); M.out('manche',br,.004,par=root); st=simple('cordes','#d9d2bf',.3,.8)
    for k in range(6): tube('corde',[q(-.17,-.022+.0088*k,.054),q(.55,-.018+.0072*k,.052)],.0008,st,root)
def couette(x,y0,y1,z,hexc,hex2,seed,genoux=None):
    """couette gonflée, avec le relief des jambes si quelqu'un est assis dessous"""
    def f(P):
        d=sbox(P,(x,(y0+y1)/2,z+.02),(.43,(y1-y0)/2,.055),.05)+.012*noise(P,11,seed)+.005*noise(P,30,seed+1)
        if genoux:
            a,b=genoux; d=smin(d,rc(P,(x-.07,a,z+.105),(x-.09,b,z+.085),.100,.075),.08); d=smin(d,rc(P,(x+.07,a,z+.105),(x+.09,b,z+.085),.100,.075),.08)
        return d
    v,fa=sdfmesh(f,(x-.55,y0-.1,z-.1),(x+.55,y1+.1,z+.34),.014); m=cloth_mat(hexc,'toile'); obj('couette',v,fa,m)
def lit(x,yh,hexc,hex2,seed,genoux=None,couv=True):
    y0=yh-1.72; M=MB(); M.box((x,(y0+yh)/2,.10),(.86,1.74,.14)); M.out('cadre lit',wood('lit','#cfa06a','#a5763f','Y',1.,.5),.012); v,f=sdfmesh(lambda P: sbox(P,(x,(y0+yh)/2,.25),(.42,.86,.085),.05)+.003*noise(P,18,seed),(x-.5,y0-.08,.12),(x+.5,yh+.08,.38),.016); obj('matelas',v,f,cloth_mat('#e9e3d4','toile'))
    v,f=sdfmesh(lambda P: sbox(P,(x,yh-.20,.385),(.28,.165,.065),.06)+.006*noise(P,20,seed+4)-.018*np.exp(-(np.hypot((P[:,0]-x)/.16,(P[:,1]-yh+.2)/.1))**2),(x-.4,yh-.45,.26),(x+.4,yh+.03,.52),.011); obj('oreiller',v,f,cloth_mat('#f3efe6','toile'))
    if couv: couette(x,y0+.02,yh-.62,.33,hexc,hex2,seed,genoux)
CY=2.12
def meubles(Y1_,X1_,pc,rs):
    for i,(x,yh,h) in enumerate(((.62,Y1-.06,'#c9683f'),(2.0,2.30,'#3f7f8c'),(3.22,2.30,'#7a5aa0'),(3.92,Y1+.02,'#4f8a5c'))): lit(x,yh,h,'#e9d9b8',60+i,genoux=(1.66,.80) if i in(1,2) else None) if i<3 else None
    lit(-.95,-.55+2.2,'#d2a13a','#fff',80)
    # caisse de chevet, lanterne, livre, verre
    M=MB(); bo=wood('caisse','#c99a62','#966a3a','X',1.,.6); [M.box((2.61,CY,z),(.20,.28,.02)) for z in(.02,.42)]; [M.box((2.61+d,CY,.22),(.018,.28,.42)) for d in(-.095,.095)]; M.out('chevet',bo,.004)
    M=MB(); M.cyl((2.61,CY,.43),(2.61,CY,.452),.055,24); M.cyl((2.61,CY,.60),(2.61,CY,.625),.05,24); [M.cyl((2.61+.048*math.cos(a),CY+.048*math.sin(a),.45),(2.61+.048*math.cos(a),CY+.048*math.sin(a),.605),.003,6) for a in np.linspace(0,6.283,7)[:-1]]; M.torus((2.61,CY,.66),(0,1,0),.045,.004,24,6); M.out('lanterne',simple('laiton','#8a6a34',.35,1),smooth=True); M=MB(); M.cyl((2.61,CY,.455),(2.61,CY,.60),.036,20); M.out('verre lanterne',simple('lumière','#ffb765',.5,emis=7),smooth=True)
    # guirlande lumineuse le long du mur et des fenêtres
    pt=[np.array((-3.2+7.7*t,Y1-.06,2.30-.13*math.sin(math.pi*((t*5)%1)))) for t in np.linspace(0,1,81)]; tube('fil',pt,.0035,simple('fil','#2b2a28',.7)); am=simple('ampoule','#ffc47a',.3,emis=16); M=MB()
    for p in pt[2::4]: M.cyl(p-[0,0,.012],p-[0,0,.045],.014,10,.008)
    M.out('ampoules',am,smooth=True)
    # chaussons, peluche, sac de couchage roulé, tabouret de Bastien
    for x,y,h in((1.38,1.05,'#c9452f'),(2.60,.75,'#2f5f8f'),(1.05,1.62,'#3f7d57')):
        for g in(-.055,.055): v,f=sdfmesh(lambda P: np.maximum(smin(ell(P,(x+g,y,.03),(.042,.105,.036)),ell(P,(x+g,y+.05,.04),(.04,.05,.045)),.03),-P[:,2]),(x+g-.08,y-.14,-.01),(x+g+.08,y+.14,.11),.007); obj('chausson',v,f,cloth_mat(h,'maille'))
    px,py,pz=.70,Y1-.34,.52; fo=lambda P: smin(smin(smin(ell(P,(px,py,pz),(.075,.06,.085)),sph(P,(px,py-.01,pz+.125),.065),.02),np.minimum(sph(P,(px-.052,py,pz+.185),.026),sph(P,(px+.052,py,pz+.185),.026)),.01),np.minimum(rc(P,(px-.05,py-.03,pz+.04),(px-.10,py-.08,pz-.02),.028,.026),rc(P,(px+.05,py-.03,pz+.04),(px+.10,py-.08,pz-.02),.028,.026)),.02)+.003*noise(P,60,3); v,f=sdfmesh(fo,(px-.18,py-.18,pz-.12),(px+.18,py+.12,pz+.26),.007); obj('peluche',v,f,cloth_mat('#b98a5a','maille')); M=MB(); [M.cyl((px+g,py-.072,pz+.14),(px+g,py-.078,pz+.14),.007,10) for g in(-.022,.022)]; M.out('yeux peluche',simple('bouton','#16110d',.2))
    for k,(x,y,h) in enumerate(((-.05,2.95,'#2f6f7a'),(-.45,3.05,'#c8456b'))): M=MB(); M.cyl((x-.0,y-.22,.13),(x+.0,y+.22,.13),.125,28); M.out('duvet roulé',cloth_mat(h,'toile'),.03,True); M=MB(); [M.torus((x,y+g,.13),(0,1,0),.127,.006,28,6) for g in(-.12,.12)]; M.out('sangle',simple('sangle','#23262b',.7))
    tx,ty=TAB; M=MB(); M.cyl((tx,ty,.41),(tx,ty,.445),.17,32); [M.cyl((tx+.14*math.cos(a),ty+.14*math.sin(a),0),(tx+.10*math.cos(a),ty+.10*math.sin(a),.42),.014,10) for a in(.6,2.2,3.8,5.3)]; M.out('tabouret',wood('tabouret','#d5a469','#a5763f','X',1.,.45),.006,True)
    # porte entrouverte sur la pièce voisine des adultes : lumière chaude
TAB=(1.22,-.38)
def perso(n,X=None,t=0):
    M=lambda a,b,c: tuple(np.array(a)*(1-abs(t))+np.array(b if t<0 else c)*abs(t))
    if n=='nour': p=pose_nour(t); k=dict(loc=(-.34,.46),yaw=-.52,X=dict(dict(smile=.35),**(X or {})),voit=OEIL); a={}
    if n=='bastien':   # assis sur son tabouret, il joue doucement ; t : la main droite gratte les cordes
        p=dict(legL=((-.20,-1,.02),(-.06,.10,-1)),legR=((.24,-1,.10),(.05,.06,-1)),footL=(-.25,-1,0),footR=(.3,-1,0),drop=.465-.505*1.80+.055,lean=(.0,-.10)); AA=dict(H=1.80,kid=False,fem=False); u=GD; n_=np.array([.06,-.985,.16]); w=np.cross(n_,u)
        hL=GC-u*.055+n_*.095+w*(-.045*t+.02); hR=GC+u*.40-n_*.020-w*.030; p['armL']=bras(AA,epaule(AA,p,-1),hL-np.array([.035,-.02,-.03]),(-1,.1,-.35)); p['armR']=bras(AA,epaule(AA,p,1),hR-np.array([.02,-.03,.05]),(.55,.2,-1))
        p['handL']=dict(n=(.15,1,-.1),d=(.80,-.25,-.50),curl=(.55,.6,.65,.7),spread=.05,tcurl=.2); p['handR']=dict(n=(-.35,-.25,.5),d=(.10,-.55,.75),curl=(1.0,1.05,1.1,1.15),spread=.04,tcurl=.5); p['head']=(.20,-.08,.10); k=dict(loc=TAB,yaw=-.80,X=dict(dict(smile=.75,look=(-.05,.18),eye=.95),**(X or {}))); a={}
    if n=='bastien2':   # 23 h 40 : debout, sans guitare, il chuchote, une main ouverte, soucieux
        p=dict(STAND,armL=((-.18,-.10,-1),M((.15,-.45,-.95),(.15,-.45,-.95),(.30,-.90,.20))),armR=((.20,-.08,-1),(-.10,-.95,.35)),handL=dict(n=(.6,.3,.5),d=M((.10,-.45,-.90),(.10,-.45,-.90),(.35,-.80,.35)),curl=(.30,.34,.38,.42)),handR=dict(n=(-.5,-.3,.8),d=(-.05,-.85,.45),curl=(.22,.26,.30,.36)),lean=(.0,-.09),head=(.05,.05,0),fwd=-.012); k=dict(loc=(.52,1.00),yaw=-.50,X=dict(dict(smile=-.1,brow=.6,frown=.5),**(X or {})),voit=OEIL); a={}
    if n in('sacha','malo'):   # assis dans leur lit, jambes sous la couette, lampe de poche à la main
        H=1.46 if n=='sacha' else 1.24; g=-1 if n=='sacha' else 1; hz=(.475*H); p=dict(legL=((-.10,-1,.03),(-.02,-1,-.10)),legR=((.10,-1,.03),(.02,-1,-.10)),footL=(0,-.3,1),footR=(0,-.3,1),drop=.425-hz,lean=(.0,.10 if n=='sacha' else .04))
        AA=dict(H=H,kid=True,fem=False); tm=M((.06*g,-.30,.66),(.06*g,-.30,.66),(.10*g,-.31,.72)); p['armL']=bras(AA,epaule(AA,p,-1),(tm if n=='malo' else (-.10,-.30,.60)),(-.8,.1,-.7)); p['armR']=bras(AA,epaule(AA,p,1),((.11,-.28,.60) if n=='malo' else tm),(.8,.1,-.7)); cu=dict(curl=(1.05,1.1,1.15,1.2),tcurl=.6,spread=.03)
        p['handL']=dict(n=(.9,.1,-.2),d=(.35,-.75,.15),**cu); p['handR']=dict(n=(-.9,.1,-.2),d=(-.35,-.75,.15),**cu); k=dict(loc=(2.0 if n=='sacha' else 3.22,1.64),yaw=-.20 if n=='sacha' else -.38,X=dict(dict(smile=.6 if n=='sacha' else .8),**(X or {})),voit=(1.22,-.38,1.15) if n=='sacha' else (1.22,-.38,1.2)); a=dict(cut='pull',top='#41628f') if n=='sacha' else dict(cut='pull',top='#d9a93a')
    def f():
        A_=CAST[n.rstrip('2')]()
        if n in('sacha','malo'): A_['cut']='pull'; A_['m_top']=cloth_mat(a['top'],'maille'); A_['m_rib']=cloth_mat(a['top'],'maille',.3)
        q=person(n,A_,p,**k)
        if n=='bastien': guitare(q['root'])
        if n in('sacha','malo'):   # sous la couette : rien à modeler plus bas que la taille
            enleve([o for o in bpy.data.objects if any(o.name.startswith(n+' '+k) for k in('pantalon','chaussure','semelle','lacet','poche'))]); q['body']=[]; q['head']=[o for o in q['head'] if o]
        if n in('sacha','malo'):
            w=q['J']['WR' if n=='sacha' else 'WL']; d=np.array([.05*(1 if n=='malo' else -1),-.55,.62]); d/=np.linalg.norm(d); c=np.array(w)+np.array([-.02 if n=='sacha' else .02,-.055,.02]); M_=MB(); M_.cyl(c-d*.07,c+d*.055,.014,18); M_.cyl(c+d*.055,c+d*.085,.015,18,.024); M_.out('lampe de poche',simple('lampe','#d8432f' if n=='malo' else '#2f8f8a',.35,coat=.4),smooth=True,par=q['root']); M_=MB(); M_.cyl(c+d*.085,c+d*.087,.022,18); M_.out('faisceau',simple('faisceau','#fff0cf',.3,emis=40),par=q['root'])
        return q
    return monte(n,f)
def bleute():   # le ciel du soir, tiré vers la nuit bleue
    t=bpy.context.scene.world.node_tree; b=[n for n in t.nodes if n.type=='BACKGROUND'][0]; l=b.inputs[0].links[0]; src=l.from_socket; m=t.nodes.new('ShaderNodeMix'); m.data_type='RGBA'; m.inputs[0].default_value=.55; m.inputs[7].default_value=(.020,.050,.150,1); t.links.new(src,m.inputs[6]); t.links.new(m.outputs[2],b.inputs[0])
def build(chars=True):
    salle.nuit_meubles=meubles; s=salle.build(False,True); sky(112,-3.4,1.5,.25,tint=.02); bleute(); s.view_settings.exposure=1.0
    for o in list(bpy.data.objects):
        if o.name.startswith('luminaire'): pass
    from mathutils import Vector
    def point(p,w,col,r=.05):
        l=bpy.data.lights.new('pt','POINT'); l.energy=w; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new('pt',l); bpy.context.scene.collection.objects.link(o); o.location=p
    area((-1.2,-3.2,.55),(.6,1.2,.35),1.4,13,(1,.74,.50)); point((2.61,CY-.06,.72),7,(1,.60,.28),.06); [point((x,Y1-.22,2.16),2.6,(1,.66,.34),.10) for x in(-2.4,-.8,.8,2.4,4.0)]
    area((-3.2,-2.9,2.0),(.4,.6,1.1),1.0,46,(1,.72,.46))                       # porte entrouverte, derrière vous à gauche
    for w in((-2.75),(-.60),(1.55)): area((X1+.35,w,1.6),(1.2,w+.5,.5),1.6,11,(.34,.52,1.))   # lueur bleue du soir par les fenêtres
    for p_,q_ in(((1.94,1.20,.95),(1.5,3.7,2.35)),((3.30,1.20,.90),(3.9,3.7,2.2))):
        l=bpy.data.lights.new('sp','SPOT'); l.energy=15; l.color=(1,.90,.70); l.spot_size=.55; l.spot_blend=.35; l.shadow_soft_size=.01; o=bpy.data.objects.new('sp',l); bpy.context.scene.collection.objects.link(o); o.location=p_; o.rotation_euler=(Vector(q_)-Vector(p_)).to_track_quat('-Z','Y').to_euler()
    lm=leaf_mat('herbe nuit',.42,.55); rs=np.random.RandomState(5)
    for i,(ya,yb) in enumerate(((-4.2,-1.4),(-1.9,.8),(.2,3.4))):
        with plan('herbe%d'%i): n=1500; r=np.stack([X1+.45+rs.gamma(2,.4,n)+.5,rs.uniform(ya,yb,n),np.full(n,-.1)],-1); grass('hautes herbes%d'%i,r,1.62,lm,90+i,wind=(.15,.35),width=.008,dry=.3,heads=.55,seg=7)
    P={}
    if chars:
        for n in('malo','sacha','bastien','nour'): P[n]=perso(n)
        if 'plans' in sys.argv: LAY_B2=True
    for o in list(bpy.data.objects):
        if o.name.startswith('tilleul'): bpy.data.objects.remove(o,do_unlink=True); continue
        if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('haie'): o.scale=(o.scale[0],o.scale[1]*1.6,o.scale[2]*.42)
    c=cam(OEIL,(1.95,1.95,1.08),29,3.2,4.4); return s,c,P
if __name__=='__main__':
    mode,out=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True); s,c,P=build()
    if mode=='apercu': render(out+'/nuit.png',960,600,int(sys.argv[3]) if len(sys.argv)>3 else 24)
    if mode=='plans':
        from calques import bounds
        fen=(.62,1.,.40,.80)
        ordre=[('dehors','dehors',0)]+[('herbe%d'%i,'herbe',.04) for i in(2,1,0)]+[('fond','fond',.0),('malo','perso',.06),('sacha','perso',.08),('bastien2','perso',.20),('bastien','perso',.24),('nour','perso',.28)]
        e0=dict(clin=dict(eye=0)); export('nuit',out,c,ordre,perso,spp=dict(dehors=24,fond=20,plan=24,perso=14,herbe=22,avant=14),fiches=dict(nour=dict(etats=dict(a1=dict(smile=.3,open=.45),a2=dict(smile=.3,open=1.0),clin=dict(eye=0)),geste=[-1,-.8,-.55,-.3,-.12,0,.12,.3,.55,.8,1]),bastien=dict(etats=dict(clin=dict(eye=0),inquiet=dict(smile=-.1,brow=.6,frown=.5,look=(-.3,0),eye=1),a1=dict(smile=.0,open=.4,brow=.5,frown=.4,look=(-.3,0),eye=1),a2=dict(smile=.0,open=.9,brow=.5,frown=.4,look=(-.3,0),eye=1)),geste=[0,.25,.5,.75,1]),sacha=dict(cache=['fond'],etats=dict(e0,triste=dict(smile=-.35,brow=.8,frown=.5,eye=.85))),malo=dict(cache=['fond'],etats=e0),bastien2=dict(etats=dict(clin=dict(eye=0),a1=dict(smile=-.05,open=.4,brow=.6,frown=.4),a2=dict(smile=-.05,open=.85,brow=.6,frown=.4)),geste=[0,.25,.5,.75,1])),seul=sys.argv[3].split(',') if len(sys.argv)>3 else None,montre=dict(alpha=['fond']),cadre=dict(dehors=fen))
