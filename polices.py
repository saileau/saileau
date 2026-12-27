"""Prépare les polices du site (sous-ensembles woff2 servis par le site, aucun appel à Google Fonts).
Outfit pour le texte, Cormorant Garamond pour les titres, les prix et le logo. Licence SIL OFL (fonts/OFL.txt)."""
import os
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
ICI=os.path.dirname(os.path.abspath(__file__)); D=ICI+'/assets/polices'; os.makedirs(D,exist_ok=True)
TXT=set(range(0x20,0x7f))|set(range(0xa0,0x100))|{0x152,0x153,0x178,0x2009,0x202f,0x2013,0x2014,0x2018,0x2019,0x201c,0x201d,0x2026,0x2039,0x203a,0x20ac,0x2190,0x2192,0x2212,0x3bc}
for src,nom,axes in (('Outfit_wght.ttf','outfit',(300,600)),('CormorantGaramond_wght.ttf','cormorant',(300,600)),('CormorantGaramond-Italic_wght.ttf','cormorant-italique',(300,400))):
    f=instancer.instantiateVariableFont(TTFont(f'{ICI}/fonts/{src}'),{'wght':axes})
    c=f.getBestCmap(); fine=c.get(0x2009) or c[0x20]
    for t in f['cmap'].tables:
        if t.isUnicode(): t.cmap.setdefault(0x202f,fine)          # espace fine insécable de la ponctuation française
    g=f['gvar']; v=dict((n,g.variations[n]) for n in f.getGlyphOrder() if n in g.variations.keys()); g.variations={n:v.get(n,[]) for n in f.getGlyphOrder()}
    o=subset.Options(); o.flavor='woff2'; o.layout_features=['kern','liga','calt','ccmp','locl','lnum','mark','mkmk','case']; o.name_IDs=[1,2,13,14]; o.hinting=False
    s=subset.Subsetter(o); s.populate(unicodes=TXT); s.subset(f); f.flavor='woff2'; f.save(f'{D}/{nom}.woff2'); print(nom,os.path.getsize(f'{D}/{nom}.woff2'))
