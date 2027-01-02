"""Scène 2 : mardi, 14 h, temps calme dans la salle des 6-11 ans. Usage : salle.py apercu|plans <dossier>"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rendu import *; from perso import *; from decor import *; from calques import *
import numpy as np, math, json
FT='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
OEIL=(-1.55,-3.35,1.50)
ASSIS=dict(legL=((-.10,-1,-.05),(-.02,.12,-1)),legR=((.10,-1,-.05),(.02,.12,-1)),footL=(-.1,-1,0),footR=(.1,-1,0))
def perso(n,X=None,t=0):
    M=lambda a,b,c: tuple(np.array(a)*(1-abs(t))+np.array(b if t<0 else c)*abs(t))
    if n=='jade':   # tient la feuille pliée contre elle : on n'en voit que le dos blanc. -1 : hoche, explique ; 1 : désigne du regard et de la main
        p=dict(STAND,armL=((-.16,.0,-1),(.50,-.80,.28)),handL=dict(n=(.9,.1,.1),d=(.55,-.55,.60),curl=(.9,.95,1.,1.05)),
          armR=(M((.20,.02,-1),(.22,-.10,-1),(.26,.10,-1)),M((-.42,-.78,-.10),(.18,-.90,.52),(.72,-.30,-.20))),handR=dict(n=M((-.1,.9,-.1),(-.5,-.4,.7),(-.2,-.4,.9)),d=M((-.80,-.35,.0),(.25,-.75,.60),(.90,-.10,-.10)),curl=(.30,.34,.38,.42),spread=.10),
          legL=((-.06,.02,-1),(-.01,.02,-1)),legR=((.08,-.08,-1),(.0,.12,-1)),lean=M((.01,-.03),(-.01,-.06),(.03,-.02)),head=M((.02,.05,0),(.05,-.04,0),(.02,.10,0))); k=dict(loc=(-.52,-.56),yaw=-.34,X=dict(dict(smile=.05,brow=.5,frown=.35),**(X or {})),voit=OEIL); a={}
    if n=='theo':   # assis, replié, les avant-bras sur la table, le regard baissé
        p=dict(ASSIS,drop=.345-.475*1.29+.045,lean=(0,-.16),handL=dict(n=(0,.1,-1),d=(.8,-.5,-.02),curl=(.25,.28,.3,.35)),handR=dict(n=(0,.1,-1),d=(-.8,-.45,-.02),curl=(.25,.28,.3,.35)),head=(.50,.06,.14),shrug=.008,fwd=-.014); k=dict(loc=(-1.20,2.13),yaw=-.05,z0=0,X=dict(dict(smile=-.35,brow=.6,frown=.5,look=(.05,.28),eye=.86),**(X or {}))); a={}
        AA=dict(H=1.29,kid=True,fem=False); p['armL']=bras(AA,epaule(AA,p,-1),(-.045,-.275,.608),(-1,.15,-.5)); p['armR']=bras(AA,epaule(AA,p,1),(.060,-.250,.612),(1,.15,-.5))
    if n=='zoe':    # dessine, concentrée ; t : la main avance sur la feuille
        p=dict(ASSIS,drop=.345-.475*1.28+.045,lean=(0,-.20),handL=dict(n=(0,.1,-1),d=(.6,-.7,-.02),curl=(.2,.22,.25,.3)),handR=dict(n=M((-.5,.1,-.8),(-.5,.1,-.8),(-.45,.1,-.85)),d=M((-.35,-.85,-.15),(-.35,-.85,-.15),(-.12,-.9,-.15)),curl=(.8,.85,1.0,1.1),tcurl=.6),head=(.36,-.06,-.05),fwd=-.014); k=dict(loc=(-.42,2.16),yaw=-.10,z0=0,X=dict(dict(smile=.35,brow=.2,look=(0,.25),eye=.9),**(X or {}))); a={}
        AA=dict(H=1.28,kid=True,fem=True); p['armL']=bras(AA,epaule(AA,p,-1),(-.085,-.275,.608),(-1,.15,-.5)); p['armR']=bras(AA,epaule(AA,p,1),(.045+.055*max(t,0),-.255-.02*max(t,0),.622),(1,.15,-.5))
    def f():
        q=person(n,CAST[n](**a),p,**k)
        if n=='jade':   # la feuille pliée, tenue contre elle : seul le verso blanc est visible
            w=q['J']['WL']; R=rotz(.12)@rotx(-.22); c=np.array(w)+np.array([.137,-.046,.050]); g=9; xs=np.linspace(-1,1,g); v=np.array([R@np.array([x*.105,.010*x*x-.012*abs(y),y*.148]) for y in xs for x in xs])+c; fa=np.array([(j*g+i,j*g+i+1,(j+1)*g+i+1,(j+1)*g+i) for j in range(g-1) for i in range(g-1)]); o=obj('feuille jade',v,fa,simple('papier plié','#fffdf6',.8,bump=.03,emis=.06),q['root']); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.0012
        return q
    return monte(n,f)
def chaise(x,y,yaw,hexc,s=1.):
    M=MB(); R=rotz(yaw); q=lambda a,b,z: tuple(np.array(R@np.array([a,b,0]))*s+np.array([x,y,z*s]))
    for a,b in((-.14,-.14),(.14,-.14)): M.cyl(q(a*1.1,b*1.15,0),q(a,b,.34),.010)
    for a in(-.14,.14): M.cyl(q(a*1.1,.17,0),q(a,.14,.34),.010); M.cyl(q(a,.14,.34),q(a*.95,.19,.66),.010)
    M.out('chaise pieds',simple('acier chaise','#aeb2b3',.35,.9),smooth=True); m=simple('plastique '+hexc,hexc,.42,0,.5,bump=.08)
    v,f=sdfmesh(lambda P: sbox(P,(0,0,.35+0),(.165,.160,.013),.012)+0*P[:,0]-.012*np.clip(np.hypot(P[:,0],P[:,1])/.2,0,1)**2*0,(-.2,-.2,.3),(.2,.2,.4),.008); v=(v@R.T)*s+np.array([x,y,0]); obj('assise',v,f,m)
    v,f=sdfmesh(lambda P: np.maximum(np.abs(P[:,1]-.185-.25*P[:,0]**2*-1)-.007,sbox(P,(0,.18,.58),(.160,.08,.085),.03)),(-.2,.1,.45),(.2,.28,.7),.008); v=(v@R.T)*s+np.array([x,y,0]); obj('dossier',v,f,m)
def manteau(x,y,z,hexc,seed,L=.62,w=.17,capuche=True):
    """Blouson accroché à sa patère, qui pend avec ses plis."""
    rs=np.random.RandomState(seed); 
    def f(P):
        q=P-np.array([x,y,z],np.float32); t=np.clip(-q[:,2]/L,0,1); W=w*(.42+.62*np.minimum(t*3.2,1)); fo=.0075*np.sin(q[:,0]*55+seed+2.0*noise(P,8,seed))*np.clip(t*1.6,0,1)+.006*noise(P,28,seed+2)
        d=ell(P*np.array([1,1,1]),(x,y-.055,z-L*.5),(w,.062,L*.54)); e=np.sqrt((np.maximum(np.abs(q[:,0])-W+.04,0))**2+(q[:,1]+.055)**2*1.)-.045+fo; e=np.maximum(e,np.abs(q[:,2]+L*.5)-L*.5); e=np.maximum(e,.0035-np.abs(q[:,0])+np.where(q[:,1]<-.06,0,-.05)); d=smin(e,d+.02,.02)
        for g in(-1,1): d=smin(d,rc(P,(x+g*w*.62,y-.055,z-.07),(x+g*(w*1.02+.015),y-.085,z-L*.90),.046,.036)+.004*np.sin(P[:,2]*60+g+2*noise(P,14,seed)),.012)
        if capuche: d=smin(d,ell(P,(x,y-.085,z-.06),(.085,.055,.085)),.03)
        return d
    v,fa=sdfmesh(f,(x-.32,y-.18,z-L-.08),(x+.32,y+.02,z+.10),.0095); obj('manteau',v,fa,cloth_mat(hexc,'toile'))
nuit_meubles=None
def build(chars=True,nuit=False):
    s=reset()
    if not nuit: sky(100,38,.24,.5,tint=8); sun(99,30,9.0,(1,.92,.78),2.2); s.view_settings.exposure=.86
    pass; rs=np.random.RandomState(8); s.cycles.max_bounces=5; s.cycles.diffuse_bounces=3; s.cycles.adaptive_threshold=.08
    # pièce : x de -3.4 à 4.6, mur du fond y=3.6, fenêtres à droite (x=4.6)
    X0,X1,Y1,HH=-3.4,4.7,3.7,2.85
    with plan('fond'):
        mur=worn('mur','#efe3c8',.9,.07,.8,160,.16,.002,dirt='#b8a684',dirt_h=.5,hex2='#e3d3b0'); bas=worn('soubassement','#8fb0a3',.55,.10,1.2,120,.12,.002,dirt='#6c8279',dirt_h=.25,hex2='#84a698')
        M=MB(); M.quad((X0,-5,0),(X1,-5,0),(X1,Y1,0),(X0,Y1,0)); o=M.out('sol',worn('lino','#b98f5f',.38,.10,1.1,70,.05,.001,hex2='#a67c4e',spec=.45,coat=.2))
        # lames de parquet
        v=[];q=[];col=[];n=0; lw=.14
        for i in range(int((X1-X0)/lw)):
            y=-5+rs.rand()*1.1; x=X0+i*lw
            while y<Y1: L=rs.uniform(.9,1.5); y2=min(Y1,y+L); v+=[(x+.0012,y+.0012,.004),(x+lw-.0012,y+.0012,.004),(x+lw-.0012,y2-.0012,.004),(x+.0012,y2-.0012,.004)]; q.append([n,n+1,n+2,n+3]); n+=4; c=rs.uniform(.74,1.12); col+=[(c,c*rs.uniform(.96,1.01),c*.97)]*4; y=y2
        raw('parquet',np.array(v),np.zeros((0,3),int),np.array(q),np.array(col),wood('parquet','#c99c68','#96693d','Y',1.,.36,.25,planks=True),False)
        M=MB(); M.quad((X0,Y1,0),(X1,Y1,0),(X1,Y1,HH),(X0,Y1,HH)); M.out('mur fond',mur); M=MB(); M.box(((X0+X1)/2,Y1-.008,.45),(X1-X0,.016,.90)); M.out('bas fond',bas); M=MB(); M.box(((X0+X1)/2,Y1-.018,.905),(X1-X0,.036,.045)); M.out('cimaise',wood('cimaise','#c9a271','#9c7546','X',1.,.45),.005); M=MB(); M.box(((X0+X1)/2,Y1-.014,.05),(X1-X0,.028,.10)); M.out('plinthe',wood('plinthe','#b48a5a','#8a6338','X',1.,.5),.004)
        # mur de gauche
        M=MB(); M.quad((X0,-5,0),(X0,Y1,0),(X0,Y1,HH),(X0,-5,HH)); M.out('mur gauche',mur); M=MB(); M.box((X0+.008,(-5+Y1)/2,.45),(.016,Y1+5,.90)); M.out('bas gauche',bas)
        # mur des fenêtres
        W=[(-3.6,-1.9),(-1.45,.25),(.70,2.40)]; z0,z1=.72,2.42; ys=[-5]+[a for w in W for a in w]+[Y1]; M=MB()
        M.box((X1+.11,(-5+Y1)/2,z0/2),(.22,Y1+5,z0)); M.box((X1+.11,(-5+Y1)/2,(z1+HH)/2),(.22,Y1+5,HH-z1)); [M.box((X1+.11,(ys[i]+ys[i+1])/2,(z0+z1)/2),(.22,ys[i+1]-ys[i],z1-z0)) for i in range(0,len(ys),2)]; M.out('mur fenêtres',mur)
        fb=worn('bois peint','#f3efe4',.45,.06,4,140,.08,.001,hex2='#e3dcc9',spec=.5); vit=glass(alpha=.05)
        for a,b in W:
            M=MB(); f=.06
            for y in(a+f/2,(a+b)/2-.03,(a+b)/2+.03,b-f/2): M.box((X1+.12,y,(z0+z1)/2),(.06,f,z1-z0))
            for z in(z0+f/2,z1-f/2,z1-.48): M.box((X1+.12,(a+b)/2,z),(.055,b-a,f*.9))
            M.out('châssis',fb,.006); M=MB(); M.box((X1+.02,(a+b)/2,z0-.02),(.30,b-a+.12,.04)); M.out('tablette',fb,.008)
            M=MB(); M.cyl((X1-.05,a-.15,2.55),(X1-.05,b+.15,2.55),.012); M.out('tringle',simple('laiton','#b59a5c',.35,1),smooth=True)
            for (y0,yy) in((a-.12,a+.20),(b-.20,b+.12)):   # rideaux tirés de chaque côté
                g=60; yy_=np.linspace(y0,yy,g); v=[(X1-.055+.030*math.sin(i*.62*2)+.008*math.sin(i*.31),yy_[i],z) for z in np.linspace(2.55,.30,8) for i in range(g)]; f_=[(j*g+i,j*g+i+1,(j+1)*g+i+1,(j+1)*g+i) for j in range(7) for i in range(g-1)]; m=cloth_mat('#d98b45','toile'); obj('rideau',np.array(v),np.array(f_),m)
        M=MB(); M.quad((X0,-5,HH),(X1,-5,HH),(X1,Y1,HH),(X0,Y1,HH)); M.out('plafond',simple('plafond','#f1ece0',.95))
        for lx in(-1.,2.4): M=MB(); M.box((lx,1.2,HH-.05),(1.25,.30,.06)); M.out('luminaire',simple('luminaire','#f4f1e8',.5),.01)
        # dehors : pré de hautes herbes et arbres derrière les vitres
        lm=leaf_mat('herbe',.42,.55); lt=leaf_mat('feuillage',.5,.45);
        with plan('dehors'):
            M=MB(); M.quad((X1+.3,-30,-.1),(70,-30,-.1),(70,40,-.1),(X1+.3,40,-.1)); M.out('pré',worn('pré','#8f9a4c',.95,.3,.25,30,.5,.01,hex2='#6f7c3a'))
            n=9000; gx=rs.uniform(0,1,n)**1.6*14; grass('pré herbes',np.stack([X1+.6+gx,rs.uniform(-8,12,n),0*gx-.1],-1),1.15,lm,8,width=.009,seg=4,dry=.4,heads=.3); tree('tilleul',(13,6.5,0),7,worn('écorce','#6a5745',.95,.4,6,40,.9,.02),lt,1,22000,hue=('#4d6b2c','#64803a','#3c5626'),leaf=.09)
            for j in range(9): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1,location=(38+rs.normal(0,1.5),-10+j*7,1.0)); o=bpy.context.object; o.scale=(2.4,rs.uniform(2.4,3.6),rs.uniform(2.2,4.2)); m=o.modifiers.new('d','DISPLACE'); t=bpy.data.textures.new('n','CLOUDS'); t.noise_scale=.5; m.texture=t; m.strength=.55; o.data.materials.append(worn('haie%d'%(j%3),('#8a9a4c','#9aa653','#7f8f45')[j%3],1,.45,1.2,9,.9,.05,hex2='#5f7434')); bpy.ops.object.shade_smooth()
        # coin des patères : bancs, sacs, blousons
        M=MB(); M.box((-.95,Y1-.03,1.33),(3.3,.035,.14)); M.out('porte-manteaux',wood('pin','#dcb483','#b78a55','X',1.,.5),.006); pc=['#d8432f','#2f6fc4','#e6a51e','#3b8f4a','#e2702a','#7b4fb0','#d65a90','#2f8f8a']
        xs=[-2.4+.42*i for i in range(8)]
        for i,x in enumerate(xs): M=MB(); M.cyl((x,Y1-.045,1.33),(x,Y1-.125,1.35),.009); M.cyl((x,Y1-.125,1.35),(x,Y1-.14,1.35),.018); M.out('patère',simple('patère%d'%i,pc[i],.4),smooth=True); M=MB(); M.box((x,Y1-.051,1.445),(.15,.004,.055)); M.out('étiquette',simple('étiquette','#f7f3e8',.7)); tube('prénom',[(x-.05+.02*k,Y1-.056,1.445+.010*math.sin(k*2.3+i)) for k in range(6)],.0028,simple('feutre','#39424c',.6))
        for i,h in((0,'#2f5f8f'),(1,'#c9452f'),(3,'#3f7d57'),(4,'#e0a92c'),(6,'#8a4f86')): manteau(xs[i]+rs.normal(0,.012),Y1-.06,1.36,h,i+2,L=rs.uniform(.54,.66),w=rs.uniform(.145,.17))
        M=MB(); M.box((-.95,Y1-.24,.40),(3.3,.34,.035)); [M.box((x,Y1-.24,.19),(.04,.30,.38)) for x in(-2.5,-.95,.62)]; M.out('banc',wood('banc','#d2a872','#a97c49','X',1.,.5),.008)
        for x,h,yw in((-2.3,'#e2702a',.1),(-1.75,'#2f6f7a',-.15),(-.62,'#7b4fa8',.22),(.35,'#3d8f5c',-.1)): backpack('sac',(x,Y1-.27,.418),yw,h,.88)
        bt=lambda x,y,h,yaw: [obj('botte',*(lambda vf: ((vf[0]@rotz(yaw).T)+np.array([x+g,y,0]),vf[1]))(sdfmesh(lambda P: smin(rc(P,(0,0,.05),(0,0,.20),.042,.050),ell(P,(0,-.06,.035),(.042,.085,.036)),.03),(-.1,-.2,-.01),(.1,.1,.26),.008)),simple('caoutchouc',h,.3)) for g in(-.055,.055)]
        bt(-1.3,Y1-.52,'#e6b223',.1); bt(-.1,Y1-.50,'#2f6fc4',-.2)
        # dessins, lettres, guirlande
        base=[(1,0,0),(0,0,1),(0,-1,0)]; k=0
        for i,(x,z,w,h) in enumerate(((-2.1,1.98,.34,.26),(-1.68,2.02,.26,.33),(-1.25,1.95,.35,.26),(-.82,2.0,.26,.34),(-.40,1.97,.34,.26),(1.10,1.62,.25,.33),(1.12,2.02,.34,.26),(1.52,1.98,.26,.34),(1.54,1.56,.34,.26))): a=rs.normal(0,.05); drawing('dessin%d'%i,(x,Y1-.006,z),w,h,[(math.cos(a),0,math.sin(a)),(-math.sin(a),0,math.cos(a)),(0,-1,0)],30+i)
        affiche('119',(.10,Y1-.008,1.80),.32,.444,[(1,0,0),(0,0,1),(0,-1,0)],os.path.dirname(os.path.abspath(__file__)))
        cs=['#e2702a','#f0b92c','#2b6fd6','#3b8f4a','#d65a90','#7b4fb0']; pt=[(-3.3+6.6*t,Y1-.05,2.62-.16*math.sin(math.pi*((t*3)%1))) for t in np.linspace(0,1,61)]; tube('ficelle',pt,.0025,simple('ficelle','#d9cdb4',.9))
        for i in range(20): p=np.array(pt[3*i]); q=np.array(pt[3*i+2]); M=MB(); M.add([p,q,(p+q)/2+np.array([0,rs.normal(-.01,.01),-.17])],[(0,1,2)]); M.out('fanion',cloth_mat(cs[i%6],'toile'))
        # étagère basse avec casiers, livres, bacs, globe
        ex,ey=(3.05 if not nuit else -2.45),Y1-.20; pin=wood('étagère','#e0bb8a','#bb8f5b','X',1.,.45); M=MB(); [M.box((ex,ey,z),(1.9,.38,.025)) for z in(.06,.42,.78)]; [M.box((ex+dx,ey,.42),(.025,.38,.74)) for dx in(-.94,-.31,.31,.94)]; M.box((ex,ey+.18,.42),(1.9,.01,.74)); M.out('étagère',pin,.004)
        for dx,z in((-.62,.44),(0,.44),(.62,.08)):
            x=ex+dx-.27
            while x<ex+dx+.22: w=rs.uniform(.012,.035); h=rs.uniform(.19,.28); M=MB(); M.box((x+w/2,ey-.06,z+h/2+.01),(w,rs.uniform(.16,.22),h),roty(rs.normal(0,.03)).astype(float)); M.out('livre',worn('livre%d'%rs.randint(12),pc[rs.randint(8)],.55,.1,5,90,.1,.001),.002); x+=w+.002
        for dx,z,h in((.62,.44,'#2f8fb0'),(-.62,.08,'#e0a92c'),(0,.08,'#d65a3c')): M=MB(); M.box((ex+dx,ey-.03,z+.11),(.50,.30,.20)); M.out('bac',simple('bac',h,.4,bump=.05),.02)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.13,location=(ex-.55,ey-.02,.98),segments=40); bpy.context.object.data.materials.append(worn('globe','#2f79a8',.35,.1,7,60,.05,.001,hex2='#7f9a4a')); bpy.ops.object.shade_smooth(); M=MB(); M.cyl((ex-.55,ey-.02,.793),(ex-.55,ey-.02,.81),.08,24); M.cyl((ex-.55,ey-.02,.80),(ex-.55,ey-.02,.86),.012); M.out('pied globe',pin,smooth=True)
        ball((ex+.25,ey-.02,.90),.105,'#e2702a','#f4efe4'); [grass('plante',np.stack([rs.normal(ex+.68,.02,90),rs.normal(ey,.02,90),np.full(90,.93)],-1),.34,lm,77,wind=(0,0),width=.010,lean=.9,dry=0,heads=0)]; M=MB(); M.cyl((ex+.68,ey,.793),(ex+.68,ey,.95),.065,24,.085); M.out('pot',worn('terre cuite','#b8683f',.85,.15,6,90,.3,.002),smooth=True)
        if nuit: nuit_meubles(Y1,X1,pc,rs)
    with plan('fond' if not nuit else 'inutile'):
      if not nuit:
        # tapis et coussins du coin lecture
        M=MB(); M.cyl((2.35,1.05,.006),(2.35,1.05,.024),1.10,64); M.out('tapis',cloth_mat('#4f86a0','maille',.25),smooth=False)
        for x,y,h,a in((1.75,1.75,'#e2702a',.3),(2.45,1.95,'#f0b92c',-.2),(3.05,1.45,'#c8456b',.5)): v,f=sdfmesh(lambda P: sbox(P@rotz(a),np.array([0,0,0]),(.24,.24,.075),.07)-.03*np.exp(-(np.hypot(P[:,0],P[:,1])/.2)**2)+.004*noise(P,22,3),(-.4,-.4,-.15),(.4,.4,.15),.014); v=v@rotx(.12).T; obj('coussin',v+np.array([x,y,.11]),f,cloth_mat(h,'maille'))
        for i,(x,y,a) in enumerate(((2.15,.85,.4),(2.7,.75,-.5))): M=MB(); R=rotz(a).astype(float); M.box((x,y,.034),(.30,.22,.012),R); M.out('album',worn('album%d'%i,pc[i+1],.5,.1,5,80,.1,.001),.002); M=MB(); M.box((x,y,.042),(.29,.21,.004),R); M.out('pages',simple('pages','#f6f1e4',.8))
        # table et chaises des enfants
        tx,ty,th=-.70,1.55,.57; pl=wood('plateau','#e8c795','#c89c64','X',1.,.33,.35); v,f=sdfmesh(lambda P: sbox(P,(tx,ty,th-.012),(.90,.42,.0125),.012),(tx-1,ty-.5,th-.04),(tx+1,ty+.5,th+.02),.012); obj('table',v,f,pl); M=MB(); [M.cyl((tx+a*.80,ty+b*.33,0),(tx+a*.78,ty+b*.32,th-.02),.020,14) for a in(-1,1) for b in(-1,1)]; M.out('pieds table',simple('pieds','#4f86a0',.4),smooth=True)
        chaise(-1.20,2.22,-.05,'#3f7fae'); chaise(-.42,2.26,-.16,'#d9592f'); chaise(-1.15,.80,2.9,'#e0a92c'); chaise(.85,1.35,1.9,'#4c9a6a')
        # sur la table : feutres, feuilles, gobelet
        for i,(x,y,a) in enumerate(((-.40,1.80,-.10),(-.92,1.38,.6))): drawing('feuille%d'%i,(x,y,th+.003),.30,.22,[(math.cos(a),math.sin(a),0),(-math.sin(a),math.cos(a),0),(0,0,1)],50+i,False)
        for i in range(13): a=rs.rand()*6.28; x,y=rs.normal(-.50,.20),rs.normal(1.42,.08); M=MB(); d=np.array([math.cos(a),math.sin(a),0])*.065; c_=np.array([x,y,th+.008]); M.cyl(c_-d,c_+d*.55,.0065,10); M.out('feutre corps',simple('blanc','#f4f1ea',.4),smooth=True); M=MB(); M.cyl(c_+d*.55,c_+d*1.05,.0072,10); M.out('bouchon',simple('bouchon',pc[i%8],.35),smooth=True)
        M=MB(); M.cyl((.16,1.36,th),(.16,1.36,th+.10),.036,24,.042,False); M.out('pot feutres',simple('pot','#3b8f8a',.35),smooth=True); M=MB(); [M.cyl((.16+.02*math.cos(a),1.36+.02*math.sin(a),th+.01),(.16+.045*math.cos(a),1.36+.045*math.sin(a),th+.17),.0055,8) for a in np.linspace(0,6,9)]; M.out('crayons',wood('crayons','#d9a75c','#b0742f','Z',1,.5),smooth=True)
        # jeux au sol, avant-plan droit
        for i,(x,y,a,h) in enumerate(((1.15,.55,.2,'#e2702a'),(1.32,.55,.5,'#2b6fd6'),(1.23,.52,.1,'#f0b92c'),(1.5,.35,.9,'#3b8f4a'),(1.0,.30,1.2,'#d8432f'))): M=MB(); z=.05 if i!=2 else .15; M.box((x,y,z),(.10,.10,.10),rotz(a).astype(float)); M.out('cube',worn('cube%d'%i,h,.5,.1,5,90,.1,.001),.008)
        ball((-2.05,.95,.115),.11,'#d8432f','#f2ede0')
    if not nuit:
     with plan('avant0'):   # premier plan : une plante haute sur son tabouret, floue
        px,py=-1.72,-1.58; grass('grande plante',np.stack([rs.normal(px,.03,46),rs.normal(py,.03,46),np.full(46,.78)],-1),.62,lm,78,wind=(0,0),width=.021,lean=.75,dry=0,heads=0,seg=8); M=MB(); M.cyl((px,py,.52),(px,py,.80),.10,32,.13); M.out('pot plante',worn('terre cuite2','#b8683f',.85,.15,6,90,.3,.002),smooth=True)
    P={}
    if chars:
        for n in('zoe','theo','jade'): P[n]=perso(n)
    if nuit: return s
    c=cam(OEIL,(.95,1.55,1.06),30,3.6,3.05); area((-1.9,-3.9,2.5),(.4,1,.9),2.4,58,(1,.96,.90)); return s,c,P
if __name__=='__main__':
    mode,out=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True); s,c,P=build()
    if mode=='apercu': render(out+'/salle.png',960,600,int(sys.argv[3]) if len(sys.argv)>3 else 24)
    if mode=='plans':
        ordre=[('fond','fond',0),('theo','perso',.10),('zoe','perso',.10),('jade','perso',.40),('avant0','avant',1.)]
        export('salle',out,c,ordre,perso,spp=dict(dehors=24,fond=22,plan=24,perso=14,herbe=22,avant=14),fiches=dict(jade=dict(etats=dict(a1=dict(smile=.05,open=.45,brow=.5,frown=.3),a2=dict(smile=.0,open=.95,brow=.6,frown=.3),clin=dict(eye=0)),geste=[-1,-.8,-.55,-.3,-.12,0,.12,.3,.55,.8,1]),zoe=dict(cache=['fond'],etats=dict(clin=dict(eye=0)),geste=[0,.3,.65,1]),theo=dict(cache=['fond'],etats=dict(clin=dict(eye=0)))),seul=sys.argv[3].split(',') if len(sys.argv)>3 else None,montre=dict(fond=['fond','dehors']))
