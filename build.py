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
MENU=[('','Accueil'),('produits/','Produits'),('piece-nautique-sur-mesure/','Sur mesure'),('professionnels/','Professionnels'),('conseils/','Conseils'),('a-propos/','À propos')]
VENTE=bool(S.get('vente'))   # faux : boutons « Me contacter » et « Plus d'infos » ; vrai : boutons « Commander »
def ico(d): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
I=dict(loupe=ico('<circle cx="11" cy="11" r="7"/><path d="m20.500 20.500-4.500-4.500"/>'),coche=ico('<circle cx="12" cy="12" r="9.500"/><path d="m8 12.300 2.800 2.800L16 9.500"/>'),sac=ico('<path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4zM3 6h18M16 10a4 4 0 0 1-8 0"/>'),bulle=ico('<path d="M21 11.5a8.4 8.4 0 0 1-12.3 7.4L3 21l2.1-5.7A8.4 8.4 0 1 1 21 11.5z"/>'),carte=ico('<rect x="2" y="5" width="20" height="14" rx="2.5"/><path d="M2 10h20M6 15h4"/>'),colis=ico('<path d="m21 8-9-5-9 5v8l9 5 9-5zM3 8l9 5 9-5M12 13v8M7.5 5.5l9 5"/>'),
 gauche=ico('<path d="m15 5-7 7 7 7"/>'),droite=ico('<path d="m9 5 7 7-7 7"/>'),instagram=ico('<rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".5" fill="currentColor" stroke="none"/>'),youtube=ico('<rect x="2" y="5" width="20" height="14" rx="4"/><path d="m10 9 5 3-5 3z"/>'),
 facebook=ico('<circle cx="12" cy="12" r="10"/><path d="M12.5 22v-9.5c0-2 .8-3 2.8-3h.7M9.5 13.5h6"/>'),linkedin=ico('<rect x="2" y="2" width="20" height="20" rx="4"/><path d="M7 10v7M7 7v.01M11 17v-7M11 13c0-4 6-4 6 0v4"/>'),tiktok=ico('<path d="M14 3v11.5a4 4 0 1 1-4-4M14 3c.3 3 2.200 5 5 5"/>'))
def menu(actif): return '<ul>'+''.join(f'<li><a href="{u(a)}"'+(' aria-current="page"' if a==actif else '')+f'>{t}</a></li>' for a,t in MENU)+'</ul>'
def barre(actif):
    c=' aria-current="page"' if actif=='contact/' else ''
    return (f'<header class="barre"><a class="logo" href="{u()}"><img src="{u("img/logo.svg")}" width="{LOGO[0]}" height="{LOGO[1]}" alt="Saileau, accueil"></a>'
            f'<nav class="nav" aria-label="Menu">{menu(actif)}</nav><div class="droite"><a class="cde" href="{u("contact/")}"{c}>{I["sac"] if VENTE else I["bulle"]}{"Commander" if VENTE else "Me contacter"}</a>'
            f'<details class="menu"><summary aria-label="Menu"><i></i><i></i><i></i></summary><nav aria-label="Menu mobile">{menu(actif)}</nav></details></div></header>')
def reseaux():
    L=[('instagram','Instagram'),('youtube','YouTube'),('facebook','Facebook'),('linkedin','LinkedIn'),('tiktok','TikTok')]
    return [(S[k],n,k) for k,n in L if S.get(k)]
def pied():
    soc=''.join(f'<a href="{a}" rel="noopener" target="_blank" aria-label="{n} Saileau">{I[k]}</a>' for a,n,k in reseaux())
    L=[('produits/','Produits'),('pieces-catamaran-deriveur/','Catamaran et dériveur'),('pieces-wing-foil/','Wing foil'),('piece-nautique-sur-mesure/','Pièce sur mesure'),('professionnels/','Professionnels'),('conseils/','Conseils'),('a-propos/','À propos'),('contact/','Commander et contact' if VENTE else 'Contact'),('mentions-legales/','Mentions légales'),('cgv/','CGV'),('retractation/','Rétractation'),('garantie-legale/','Garantie légale'),('confidentialite/','Données personnelles')]
    return f"""<footer class="pied"><div class="rang"><div><a class="logo" href="{u()}"><img src="{u('img/logo.svg')}" width="{LOGO[0]}" height="{LOGO[1]}" alt="Saileau, accueil" loading="lazy"></a><p class="devise">Conception et fabrication de pièces nautiques sur mesure · Toulon, Var</p></div>
<div class="social">{soc}</div><ul>{''.join(f'<li><a href="{u(a)}">{t}</a></li>' for a,t in L)}</ul></div>
<p class="bas-p">© {JOUR[:4]} Saileau, {S['nom']} EI, SIRET {S['siret']}. TVA non applicable, article 293 B du CGI.</p></footer>"""
PAGES=[]; DATES=ICI+'/data/dates.json'; VU=json.load(open(DATES)) if os.path.exists(DATES) else {}
def derniere(chemin,contenu):
    """Date de dernière modification réelle de la page, pour le plan du site : elle ne bouge que si le contenu change."""
    k=chemin or '/'; h=hashlib.md5(re.sub(r'-\d+\.webp','',contenu).encode()).hexdigest()[:10]
    if VU.get(k,['',''])[0]!=h: VU[k]=[h,JOUR]
    return VU[k][1]
