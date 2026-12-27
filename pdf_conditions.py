"""PDF à joindre à chaque confirmation de commande : conditions de vente, rétractation avec formulaire, notice de garantie légale.
Lancer build.py avant. Résultat : ../Conditions de vente Saileau.pdf"""
import os, re, tempfile
from playwright.sync_api import sync_playwright
ICI=os.path.dirname(os.path.abspath(__file__)); P=os.path.normpath(ICI+'/../public')+'/'; PDF=os.path.normpath(ICI+'/../Conditions de vente Saileau.pdf'); DOC=tempfile.gettempdir()+'/conditions.html'
def main(f):
    s=open(P+f+'/index.html',encoding='utf-8').read(); s=re.search(r'<main id="contenu">(.*?)</main>',s,re.S).group(1)
    s=re.sub(r'(?s)<nav class="fil".*?</nav>','',s).replace('href="/saileau/','href="https://saileau.github.io/saileau/')
    return re.sub(r'\b([LDR]\.\s?\d+-\d+)',r'<span style="white-space:nowrap">\1</span>',s)
cgv,ret=main('cgv'),main('retractation')
logo=open(P+'img/logo.svg',encoding='utf-8').read().replace('<svg ','<svg class="logo" ')
notice=open(P+'img/garantie-legale-fr.svg',encoding='utf-8').read(); notice=notice[notice.index('<svg'):]
open(DOC,'w',encoding='utf-8').write(f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Conditions de vente Saileau</title><style>
@font-face{{font-family:T;src:url("file://{P}polices/archivo-titre.woff2")}}
@font-face{{font-family:A;font-weight:400 700;src:url("file://{P}polices/archivo-texte.woff2")}}
@page{{size:A4;margin:17mm 18mm 18mm}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font:400 10.6pt/1.48 A,sans-serif;color:#07111F}}
.logo{{height:9mm;display:block;margin-bottom:9mm}}
h1{{font:20pt/1.15 T;margin-bottom:5mm}}h2{{font:12.5pt/1.25 T;margin:6.5mm 0 2mm;break-after:avoid}}h3{{font:11pt/1.3 T;margin:4mm 0 1mm;break-after:avoid}}
p,li{{orphans:3;widows:3}}p{{margin-bottom:2mm}}ul,ol{{padding-left:5mm;margin-bottom:2mm}}
a{{color:inherit;text-decoration:underline;text-decoration-color:#3DBDCC;text-underline-offset:2px}}b{{font-weight:650}}
.chap{{break-before:page}}
.essentiel{{background:#3DBDCC;padding:4mm 5mm}}
.bts{{display:block;margin:3mm 0}}.bts a{{display:block;font-weight:650}}
.notice{{break-before:page;display:flex;justify-content:center;align-items:center;height:255mm}}.notice svg{{height:255mm;width:auto;max-width:100%}}
.cadre{{background:#EAF3F5;padding:5mm 6mm;margin-bottom:4mm;-webkit-box-decoration-break:clone;box-decoration-break:clone}}.cadre.eau{{background:#3DBDCC;padding:4mm 5mm;margin-bottom:4mm}}.cadre.eau p{{margin:0}}.chapo{{font-size:11.5pt;margin-bottom:3mm}}.petit{{font-size:9.5pt;color:#46535F;margin-top:6mm!important}}.r .cadre{{break-inside:avoid}}.r .cadre p{{margin-bottom:8mm}}.r .cadre p:nth-child(-n+3){{margin-bottom:3mm}}.r .cadre p:nth-child(3){{margin-bottom:12mm}}.liste{{list-style:none;padding:0}}.liste li{{padding-left:4mm;position:relative}}.liste li::before{{content:"";position:absolute;left:0;top:2mm;width:1.6mm;height:1.6mm;background:#3DBDCC;border-radius:50%}}</style></head><body>{logo}<div class="c">{cgv}</div><div class="chap r">{ret}</div><div class="notice">{notice}</div></body></html>''')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=next((c for c in ('/usr/bin/google-chrome','/usr/bin/chromium') if os.path.exists(c)),None),args=['--no-sandbox','--allow-file-access-from-files']); pg=b.new_page(); pg.goto('file://'+DOC); pg.wait_for_timeout(600); pg.evaluate('document.fonts.ready')
    pg.pdf(path=PDF,prefer_css_page_size=True,print_background=True,tagged=True); b.close()
