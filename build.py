#!/usr/bin/env python3
"""Génère le site Saileau en HTML pur (aucun JavaScript) dans ../public.
Données : data/site.json, data/produits.json. Textes longs : pages/*.html, conseils/*.html.
Images : pieces/*.webp (pièces détourées, photos.py) et vues/*.webp (photos recadrées, cadrages.py)."""
import datetime, hashlib, html, json, os, re, shutil, sys
from urllib.parse import quote
from PIL import Image, ImageDraw, ImageFont
ICI=os.path.dirname(os.path.abspath(__file__)); PUB=os.path.normpath(ICI+'/../public'); CACHE=os.path.normpath(ICI+'/../cache')
S=json.load(open(ICI+'/data/site.json',encoding='utf-8')); P=json.load(open(ICI+'/data/produits.json',encoding='utf-8'))
PAR={p['slug']:p for p in P}; B=S['base']; URL=S['url']; JOUR=datetime.date.today().isoformat()
MOIS='janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()
def date_fr(d): a,m,j=d.split('-'); return f"{int(j)}{'er' if int(j)==1 else ''} {MOIS[int(m)-1]} {a}"
os.makedirs(CACHE,exist_ok=True)
E=html.escape

# ---------------------------------------------------------------- typographie française
NB,FI='\u00a0','\u202f'
def _typo(t):
    t=re.sub(r"(?<=[A-Za-zÀ-ÿ0-9œŒ])'(?=[A-Za-zÀ-ÿœŒ0-9])",'’',t)
    t=re.sub(r' ([?!;])',FI+r'\1',t); t=t.replace(' :',NB+':').replace('« ','«'+NB).replace(' »',NB+'»')
    t=re.sub(r'(?<=\d) (?=(?:€|mm|cm|g|kg|%|°C|ans|an|jours|mois|bateaux|heures|pièces|×)(?![A-Za-zÀ-ÿ]))',NB,t)
    t=re.sub(r'× (?=\d)','×'+NB,t); t=re.sub(r'(?<=\d) (?=\d{2,3}\b)',NB,t)
    return re.sub(r'\b(M|Mme|n°|article|articles|Réf\.) (?=[A-Z0-9])',lambda m:m.group(1)+NB,t)
def typo(h):
    out=[]; script=False
    for seg in re.split(r'(<[^>]+>)',h):
        if seg.startswith('<'): script = seg.startswith('<script') or (script and not seg.startswith('</script')); out.append(seg)
        else: out.append(seg if script else _typo(seg))
    return ''.join(out)

# ---------------------------------------------------------------- liens
def u(p=''): return B+p
def absu(p=''): return URL+'/'+p
def wa(t): return 'https://wa.me/'+S['tel_intl'].lstrip('+')+'?text='+quote(t)
def mail(sujet,corps=''): return 'mailto:'+S['email']+'?subject='+quote(sujet)+('&body='+quote(corps.replace('\n','\r\n')) if corps else '')
def eur(v): return (f'{v:.0f}' if float(v).is_integer() else f'{v:.2f}'.replace('.',','))+' €'

# ---------------------------------------------------------------- images
def _source(cle):
    for d in ('pieces','vues'):
        for x in ('webp','png','jpg'):
            f=f'{ICI}/{d}/{cle}.{x}'
            if os.path.exists(f): return f
    raise SystemExit('image absente : '+cle)
def variantes(cle,largeurs):
    src=_source(cle); im=None; w0,h0=Image.open(src).size; sig=hashlib.md5(open(src,'rb').read()).hexdigest()[:8]; out=[]
    for w in sorted({min(x,w0) for x in largeurs}):
        nom=f'{cle}-{w}.webp'; c=f'{CACHE}/{sig}-{nom}'
        if not os.path.exists(c):
            im=im or Image.open(src); r=im.resize((w,round(h0*w/w0)),Image.LANCZOS) if w<w0 else im
            r.save(c,'WEBP',quality=80 if im.mode=='RGBA' else 78,alpha_quality=82,method=6)
        d=f'{PUB}/img/{nom}'; os.makedirs(os.path.dirname(d),exist_ok=True); shutil.copyfile(c,d); out.append((u('img/'+nom),w))
    return out,w0,h0
def img(cle,alt,largeurs=(400,800),sizes='100vw',tot=False,style=''):
    v,w,h=variantes(cle,largeurs)
    return (f'<img src="{v[-1][0]}" srcset="{", ".join(f"{a} {b}w" for a,b in v)}" sizes="{sizes}" width="{w}" height="{h}" alt="{E(_typo(alt))}"'
            +(' fetchpriority="high"' if tot else ' loading="lazy" decoding="async"')+(f' style="{style}"' if style else '')+'>')

# ---------------------------------------------------------------- gabarit
MENU=[('produits/','Produits'),('piece-nautique-sur-mesure/','Sur mesure'),('professionnels/','Professionnels'),('conseils/','Conseils'),('a-propos/','À propos'),('contact/','Contact')]
def menu(actif): return '<ul>'+''.join(f'<li><a href="{u(a)}"'+(' aria-current="page"' if a==actif else '')+f'>{t}</a></li>' for a,t in MENU)+'</ul>'
def tete(actif,eau=False):
    logo='logo-eau.svg' if eau else 'logo.svg'
    return (f'<header class="tete"><a class="logo" href="{u()}"><img src="{u("img/"+logo)}" width="{LOGO[0]}" height="{LOGO[1]}" alt="Saileau, accueil"></a>'
            f'<nav class="nav" aria-label="Menu">{menu(actif)}</nav><details class="menu"><summary>Menu</summary><nav aria-label="Menu mobile">{menu(actif)}</nav></details></header>')
def reseaux():
    L=[('instagram','Instagram'),('youtube','YouTube'),('facebook','Facebook'),('linkedin','LinkedIn'),('tiktok','TikTok')]
    return [(S[k],n) for k,n in L if S.get(k)]