CSP="default-src 'none'; img-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'"
def page(chemin,titre,desc,corps,actif='-',og=None,ld=(),plan=True,prio=None,images=(),maj=None,typ='website'):
    canon=absu(chemin); og=og or 'og-saileau.jpg'; t=titre if titre.startswith('Saileau') else titre+' | Saileau'
    lds=''.join('<script type="application/ld+json">'+json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>' for x in ld)
    gv=f'<meta name="google-site-verification" content="{S["google_verification"]}">' if chemin=='' and S.get('google_verification') else ''
    d=E(_typo(desc)); T_=E(_typo(t))
    h=f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{T_}</title>
<meta name="description" content="{d}">
{'<link rel="canonical" href="'+canon+'">' if plan else '<meta name="robots" content="noindex">'}
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#07111F"><meta name="color-scheme" content="dark">
<meta property="og:type" content="{typ}"><meta property="og:site_name" content="Saileau"><meta property="og:locale" content="fr_FR">
<meta property="og:title" content="{T_}"><meta property="og:description" content="{d}"><meta property="og:url" content="{canon}">
<meta property="og:image" content="{absu('img/'+og)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">{gv}
<link rel="icon" href="{u('favicon.ico')}" sizes="48x48"><link rel="icon" href="{u('img/icone.svg')}" type="image/svg+xml"><link rel="apple-touch-icon" href="{u('img/icone-180.png')}">
<link rel="preload" href="{u('polices/outfit.woff2')}" as="font" type="font/woff2" crossorigin><link rel="preload" href="{u('polices/cormorant.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{u('style.css')}?v={VCSS}">
{lds}
</head>
<body>
<a class="sauter" href="#contenu">Aller au contenu</a>
{barre(actif)}
<main id="contenu">
{corps}
</main>
{pied()}
</body>
</html>
"""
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
def em(t): return re.sub(r'\*([^*]+)\*',r'<em>\1</em>',t)
def tete_p(f,lab,h1,intro='',suite='',cls=''):
    return f'<div class="tete-p{cls}">{f}'+(f'<p class="lab">{lab}</p>' if lab else '')+f'<h1>{em(h1)}</h1>'+(f'<p class="intro">{intro}</p>' if intro else '')+suite+'</div>'
def tete_s(lab,h2,intro=''): return f'<div class="tete-s"><p class="lab">{lab}</p><h2>{em(h2)}</h2>'+(f'<p class="intro">{intro}</p>' if intro else '')+'</div>'
ORG={'@type':'LocalBusiness','@id':absu('#saileau'),'name':'Saileau','url':absu(),'logo':absu('img/icone-512.png'),'image':absu('img/og-saileau.jpg'),'description':'Conception et production de pièces nautiques sur mesure et en petite série, à Toulon.','telephone':S['tel_intl'],'email':S['email'],'address':{'@type':'PostalAddress','postalCode':S['cp'],'addressLocality':S['ville'],'addressCountry':'FR'},'areaServed':{'@type':'Country','name':'France'},'founder':{'@type':'Person','name':S['nom']},'sameAs':[a for a,_,_ in reseaux()]}

# ---------------------------------------------------------------- logo, icônes, images de partage
CREME,NAVY,TEAL='#EDE9E0','#07111F','#3DBDCC'
def _police(f,w,t):
    p=ImageFont.truetype(f'{ICI}/fonts/{f}',t); p.set_variation_by_axes([w]); return p
def _logo_img(im,x,y,t,c=CREME):
    """Écrit le logo sur une image, à partir du même dessin que le logo du site."""
    d=ImageDraw.Draw(im); a,b=_police('CormorantGaramond_wght.ttf',400,t),_police('CormorantGaramond-Italic_wght.ttf',400,t)
    d.text((x,y),'Sail',font=a,fill=c); d.text((x+d.textlength('Sail',font=a)-t*.006,y),'eau',font=b,fill=TEAL)
def logos():
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    c=f'{CACHE}/logo.json'
    if not os.path.exists(c):
        fr=instancer.instantiateVariableFont(TTFont(ICI+'/fonts/CormorantGaramond_wght.ttf'),{'wght':400}); fi=instancer.instantiateVariableFont(TTFont(ICI+'/fonts/CormorantGaramond-Italic_wght.ttf'),{'wght':400})
        x=0; T=['','']
        def trace(f,ch,dx):
            gs=f.getGlyphSet(); n=f.getBestCmap()[ord(ch)]; k0=1000/f['head'].unitsPerEm; p=SVGPathPen(gs,lambda v:f'{v:.1f}'.rstrip('0').rstrip('.')); gs[n].draw(TransformPen(p,(k0,0,0,-k0,dx,0))); return p.getCommands(),gs[n].width*k0
        for i,(f,ch,k) in enumerate(((fr,'S',0),(fr,'a',0),(fr,'i',0),(fr,'l',0),(fi,'e',-5.5),(fi,'a',0),(fi,'u',0))):
            q,w=trace(f,ch,x); T[i>3]+=q; x+=w+k
        sp,sw=trace(instancer.instantiateVariableFont(TTFont(ICI+'/fonts/CormorantGaramond_wght.ttf'),{'wght':600}),'S',0)
        json.dump({'sail':T[0],'eau':T[1],'w':x,'S':sp,'Sw':sw},open(c,'w'))
    L=json.load(open(c)); os.makedirs(PUB+'/img',exist_ok=True); vb=f'20 -770 {L["w"]-30:.0f} 800'
    for n,a in (('logo',CREME),('logo-fonce',NAVY)):
        open(f'{PUB}/img/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><path fill="{a}" d="{L["sail"]}"/><path fill="{TEAL}" d="{L["eau"]}"/></svg>')
    k=.9; tx=(1000-L['Sw']*k)/2; vague='M255 850q61-52 122 0t122 0 122 0 124 0'
    open(f'{PUB}/img/icone.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><rect width="1000" height="1000" rx="190" fill="{NAVY}"/><path transform="translate({tx:.0f} 720) scale({k})" fill="{CREME}" d="{L["S"]}"/><path d="{vague}" fill="none" stroke="{TEAL}" stroke-width="44" stroke-linecap="round"/></svg>')
    def icone(t,rond):
        q=8; n=t*q; im=Image.new('RGBA',(n,n),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([0,0,n-1,n-1],radius=n*.19 if rond else 0,fill=NAVY); f=_police('CormorantGaramond_wght.ttf',600,int(n*.9)); b=d.textbbox((0,0),'S',font=f); d.text(((n-b[2]-b[0])/2,n*.72-b[3]),'S',font=f,fill=CREME)
        import math
        pts=[(n*(.255+.49*i/60),n*(.85-.026*math.sin(i/60*4*math.pi))) for i in range(61)]; d.line(pts,fill=TEAL,width=max(1,int(n*.044)),joint='curve'); return im.resize((t,t),Image.LANCZOS)
    def plein(t):
        im=Image.new('RGB',(t*2,t*2),NAVY); z=int(t*2*.335); a,b=_police('CormorantGaramond_wght.ttf',400,z),_police('CormorantGaramond-Italic_wght.ttf',400,z); d=ImageDraw.Draw(im); w=d.textlength('Sail',font=a)+d.textlength('eau',font=b); _logo_img(im,(t*2-w)/2,t-z*.72,z); return im.resize((t,t),Image.LANCZOS)
    plein(180).save(PUB+'/img/icone-180.png'); plein(512).save(PUB+'/img/icone-512.png'); icone(48,True).save(PUB+'/favicon.ico',sizes=[(48,48),(32,32),(16,16)])
    return round((L['w']-30)*40/800),40
def _studio(w,h):
    """Fond clair des photos de pièces, le même que sur le site."""
    im=Image.new('RGB',(w,h)); m=Image.radial_gradient('L').resize((int(w*1.5),int(h*1.5))); m=m.crop((int(w*.25),int(h*.33),int(w*.25)+w,int(h*.33)+h)); return Image.composite(Image.new('RGB',(w,h),'#DDE5E8'),Image.new('RGB',(w,h),'#FFFFFF'),m.point(lambda v:min(255,int(v*1.15))))
def _lignes(d,t,f,w):
    L=['']
    for m in t.split(' '):
        if d.textlength((L[-1]+' '+m).strip(),font=f)<=w: L[-1]=(L[-1]+' '+m).strip()
        else: L.append(m)
    return L
def partage(nom,cle,titre):
    """Image d'aperçu 1200 x 630 pour WhatsApp, Instagram, Facebook : le logo, le nom, la pièce sur fond clair."""
    im=Image.new('RGB',(1200,630),NAVY); g=Image.radial_gradient('L').resize((1900,1300)); im.paste(Image.composite(im,Image.new('RGB',(1200,630),'#0F3140'),g.crop((350,20,1550,650)).point(lambda v:min(255,int(v*1.5)))),(0,0))
    c=470; b=_studio(c,c); p=Image.open(_source(cle)).convert('RGBA'); k=min(c*.84/p.width,c*.8/p.height); p=p.resize((round(p.width*k),round(p.height*k)),Image.LANCZOS); b.paste(p,((c-p.width)//2,(c-p.height)//2),p)
    m=Image.new('L',(c*3,c*3),0); ImageDraw.Draw(m).rounded_rectangle([0,0,c*3-1,c*3-1],radius=90,fill=255); im.paste(b,(650,80),m.resize((c,c),Image.LANCZOS))
    d=ImageDraw.Draw(im); _logo_img(im,78,70,124); f=_police('CormorantGaramond_wght.ttf',500,54); L=_lignes(d,_typo(titre),f,530); y=278
    for x in L: d.text((82,y),x,font=f,fill=CREME,features=['lnum']); y+=60
    d.text((82,486),'Pièces nautiques · Toulon',font=_police('Outfit_wght.ttf',300,30),fill=TEAL)
    im.save(f'{PUB}/img/{nom}',quality=88,optimize=True)

# ---------------------------------------------------------------- morceaux communs
TAILLE={'cache-ecrou-ridoire-staymaster':(.5,.72),'protection-crochet-trapeze':(.5,.7),'cle-serrage-vis-gopro':(.7,.76),'sifflet-plat':(.72,.76),'poulie-16mm-bout-5mm':(.56,.78),'anneau-friction-20mm':(.6,.78),'anneau-friction-gorge-10x7mm':(.68,.84),'cale-rake-wing-foil-boitier-us':(.8,.78),'rondelle-transition-tete-fraisee-wing-foil':(.6,.8),'cache-poulie-winch-harken-57c':(.76,.78)}
def pastille(p,cls='pastille'): return f'<span class="{cls}">Produit à Toulon</span>' if p['origine']=='saileau' else f'<span class="{cls} or">Accastillage</span>'
def carte(p,niv='h3',ancre=False):
    t=TAILLE.get(p['slug'],(.7,.8))[0]; n=1+len(p['photos'])
    return (f'<article class="carte" data-g="{p["groupe"]}"{" id=%saccastillage%s"%(chr(34),chr(34)) if ancre else ""}><a href="{u("produits/"+p["slug"]+"/")}"><span class="vue" style="--t:{t}">{img(p["slug"],p["alt"],(360,640,1000),"(max-width:620px) 88vw, (max-width:900px) 44vw, 285px")}{pastille(p)}'
            +(f'<span class="nb">{n} photos</span>' if n>1 else '')+f'</span><div class="corps"><{niv} class="nom">{p["tuile"]}</{niv}><p class="accroche">{p.get("court") or p["accroche"]}</p><div class="bas"><span class="prix">{eur(p["prix"])}<small>{p["unite"]}</small></span><span class="voir">Voir la fiche →</span></div></div></a></article>')
def carte_sm(niv='h3'):
    return (f'<article class="carte" data-g="catamaran wing-foil accessoires"><a href="{u("piece-nautique-sur-mesure/")}"><span class="vue pleine">{img("cache-winch-main","Pièce produite sur mesure, tenue dans la main",(480,692),"(max-width:620px) 88vw, (max-width:900px) 44vw, 285px")}<span class="pastille">Produit à Toulon</span></span>'
            f'<div class="corps"><{niv} class="nom">Pièce sur mesure</{niv}><p class="accroche">Une pièce cassée ou introuvable ? Envoyez une photo et quelques cotes, le devis est gratuit.</p><div class="bas"><span class="prix">Sur devis</span><span class="voir">En savoir plus →</span></div></div></a></article>')
def grille(L,niv='h3',cls=''): return f'<div class="grille{cls}">'+''.join(carte(p,niv) for p in L)+'</div>'
def groupe(g): return [p for p in P if p['groupe']==g]
MSG_SM='Bonjour, je cherche à faire fabriquer une pièce.\n\nBateau ou support : \nÀ quoi elle sert : \nCotes principales (en mm) : \nQuantité : \n\nJe joins des photos.'
MSG_PRO='Bonjour,\n\nEntreprise : \nPièce ou besoin : \nQuantité : \nDélai souhaité : \n\nJe joins un plan, un fichier 3D ou des photos.'
def question(p):
    return f"Bonjour, j'aimerais plus d'infos sur :\n\n{p['nom']} (réf. {p['ref']})\n"+(p['choix']+' : \n' if p.get('choix') else '')+f"\nMa question : \n\nFiche du produit : {absu('produits/'+p['slug']+'/')}"
def commande(p):
    return f"Bonjour, je souhaite commander :\n\n{p['nom']} (réf. {p['ref']}), {eur(p['prix'])} {p['unite']}\n"+(p['choix']+' : \n' if p.get('choix') else '')+f"Quantité : 1\n\nNom : \nAdresse de livraison : \n\nJ'ai lu les conditions de vente : {absu('cgv/')}\nFiche du produit : {absu('produits/'+p['slug']+'/')}"
def boutons_sm(): return f'<div class="bts"><a class="bt" href="{wa(MSG_SM)}" rel="noopener" target="_blank">Envoyer une photo par WhatsApp</a><a class="bt creux" href="{mail("Pièce sur mesure",MSG_SM)}">Écrire un mail</a></div>'
def bandeau(h,t,b,niv='h2'): return f'<div class="bandeau"><div><{niv}>{em(h)}</{niv}><p>{t}</p></div><div class="bts">{b}</div></div>'
def bandeau_sm(cls=''):
    return f'<section class="s {cls}">'+bandeau('Vous ne trouvez pas *votre pièce* ?',"Envoyez une photo et quelques cotes. Je vous dis si je peux la faire, et à quel prix.",f'<a class="bt" href="{wa(MSG_SM)}" rel="noopener" target="_blank">Envoyer une photo</a><a class="bt creux" href="{u("piece-nautique-sur-mesure/")}">Comment ça se passe</a>')+'</section>'
def cadre(cle,alt,sizes='(max-width:900px) 90vw, 560px',larg=(480,800,1200)): return f'<div class="cadre-photo">{img(cle,alt,larg,sizes)}</div>'
def figure(cle,alt,legende): return f'<figure class="photo">{img(cle,alt,(480,900,1400),"(max-width:820px) 90vw, 740px")}<figcaption>{legende}</figcaption></figure>'
def mur(L,cls=''): return f'<div class="mur{cls}">'+''.join(img(c,a,(480,900,1400),'(max-width:620px) 90vw, (max-width:900px) 44vw, '+('590px' if cls else '385px')) for c,a in L)+'</div>'
MUR_CATA=[('f18-trapeze','F18 à la Saint-Barth Cata Cup, un équipier au trapèze'),('f18-spi','F18 sous spi noir à la Saint-Barth Cata Cup'),('flotte','Départ groupé en Nacra 15, plusieurs bateaux français au près'),('lac-spi-rouge','Nacra 15 sous spi rouge sur un lac de montagne')]
MUR_APROPOS=[('trapeze','Nacra 15, les deux équipiers au trapèze'),('rappel','Nacra 15 au près dans le clapot'),('flotte-haut','Flotte de Nacra 15 en régate'),('vue-du-ciel','Nacra 15 FRA 308 vu du ciel'),('f18-falaise','F18 sous spi devant une falaise de Saint-Barthélemy')]
def cas(cle,alt,titre,texte,niv='h3',sizes='(max-width:620px) 90vw, (max-width:900px) 44vw, 385px'):
    return f'<article class="carte fixe"><span class="vue pleine">{img(cle,alt,(480,800,1100),sizes)}</span><div class="corps"><{niv} class="nom">{titre}</{niv}><p class="accroche">{texte}</p></div></article>'
HOBIE=('realisation-hobie-cat','Bobine, carter, cage de roulement et base de chariot pour enrouleur de foc Hobie Cat','Hobie Cat Europe')
TROPHEES=('realisation-trophees-duc-albe',"Trois tailles de trophées du Duc d'Albe, avec un drapeau personnalisé","Duc d'Albe New Génération 2026")
def realisations():
    L=[(*HOBIE,"Pièces d'enrouleur de foc et cales de gouvernail, produites en petite série pour le constructeur de catamarans."),
       (*TROPHEES,'Les trophées de la régate, en trois tailles : conception, production, assemblage et peinture.'),
       ('realisation-classe-a','Pièce neuve en ASA pour catamaran Classe A','Classe A',"La pièce qui bloque le safran en position basse. L'originale commençait à se fissurer, je l'ai refaite en ASA."),
       ('realisation-f18-goodall','Pièce de rechange noire pour F18 Goodall','F18 Goodall','Une pièce de rechange pour catamaran F18.'),
       ('realisation-support-gopro','Support tenu à la main, avec deux caméras GoPro montées','Support pour deux GoPro','Un cadre qui porte deux caméras à la fois.'),
       ('realisation-girouette-hobie-16','Girouette avec son bras de fixation pour Hobie 16','Girouette Hobie 16','La girouette et son bras de fixation.')]
    return '<div class="articles realisations">'+''.join(cas(*x) for x in L)+'</div>'
def parcours(): return '<div class="articles realisations">'+cas('nacra-toulon','Nacra 15 FRA 308 au près, les deux équipiers au trapèze','Nacra 15','Championnat de France Jeunes, Martigues, août 2026.')+cas('plage-saint-barth','Catamarans de sport sur la plage à Saint-Barthélemy','F18','Saint-Barth Cata Cup, novembre 2026. 24<sup>e</sup> sur 45 bateaux.')+cas('wing-foil-vol',"Wing foil en vol, aile jaune et planche au-dessus de l'eau",'Wing foil','En compétition, au Yacht Club de Toulon.')+'</div>'+mur(MUR_APROPOS)

# ---------------------------------------------------------------- pages
def lire(f): return open(f'{ICI}/pages/{f}.html',encoding='utf-8').read()
def remplir(t,**k):
    for a,b in k.items(): t=t.replace('{{'+a+'}}',b)
    t=re.sub(r'\{\{u:([^}]*)\}\}',lambda m:u(m.group(1)),t); r=re.findall(r'\{\{[^}]+\}\}',t)
    if r: raise SystemExit('champ non rempli : '+str(r))
    return t

VEDETTES=['cale-rake-wing-foil-boitier-us','cache-poulie-winch-harken-57c','cache-ecrou-ridoire-staymaster','protection-crochet-trapeze','rondelle-transition-tete-fraisee-wing-foil','cle-serrage-vis-gopro','anneau-friction-gorge-10x7mm']
def accueil():
    corps=f"""<section class="hero"><div class="hero-mots"><p class="hero-badge">Accastillage et sur mesure · Toulon</p>
<h1><img src="{u('img/logo.svg')}" width="{LOGO[0]*4}" height="{LOGO[1]*4}" alt="Saileau" fetchpriority="high"><span class="sr">Pièces nautiques sur mesure et accastillage à Toulon</span></h1>
<p class="hero-sub">Pièces sur mesure pour la voile légère, conçues, produites et expédiées depuis Toulon.</p>
<div class="bts"><a class="bt" href="{u('produits/')}">Voir les produits</a><a class="bt creux" href="{u('piece-nautique-sur-mesure/')}">Faire fabriquer une pièce</a></div></div>
<svg class="vague" viewBox="0 0 1440 60" preserveAspectRatio="none" aria-hidden="true"><path d="M0 60V30C240 0 480 60 720 30S1200 60 1440 30V60Z" fill="#0E1E30"/></svg></section>
<section class="s s2">{tete_s('Sélection','Nos *produits*','Des pièces produites à la commande et du petit accastillage pour la voile légère, le wing foil et le catamaran.')}
<div class="grille">{''.join(carte(PAR[k]) for k in VEDETTES)}{carte_sm()}</div>
<p class="suite"><a class="bt" href="{u('produits/')}">Voir tout le catalogue ({len(P)} produits)</a></p></section>
<section class="large">{img('nacra-spi-bleu',"Nacra 15 sous spi bleu, les deux équipiers en appui sur la coque au vent",(640,1000,1440,1980),'100vw')}<svg class="vague" viewBox="0 0 1440 60" preserveAspectRatio="none" aria-hidden="true"><path d="M0 60V30C240 0 480 60 720 30S1200 60 1440 30V60Z" fill="#0E1E30"/></svg><div class="mots"><p class="lab">Sur l'eau</p><h2>{em('Des pièces nées *en régate*')}</h2><p class="intro">Je navigue en catamaran et en wing foil. J'ai commencé par fabriquer les pièces qui me manquaient à bord.</p><p style="margin-top:1.4rem"><a class="bt creux" href="{u('a-propos/')}">Qui je suis</a></p></div></section>
<section class="s"><div class="duo"><div><p class="lab">L'atelier</p><h2>{em('Conçu et fabriqué *à Toulon*')}</h2><p class="intro">Saileau conçoit et fabrique des pièces nautiques : dessin en CAO, choix de la matière pour le milieu marin, petite série et contrôle des cotes.</p>
<ol class="etapes"><li><div><h3>Conception CAO</h3><p>Je mesure le support réel, puis je dessine la pièce avec les contraintes du bord : eau salée, soleil, efforts.</p></div></li><li><div><h3>Fabrication et contrôle</h3><p>La matière dépend de l'usage : souple, rigide ou stable au soleil. Les cotes sont vérifiées avant l'envoi.</p></div></li><li><div><h3>Expédition</h3><p>Livraison offerte en France métropolitaine dès 25 € de commande.</p></div></li></ol>
<p class="lieu">Yacht Club de Toulon, Var (83)</p><p style="margin-top:1.5rem"><a class="bt creux" href="{u('a-propos/')}">En savoir plus sur l'atelier</a></p></div>
<div class="cadre-photo">{img('cache-winch-detail','Cache de poulie winch ajouré, avec le nom Saileau en relief',(480,787),'(max-width:900px) 90vw, 560px')}</div></div></section>
<section class="s s2"><div class="duo haut"><div><p class="lab">Sur mesure</p><h2>{em('Une pièce cassée, ou *introuvable* ?')}</h2>
<ol class="etapes"><li><div><h3>Vous envoyez une photo et quelques cotes</h3><p>Un croquis à la main suffit. Pas besoin de fichier 3D.</p></div></li><li><div><h3>Je vous dis si c'est faisable et à quel prix</h3><p>Le devis est gratuit et sans engagement.</p></div></li><li><div><h3>Je conçois, je produis et j'expédie</h3><p>À partir d'une seule pièce.</p></div></li></ol></div>
<div class="carte-contact"><h2>{em('Montrez-moi *votre pièce*')}</h2><p>Une photo suffit pour commencer. C'est moi, Philémon, qui réponds.</p><div style="margin-top:1.3rem"><a class="bt vert" href="{wa(MSG_SM)}" rel="noopener" target="_blank">WhatsApp</a><p class="ou">ou</p><a class="bt creux" href="{mail('Pièce sur mesure',MSG_SM)}">{S['email']}</a></div></div></div></section>
<section class="s">{tete_s('Professionnels','Ils me confient *leurs pièces*')}<div class="trio deux">{''.join(f'<div class="bloc cote">{img(c,a,(480,800),"(max-width:620px) 90vw, 260px")}<div><p class="grand-nom">{n}</p><p>{t}</p></div></div>' for (c,a,n),t in ((HOBIE,'Des pièces plastiques produites en petite série pour le constructeur de catamarans.'),(TROPHEES,'Les trophées de la régate, de la conception à la peinture.')))}</div>
<div style="margin-top:1.25rem">{bandeau('Chantier, club ou *équipe de course* ?','De la pièce unique à la petite série, à partir de votre plan, de votre fichier ou de la pièce elle-même.',f'<a class="voir" href="{u("professionnels/")}">Voir les réalisations →</a>','h3')}</div></section>"""
    site={'@context':'https://schema.org','@graph':[ORG,{'@type':'WebSite','@id':absu('#site'),'url':absu(),'name':'Saileau','inLanguage':'fr-FR','publisher':{'@id':absu('#saileau')}}]}
    page('','Saileau : pièces nautiques sur mesure et accastillage à Toulon','Pièces pour catamaran, dériveur et wing foil, conçues et produites à Toulon. Pièce cassée ou introuvable ? Envoyez une photo, le devis est gratuit.',corps,'',ld=[site],prio='1.0')

GROUPES=[('catamaran','Catamaran et dériveur'),('wing-foil','Wing foil'),('accessoires','À garder sur soi'),('accastillage','Accastillage')]
def catalogue():
    f,ld=fil((None,'Produits'))
    F='<input class="radio" type="radio" name="f" id="f-tout" checked><label for="f-tout">Tout voir</label>'+''.join(f'<input class="radio" type="radio" name="f" id="f-{g}"><label for="f-{g}">{t}</label>' for g,t in GROUPES)
    prem=next(p['slug'] for p in P if p['groupe']=='accastillage'); c=''.join(carte(p,'h2',p['slug']==prem) for p in P if p['groupe']!='accastillage')+carte_sm('h2')+''.join(carte(p,'h2',p['slug']==prem) for p in P if p['groupe']=='accastillage')
    corps=f"""{tete_p(f,'Catalogue','Nos *produits*',"Les pièces Saileau sont conçues et produites à Toulon, à la commande. L'accastillage est importé. Chaque fiche donne la matière, les cotes utiles et la compatibilité.")}
<section class="s court"><div class="cat" role="group" aria-label="Filtrer les produits">{F}<div class="grille">{c}</div></div>
<p class="petit" style="margin-top:2rem">Vos droits : <a class="lien" href="{u('garantie-legale/')}">garantie légale de 2 ans</a> et <a class="lien" href="{u('retractation/')}">14 jours pour changer d'avis</a>.</p></section>{bandeau_sm('court')}"""
    liste={'@context':'https://schema.org','@type':'ItemList','name':'Produits Saileau','itemListElement':[{'@type':'ListItem','position':i+1,'url':absu('produits/'+p['slug']+'/'),'name':_typo(p['nom'])} for i,p in enumerate(P)]}
    page('produits/','Pièces et accastillage pour catamaran et wing foil','Dix pièces pour la voile légère : cale de rake, cache de poulie winch, cache de ridoire, protection de crochet de trapèze, anneaux de friction, poulies.',corps,'produits/',ld=[ld,liste],prio='0.9')

def rubrique(chemin,g,titre,h1,desc,intro,h2,points,photo,liens=''):
    f,ld=fil(('produits/','Produits'),(None,h1.replace('*',''))); L=groupe(g); n=len(L)
    corps=f"""{tete_p(f,'Catalogue',h1,intro)}<section class="s court"><div class="grille{' trois' if n<4 else ''}">{''.join(carte(p,'h2') for p in L)}{carte_sm('h2') if n<3 else ''}</div></section>
<section class="s s2">{tete_s('En pratique',h2)}<div class="duo">{cadre(*photo)}<div class="pile-d">{''.join(f'<div class="bloc"><h3>{a}</h3><p>{b}</p></div>' for a,b in points)}</div></div>{liens}</section>{bandeau_sm()}"""
    page(chemin,titre,desc,corps,'produits/',og=f'og-{L[0]["slug"]}.jpg',ld=[ld],prio='0.8')

def angles_svg():
    """Six cales au même format : seule la pente change (angles vrais)."""
    import math
    L=300; h=''.join(f'<div><b>{a}°</b><svg viewBox="0 0 {L} 37" aria-hidden="true"><path d="M0 37H{L}V{33-L*math.tan(math.radians(a)):.1f}L0 33Z"/></svg></div>' for a in range(1,7))
    return f'<figure class="angles"><div class="six">{h}</div><figcaption>Les six pentes, à leur angle réel. Sur 17 cm de platine, 1° représente 3 mm d\'écart entre l\'avant et l\'arrière.</figcaption></figure>'

def galerie(p):
    """Grande photo, flèches et vignettes, sans JavaScript : des boutons radio choisissent la photo affichée."""
    t=TAILLE.get(p['slug'],(.7,.8))[1]; L=[(p['slug'],p['alt'],True)]+[(k,a,False) for k,a in p['photos']]; n=len(L); sz='(max-width:900px) 90vw, 600px'
    def fig(i,k,a,st):
        g=variantes(k,(1400,))[0][-1][0]; b=img(k,a,(480,800,1166) if st else (480,900,1400),sz,tot=i==1)
        fl='' if n==1 else f'<label class="fleche av" for="ph{(i-2)%n+1}" aria-hidden="true">{I["gauche"]}</label><label class="fleche ap" for="ph{i%n+1}" aria-hidden="true">{I["droite"]}</label>'
        return f'<figure{" class=%sstudio%s style=%s--p:%s%s"%(chr(34),chr(34),chr(34),t,chr(34)) if st else ""}><a href="{g}">{b}</a>{fl}</figure>'
    figs=''.join(fig(i,*x) for i,x in enumerate(L,1))
    if n==1: return f'<div class="gal"><div class="grand seul">{figs}</div></div>'
    r=''.join(f'<input class="radio" type="radio" name="photo" id="ph{i}" aria-label="Photo {i} sur {n}"{" checked" if i==1 else ""}>' for i in range(1,n+1))
    v=''.join(f'<label for="ph{i}"{" class=%sstudio%s"%(chr(34),chr(34)) if st else ""} aria-hidden="true">{img(k,"",(160,),"68px")}</label>' for i,(k,a,st) in enumerate(L,1))
    return f'<div class="gal">{r}<div class="grand">{figs}</div><div class="vignettes">{v}</div></div>'
def fabricant(p):
    adr=f"{S['nom']} EI, {S['rue']}, {S['cp']} {S['ville']}, France, <a class=\"lien\" href=\"mailto:{S['email']}\">{S['email']}</a>"
    if p['origine']=='saileau': return f"<p>Conçu et produit à Toulon par Saileau : {adr}.</p><p>Référence du produit : {p['ref']}.</p>"
    fab=p.get('fabricant'); return (f"<p>Fabricant : {fab}.</p>" if fab else '')+f"<p>Importé dans l'Union européenne par Saileau, qui en est la personne responsable : {adr}.</p><p>Référence du produit : {p['ref']}.</p>"
def produit(p):
    ch='produits/'+p['slug']+'/'; f,ldf=fil(('produits/','Produits'),(None,p['tuile'])); msg=commande(p) if VENTE else question(p); og=f"og-{p['slug']}.jpg"; lien=absu(ch); sai=p['origine']=='saileau'
    B2=[]
    if p.get('video'):
        v=p['video']; B2.append(f'<div class="bloc"><h2>En vidéo</h2><a class="film" href="https://www.youtube.com/watch?v={v["id"]}" rel="noopener" target="_blank">{img(v.get("image") or (p["photos"][0][0] if p["photos"] else p["slug"]),v.get("titre") or p["nom"],(800,),"(max-width:900px) 90vw, 560px")}<span><b>{v.get("titre") or p["nom"]}</b>Voir sur YouTube</span></a></div>')
    lg=f'<p style="margin-top:1rem"><a class="lien" href="{u("conseils/"+p["guide"]+"/")}">{GUIDES[p["guide"]]["lien"]}</a></p>' if p.get('guide') else ''
    if p['slug'].startswith('cale-rake'): B2.append(f'<div class="bloc"><h2>Les six angles</h2>{angles_svg()}{lg}</div>'); lg=''
    B2.append(f'<div class="bloc"><h2>Montage et sécurité</h2><ul class="liste">{"".join(f"<li>{t}</li>" for t in p["securite"])}</ul>{lg}</div>')
    B2.append(f'<div class="bloc"><h2>{"Fabricant" if sai else "Origine"}</h2>{fabricant(p)}</div>')
    voisins=[q for q in P if q['slug']!=p['slug'] and q['groupe']==p['groupe']]; voisins+=[q for q in P if q['slug']!=p['slug'] and q not in voisins and q['origine']=='saileau']; voisins=voisins[:4]
    corps=f"""<div class="tete-p" style="padding-bottom:0">{f}</div><article><div class="fiche">{galerie(p)}
<div class="infos">{pastille(p,'badge')}<h1>{p['nom']}</h1><p class="tarif">{eur(p['prix'])} <small>{p['unite']}</small></p><p class="petit">Prix net, TVA non applicable, article 293 B du CGI.</p>
<div class="texte"><p>{p['accroche']}</p>{''.join(f'<p>{t}</p>' for t in p['texte'])}</div>
<div class="achat"><a class="bt" href="{wa(msg)}" rel="noopener" target="_blank">{"Commander par" if VENTE else "Plus d'infos par"} WhatsApp</a><a class="bt creux" href="{mail(('Commande ' if VENTE else 'Question ')+p['ref'],msg)}">{"Commander par" if VENTE else "Plus d'infos par"} mail</a></div>
<p class="petit">{"Le message est déjà rempli, vous n'avez qu'à l'envoyer. Je confirme le prix total et le délai avant tout paiement." if VENTE else "Le message est déjà préparé, ajoutez votre question. C'est moi, Philémon, qui réponds."}</p>
<div class="specs"><h2>Caractéristiques</h2><dl>{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in p['specs'])}</dl></div>
<div class="rassure"><p><b>{'Fabrication :</b> à Toulon, à la commande.' if sai else 'Origine :</b> importé par Saileau, expédié de Toulon.'}</p><p><b>Délai :</b> départ sous 1 à 5 jours ouvrés.</p><p><b>Livraison :</b> offerte dès 25 € en France métropolitaine, sinon frais réels annoncés avant paiement.</p><p><b>Vos droits :</b> <a class="lien" href="{u('retractation/')}">14 jours pour changer d'avis</a>, <a class="lien" href="{u('garantie-legale/')}">garantie légale de 2 ans</a>.</p><p><b>Partager la fiche :</b> <a class="lien" href="https://wa.me/?text={quote(lien)}" rel="noopener" target="_blank">WhatsApp</a> ou <a class="lien" href="mailto:?subject={quote(p['nom']+' (Saileau)')}&amp;body={quote(lien)}">mail</a>.</p></div></div></div>
<div class="plus">{''.join(B2)}</div></article>
<section class="s s2"><div class="tete-s"><h2>{em('À voir *aussi*')}</h2></div>{grille(voisins)}</section>"""
    ims=[absu('img/'+og)]+[absu(variantes(k,(1400,))[0][-1][0][len(B):]) for k,_ in p['photos']]
    ldp={'@context':'https://schema.org','@type':'Product','name':_typo(p['nom']),'description':_typo(p['meta']),'sku':p['ref'],'image':ims,'material':dict(map(tuple,p['specs'])).get('Matière'),**({'brand':{'@type':'Brand','name':'Saileau'}} if sai else {}),'url':lien,
      'offers':{'@type':'Offer','url':lien,'price':f"{p['prix']:.2f}",'priceCurrency':'EUR',**({'availability':'https://schema.org/InStock'} if VENTE else {}),'itemCondition':'https://schema.org/NewCondition','seller':{'@id':absu('#saileau'),'@type':'LocalBusiness','name':'Saileau'},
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
    def vue(g,s): return f'<span class="vue{" pleine" if g["pleine"] else ""}" style="--t:.62">{img(g["cle"],g["titre"],(480,900),s)}</span>'
    c=''.join(f'<article class="carte"><a href="{u("conseils/"+k+"/")}">{vue(g,"(max-width:620px) 90vw, (max-width:900px) 44vw, 385px")}<div class="corps"><h2>{g["titre"]}</h2><p class="accroche">{g["resume"]}</p><div class="bas"><span class="voir">Lire le conseil →</span></div></div></a></article>' for k,g in GUIDES.items())
    page('conseils/','Conseils pour régler et équiper votre bateau','Des réponses courtes et techniques sur le rake en wing foil, le choix des plastiques en mer et les anneaux de friction.',f'{tete_p(f,"Le carnet","Conseils *pratiques*","Réglages, choix des matières, entretien du matériel : des réponses courtes, avec les raisons techniques.")}<section class="s court"><div class="articles">{c}</div></section>{bandeau_sm("court")}','conseils/',ld=[ld],prio='0.7')
    for k,g in GUIDES.items():
        f,ld=fil(('conseils/','Conseils'),(None,g['titre'])); t=remplir(open(f'{ICI}/conseils/{k}.html',encoding='utf-8').read(),angles=angles_svg(),vol=figure('wing-foil-vol',"Planche de wing foil en vol au-dessus de l'eau","En vol, la planche ne touche plus l'eau : le foil porte tout."),foil=figure('foil-planche','Foil complet monté sous une planche, posé sur le gravier',"Le foil entier : l'aile avant, le stabilisateur, le mât, et la platine sous la planche."),etrave=figure('etrave','Étrave de catamaran dans les embruns',"À bord, tout prend l'eau, le soleil et les chocs."),montage=figure('foil-cale-montee','Cale de rake montée entre la planche et la platine en carbone','La cale est prise entre la planche et la platine du mât.'))
        lda={'@context':'https://schema.org','@type':'Article','headline':_typo(g['titre']),'description':_typo(g['desc']),'image':absu('img/'+g['og']),'datePublished':g['date'],'dateModified':g['date'],'inLanguage':'fr-FR','author':{'@type':'Person','name':S['nom'],'url':absu('a-propos/')},'publisher':{'@id':absu('#saileau'),'@type':'LocalBusiness','name':'Saileau'},'mainEntityOfPage':absu('conseils/'+k+'/')}
        lies=(groupe('wing-foil') if k.startswith('angle') else [p for p in P if p.get('guide')==k]) or [PAR['cache-ecrou-ridoire-staymaster'],PAR['cale-rake-wing-foil-boitier-us'],PAR['protection-crochet-trapeze']]
        une=f'<figure class="une{"" if g["pleine"] else " studio"}">{img(g["cle"],g["titre"],(480,900),"(max-width:820px) 90vw, 740px",tot=True)}</figure>'
        corps=f"""{tete_p(f,date_fr(g['date']),g['titre'],g['resume'],cls=' etroit')}<article class="article">{une}{t}<p class="petit" style="margin-top:2.4rem">Philémon Savi-Pathier, Saileau</p></article>
<section class="s s2"><div class="tete-s"><h2>{em('Les pièces *concernées*')}</h2></div>{grille(lies[:4],cls=' trois' if len(lies)<4 else '')}</section>"""
        page('conseils/'+k+'/',g['seo'],g['desc'],corps,'conseils/',og=g['og'],ld=[ld,lda],prio='0.6',maj=g['date'],typ='article')

def simple(chemin,titre,desc,lib,actif='-',prio='0.3',fichier=None,**k):
    f,ld=fil((None,lib)); t=remplir(lire(fichier or chemin.strip('/')),fil=f,**k)
    page(chemin,titre,desc,re.sub(r'(?<=>)([^<>]*)\*([^*<>]+)\*([^<>]*)(?=</h[12]>)',r'\1<em>\2</em>\3',t),actif,ld=[ld],prio=prio)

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
    css=open(ICI+'/assets/style.css',encoding='utf-8').read()
    css+=''.join(f'#ph{i}:checked~.grand figure:nth-of-type({i}){{display:block}}#ph{i}:checked~.vignettes label:nth-of-type({i}){{opacity:1;border-color:var(--teal)}}#ph{i}:focus-visible~.vignettes label:nth-of-type({i}){{outline:2px solid var(--teal);outline-offset:3px}}' for i in range(1,2+max(len(p['photos']) for p in P)))
    mini=re.sub(r'\s+',' ',re.sub(r'/\*.*?\*/','',css,flags=re.S)); mini=re.sub(r'\s*([{};,>])\s*',r'\1',mini); mini=re.sub(r':\s+',':',mini).replace(';}','}').strip()
    VCSS=hashlib.md5(mini.encode()).hexdigest()[:8]; open(PUB+'/style.css','w',encoding='utf-8').write(mini); shutil.copytree(ICI+'/assets/polices',PUB+'/polices'); shutil.copyfile(ICI+'/legal/garantie-legale-fr.svg',PUB+'/img/garantie-legale-fr.svg')
    LOGO=logos(); partage('og-saileau.jpg','cale-rake-wing-foil-boitier-us','Accastillage et pièces nautiques sur mesure')
    med=S['mediateur']; M=(f"<p>Médiateur dont relève Saileau : <b>{med['nom']}</b>, {med['adresse']}, <a href=\"{med['site']}\" rel=\"noopener\" target=\"_blank\">{med['site']}</a>.</p>" if med['nom'] else '<p>La liste des médiateurs référencés est publiée sur <a href="https://www.economie.gouv.fr/mediation-conso" rel="noopener" target="_blank">economie.gouv.fr/mediation-conso</a>.</p>')
    IDU=f"<p>Identifiant unique REP, emballages ménagers : {S['idu_emballages']}.</p>" if S['idu_emballages'] else ''
    X=dict(nom=S['nom'],rue=S['rue'],cp=S['cp'],ville=S['ville'],tel=S['tel'],telint=S['tel_intl'],email=S['email'],siret=S['siret'],siren=S['siren'],ape=S['ape'],mediateur=M,idu=IDU,hnom=S['hebergeur']['nom'],hadr=S['hebergeur']['adresse'],htel=S['hebergeur']['tel'],hsite=S['hebergeur']['site'],maj=date_fr(S.get('maj_legale','2026-12-27')))
    accueil(); catalogue()
    L=lambda c,t: f'<a class="lien" href="{u(c)}">{t}</a>'
    rubrique('pieces-catamaran-deriveur/','catamaran','Pièces pour catamaran et dériveur, faites à Toulon','Pièces pour *catamaran et dériveur*','Cache de poulie winch Harken 57C, cache d\'écrou de ridoire, protection de crochet de trapèze. Conçus par un régatier et produits à Toulon.','Trois pièces nées de problèmes rencontrés en régate.','À chaque problème, *sa pièce*',[('Un bout se coince dans la poulie winch',f'Le {L("produits/cache-poulie-winch-harken-57c/","cache pour Harken 57C")} ferme l\'accès et laisse passer l\'écoute de spi.'),('L\'écrou de ridoire déchire les combinaisons',f'Le {L("produits/cache-ecrou-ridoire-staymaster/","cache en TPU")} remplace la pièce métallique d\'origine, sans arête coupante.'),('Le crochet de trapèze marque la coque',f'La {L("produits/protection-crochet-trapeze/","protection souple")} limite les rayures et les accrocs de gelcoat.')],('nacra-spi-rouge',"Nacra 15 sous spi rouge, un équipier au trapèze et la coque au vent en l'air"),f'<p class="intro" style="margin-top:2rem">Pour vos renvois et votre raval mou, voyez aussi les {L("produits/#accastillage","poulies et anneaux de friction")}.</p>'+mur(MUR_CATA,' deux'))
    rubrique('pieces-wing-foil/','wing-foil','Pièces pour wing foil : cales de rake et rondelles','Pièces pour *wing foil*','Cale de rake de 1° à 6° pour boîtier US et rondelles pour vis à tête fraisée M6 et M8. Conçues et produites à Toulon.','De quoi régler l\'angle du foil et bien fixer la platine sur la planche.','Régler, *puis fixer*',[('Régler l\'angle du foil',f'La {L("produits/cale-rake-wing-foil-boitier-us/","cale de rake")} existe de 1° à 6°, au même prix.'),('Choisir le bon angle',f'{L("conseils/angle-rake-wing-foil/","Ce que la cale change au décollage et en vol")}, et comment faire vos essais.'),('Fixer avec des vis à tête fraisée',f'Les {L("produits/rondelle-transition-tete-fraisee-wing-foil/","rondelles M6 et M8")} donnent un appui plat à la vis.')],('wing-foil-vol',"Wing foil en vol : la planche est au-dessus de l'eau, portée par le foil"))
    for p in P: produit(p)
    conseils(); ph='(max-width:900px) 90vw, 560px'
    simple('piece-nautique-sur-mesure/','Pièce nautique sur mesure, devis gratuit sur photo','Pièce de bateau cassée, introuvable ou à adapter ? Envoyez une photo et quelques cotes : devis gratuit, production à Toulon à partir d\'une pièce.','Pièce sur mesure','piece-nautique-sur-mesure/','0.9',bsm=boutons_sm(),photo=img('cache-winch-main','Cache pour poulie winch tenu dans la main, à côté de la poulie équipée',(480,692),ph),wa=wa(MSG_SM),mailsm=mail('Pièce sur mesure',MSG_SM),email=S['email'],exemple=img('realisation-classe-a-avant-apres',"À gauche la pièce blanche d'origine, à droite la pièce neuve en ASA noir",(480,900,1353),ph))
    simple('professionnels/','Petites séries de pièces plastiques pour le nautisme','Chantiers, accastilleurs, clubs et équipes : conception et production de pièces en polymères techniques à Toulon, de la pièce unique à la petite série.','Professionnels','professionnels/','0.9',mailpro=mail('Demande professionnelle',MSG_PRO),wapro=wa(MSG_PRO),tel=S['tel'],telint=S['tel_intl'],email=S['email'],realisations=realisations())
    simple('a-propos/','À propos : des pièces conçues par un régatier','Philémon Savi-Pathier conçoit et produit les pièces Saileau à Toulon. Régatier en catamaran et en wing foil, étudiant en conception mécanique.','À propos','a-propos/','0.6',portrait=img('portrait','Philémon Savi-Pathier prépare un F18 avant une régate à Saint-Barthélemy',(480,900,1400),ph),photo=img('anneau-gorge-rade','Anneau de friction suspendu à un bout devant la rade de Toulon',(480,920),ph),parcours=parcours())
    TC=('Commander et contact : WhatsApp, téléphone, mail','Commander une pièce Saileau ou poser une question : WhatsApp, téléphone 06 17 25 95 70 ou mail. Prix et délai confirmés avant tout paiement.','Commander') if VENTE else ('Contact : WhatsApp, téléphone, mail','Une question sur une pièce Saileau, une pièce à refaire ? WhatsApp, téléphone 06 17 25 95 70 ou mail. Réponse directe de Philémon, à Toulon.','Contact')
    simple('contact/',*TC,'contact/','0.7','commander' if VENTE else 'contact',tel=S['tel'],telint=S['tel_intl'],email=S['email'],wa=wa('Bonjour, '),mailq=mail('Question'),i1=I['sac'],i5=I['loupe'],i6=I['coche'],i2=I['bulle'],i3=I['carte'],i4=I['colis'],reseaux=''.join(f'<a class="bt creux" href="{a}" rel="noopener" target="_blank">{n}</a>' for a,n,_ in reseaux()))
    simple('mentions-legales/','Mentions légales','Éditeur, hébergeur et informations légales du site Saileau.','Mentions légales',**X)
    ENC=open(ICI+'/legal/encadre-garantie.html',encoding='utf-8').read()
    simple('cgv/','Conditions générales de vente','Prix, commande, livraison, rétractation, garanties et litiges : les conditions de vente de Saileau.','Conditions générales de vente',encadre=ENC,**X)
    FORM=f"À l'attention de {S['nom']} EI (Saileau), {S['rue']}, {S['cp']} {S['ville']}, France, {S['email']} :\n\nJe vous notifie par la présente ma rétractation du contrat portant sur la vente du bien ci-dessous :\n\nProduit et référence : \nCommandé le : \nReçu le : \n\nNom et prénom : \nAdresse : \nE-mail pour l'accusé de réception : \n\nDate : "
    simple('retractation/','Rétractation : renoncer à une commande','Vous avez 14 jours pour changer d\'avis. Délai, retour, remboursement et formulaire de rétractation Saileau.','Droit de rétractation',mailr=mail('Rétractation',FORM),war=wa(FORM),**X)
    simple('garantie-legale/','Garantie légale de conformité de 2 ans','La notice européenne sur la garantie légale de conformité, et comment la faire jouer auprès de Saileau.','Garantie légale',notice=u('img/garantie-legale-fr.svg'),**X)
    simple('confidentialite/','Données personnelles','Ce que Saileau fait de vos données : pas de cookie, pas de suivi, seulement les informations utiles à votre commande.','Données personnelles',**X)
    page('404.html','Page introuvable','Cette page n\'existe pas.',tete_p('','Erreur 404','Cette page n\'existe pas, *ou plus*','Le lien est peut-être ancien. Les produits et le contact sont ici.',f'<div class="bts"><a class="bt" href="{u("produits/")}">Voir les produits</a><a class="bt creux" href="{u("contact/")}">Me contacter</a></div>')+'<div style="height:14vh"></div>',plan=False)
    for a,n in (('commander/','contact/'),('actualites/','conseils/'),('actualites/01-quel-angle-de-rake-wing-foil/','conseils/angle-rake-wing-foil/'),('actualites/saileau-championnat-france-jeunes-martigues-2026/','a-propos/'),('produits/piece-sur-mesure-impression-3d/','piece-nautique-sur-mesure/')): renvoi(a,n)
    x='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'+''.join(f'<url><loc>{l}</loc><lastmod>{m}</lastmod>'+''.join(f'<image:image><image:loc>{i}</image:loc></image:image>' for i in ims)+'</url>\n' for l,_,m,ims in PAGES)+'</urlset>\n'
    open(PUB+'/sitemap.xml','w',encoding='utf-8').write(x); open(PUB+'/robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: {absu("sitemap.xml")}\n'); open(PUB+'/.nojekyll','w').write('')
    controles(); json.dump(VU,open(DATES,'w'),indent=0,sort_keys=True)
    n=sum(len(F) for _,_,F in os.walk(PUB)); t=sum(os.path.getsize(os.path.join(r,x)) for r,_,F in os.walk(PUB) for x in F); print(f'{len(PAGES)} pages, {n} fichiers, {t/1e6:.1f} Mo')
