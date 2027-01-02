"""Découpage d'une scène en plans : chaque plan est rendu seul, éclairé et ombré par tous les autres."""
import bpy, json, os, numpy as np
from rendu import render
from contextlib import contextmanager
LAY={}
@contextmanager
def plan(n):
    a=set(bpy.data.objects); yield; deja={o for m,L in LAY.items() if m!=n for o in L}; LAY.setdefault(n,[]).extend([o for o in bpy.data.objects if o not in a and o not in deja])
def vis(show,hold=()):
    """show : plans visibles ; hold : plans qui cachent (découpe) ; les autres restent présents pour la lumière."""
    for n,L in LAY.items():
        for o in L:
            try: o.visible_camera=n in show or n in hold; o.is_holdout=n in hold and n not in show
            except ReferenceError: pass
def bounds(objs,cam,W,H,pad=10):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    bpy.context.view_layer.update(); s=bpy.context.scene; s.render.resolution_x=W; s.render.resolution_y=H; X=[];Y=[]; dg=bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.type not in('MESH','CURVE','CURVES','FONT'): continue
        for c in o.bound_box:
            from mathutils import Vector
            p=w2c(s,cam,o.matrix_world@Vector(c))
            if p.z>0: X.append(p.x);Y.append(p.y)
    if not X: return None
    x0,x1,y0,y1=max(0,min(X)-pad/W),min(1,max(X)+pad/W),max(0,min(Y)-pad/H),min(1,max(Y)+pad/H)
    if x1<=x0 or y1<=y0: return None
    return (np.floor(x0*W)/W,np.ceil(x1*W)/W,np.floor(y0*H)/H,np.ceil(y1*H)/H)
MONT={}
def enleve(objs):
    for o in objs:
        try: d=o.data; bpy.data.objects.remove(o,do_unlink=True)
        except ReferenceError: continue
        try:
            if d and d.users==0: (bpy.data.meshes if isinstance(d,bpy.types.Mesh) else bpy.data.curves if isinstance(d,bpy.types.Curve) else bpy.data.hair_curves).remove(d)
        except Exception: pass
def monte(n,f):
    """(re)fabrique un personnage et range son corps et sa tête dans deux plans"""
    if n in MONT: enleve(MONT[n])
    a=set(bpy.data.objects); p=f(); new=[o for o in bpy.data.objects if o not in a]; MONT[n]=new; hd=set(x for x in p['head'] if x); LAY[n+':tete']=[o for o in new if o in hd]; LAY[n+':corps']=[o for o in new if o not in hd]; return p
W,H=1600,1000
def export(cle,out,cam,ordre,perso,fiches,spp=dict(dehors=40,fond=56,plan=40,perso=40,herbe=26,avant=20),seul=None,montre={},cadre={}):
    from PIL import Image
    brut=out+'/brut'; os.makedirs(brut,exist_ok=True); mj=out+'/plans.json'; meta=json.load(open(mj)) if os.path.exists(mj) and seul else dict(cle=cle,w=W,h=H,plans=[]); tous=[n for n,_,_ in ordre]
    def tire(nom,show,hold,bd,sp,alpha=True):
        f='%s/%s.png'%(brut,nom)
        if os.environ.get('REPRISE') and os.path.exists(f): return f
        vis(show,hold); render(f,W,H,sp,bd,alpha); return f
    def boite(bd): return [round(bd[0],5),round(1-bd[3],5),round(bd[1]-bd[0],5),round(bd[3]-bd[2],5)]   # x,y,l,h depuis le haut
    zones=[]
    for n,typ,prof in ordre:
        for o in [o for m in montre.get(n,[n]) for o in LAY.get(m,[])]:
            try: nom=o.name
            except ReferenceError: continue
            if nom.startswith('affiche:'): b_=bounds([o],cam,W,H,0); b_ and zones.append(dict(k=nom.split(':')[1].split('.')[0],b=boite(b_),p=prof))
    meta['zones']=zones
    res=[]
    for n,typ,prof in ordre:
        if seul and n not in seul:
            res+= [p for p in meta['plans'] if p['n']==n]; continue
        sp=spp[typ]
        if typ=='fond': tire(n,montre.get(n,[n]),[],None,sp,n not in montre.get('alpha',[]) and False or n in montre.get('alpha',[])); res.append(dict(n=n,t=typ,p=prof,b=[0,0,1,1],f={'':n})); continue
        if typ!='perso':
            bd=cadre.get(n) or bounds(LAY[n],cam,W,H,6); 
            if not bd: print('hors cadre',n); continue
            tire(n,montre.get(n,[n]),[],bd,sp,typ!='dehors'); res.append(dict(n=n,t=typ,p=prof,b=boite(bd),f={'':n})); continue
        double=n.rstrip('2') if n.endswith('2') else None
        if double and double in MONT: enleve(MONT.pop(double)); LAY[double+':corps']=[]; LAY[double+':tete']=[]
        F=fiches[n]; g=F.get('geste',[]); ext=(sorted({min(g),0,max(g)}) if g else (0,)); corps,tete=n+':corps',n+':tete'; e=dict(n=n,t=typ,p=prof,f={})
        bds=[]   # cadre commun à toutes les images du geste
        for t in ext: perso(n,None,t); bds.append(bounds(LAY[corps],cam,W,H,8))
        bd=(min(b[0] for b in bds),max(b[1] for b in bds),min(b[2] for b in bds),max(b[3] for b in bds)); e['b']=boite(bd); th=[]
        for t in ext: perso(n,None,t); th.append(bounds(LAY[tete],cam,W,H,8))
        hb=(min(b[0] for b in th),max(b[1] for b in th),min(b[2] for b in th),max(b[3] for b in th)); e['tb']=boite(hb)
        q=perso(n); from bpy_extras.object_utils import world_to_camera_view as w2c; bpy.context.view_layer.update(); pv=w2c(bpy.context.scene,cam,q['piv'].matrix_world.translation); e['piv']=[round(pv.x,5),round(1-pv.y,5)]
        for i,t in enumerate(g or [0]):
            q=perso(n,None,t); bpy.context.view_layer.update(); pv=w2c(bpy.context.scene,cam,q['piv'].matrix_world.translation); e.setdefault('suit',[]).append([round((pv.x-e['piv'][0])*W,2),round((1-pv.y-e['piv'][1])*H,2)]); tire('%s_g%d'%(n,i),[corps],F.get('cache',[]),bd,sp)
        e['g']=len(g or [0]); e['g0']=(g or [0]).index(0); perso(n); tire(n+'_tete',[tete],[corps]+F.get('cache',[]),hb,sp+16); e['f']['']=n+'_tete'
        for k,X in F.get('etats',{}).items(): perso(n,X); tire('%s_tete_%s'%(n,k),[tete],[corps]+F.get('cache',[]),hb,sp+16); e['f'][k]='%s_tete_%s'%(n,k)
        perso(n); res.append(e)
        if double: enleve(MONT.pop(n)); LAY[n+':corps']=[]; LAY[n+':tete']=[]; perso(double)
    meta['plans']=res; json.dump(meta,open(mj,'w'),ensure_ascii=False,indent=1); print('PLANS',cle,len(res),flush=True)
