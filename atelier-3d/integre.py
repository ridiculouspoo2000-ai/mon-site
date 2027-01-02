"""Assemble les images rendues et branche les décors dans le jeu. Repart toujours des fichiers d'origine (branche main)."""
import sys, os, json, glob, hashlib, subprocess, re
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
ICI=os.path.dirname(os.path.abspath(__file__)); J=os.path.join(ICI,'..','public','fourmiaction-vss'); OUT=os.path.join(J,'decors'); PL=sys.argv[1]; SC=sys.argv[2].split(',')
base=lambda f: subprocess.run(['git','-C',ICI,'show','origin/main:public/fourmiaction-vss/'+f],capture_output=True,check=True).stdout.decode()
h8=lambda b: hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()[:8]
os.makedirs(OUT,exist_ok=True); [os.remove(f) for f in glob.glob(OUT+'/*')]; [os.remove(f) for f in glob.glob(J+'/jeu-3-*.js')+glob.glob(J+'/jeu-4-*.js')]
Q=dict(fond=74,dehors=66,plan=72,herbe=52,avant=40,corps=74,tete=82)
def webp(im,nom,q,ech=1.,aq=False):
    if ech!=1: im=im.resize((max(1,round(im.width*ech)),max(1,round(im.height*ech))),Image.LANCZOS)
    if im.mode=='RGBA': im.putalpha(im.getchannel('A').point(lambda v:0 if v<7 else v))   # bords nets, sans trace de compression
    p=OUT+'/tmp.webp'; im.save(p,'WEBP',quality=q,method=6,alpha_quality=100 if aq else 70); b=open(p,'rb').read(); f='%s-%s.webp'%(nom,h8(b)); os.replace(p,OUT+'/'+f); return f
D={}
for cle in SC:
    m=json.load(open('%s/%s/plans.json'%(PL,cle))); B='%s/%s/brut/'%(PL,cle); L=[]
    for p in m['plans']:
        e=dict(n=p['n'],t=p['t'] if p['t']!='dehors' else 'fond',p=p['p'],b=p['b']); t=p['t']
        if t!='perso':
            im=Image.open(B+p['n']+'.png'); im=im.convert('RGBA' if im.mode=='RGBA' else 'RGB')
            if im.mode=='RGBA' and t!='fond':   # on retire les bords vides
                bb=im.getchannel('A').point(lambda v:255 if v>6 else 0).getbbox()
                if not bb: continue
                b=p['b']; W_,H_=im.size; e['b']=[round(b[0]+b[2]*bb[0]/W_,5),round(b[1]+b[3]*bb[1]/H_,5),round(b[2]*(bb[2]-bb[0])/W_,5),round(b[3]*(bb[3]-bb[1])/H_,5)]; im=im.crop(bb)
            e['src']=webp(im,cle+'-'+p['n'],Q[t],dict(herbe=.8,avant=.55).get(t,1.))
        else:
            fr=[Image.open('%s%s_g%d.png'%(B,p['n'],i)).convert('RGBA') for i in range(p['g'])]; w,h=fr[0].size; bb=[9**9,9**9,0,0]
            for f in fr:
                q=f.getchannel('A').point(lambda v:255 if v>6 else 0).getbbox(); bb=[min(bb[0],q[0]),min(bb[1],q[1]),max(bb[2],q[2]),max(bb[3],q[3])]
            b=p['b']; e['b']=[round(b[0]+b[2]*bb[0]/w,5),round(b[1]+b[3]*bb[1]/h,5),round(b[2]*(bb[2]-bb[0])/w,5),round(b[3]*(bb[3]-bb[1])/h,5)]; cw,ch=bb[2]-bb[0],bb[3]-bb[1]; S=Image.new('RGBA',(cw*len(fr),ch))
            for i,f in enumerate(fr): S.paste(f.crop(bb),(i*cw,0))
            e.update(src=webp(S,cle+'-'+p['n'],Q['corps'],aq=True),g=p['g'],g0=p['g0'],suit=p['suit'],piv=p['piv'],tb=p['tb'],W=m['w'],H=m['h']); tt={}
            for k,f in p['f'].items(): tt[k]=webp(Image.open(B+f+'.png').convert('RGBA'),cle+'-'+f.replace('_','-'),Q['tete'],aq=True)
            e['tetes']=tt
            e.update(json.load(open(ICI+'/jeu/vie.json')).get(cle,{}).get(p['n'],{}))
        L.append(e)
    D[cle]=dict(w=m['w'],h=m['h'],plans=L,zones=m.get('zones',[]))
ec=json.load(open(ICI+'/jeu/ecrans.json')); ec={k:v for k,v in ec.items() if v['d'] in D}
js4="/* Les Hautes Herbes : décors en 3D, données et affichage (fabriqué par atelier-3d/integre.py) */\nwindow.DECORS=%s;\nwindow.DECORS_ECRANS=%s;\n"%(json.dumps(D,separators=(',',':')),json.dumps(ec,ensure_ascii=False,separators=(',',':')))+open(ICI+'/jeu/cine.js').read()
css=open(ICI+'/jeu/cine.css').read(); fc='cine-%s.css'%h8(css); open(OUT+'/'+fc,'w').write(css); f4='jeu-4-%s.js'%h8(js4); open(J+'/'+f4,'w').write(js4)
js3=base('jeu-3-65f78b9f.js')
def r(a,b):
    global js3
    assert js3.count(a)==1,(js3.count(a),a[:80]); js3=js3.replace(a,b)
r("  // 20 gestes de conversation (gest2.css","""  // Décors en 3D à hauteur d'adulte (voir jeu-4) : ils remplacent le plan vu de haut pour les écrans qui en ont un.
  if (window.Cine) { Cine.place = placeName; Cine.hook(World, (sc) => { const i = SCREENS.findIndex((x) => x.id === sc.id); if (i < 0) return null; for (let j = i + 1; j < Math.min(i + 4, SCREENS.length); j++) { const x = SCREENS[j]; if ((x.nuitee && !st.nuitee) || x.inRoam) continue; return x.id; } return null; }); }
  // 20 gestes de conversation (gest2.css""")
r("""if (L.live === "portail" && typeof families === "function")""","""if (L.live === "portail" && typeof families === "function" && !(window.Cine && Cine.on))""")
r("""Life.clear(sc.id === "intro" && SCREENS""","""Life.clear(sc.id === "intro" && !(window.Cine && Cine.has("intro")) && SCREENS""")
f3='jeu-3-%s.js'%h8(js3); open(J+'/'+f3,'w').write(js3)
for pg in('jeu-les-hautes-herbes.html','jeu-test.html'):
    s=base(pg); assert s.count('<script src="jeu-3-65f78b9f.js">')==1; s=s.replace('<script src="jeu-3-65f78b9f.js">','<script src="%s"></script><script src="%s">'%(f4,f3)); s=s.replace('</head>','<link rel="stylesheet" href="decors/%s"></head>'%fc,1); open(J+'/'+pg,'w').write(s)
for c in SC:
    fs=glob.glob(OUT+'/'+c+'-*'); print(c,len(fs),'images',round(sum(map(os.path.getsize,fs))/1024),'Ko'); 
    for f in sorted(fs,key=os.path.getsize)[::-1][:6]: print('   ',os.path.basename(f),round(os.path.getsize(f)/1024))