def pied():
    soc=''.join(f'<li><a href="{a}" rel="noopener" target="_blank">{n}</a></li>' for a,n in reseaux())
    li=lambda L:'<ul>'+''.join(f'<li><a href="{u(a)}">{t}</a></li>' for a,t in L)+'</ul>'
    return f'''<footer class="pied"><div class="l"><div class="rang">
<div><a class="logo" href="{u()}"><img src="{u('img/logo-blanc.svg')}" width="{LOGO[0]}" height="{LOGO[1]}" alt="Saileau, accueil" loading="lazy"></a><p>Pièces nautiques conçues et produites à Toulon.</p></div>
<div><h2>Produits</h2>{li([('pieces-catamaran-deriveur/','Catamaran et dériveur'),('pieces-wing-foil/','Wing foil'),('produits/','Tous les produits'),('piece-nautique-sur-mesure/','Pièce sur mesure')])}</div>
<div><h2>Informations</h2>{li([('mentions-legales/','Mentions légales'),('cgv/','Conditions de vente'),('garantie-legale/','Garantie légale'),('retractation/','Rétractation'),('confidentialite/','Données personnelles')])}</div>
<div><h2>Contact</h2><ul><li><a href="tel:{S['tel_intl']}">{S['tel']}</a></li><li><a href="mailto:{S['email']}">{S['email']}</a></li><li><a href="{wa('Bonjour, ')}" rel="noopener" target="_blank">WhatsApp</a></li>{soc}</ul></div>
</div><p class="bas">{S['nom']} EI, SIRET {S['siret']}. TVA non applicable, article 293 B du CGI.</p></div></footer>'''
PAGES=[]; DATES=ICI+'/data/dates.json'; VU=json.load(open(DATES)) if os.path.exists(DATES) else {}
def derniere(chemin,contenu):
    """Date de dernière modification réelle de la page, pour le plan du site : elle ne bouge que si le contenu change."""
    k=chemin or '/'; h=hashlib.md5(re.sub(r'-\d+\.webp','',contenu).encode()).hexdigest()[:10]
    if VU.get(k,['',''])[0]!=h: VU[k]=[h,JOUR]
    return VU[k][1]
