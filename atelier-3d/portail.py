"""Scène 1 : lundi, 8 h 30, le portail des familles. Usage : portail.py apercu|plans <dossier>"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rendu import *; from perso import *; from decor import *; from calques import *
import numpy as np, math, json
FT='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
OEIL=(-1.35,-4.7,1.5)
AZ,EL=112,20   # soleil du matin : bas, à droite, rasant sur la façade
def pose_nour(t=0):
    M=lambda a,b,c: tuple(np.array(a)*(1-abs(t))+np.array(b if t<0 else c)*abs(t))
    p=dict(STAND,armL=(M((-.22,.02,-1),(-.20,-.10,-1),(-.24,.02,-1)),M((.52,-.72,-.02),(.22,-.95,.42),(.52,-.72,-.06))),armR=(M((.22,.02,-1),(.20,-.12,-1),(.30,.02,-1)),M((-.52,-.72,-.08),(.02,-.95,.46),(.66,-.62,.36))),
          handL=dict(n=M((.05,.9,-.25),(.7,-.2,.65),(.05,.9,-.25)),d=M((.80,-.35,-.15),(.30,-.80,.50),(.80,-.35,-.15)),curl=(.35,.38,.42,.48),spread=.08),handR=dict(n=M((-.05,.9,-.2),(-.7,-.3,.6),(-.35,-.50,.80)),d=M((-.85,-.30,-.10),(.10,-.85,.50),(.82,-.45,.32)),curl=(.26,.30,.34,.40),spread=.12),
          legL=((-.07,.02,-1),(-.01,.02,-1)),legR=((.07,-.10,-1),(.0,.13,-1)),lean=M((.006,-.02),(-.005,-.05),(.025,-.02)),head=M((.02,.03,0),(.04,-.03,0),(.0,.09,0)))
    return p
def perso(n,X=None,t=0):
    """t : avancement du geste (0 : attitude de repos, 1 : geste)"""
    L=lambda a,b: tuple(np.array(a)*(1-t)+np.array(b)*t)
    if n=='nour':   # -1 : explique des deux mains ; 0 : mains l'une sur l'autre ; 1 : ouvre le bras vers l'accueil
        p=pose_nour(t); k=dict(loc=(.17,-2.20),yaw=-.26,X=dict(dict(smile=.85),**(X or {})),voit=OEIL); a={}
    if n=='sacha':   # 0 : bras le long du corps, main sur la bretelle ; 0,6 à 1 : salut de la main
        u=min(1,t/.6); w=max(0,(t-.6)/.4); M=lambda a,b: tuple(np.array(a)*(1-u)+np.array(b)*u)
        p=dict(STAND,armL=((-.10,-.05,-1),(.42,-.62,.72)),handL=dict(n=(.3,.8,.1),d=(.60,-.15,.55),curl=(.95,1.,1.05,1.1)),armR=(M((.20,.05,-1),(.80,-.15,.28)),tuple(np.array(M((.12,-.30,-1),(-.05,-.18,1)))+np.array((.55,0,0))*w)),handR=dict(n=M((-.6,.6,0),(0,-1,0)),d=M((.05,-.20,-1),(-.10+.62*w,-.05,1)),curl=(.08+.3*(1-u),.05+.34*(1-u),.07+.38*(1-u),.12+.4*(1-u)),spread=.10+.14*u,tcurl=.05+.2*(1-u)),legL=((-.05,.05,-1),(-.01,.05,-1)),legR=((.07,-.05,-1),(.0,.08,-1)),lean=(-.03*u,-.01),head=(.0,-.10*u-.02,.05)); k=dict(loc=(1.72,-1.05),yaw=-.42,X=dict(dict(smile=.95),**(X or {})),voit=OEIL); a=dict(bag='#2f6f7a')
    if n=='theo':
        p=dict(STAND,armL=((-.10,-.10,-1),(.18,-.55,-.55)),armR=((.12,-.10,-1),(-.12,-.55,-.50)),handL=dict(n=(.9,0,.2),curl=(1.,1.05,1.1,1.1)),handR=dict(n=(-.9,0,.2),curl=(1.,1.05,1.1,1.1)),head=(-.04,0,.45)); k=dict(loc=(.02,.72),yaw=-.30,X=dict(dict(smile=.6),**(X or {})),voit=(.17,-2.2,1.55)); a=dict(bag='#3d8f5c')
    if n=='parent':
        p=dict(STAND,armR=((.30,-.10,-1),(.55,-.55,-.45)),handR=dict(n=(-.3,0,-1),curl=(.3,.3,.35,.4)),legL=((-.05,-.16,-1),(0,.05,-1)),legR=((.05,.14,-1),(0,.22,-1))); k=dict(loc=(-.58,1.18),yaw=.25,X=dict(dict(smile=.7),**(X or {})),voit=(.1,-.9,1.35)); a={}
    return monte(n,lambda: person(n,CAST[n](**a),p,**k))
def grass_zone(rs,n,x0,x1,y0,y1): return np.stack([rs.uniform(x0,x1,n),rs.uniform(y0,y1,n),np.zeros(n)],-1)
def build(chars=True):
    s=reset(); sky(AZ,EL,.115,.6,tint=8); sun(AZ,EL,8.2,(1,.80,.56),1.0); s.view_settings.exposure=.12
    rs=np.random.RandomState(4)
    bleu=worn('bleu portail','#1f67ad',.42,.10,3.,160,.12,.001,hex2='#1f5d98',spec=.5,coat=.15); enduit=worn('enduit','#e6d8bd',.92,.16,.7,120,.5,.006,dirt='#8c7c60',dirt_h=.9,hex2='#cdb995'); blanc=worn('pilier','#ece7db',.9,.14,1.5,110,.45,.005,dirt='#857b66',dirt_h=.55,hex2='#d3cab6')
    lm=leaf_mat('herbe',.42,.55); lt=leaf_mat('feuillage',.5,.45); ecorce=worn('écorce','#6a5745',.95,.4,6,40,.9,.02,hex2='#8d8069')
    with plan('fond'):
        # sols
        M=MB(); M.quad((-40,-9,0),(40,-9,0),(40,-.35,0),(-40,-.35,0)); M.out('bitume',worn('bitume','#6d6c69',.9,.25,.9,190,.9,.006,hex2='#55534f',crack=.55,spec=.35))
        M=MB(); M.quad((-40,-.35,.012),(40,-.35,.012),(40,46,.012),(-40,46,.012)); M.out('cour',worn('cour','#c9b28a',.95,.22,.5,150,.7,.006,hex2='#a8926a',spec=.15))
        M=MB(); M.box((0,-.40,.03),(80,.16,.10)); M.out('bordure',worn('bordure','#b9b4a8',.9,.2,2,120,.5,.004),.012)
        # marelle à la craie
        cr=worn('craie','#efe9dc',.95,.1,9,60,.3,.002,hex2='#cbb793'); 
        def sq(cx,cy,w,a): 
            M=MB(); c,s_=math.cos(a),math.sin(a)
            for (x0,y0,x1,y1) in((-w,-w,w,-w),(w,-w,w,w),(w,w,-w,w),(-w,w,-w,-w)):
                d=np.array([x1-x0,y1-y0]); l=np.linalg.norm(d); n=np.array([-d[1],d[0]])/l*.022; q=[np.array([x0,y0])-n,np.array([x1,y1])-n,np.array([x1,y1])+n,np.array([x0,y0])+n]; M.add([(cx+c*p[0]-s_*p[1],cy+s_*p[0]+c*p[1],.018) for p in q],[(0,1,2,3)])
            M.out('marelle',cr)
        ox,oy=-1.25,2.3
        for i,(a,b) in enumerate(((0,0),(0,.62),(-.31,1.24),(.31,1.24),(0,1.86),(-.31,2.48),(.31,2.48))): sq(ox+a,oy+b,.30,0)
        # bâtiment
        bx0,bx1,by,hh=-9.5,11.5,11.5,3.05; M=MB(); M.box(((bx0+bx1)/2,by+3,hh/2),(bx1-bx0,6,hh)); M.out('mur',enduit)
        M=MB(); M.box(((bx0+bx1)/2,by-.012,.16),(bx1-bx0+.02,.05,.32)); M.out('soubassement',worn('soubassement','#8f8674',.95,.25,2,90,.6,.006,dirt='#5d5444',dirt_h=.3),.01)
        tm=tile_mat(); tiles('toit',bx0-.45,bx1+.45,by-.75,hh-.08,4.1,1.75,tm); M=MB(); M.box(((bx0+bx1)/2,by-.72,hh-.16),(bx1-bx0+.9,.04,.16)); M.out('planche',wood('planche','#8a6a48','#5f452d','X'),.006)
        M=MB(); M.cyl((bx0-.45,by-.82,hh-.10),(bx1+.45,by-.82,hh-.10),.062,12); M.cyl((3.1,by-.06,0),(3.1,by-.06,hh-.2),.042); M.out('gouttière',simple('zinc','#9aa0a1',.45,.7,bump=.1),smooth=True)
        vit=glass(alpha=.34); bleuf=worn('menuiserie','#3c7f9c',.5,.15,4,120,.15,.001,hex2='#4b8ba6'); inter=simple('intérieur','#b89a68',.9,emis=.5)
        for k,(wx,ww,z0,wh) in enumerate(((-7.4,1.9,.95,1.45),(-4.4,1.9,.95,1.45),(-1.2,1.7,.05,2.35),(1.35,1.9,.95,1.45),(4.9,1.9,.95,1.45),(8.2,1.9,.95,1.45))):
            M=MB(); M.box((wx,by+.02,z0+wh/2),(ww,.10,wh)); M.out('baie',inter); f=.065; M=MB()
            for dx in(-ww/2+f/2,0,ww/2-f/2): M.box((wx+dx,by-.045,z0+wh/2),(f,.07,wh))
            for dz in(f/2,wh-f/2): M.box((wx,by-.045,z0+dz),(ww,.07,f))
            M.out('cadre fenêtre',bleuf,.006); M=MB(); M.box((wx,by-.035,z0+wh/2),(ww-.04,.01,wh-.04)); M.out('vitre',vit); M=MB(); M.box((wx,by-.10,z0-.04),(ww+.2,.24,.06)); M.out('appui',blanc,.008)
            if z0>.5:
                M=MB(); M.quad((wx-ww/2+.05,by-.032,z0+wh*.62),(wx-.1,by-.032,z0+wh*.62),(wx-.1,by-.032,z0+wh-.05),(wx-ww/2+.05,by-.032,z0+wh-.05)); M.out('rideau',cloth_mat('#e0c9a0' if k%2 else '#a9c3b0','toile'))
                for j in range(3): drawing('dessin vitre',(wx-.55+.5*j+rs.normal(0,.04),by-.048,z0+.42+rs.normal(0,.05)),.34,.26,[(1,0,0),(0,0,1),(0,-1,0)],20+k*5+j)
        # la façade vit : jardinières fleuries, banc, blouson oublié, dessins à la craie dans la cour
        for wx in(1.35,4.9):
            M=MB(); M.box((wx,by-.26,.80),(1.5,.20,.19)); M.out('jardinière',wood('jardinière','#9b6f45','#6b4929','X',1.,.7),.01); g=np.stack([rs.uniform(wx-.7,wx+.7,420),rs.uniform(by-.33,by-.19,420),np.full(420,.88)],-1); grass('feuillage jardinière',g,.24,lm,int(wx*10)%97,width=.009,seg=3,dry=0,heads=0,lean=.8)
            for k_,hc in enumerate(('#d8351f','#f2efe4','#e06a9c')): flowers('fleurs',g[k_*16:(k_+1)*16],.25,lm,hc,k_+30,size=.030)
        M=MB(); [M.box((3.15,by-.62+.11*k,.45),(1.6,.09,.035)) for k in range(4)]; [M.box((3.15,by-.24+.03*k,.62+.14*k),(1.6,.03,.10)) for k in range(2)]; [M.box((3.15+a,by-.45,.22),(.06,.42,.44)) for a in(-.68,.68)]; M.out('banc',wood('banc ext','#b28a5c','#7f5d38','X',1.,.65),.008)
        v,f=sdfmesh(lambda P: smin(sbox(P,(3.70,by-.50,.53),(.20,.17,.055),.05)+.012*noise(P,22,3),rc(P,(3.55,by-.60,.53),(3.43,by-.74,.34),.05,.04)+.006*noise(P,40,2),.05),(3.25,by-.95,.25),(4.0,by-.2,.66),.012); obj('blouson',v,f,cloth_mat('#d8a02e','toile'))
        for (cx,cy,hc,sc) in((.55,2.0,'#e8c24a',.42),(-.35,1.35,'#e79ab4',.30),(1.35,1.2,'#8fc0e6',.34)):
            m=worn('craie '+hc,hc,.95,.25,9,60,.3,.002,hex2='#c9b28a'); q=lambda a,r_: (cx+r_*sc*math.cos(a),cy+r_*sc*math.sin(a)*1.0,.0165)
            def trait(pts,w=.016):
                M=MB()
                for a_,b_ in zip(pts,pts[1:]): a_=np.array(a_); b_=np.array(b_); dd=b_-a_; n_=np.array([-dd[1],dd[0],0]); n_=n_/(np.linalg.norm(n_)+1e-9)*w; M.quad(a_-n_,b_-n_,b_+n_,a_+n_)
                M.out('dessin craie',m)
            trait([q(a,.38) for a in np.linspace(0,6.3,22)])
            if sc>.4: [trait([q(a,.52),q(a,.85)]) for a in np.linspace(0,6.283,10)[:-1]]
            else: [trait([(q(a,.62)[0]+.10*sc*2*math.cos(t),q(a,.62)[1]+.10*sc*2*math.sin(t),.0165) for t in np.linspace(0,6.3,10)]) for a in np.linspace(0,6.283,7)[:-1]]
        # préau en bois à droite, panneau d'affichage
        bois=wood('bois ext','#b08a5c','#7d5b38','Z',1.,.7); M=MB()
        for x in(4.2,7.4): M.box((x,7.2,1.35),(.14,.14,2.7))
        M.box((5.8,7.2,2.72),(3.7,.12,.20)); [M.box((4.1+.62*i,8.9,2.86),(.09,4.2,.14)) for i in range(6)]; M.out('préau',bois,.008); M=MB(); M.box((5.8,8.9,2.97),(4.2,4.6,.05)); M.out('toit préau',worn('bac acier','#6f8790',.5,.15,2,60,.1,.002,metal=.3))
        # râtelier et vélos d'enfants
        M=MB(); [M.torus((2.15+.42*i,5.7,.30),(1,0,0),.28,.016,28,8) for i in range(6)]; M.cyl((1.95,5.7,.03),(4.5,5.7,.03),.018); M.out('râtelier',simple('acier','#8e9496',.45,.8),smooth=True)
        bike('vélo1',(2.45,5.55,0),1.35,'#c9382b',.86); bike('vélo2',(3.10,5.60,0),1.50,'#2f8f62',.80,.10); bike('vélo3',(3.85,5.5,0),1.28,'#e9a922',.84,.14)
        backpack('sac au pied',(1.75,5.35,0),.5,'#7b4fa8',.95); ball((-.15,3.75,.12),.115,'#eeeae0','#2f6fc4')
        # arbres et haie du fond
        tree('tilleul',(-5.2,8.6,0),6.8,ecorce,lt,1,52000,leaf=.075,hue=('#4d6b2c','#64803a','#3c5626')); tree('érable',(8.9,10.4,0),7.5,ecorce,lt,2,56000,leaf=.075,hue=('#58752f','#6f883c','#43602a')); tree('bouleau',(-12,16,0),9.5,ecorce,lt,3,26000,leaf=.08); tree('chêne',(3.2,21,0),11,ecorce,lt,5,30000,leaf=.10); tree('frêne',(14,19,0),10.5,ecorce,lt,7,26000,leaf=.10)
        # campagne : pré de hautes herbes, haies, collines
        M=MB(); M.quad((11.8,-.35,.02),(90,-.35,.02),(90,160,.02),(11.8,160,.02)); M.quad((-90,18,.02),(11.8,18,.02),(11.8,160,.02),(-90,160,.02)); M.out('pré',worn('pré','#8f8f4c',.95,.3,.25,30,.5,.01,hex2='#6f7c3a'))
        n=26000; gy=rs.uniform(.6,1,n)**2*34; grass('pré herbes',np.stack([12+rs.uniform(0,1,n)*(6+gy*1.5),gy+rs.uniform(-.3,2,n),0*gy],-1),.95,lm,8,width=.014,seg=3,dry=.45,heads=.2)
        grass('bord cour',grass_zone(rs,5200,5.6,11.8,.3,5.2),.75,lm,9,width=.006,seg=4,dry=.4,heads=.4)
        for j,(hx,hy,hw,hz,hc) in enumerate(((40,120,120,9,'#6d7f6a'),(-10,150,160,13,'#8496a0'),(80,100,70,7,'#67784f'))): bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(hx,hy,-1),segments=48); o=bpy.context.object; o.scale=(hw,20,hz); o.data.materials.append(worn('colline%d'%j,hc,1,.2,.06,2,.1)); bpy.ops.object.shade_smooth()
        v=[];
        for j in range(15): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1,location=(13+j*4.2+rs.normal(0,1),44+j*1.5+rs.normal(0,3),1.6)); o=bpy.context.object; o.scale=(rs.uniform(2.2,3.6),2.2,rs.uniform(2.2,4.4)); m=o.modifiers.new('d','DISPLACE'); t=bpy.data.textures.new('n','CLOUDS'); t.noise_scale=.5; m.texture=t; m.strength=.55; o.data.materials.append(worn('haie%d'%(j%3),('#4f6a34','#5c7440','#456030')[j%3],1,.5,1.2,9,.9,.05)); bpy.ops.object.shade_smooth()
        # gravillons et feuilles tombées
        n=2600; q=grass_zone(rs,n,-6,7,-.3,8); sz=rs.gamma(2,.0032,n)[:,None]; oc=np.array([[1,0,0],[0,1,0],[-1,0,0],[0,-1,0],[0,0,.7]]); v=(q[:,None]+oc[None]*sz[:,None]+[0,0,.014]).reshape(-1,3); i5=np.arange(n)[:,None,None]*5; tr=(i5+np.array([[0,1,4],[1,2,4],[2,3,4],[3,0,4]])).reshape(-1,3); raw('gravillons',v,tr,np.zeros((0,4),int),np.repeat(np.array([srgb('#b7a78a')[:3]])*rs.uniform(.5,1.2,(n,1)),5,0),lm,False)
        n=420; q=grass_zone(rs,n,-5,7,-.3,8); a=rs.rand(n)*6.28; L_=rs.uniform(.018,.035,n)[:,None]; d=np.stack([np.cos(a),np.sin(a),rs.uniform(-.1,.3,n)],-1); e=np.stack([-np.sin(a),np.cos(a),rs.uniform(-.1,.3,n)],-1); v=np.stack([q-d*L_,q+e*L_*.5,q+d*L_,q-e*L_*.5],1).reshape(-1,3)+[0,0,.022]; raw('feuilles au sol',v,np.zeros((0,3),int),np.arange(n*4).reshape(-1,4),np.repeat(np.array([srgb(h)[:3] for h in('#a98a3c','#8a6a2f','#7d8a3a')])[rs.randint(0,3,n)],4,0),lm,False)
        # herbe rase et pissenlits le long du mur
        grass('pelouse',grass_zone(rs,26000,-10,-2.6,1.0,11.2),.11,lm,3,width=.004,seg=3,dry=.2,heads=0); grass('pied de mur',grass_zone(rs,5200,-9.5,11.5,by-.5,by-.1),.20,lm,4,seg=4,heads=.2)
        grass('joint',np.concatenate([grass_zone(rs,2600,-9,9,-.34,-.20)]),.10,lm,5,seg=3,heads=.1)
    with plan('portail'):
        gx0,gx1=-1.95,2.55
        for x in(gx0,gx1): M=MB(); M.box((x,0,1.12),(.40,.40,2.24)); M.out('pilier',blanc,.018); M=MB(); M.box((x,0,2.275),(.50,.50,.08)); M.out('chapeau',worn('pierre','#b5aa95',.9,.25,3,90,.6,.006),.014)
        M=MB(); M.box(((gx0+gx1)/2,-.03,2.66),(gx1-gx0+.36,.05,.56)); M.out('enseigne',bleu,.012); M=MB(); [M.cyl((x,0.02,2.3),(x,0.02,2.95),.028) for x in(gx0,gx1)]; M.out('poteaux enseigne',bleu,smooth=True)
        bl=simple('lettres','#f5f2ea',.5); text("Bienvenue à l’ACM",((gx0+gx1)/2,-.0563,2.775),.205,bl,depth=.0015,font=FT); text("des Hautes Herbes",((gx0+gx1)/2,-.0563,2.545),.205,bl,depth=.0015,font=FT)
        def leaf(x,sg,yaw):
            M=MB(); c,s_=math.cos(yaw),math.sin(yaw); q=lambda u,z:(x+sg*u*c,u*s_,z); 
            for z in(.16,.62,1.30): M.cyl(q(.05,z),q(2.0,z),.022)
            [M.cyl(q(.10+.118*i,.12),q(.10+.118*i,1.42 if i%2 else 1.36),.013,10) for i in range(17)]; M.cyl(q(.05,.05),q(.05,1.48),.03); M.cyl(q(2.0,.10),q(2.0,1.42),.026); M.out('vantail',bleu,smooth=True)
        leaf(gx0+.2,1,1.28); leaf(gx1-.2,-1,1.36)
        # clôture
        for a,b in((-9,gx0-.25),(gx1+.25,9)):
            M=MB(); [M.cyl((a,0,z),(b,0,z),.017) for z in(.22,1.12)]; [M.cyl((x,0,.05),(x,0,1.25),.0115,8) for x in np.arange(a,b,.118)]; [M.cyl((x,0,0),(x,0,1.36),.026) for x in np.arange(a,b,2.1)]; M.out('clôture',bleu,smooth=True)
        # dessins et fanions accrochés par les enfants
        drawing('dessin pilier',(gx1,-.206,1.55),.24,.30,[(1,0,0),(0,0,1),(0,-1,0)],2); drawing('dessin pilier2',(gx0+.02,-.206,1.52),.27,.21,[(1,0,0),(.05,0,1),(0,-1,0)],6)
        cs=['#e2702a','#f0b92c','#2b6fd6','#3b8f4a','#d65a90']; a=np.array((gx0+.1,-.05,2.33)); b=np.array((gx1-.1,-.05,2.33)); pt=[a+(b-a)*t-np.array([0,0,.30*4*t*(1-t)*.55]) for t in np.linspace(0,1,40)]; tube('ficelle',pt,.003,simple('ficelle','#d9cdb4',.9))
        for i in range(13): p=pt[2+3*i]; q=pt[min(39,4+3*i)]; M=MB(); M.add([p,q,(p+q)/2-np.array([rs.normal(0,.015),rs.normal(-.02,.03),.19])],[(0,1,2)]); M.out('fanion',cloth_mat(cs[i%5],'toile'))
        M=MB(); M.box((gx0+.02,-.215,1.02),(.26,.04,.34)); M.out('boîte aux lettres',worn('boîte','#d9a733',.45,.15,4,120,.1,.001,hex2='#b98a2a',metal=.2),.008); M=MB(); M.box((gx0+.02,-.237,1.12),(.17,.004,.014)); M.out('fente',simple('fente','#1b1712',.8))
        M=MB(); M.box((gx1,-.205,1.10),(.24,.006,.16)); M.out('plaque horaires',simple('plaque','#f3efe4',.35,coat=.5),.003); [tube('ligne plaque',[(gx1-.09,-.210,1.15-.022*k),(gx1-.09+(.17,.12,.15,.10,.13)[k],-.210,1.15-.022*k)],.0026 if k==0 else .0015,simple('encre','#1f4f86',.5)) for k in range(5)]
        M=MB(); M.cyl((gx1+2.02,-.18,.62),(gx1+2.02,-.02,.62),.008); M.out('patère',bleu)
        # panneau des affichages obligatoires (cliquable, comme avant)
        px,py,pz=gx1+.98,-.16,1.42; M=MB(); [M.box((px+a,py+.05,.98),(.07,.07,1.96)) for a in(-.60,.60)]; M.box((px,py+.03,pz),(1.16,.05,.86)); M.box((px,py-.02,1.93),(1.34,.22,.04)); M.out('panneau',bleu,.008); affiche('obligatoires',(px,py-.004,pz),1.06,.751,[(1,0,0),(0,0,1),(0,-1,0)],os.path.dirname(os.path.abspath(__file__)))
        backpack('sac accroché',(gx1+2.02,-.16,.60),.1,'#e2702a',.82,.05)
    P={}
    if chars:
        for n in('parent','theo','sacha','nour'): P[n]=perso(n)
    # hautes herbes : touffes séparées, qui bougeront au vent
    T=[(-3.9,-2.1,.95,.5,1.12,1500),(-2.95,-2.45,.85,.45,1.05,1300),(-2.15,-1.35,.55,.42,.95,900),(3.35,-1.1,.65,.45,1.08,1150),(4.2,-1.9,.9,.5,1.18,1500),(-3.3,.75,1.0,.5,1.15,1300),(3.9,.9,1.1,.5,1.20,1400)]
    for i,(x,y,wx,wy,h,n) in enumerate(T):
        with plan('herbe%d'%i):
            r=np.stack([rs.normal(x,wx*.5,n),rs.normal(y,wy*.5,n),np.zeros(n)],-1); grass('touffe%d'%i,r,h,lm,40+i,width=.0052,dry=.34,heads=.5)
            if i in(1,4,3): flowers('coquelicots%d'%i,r[:7],h*.78,lm,'#d8351f',i); flowers('marguerites%d'%i,r[7:15],h*.7,lm,'#f2efe4',i+9,size=.018)
    for i,(x,y,w,h,n) in enumerate(((-1.62,-3.02,.34,1.32,420),(.28,-3.56,.14,1.30,150))):   # tout premier plan, flou
        with plan('avant%d'%i): grass('avant%d'%i,np.stack([rs.normal(x,w*.55,n),rs.normal(y,.16,n),np.zeros(n)],-1),h,lm,60+i,width=.006,dry=.3,heads=.5)
    c=cam((-1.35,-4.7,1.52),(.72,.2,1.62),31,3.2,2.95); return s,c,P
if __name__=='__main__':
    mode,out=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True); import time; t=time.time(); s,c,P=build(); print('construction',round(time.time()-t),'s',flush=True)
    if mode=='visages':
        for n,b in(('nour',(.59,.70,.46,.72)),('sacha',(.725,.80,.35,.47)),('theo',(.335,.40,.33,.43)),('parent',(.23,.30,.45,.56))): render(out+'/v_%s.png'%n,2880,1800,26,(b[0],b[1],b[2],b[3]))
    if mode=='poses':
        for i,t in enumerate((-1,0,1)):
            perso('nour',None,t); perso('sacha',None,[0,.6,1][i]); render(out+'/p%d.png'%i,960,600,10,(.5,.86,.0,.62))
    if mode=='apercu': render(out+'/portail.png',960,600,int(sys.argv[3]) if len(sys.argv)>3 else 24)
    if mode=='plans':
        ordre=[('fond','fond',0),('herbe5','herbe',.10),('herbe6','herbe',.10),('parent','perso',.12),('theo','perso',.15),('portail','plan',.18),('herbe0','herbe',.34),('herbe3','herbe',.30),('sacha','perso',.28),('herbe1','herbe',.42),('herbe2','herbe',.36),('herbe4','herbe',.38),('nour','perso',.46),('avant0','avant',1.),('avant1','avant',1.)]
        export('portail',out,c,ordre,perso,dict(nour=dict(etats=dict(calme=dict(smile=.30),a1=dict(smile=.5,open=.45),a2=dict(smile=.45,open=1.0),clin=dict(eye=0)),geste=[-1,-.8,-.55,-.3,-.12,0,.12,.3,.55,.8,1]),sacha=dict(etats=dict(clin=dict(eye=0),a1=dict(smile=.9,open=.55)),geste=[0,.12,.27,.43,.6,.72,.86,1]),theo=dict(etats=dict(clin=dict(eye=0))),parent=dict(etats=dict(clin=dict(eye=0)))),seul=sys.argv[3].split(',') if len(sys.argv)>3 else None,spp=dict(fond=34,plan=28,perso=24,herbe=20,avant=14))