CSP="default-src 'none'; img-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'"
def page(chemin,titre,desc,corps,actif='',og=None,ld=(),eau=False,plan=True,prio=None,images=(),maj=None,typ='website'):
    canon=absu(chemin); og=og or 'og-saileau.jpg'; t=titre if titre.startswith('Saileau') else titre+' | Saileau'
    lds=''.join('<script type="application/ld+json">'+json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>' for x in ld)
    gv=f'<meta name="google-site-verification" content="{S["google_verification"]}">' if chemin=='' and S.get('google_verification') else ''
    d=E(_typo(desc)); T_=E(_typo(t))
    h=f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{T_}</title>
<meta name="description" content="{d}">
{'<link rel="canonical" href="'+canon+'">' if plan else '<meta name="robots" content="noindex">'}
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#3DBDCC">
<meta property="og:type" content="{typ}"><meta property="og:site_name" content="Saileau"><meta property="og:locale" content="fr_FR">
<meta property="og:title" content="{T_}"><meta property="og:description" content="{d}"><meta property="og:url" content="{canon}">
<meta property="og:image" content="{absu('img/'+og)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">{gv}
<link rel="icon" href="{u('favicon.ico')}" sizes="48x48"><link rel="icon" href="{u('img/icone.svg')}" type="image/svg+xml"><link rel="apple-touch-icon" href="{u('img/icone-180.png')}">
<link rel="preload" href="{u('polices/archivo-titre.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{u('style.css')}?v={VCSS}">
{lds}
</head>
<body{' class="sur-eau-page"' if eau else ''}>
<a class="sauter" href="#contenu">Aller au contenu</a>
{'' if eau else tete(actif)}
<main id="contenu">
{corps}
</main>
{pied()}
</body>
</html>
'''
    f=f'{PUB}/{chemin}index.html' if not chemin.endswith('.html') else f'{PUB}/{chemin}'
    os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'w',encoding='utf-8').write(typo(h))
    if plan: PAGES.append((canon,prio,maj or derniere(chemin,titre+desc+corps),[absu('img/'+i) for i in images]))
def renvoi(ancien,nouveau):
    f=f'{PUB}/{ancien}index.html'; os.makedirs(os.path.dirname(f),exist_ok=True); c=absu(nouveau)
    open(f,'w',encoding='utf-8').write(f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Page déplacée | Saileau</title><link rel="canonical" href="{c}"><meta http-equiv="refresh" content="0; url={u(nouveau)}"><meta name="viewport" content="width=device-width, initial-scale=1"></head><body><p>Cette page a changé d’adresse : <a href="{u(nouveau)}">{c}</a></p></body></html>\n')
def fil(*L):
    """Fil d'Ariane visible et sa version structurée."""
    v='<nav class="fil" aria-label="Fil d’Ariane"><ol><li><a href="'+u()+'">Accueil</a></li>'+''.join(f'<li><a href="{u(a)}">{t}</a></li>' if a is not None else f'<li aria-current="page">{t}</li>' for a,t in L)+'</ol></nav>'
    it=[{'@type':'ListItem','position':1,'name':'Accueil','item':absu()}]+[{'@type':'ListItem','position':i+2,'name':t,**({'item':absu(a)} if a is not None else {})} for i,(a,t) in enumerate(L)]
    return v,{'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':it}
ORG={'@type':'LocalBusiness','@id':absu('#saileau'),'name':'Saileau','url':absu(),'logo':absu('img/icone-512.png'),'image':absu('img/og-saileau.jpg'),'description':'Conception et production de pièces nautiques sur mesure et en petite série, à Toulon.','telephone':S['tel_intl'],'email':S['email'],'address':{'@type':'PostalAddress','postalCode':S['cp'],'addressLocality':S['ville'],'addressCountry':'FR'},'areaServed':{'@type':'Country','name':'France'},'founder':{'@type':'Person','name':S['nom']},'sameAs':[a for a,_ in reseaux()]}

# ---------------------------------------------------------------- logo, icônes, images de partage
def _police(f,w,t):
    p=ImageFont.truetype(f'{ICI}/fonts/{f}',t); p.set_variation_by_axes([w]); return p
def logos():
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    c=f'{CACHE}/logo.json'
    if not os.path.exists(c):
        fr=instancer.instantiateVariableFont(TTFont(ICI+'/fonts/CormorantGaramond_wght.ttf'),{'wght':400}); fi=instancer.instantiateVariableFont(TTFont(ICI+'/fonts/CormorantGaramond-Italic_wght.ttf'),{'wght':400})
        x=0; T=['','']
        for i,(f,ch,k) in enumerate(((fr,'S',0),(fr,'a',0),(fr,'i',0),(fr,'l',0),(fi,'e',-5.5),(fi,'a',0),(fi,'u',0))):
            gs=f.getGlyphSet(); n=f.getBestCmap()[ord(ch)]; k0=1000/f['head'].unitsPerEm; p=SVGPathPen(gs,lambda v:f'{v:.1f}'.rstrip('0').rstrip('.')); gs[n].draw(TransformPen(p,(k0,0,0,-k0,x,0))); T[i>3]+=p.getCommands(); x+=gs[n].width*k0+k
        s=[]
        def cap(f,ch):
            gs=f.getGlyphSet(); n=f.getBestCmap()[ord(ch)]; k0=1000/f['head'].unitsPerEm; p=SVGPathPen(gs,lambda v:f'{v:.1f}'); gs[n].draw(TransformPen(p,(k0,0,0,-k0,0,0))); return p.getCommands(),gs[n].width*k0
        S1=instancer.instantiateVariableFont(TTFont(ICI+'/fonts/CormorantGaramond_wght.ttf'),{'wght':600}); sp,sw=cap(S1,'S')
        json.dump({'sail':T[0],'eau':T[1],'w':x,'S':sp,'Sw':sw},open(c,'w'))
    L=json.load(open(c)); os.makedirs(PUB+'/img',exist_ok=True); vb=f'20 -770 {L["w"]-30:.0f} 800'
    for n,a,b in (('logo','#07111F','#1BA3B4'),('logo-eau','#07111F','#fff'),('logo-blanc','#fff','#3DBDCC')):
        open(f'{PUB}/img/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><path fill="{a}" d="{L["sail"]}"/><path fill="{b}" d="{L["eau"]}"/></svg>')
    k=.62; tx=(1000-L['Sw']*k*1.5)/2
    open(f'{PUB}/img/icone.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><rect width="1000" height="1000" rx="190" fill="#3DBDCC"/><path transform="translate({tx+8:.0f} 800) scale({k*1.5})" fill="#07111F" d="{L["S"]}"/></svg>')
    def icone(t,rond=True):
        q=4; im=Image.new('RGBA',(t*q,t*q),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([0,0,t*q-1,t*q-1],radius=t*q*.19 if rond else 0,fill='#3DBDCC'); f=_police('CormorantGaramond_wght.ttf',600,int(t*q*.93)); b=d.textbbox((0,0),'S',font=f); d.text(((t*q-b[2]-b[0])/2,(t*q-b[3]-b[1])/2),'S',font=f,fill='#07111F'); return im.resize((t,t),Image.LANCZOS)
    icone(180,False).save(PUB+'/img/icone-180.png'); icone(512).save(PUB+'/img/icone-512.png'); icone(48).save(PUB+'/favicon.ico',sizes=[(48,48),(32,32),(16,16)])
    return round((L['w']-30)*40/800),40
def partage(nom,cle,titre=None):
    """Image d'aperçu 1200 x 630 pour WhatsApp, Instagram, Facebook : la pièce sur l'eau."""
    im=Image.new('RGB',(1200,630),'#3DBDCC'); p=Image.open(_source(cle)).convert('RGBA'); d=ImageDraw.Draw(im)
    k=min(760/p.width,(385 if titre else 470)/p.height); p=p.resize((round(p.width*k),round(p.height*k)),Image.LANCZOS); im.paste(p,((1200-p.width)//2,(312 if titre else 330)-p.height//2),p)
    a,b=_police('CormorantGaramond_wght.ttf',400,64),_police('CormorantGaramond-Italic_wght.ttf',400,64); d.text((56,34),'Sail',font=a,fill='#07111F'); d.text((56+d.textlength('Sail',font=a)-1,34),'eau',font=b,fill='#fff')
    if titre:
        f=ImageFont.truetype(ICI+'/fonts/Archivo_wdth_wght.ttf',46); f.set_variation_by_axes([680,118]); d.text((600,566),_typo(titre),font=f,fill='#07111F',anchor='mm')
    im.save(f'{PUB}/img/{nom}',quality=86,optimize=True)

# ---------------------------------------------------------------- morceaux communs
TAILLE={'cache-ecrou-ridoire-staymaster':(.62,.42),'protection-crochet-trapeze':(.62,.36),'cle-serrage-vis-gopro':(.74,.52),'sifflet-plat':(.78,.56),'poulie-16mm-bout-5mm':(.66,.46),'anneau-friction-20mm':(.66,.5),'anneau-friction-gorge-10x7mm':(.74,.56),'cale-rake-wing-foil-boitier-us':(.84,.74),'rondelle-transition-tete-fraisee-wing-foil':(.7,.44),'cache-poulie-winch-harken-57c':(.82,.6)}
def tuile(p,large=False,niv='b'):
    t,tl=TAILLE.get(p['slug'],(.7,.5)); s='(max-width:900px) 60vw, '+('34vw' if large else '20vw')
    return f'<a class="prod{" large" if large else ""}" href="{u("produits/"+p["slug"]+"/")}"><span class="vue">{img(p["slug"],p["alt"],(360,640,1000),s,style=f"--t:{t};--tl:{tl}")}</span><b>{p["tuile"]}</b><span class="prix">{eur(p["prix"])} {p["unite"]}</span></a>'
def rayon(L,larges): return '<div class="rayon">'+''.join(tuile(p,i in larges) for i,p in enumerate(L))+'</div>'
def groupe(g): return [p for p in P if p['groupe']==g]
MSG_SM='Bonjour, je cherche à faire fabriquer une pièce.\n\nBateau ou support : \nÀ quoi elle sert : \nCotes principales (en mm) : \nQuantité : \n\nJe joins des photos.'
MSG_PRO='Bonjour,\n\nEntreprise : \nPièce ou besoin : \nQuantité : \nDélai souhaité : \n\nJe joins un plan, un fichier 3D ou des photos.'
def commande(p):
    return f"Bonjour, je souhaite commander :\n\n{p['nom']} (réf. {p['ref']}), {eur(p['prix'])} {p['unite']}\n"+(p['choix']+' : \n' if p.get('choix') else '')+f"Quantité : 1\n\nNom : \nAdresse de livraison : \n\nJ'ai lu les conditions de vente : {absu('cgv/')}\nFiche du produit : {absu('produits/'+p['slug']+'/')}"
def boutons_sm(cls='bt'): return f'<div class="bts"><a class="bt eau" href="{wa(MSG_SM)}" rel="noopener" target="_blank">Envoyer une photo par WhatsApp</a><a class="bt clair" href="{mail("Pièce sur mesure",MSG_SM)}">Écrire un mail</a></div>'

# ---------------------------------------------------------------- pages
def lire(f): return open(f'{ICI}/pages/{f}.html',encoding='utf-8').read()
def remplir(t,**k):
    for a,b in k.items(): t=t.replace('{{'+a+'}}',b)
    t=re.sub(r'\{\{u:([^}]*)\}\}',lambda m:u(m.group(1)),t); r=re.findall(r'\{\{[^}]+\}\}',t)
    if r: raise SystemExit('champ non rempli : '+str(r))
    return t

def accueil():
    SC=[('cale-rake-wing-foil-boitier-us',46.5,55,41,3,45,68),('protection-crochet-trapeze',58.5,12.5,13.4,2,0,31),('cle-serrage-vis-gopro',76.5,9.5,18.5,55,4,43),('rondelle-transition-tete-fraisee-wing-foil',80.5,35,15,71,33,28),('cache-poulie-winch-harken-57c',24.5,73.5,18.5,8,82,40),('cache-ecrou-ridoire-staymaster',88.5,75,10.6,71,75,25),('sifflet-plat',4.6,75.5,16.5,34,25,34)]
    sc=''.join(f'<a href="{u("produits/"+k+"/")}" style="--x:{x}%;--y:{y}%;--w:{w}%;--mx:{mx}%;--my:{my}%;--mw:{mw}%">{img(k,PAR[k]["alt"],(360,640,1000),f"(max-width:900px) {mw}vw, {w}vw",tot=True)}<span>{PAR[k]["tuile"]}</span></a>' for k,x,y,w,mx,my,mw in SC)
    cata,wing=groupe('catamaran'),groupe('wing-foil')
    corps=f'''<div class="sur-eau hero">{tete('',True)}
<div class="l mots"><h1>Introuvable ?<br>On la fabrique.</h1><p class="chapo">Des pièces pour le catamaran, le dériveur et le wing foil, conçues et produites à Toulon.</p>
<div class="bts"><a class="bt" href="{u('produits/')}">Voir les produits</a><a class="bt clair" href="{u('piece-nautique-sur-mesure/')}">Faire fabriquer une pièce</a></div></div>
<div class="scene">{sc}</div></div>
<section class="bloc l"><div class="entete"><h2>Pour le catamaran et le dériveur</h2><a class="lien" href="{u('pieces-catamaran-deriveur/')}">Toutes les pièces catamaran</a></div>{rayon(cata,{0})}
<div class="entete"><h2>Pour le wing foil</h2><a class="lien" href="{u('pieces-wing-foil/')}">Toutes les pièces wing foil</a></div>{rayon(wing,{0,1})}
<p class="chapo" style="margin-top:clamp(28px,3vw,44px)">Et aussi : <a class="lien" href="{u('produits/cle-serrage-vis-gopro/')}">clé pour vis GoPro</a>, <a class="lien" href="{u('produits/sifflet-plat/')}">sifflet plat</a>, <a class="lien" href="{u('produits/#accastillage')}">poulies et anneaux de friction</a>.</p></section>
<section class="duo"><div class="photo">{img('cache-winch-detail','Pièce noire ajourée avec le nom Saileau en relief, posée sur une table en bois',(480,787),'(max-width:900px) 100vw, 50vw')}</div>
<div class="cote"><h2>Une pièce cassée, ou que plus personne ne vend ?</h2><ol class="etapes"><li><div><b>Vous envoyez une photo et quelques cotes</b><span>Un croquis à la main suffit. Pas besoin de fichier 3D.</span></div></li><li><div><b>Je vous dis si c'est faisable et à quel prix</b><span>Le devis est gratuit et sans engagement.</span></div></li><li><div><b>Je conçois, je produis et j'expédie</b><span>À partir d'une seule pièce.</span></div></li></ol>{boutons_sm()}</div></section>
<section class="bloc l"><h2>Des professionnels me confient leurs pièces</h2><div class="refs"><div><p class="gros">Hobie Cat Europe</p><p>Des pièces plastiques produites en petite série pour le constructeur de catamarans.</p></div><div><p class="gros">Duc d'Albe New Génération 2026</p><p>Les trophées de la régate, de la conception à la peinture.</p></div></div><a class="lien" href="{u('professionnels/')}">Voir les réalisations et parler d'un projet</a></section>
<section class="bloc l" style="padding-top:0"><div class="moitie"><div class="photo">{img('anneau-gorge-rade','Anneau de friction suspendu à un bout devant la rade de Toulon',(480,920),'(max-width:900px) 90vw, 42vw')}</div><div><h2>Conçu par un régatier</h2><div style="margin-top:20px"><p>Je m'appelle Philémon. Je régate en catamaran et en wing foil à Toulon, et j'ai commencé par fabriquer les pièces qui me manquaient à bord.</p></div>{parcours()}<a class="lien" href="{u('a-propos/')}">En savoir plus</a></div></div></section>
<section class="fond"><div class="l bloc"><h2>Commander, en clair</h2><div class="colonnes">{ETAPES_CMD}</div></div></section>'''
    site={'@context':'https://schema.org','@graph':[ORG,{'@type':'WebSite','@id':absu('#site'),'url':absu(),'name':'Saileau','inLanguage':'fr-FR','publisher':{'@id':absu('#saileau')}}]}
    page('','Saileau : pièces nautiques sur mesure et accastillage à Toulon','Pièces pour catamaran, dériveur et wing foil, conçues et produites à Toulon. Pièce cassée ou introuvable ? Envoyez une photo, le devis est gratuit.',corps,ld=[site],eau=True,prio='1.0')
ETAPES_CMD='''<div><h3>Vous m'écrivez</h3><p>Chaque fiche a un bouton WhatsApp et un bouton mail, avec le message déjà rempli.</p></div><div><h3>Je confirme</h3><p>Vous recevez le prix total, livraison comprise, et le délai. Rien n'est dû avant.</p></div><div><h3>Vous réglez</h3><p>Par virement, Wero ou PayPal.</p></div><div><h3>J'expédie</h3><p>Départ sous 1 à 5 jours ouvrés. Livraison offerte dès 25 € en France métropolitaine.</p></div>'''
def parcours(): return '''<ul class="parcours"><li><b>Saint-Barth Cata Cup, novembre 2026</b><span>F18, 24<sup>e</sup> sur 45 bateaux</span></li><li><b>Championnat de France Jeunes, Martigues, août 2026</b><span>Nacra 15</span></li></ul>'''

INTRO_ACC="De petites pièces en inox, importées par Saileau, pour compléter vos montages."
def catalogue():
    f,ld=fil((None,'Produits'))
    G=[('catamaran','Catamaran et dériveur','Pour les ridoires, les poulies winch et le trapèze.',{0},'pieces-catamaran-deriveur/'),('wing-foil','Wing foil','Pour régler et fixer le foil.',{0,1},'pieces-wing-foil/'),('accessoires','À garder sur soi','',{0,1},None),('accastillage','Accastillage',INTRO_ACC,{0},None)]
    c=''.join(f'<div class="entete" id="{g}"><h2>{t}</h2>'+(f'<p>{d}</p>' if d else '')+f'</div>{rayon(groupe(g),l)}' for g,t,d,l,_ in G)
    corps=f'''{f}<div class="l page"><h1>Tous les produits</h1><p class="chapo">Les pièces Saileau sont conçues et produites à Toulon, à la commande. L'accastillage est importé. Chaque fiche donne la matière, les cotes utiles et la compatibilité.</p><p class="chapo" style="margin-top:14px"><a class="lien" href="{u('garantie-legale/')}">Vos droits : garantie légale de 2 ans</a></p></div>
<section class="l" style="padding-bottom:var(--vide)">{c}</section>{bande_sm()}'''
    liste={'@context':'https://schema.org','@type':'ItemList','name':'Produits Saileau','itemListElement':[{'@type':'ListItem','position':i+1,'url':absu('produits/'+p['slug']+'/'),'name':_typo(p['nom'])} for i,p in enumerate(P)]}
    page('produits/','Pièces et accastillage pour catamaran et wing foil','Dix pièces pour la voile légère : cale de rake, cache de poulie winch, cache de ridoire, protection de crochet de trapèze, anneaux de friction, poulies.',corps,'produits/',ld=[ld,liste],prio='0.9')
def bande_sm():
    return f'''<section class="sur-eau"><div class="l bloc"><h2>Vous ne trouvez pas votre pièce ?</h2><p class="chapo" style="margin:14px 0 26px">Envoyez une photo et quelques cotes. Je vous dis si je peux la faire, et à quel prix.</p><div class="bts"><a class="bt" href="{wa(MSG_SM)}" rel="noopener" target="_blank">Envoyer une photo par WhatsApp</a><a class="bt clair" href="{u('piece-nautique-sur-mesure/')}">Comment ça se passe</a></div></div></section>'''

def rubrique(chemin,g,titre,h1,desc,intro,h2,points,larges,liens=''):
    f,ld=fil(('produits/','Produits'),(None,h1)); L=groupe(g)
    corps=f'''{f}<div class="l page"><h1>{h1}</h1><p class="chapo">{intro}</p></div><section class="l">{rayon(L,larges)}</section>
<section class="l bloc"><h2>{h2}</h2><div class="colonnes trois">{''.join(f"<div><h3>{a}</h3><p>{b}</p></div>" for a,b in points)}</div>{liens}</section>{bande_sm()}'''
    page(chemin,titre,desc,corps,'produits/',og=f'og-{L[0]["slug"]}.jpg',ld=[ld],prio='0.8')

def angles_svg():
    """Six cales au même format : seule la pente change (angles vrais)."""
    import math
    L=300; h=''.join(f'<div><b>{a}°</b><svg viewBox="0 0 {L} 37" aria-hidden="true"><path d="M0 37H{L}V{33-L*math.tan(math.radians(a)):.1f}L0 33Z" fill="#07111F"/></svg></div>' for a in range(1,7))
    return f'<figure class="angles"><div class="grille">{h}</div><figcaption>Les six pentes, à leur angle réel. Sur 17 cm de platine, 1° représente 3 mm d\'écart entre l\'avant et l\'arrière.</figcaption></figure>'

def galerie(L):
    """Photos en lignes justifiées : même hauteur sur une ligne, aucune photo rognée."""
    if not L: return ''
    R=[]
    for k,a in L: v,w,h=variantes(k,(1400,)); R.append((k,a,w/h,v[-1][0]))
    n=len(R); best=None; cible=2.9
    from itertools import combinations
    for c in range(0,max(1,n//2)+1):
        for coupes in combinations(range(1,n),c):
            B2=(0,)+coupes+(n,); som=[sum(x[2] for x in R[i:j]) for i,j in zip(B2,B2[1:])]; cout=sum((x-cible)**2 if x<cible else 1.4*(x-cible)**2 for x in som)+.35*c
            if best is None or cout<best[0]: best=(cout,B2)
    B2=best[1]; h=''
    for i,j in zip(B2,B2[1:]):
        L2=R[i:j]; t=sum(x[2] for x in L2); vide=max(0,1.75-t)
        h+='<div class="ligne"'+(f' style="max-width:min({t/1.75*100:.0f}%,{620*t:.0f}px)"' if vide else '')+'>'+''.join(f'<a href="{g}" style="--r:{r:.3f}">{img(k,a,(480,900,1400),f"(max-width:900px) {min(130,72*r):.0f}vw, {94*r/max(t,1.75):.0f}vw")}</a>' for k,a,r,g in L2)+'</div>'
    return f'<div class="galerie">{h}</div>'
def fabricant(p):
    adr=f"{S['nom']} EI, {S['rue']}, {S['cp']} {S['ville']}, France, <a class=\"lien\" href=\"mailto:{S['email']}\">{S['email']}</a>"
    if p['origine']=='saileau': return f"<p>Conçu et produit à Toulon par Saileau : {adr}.</p><p>Référence du produit : {p['ref']}.</p>"
    fab=p.get('fabricant'); return f"<p>Importé dans l'Union européenne par Saileau, qui en est la personne responsable : {adr}.</p>"+(f"<p>Fabricant : {fab}.</p>" if fab else '')+f"<p>Référence du produit : {p['ref']}.</p>"
def produit(p):
    ch='produits/'+p['slug']+'/'; f,ldf=fil(('produits/','Produits'),(None,p['nom'])); msg=commande(p); og=f"og-{p['slug']}.jpg"
    gal=galerie(p['photos'])
    video=''
    if p.get('video'):
        v=p['video']; video=f'<h2>En vidéo</h2><a class="film" href="https://www.youtube.com/watch?v={v["id"]}" rel="noopener" target="_blank">{img(v.get("image") or (p["photos"][0][0] if p["photos"] else p["slug"]),v.get("titre") or p["nom"],(800,),"50vw")}<span><b>{v.get("titre") or p["nom"]}</b>Voir sur YouTube</span></a>'
    voisins=[q for q in P if q['slug']!=p['slug'] and q['groupe']==p['groupe']]; voisins+=[q for q in P if q['slug']!=p['slug'] and q not in voisins and q['origine']=='saileau']; voisins=voisins[:4]
    guide=f'<p style="margin-top:20px"><a class="lien" href="{u("conseils/"+p["guide"]+"/")}">{GUIDES[p["guide"]]["lien"]}</a></p>' if p.get('guide') else ''
    lien=absu(ch)
    gauche=video
    texte=f'<h2>Description</h2>{"".join(f"<p>{t}</p>" for t in p["texte"])}{angles_svg() if p["slug"].startswith("cale-rake") else ""}{guide}'
    droite=f'''<h2>Caractéristiques</h2><dl class="specs">{''.join(f"<dt>{a}</dt><dd>{b}</dd>" for a,b in p['specs'])}</dl><h2>Montage et sécurité</h2><ul class="liste">{''.join(f"<li>{t}</li>" for t in p['securite'])}</ul><h2>{'Fabricant' if p['origine']=='saileau' else 'Origine'}</h2>{fabricant(p)}'''
    corps=f'''{f}<article><div class="fiche"><div class="plan">{img(p['slug'],p['alt'],(480,800,1166),'(max-width:900px) 84vw, 46vw',tot=True,style='--p:'+str(min(1,TAILLE.get(p['slug'],(.7,.5))[0]+.16)))}</div>
<div class="infos"><h1>{p['nom']}</h1><p class="tarif">{eur(p['prix'])} <small>{p['unite']}</small></p><p>{p['accroche']}</p>
<div class="bts"><a class="bt" href="{wa(msg)}" rel="noopener" target="_blank">Commander par WhatsApp</a><a class="bt pale" href="{mail('Commande '+p['ref'],msg)}">Commander par mail</a></div>
<p class="petit">Le message est déjà rempli, vous n'avez qu'à l'envoyer. Je confirme le prix total et le délai avant tout paiement.</p>
<ul class="avant petit"><li>Départ sous 1 à 5 jours ouvrés</li><li>Livraison offerte dès 25 € en France métropolitaine, sinon frais réels annoncés avant paiement</li><li><a href="{u('retractation/')}">14 jours pour changer d'avis</a></li><li><a href="{u('garantie-legale/')}">Garantie légale de 2 ans</a></li></ul>
<p class="petit" style="margin-top:20px">Envoyer cette fiche à quelqu'un : <a href="https://wa.me/?text={quote(lien)}" rel="noopener" target="_blank">WhatsApp</a> ou <a href="mailto:?subject={quote(p['nom']+' (Saileau)')}&amp;body={quote(lien)}">mail</a></p></div></div>{'<div class="photos">'+gal+'</div>' if gal else ''}
<div class="l bloc"><div class="detail"><div>{texte}{gauche}</div><div>{droite}</div></div></div></article>
<section class="l bloc" style="padding-top:0"><div class="entete"><h2>À voir aussi</h2></div>{rayon(voisins,set())}</section>'''
    ims=[absu('img/'+og)]+[absu(variantes(k,(1400,))[0][-1][0][len(B):]) for k,_ in p['photos']]
    ldp={'@context':'https://schema.org','@type':'Product','name':_typo(p['nom']),'description':_typo(p['meta']),'sku':p['ref'],'image':ims,'material':dict(map(tuple,p['specs'])).get('Matière') or 'Inox 316 et nylon',**({'brand':{'@type':'Brand','name':'Saileau'}} if p['origine']=='saileau' else {}),'url':absu(ch),
      'offers':{'@type':'Offer','url':absu(ch),'price':f"{p['prix']:.2f}",'priceCurrency':'EUR','availability':'https://schema.org/InStock','itemCondition':'https://schema.org/NewCondition','seller':{'@id':absu('#saileau'),'@type':'LocalBusiness','name':'Saileau'},
      'hasMerchantReturnPolicy':{'@type':'MerchantReturnPolicy','applicableCountry':'FR','returnPolicyCategory':'https://schema.org/MerchantReturnFiniteReturnWindow','merchantReturnDays':14,'returnMethod':'https://schema.org/ReturnByMail','returnFees':'https://schema.org/ReturnFeesCustomerResponsibility'}}}
    if p.get('video'): ldp['subjectOf']={'@type':'VideoObject','name':p['video'].get('titre') or p['nom'],'embedUrl':'https://www.youtube.com/embed/'+p['video']['id'],'thumbnailUrl':ims[0],'uploadDate':p['video'].get('date',JOUR),'description':_typo(p['meta'])}
    partage(og,p['slug'],p['tuile'])
    page(ch,p['titre'],p['meta'],corps,'produits/',og=og,ld=[ldf,ldp],prio='0.8',images=[og]+[variantes(k,(1400,))[0][-1][0].split('/')[-1] for k,_ in p['photos']],typ='product')

GUIDES={
 'angle-rake-wing-foil':dict(titre='Quel angle de rake choisir en wing foil ?',seo='Quel angle de rake choisir en wing foil ?',desc="À quoi sert une cale de rake, ce qu'elle change au décollage et en vol, et comment trouver le bon angle par pas de 1°.",resume='Ce que la cale change au décollage et en vol, et comment trouver le bon angle.',lien="Quel angle choisir ? Lire le conseil",cle='cale-rake-avant',pleine=True,og='og-cale-rake-wing-foil-boitier-us.jpg',date='2026-12-27'),
 'plastique-milieu-marin':dict(titre='Quel plastique pour une pièce qui reste en mer ?',seo='PETG, TPU, ASA : quel plastique pour une pièce en mer ?',desc="PETG, TPU, ASA, ABS et PLA face au soleil, à la chaleur et aux efforts : quelle matière choisir pour une pièce de bateau, et pourquoi.",resume='PETG, TPU, ASA, ABS et PLA face au soleil, à la chaleur et aux efforts.',lien='Quelle matière choisir ? Lire le conseil',cle='cache-ecrou-ridoire-corde',pleine=False,og='og-cache-ecrou-ridoire-staymaster.jpg',date='2026-12-27'),
 'anneau-friction-ou-poulie':dict(titre='Anneau de friction ou poulie : que choisir ?',seo='Anneau de friction ou poulie : que choisir ?',desc="Frottement, poids, prix : quand un anneau de friction suffit et quand il faut une vraie poulie, avec les ordres de grandeur.",resume='Quand un anneau suffit, et quand il faut une vraie poulie.',lien='Anneau ou poulie ? Lire le conseil',cle='anneaux-montage',pleine=True,og='og-anneau-friction-gorge-10x7mm.jpg',date='2026-12-27'),
}
def conseils():
    f,ld=fil((None,'Conseils'))
    c=''.join(f'<a href="{u("conseils/"+k+"/")}"><span class="vue{" pleine" if g["pleine"] else ""}">{img(g["cle"],g["titre"],(480,900),"(max-width:560px) 90vw, 30vw")}</span><h2>{g["titre"]}</h2><p>{g["resume"]}</p></a>' for k,g in GUIDES.items())
    page('conseils/','Conseils pour régler et équiper votre bateau','Des réponses courtes et techniques sur le rake en wing foil, le choix des plastiques en mer et les anneaux de friction.',f'{f}<div class="l page"><h1>Conseils</h1><p class="chapo">Des réponses courtes, avec les raisons techniques.</p></div><section class="l" style="padding-bottom:var(--vide)"><div class="guides">{c}</div></section>{bande_sm()}','conseils/',ld=[ld],prio='0.7')
    for k,g in GUIDES.items():
        f,ld=fil(('conseils/','Conseils'),(None,g['titre'])); t=remplir(open(f'{ICI}/conseils/{k}.html',encoding='utf-8').read(),angles=angles_svg())
        lda={'@context':'https://schema.org','@type':'Article','headline':_typo(g['titre']),'description':_typo(g['desc']),'image':absu('img/'+g['og']),'datePublished':g['date'],'dateModified':g['date'],'inLanguage':'fr-FR','author':{'@type':'Person','name':S['nom'],'url':absu('a-propos/')},'publisher':{'@id':absu('#saileau'),'@type':'LocalBusiness','name':'Saileau'},'mainEntityOfPage':absu('conseils/'+k+'/')}
        lies=(groupe('wing-foil') if k.startswith('angle') else [p for p in P if p.get('guide')==k]) or [PAR['cache-ecrou-ridoire-staymaster'],PAR['cale-rake-wing-foil-boitier-us'],PAR['protection-crochet-trapeze']]
        page('conseils/'+k+'/',g['seo'],g['desc'],f'{f}<article class="l page"><h1 style="max-width:16em">{g["titre"]}</h1><p class="petit" style="margin-top:14px">Philémon Savi-Pathier, {date_fr(g["date"])}</p><div class="lecture" style="margin-top:28px">{t}</div></article><section class="l bloc" style="padding-top:0"><div class="entete"><h2>Les pièces concernées</h2></div>{rayon(lies[:4],set())}</section>','conseils/',og=g['og'],ld=[ld,lda],prio='0.6',maj=g['date'],typ='article')

def simple(chemin,titre,desc,lib,actif='',prio='0.3',**k):
    f,ld=fil((None,lib)); page(chemin,titre,desc,f+remplir(lire(k.pop('fichier',chemin.strip('/'))),**k),actif,ld=[ld],prio=prio)

def controles():
    """Refuse de publier si un texte visible contient un tiret long, un mot interdit ou un lien interne cassé."""
    pb=[]
    for r,_,F in os.walk(PUB):
        for n in F:
            if not n.endswith('.html'): continue
            f=os.path.join(r,n); s=open(f,encoding='utf-8').read(); t=html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<script.*?</script>','',s))); rel=os.path.relpath(f,PUB)
            for m in re.finditer(r"[—–]|\bimpression|\bimprim|À COMPLÉTER|\[Nom|undefined|None\b",t): pb.append((rel,t[max(0,m.start()-40):m.end()+30].strip()))
            for a in set(re.findall(r'(?:href|src)="('+re.escape(B)+r'[^"#?]*)',s)):
                c=PUB+'/'+a[len(B):]; c=c+'index.html' if c.endswith('/') else c
                if not os.path.exists(c): pb.append((rel,'lien cassé '+a))
            for a in re.findall(r'srcset="([^"]+)"',s):
                for x in a.split(','):
                    if not os.path.exists(PUB+'/'+x.split()[0][len(B):]): pb.append((rel,'image absente '+x))
    if pb: print('\n'.join(map(str,pb))); raise SystemExit(f'{len(pb)} problème(s)')

if __name__=='__main__':
    shutil.rmtree(PUB,ignore_errors=True); os.makedirs(PUB+'/img')
    css=open(ICI+'/assets/style.css',encoding='utf-8').read(); mini=re.sub(r'\s+',' ',re.sub(r'/\*.*?\*/','',css,flags=re.S)); mini=re.sub(r'\s*([{};,>])\s*',r'\1',mini); mini=re.sub(r':\s+',':',mini).replace(';}','}').strip()
    VCSS=hashlib.md5(mini.encode()).hexdigest()[:8]; open(PUB+'/style.css','w',encoding='utf-8').write(mini); shutil.copytree(ICI+'/assets/polices',PUB+'/polices'); shutil.copyfile(ICI+'/legal/garantie-legale-fr.svg',PUB+'/img/garantie-legale-fr.svg')
    LOGO=logos(); partage('og-saileau.jpg','cale-rake-wing-foil-boitier-us','Pièces nautiques sur mesure, Toulon')
    med=S['mediateur']; M=(f"<p>Médiateur dont relève Saileau : <b>{med['nom']}</b>, {med['adresse']}, <a href=\"{med['site']}\" rel=\"noopener\" target=\"_blank\">{med['site']}</a>.</p>" if med['nom'] else '<p>La liste des médiateurs référencés est publiée sur <a href="https://www.economie.gouv.fr/mediation-conso" rel="noopener" target="_blank">economie.gouv.fr/mediation-conso</a>.</p>')
    IDU=f"<p>Identifiant unique REP, emballages ménagers : {S['idu_emballages']}.</p>" if S['idu_emballages'] else ''
    X=dict(nom=S['nom'],rue=S['rue'],cp=S['cp'],ville=S['ville'],tel=S['tel'],telint=S['tel_intl'],email=S['email'],siret=S['siret'],siren=S['siren'],ape=S['ape'],mediateur=M,idu=IDU,hnom=S['hebergeur']['nom'],hadr=S['hebergeur']['adresse'],htel=S['hebergeur']['tel'],hsite=S['hebergeur']['site'],maj=date_fr(S.get('maj_legale','2026-12-27')))
    accueil(); catalogue()
    rubrique('pieces-catamaran-deriveur/','catamaran','Pièces pour catamaran et dériveur, faites à Toulon','Pièces pour catamaran et dériveur','Cache de poulie winch Harken 57C, cache d\'écrou de ridoire, protection de crochet de trapèze. Conçus par un régatier et produits à Toulon.','Trois pièces nées de problèmes rencontrés en régate.','À chaque problème, sa pièce',[('Un bout se coince dans la poulie winch',f'Le <a class="lien" href="{u("produits/cache-poulie-winch-harken-57c/")}">cache pour Harken 57C</a> ferme l\'accès et laisse passer l\'écoute de spi.'),('L\'écrou de ridoire déchire les combinaisons',f'Le <a class="lien" href="{u("produits/cache-ecrou-ridoire-staymaster/")}">cache en TPU</a> remplace la pièce métallique d\'origine, sans arête coupante.'),('Le crochet de trapèze marque la coque',f'La <a class="lien" href="{u("produits/protection-crochet-trapeze/")}">protection souple</a> limite les rayures et les accrocs de gelcoat.')],{0},f'<p class="chapo" style="margin-top:clamp(28px,3vw,44px)">Pour vos renvois et votre raval mou, voyez aussi les <a class="lien" href="{u("produits/#accastillage")}">poulies et anneaux de friction</a>.</p>')
    rubrique('pieces-wing-foil/','wing-foil','Pièces pour wing foil : cales de rake et rondelles','Pièces pour wing foil','Cale de rake de 1° à 6° pour boîtier US et rondelles pour vis à tête fraisée M6 et M8. Conçues et produites à Toulon.','De quoi régler l\'angle du foil et bien fixer la platine sur la planche.','Régler, puis fixer',[('Régler l\'angle du foil',f'La <a class="lien" href="{u("produits/cale-rake-wing-foil-boitier-us/")}">cale de rake</a> existe de 1° à 6°, au même prix.'),('Choisir le bon angle',f'<a class="lien" href="{u("conseils/angle-rake-wing-foil/")}">Ce que la cale change au décollage et en vol</a>, et comment faire vos essais.'),('Fixer avec des vis à tête fraisée',f'Les <a class="lien" href="{u("produits/rondelle-transition-tete-fraisee-wing-foil/")}">rondelles M6 et M8</a> donnent un appui plat à la vis.')],{0,1})
    for p in P: produit(p)
    conseils()
    simple('piece-nautique-sur-mesure/','Pièce nautique sur mesure, devis gratuit sur photo','Pièce de bateau cassée, introuvable ou à adapter ? Envoyez une photo et quelques cotes : devis gratuit, production à Toulon à partir d\'une pièce.','Pièce sur mesure','piece-nautique-sur-mesure/','0.9',bsm=boutons_sm().replace('bt eau','bt').replace('bt clair','bt pale'),photo=img('cache-winch-main','Cache pour poulie winch tenu dans la main, à côté de la poulie équipée',(480,692),'(max-width:900px) 90vw, 40vw'),wa=wa(MSG_SM))
    simple('professionnels/','Petites séries de pièces plastiques pour le nautisme','Chantiers, accastilleurs, clubs et équipes : conception et production de pièces en polymères techniques à Toulon, de la pièce unique à la petite série.','Professionnels','professionnels/','0.9',mailpro=mail('Demande professionnelle',MSG_PRO),wapro=wa(MSG_PRO),tel=S['tel'],telint=S['tel_intl'],p1=img('cache-winch-detail','Détail du cache de poulie winch avec le nom Saileau en relief',(480,787),'(max-width:900px) 90vw, 30vw'),p2=img('cale-rake-avant','Avant profilé de la cale de rake sous une platine en carbone',(480,933),'(max-width:900px) 90vw, 30vw'),p3=img('cache-ridoire-lot','Caches en TPU pour écrou de ridoire',(480,822),'(max-width:900px) 90vw, 30vw'))
    simple('a-propos/','À propos : des pièces conçues par un régatier','Philémon Savi-Pathier conçoit et produit les pièces Saileau à Toulon. Régatier en catamaran et en wing foil, étudiant en conception mécanique.','À propos','a-propos/','0.6',photo=img('anneau-gorge-rade','Anneau de friction suspendu à un bout devant la rade de Toulon',(480,920),'(max-width:900px) 90vw, 42vw'),parcours=parcours())
    simple('contact/','Contact : WhatsApp, téléphone et mail','Contacter Saileau à Toulon pour une commande, une pièce sur mesure ou une demande professionnelle. WhatsApp et téléphone : 06 17 25 95 70.','Contact','contact/','0.7',tel=S['tel'],telint=S['tel_intl'],email=S['email'],wa=wa('Bonjour, '),mailq=mail('Question'),etapes=ETAPES_CMD,insta=S['instagram'],autres=''.join(f'<a href="{a}" rel="noopener" target="_blank"><b>{n}</b><span>Voir la page</span></a>' for a,n in reseaux() if n!='Instagram'))
    simple('mentions-legales/','Mentions légales','Éditeur, hébergeur et informations légales du site Saileau.','Mentions légales',**X)
    ENC=open(ICI+'/legal/encadre-garantie.html',encoding='utf-8').read()
    simple('cgv/','Conditions générales de vente','Prix, commande, livraison, rétractation, garanties et litiges : les conditions de vente de Saileau.','Conditions générales de vente',encadre=ENC,**X)
    FORM=f"À l'attention de {S['nom']} EI (Saileau), {S['rue']}, {S['cp']} {S['ville']}, France, {S['email']} :\n\nJe vous notifie par la présente ma rétractation du contrat portant sur la vente du bien ci-dessous :\n\nProduit et référence : \nCommandé le : \nReçu le : \n\nNom et prénom : \nAdresse : \nE-mail pour l'accusé de réception : \n\nDate : "
    simple('retractation/','Rétractation : renoncer à une commande','Vous avez 14 jours pour changer d\'avis. Délai, retour, remboursement et formulaire de rétractation Saileau.','Droit de rétractation',mailr=mail('Rétractation',FORM),war=wa(FORM),**X)
    simple('garantie-legale/','Garantie légale de conformité de 2 ans','La notice européenne sur la garantie légale de conformité, et comment la faire jouer auprès de Saileau.','Garantie légale',notice=u('img/garantie-legale-fr.svg'),**X)
    simple('confidentialite/','Données personnelles','Ce que Saileau fait de vos données : pas de cookie, pas de suivi, seulement les informations utiles à votre commande.','Données personnelles',**X)
    f404=f'''<div class="l page" style="padding-bottom:var(--vide)"><h1>Cette page n'existe pas, ou plus</h1><p class="chapo">Le lien est peut-être ancien. Les produits et le contact sont ici.</p><div class="bts"><a class="bt" href="{u('produits/')}">Voir les produits</a><a class="bt pale" href="{u('contact/')}">Me contacter</a></div></div>'''
    page('404.html','Page introuvable','Cette page n\'existe pas.',f404,plan=False)
    for a,n in (('commander/','contact/'),('actualites/','conseils/'),('actualites/01-quel-angle-de-rake-wing-foil/','conseils/angle-rake-wing-foil/'),('actualites/saileau-championnat-france-jeunes-martigues-2026/','a-propos/'),('produits/piece-sur-mesure-impression-3d/','piece-nautique-sur-mesure/')): renvoi(a,n)
    x='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'+''.join(f'<url><loc>{l}</loc><lastmod>{m}</lastmod>'+''.join(f'<image:image><image:loc>{i}</image:loc></image:image>' for i in ims)+'</url>\n' for l,_,m,ims in PAGES)+'</urlset>\n'
    open(PUB+'/sitemap.xml','w',encoding='utf-8').write(x); open(PUB+'/robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: {absu("sitemap.xml")}\n'); open(PUB+'/.nojekyll','w').write('')
    controles(); json.dump(VU,open(DATES,'w'),indent=0,sort_keys=True)
    n=sum(len(F) for _,_,F in os.walk(PUB)); t=sum(os.path.getsize(os.path.join(r,x)) for r,_,F in os.walk(PUB) for x in F); print(f'{len(PAGES)} pages, {n} fichiers, {t/1e6:.1f} Mo')
