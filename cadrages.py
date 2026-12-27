"""Photos affichées sur les fiches : (source, rotation, fond blanc ?, cadre x0,x1,y0,y1, redressement en degrés)."""
import sys, os, cv2, numpy as np; sys.dont_write_bytecode=True
from photos import ouvrir, fond_blanc, redresse, ICI
SORTIE=ICI+'/vues/'
R='rondelle-transition-tete-fraisee-wing-foil-'
VUES={
 'cale-rake-profil':('cale-rake-wing-foil-boitier-us-1',0,1,(.02,1,0,.80),0),
 'cale-rake-avant':('cale-rake-wing-foil-boitier-us-2',0,1,(0,1,.02,.66),0),
 'cale-rake-ensemble':('cale-rake-wing-foil-boitier-us-3',0,1,(.02,.98,0,.86),0),
 'cale-rake-dessus':('cale-rake-wing-foil-boitier-us-5',90,1,(.17,.83,.17,.88),-1.0),
 'cache-ridoire-paire':('cache-ecrou-ridoire-staymaster-2',0,1,(.05,.95,.36,.80),0),
 'cache-ridoire-lot':('cache-ecrou-ridoire-staymaster-3',90,1,(.06,.94,.30,.80),0),
 'cache-winch-monte':('cache-poulie-winch-harken-57c-1',0,0,(0,1,.27,.90),0),
 'cache-winch-detail':('cache-poulie-winch-harken-57c-3',0,0,(0,1,.25,.90),0),
 'cache-winch-dessus':('cache-poulie-winch-harken-57c-4',0,0,(.08,.92,.15,.73),0),
 'cache-winch-main':('cache-poulie-winch-harken-57c-5',0,0,(.0,.88,.27,.84),0),
 'cle-gopro-montee':('cle-serrage-vis-gopro-1',0,1,(.20,1,.34,.76),0),
 'cle-gopro-plat':('cle-serrage-vis-gopro-2',0,1,(.17,.77,.25,.83),0),
 'cle-gopro-face':('cle-serrage-vis-gopro-3',0,1,(.14,.76,.10,.77),0),
 'poulies-table':('poulie-16mm-bout-5mm-1',0,0,(.0,.92,.27,.67),0),
 'poulies-dessus':('poulie-16mm-bout-5mm-3',0,0,(.08,.78,.34,.66),0),
 'anneau-gorge-rade':('anneau-friction-gorge-10x7mm-1',0,0,(0,1,.12,1),0),
 'anneaux-montage':('anneau-friction-gorge-10x7mm-2',0,0,(0,1,0,.98),0),
 'anneaux-simples':('anneau-friction-20mm-1',0,0,(.20,.76,.44,.92),0),
 'rondelle-m6-standard':(R+'1-1',0,1,(.10,.92,.28,.80),0),
 'rondelle-m6-standard-montee':(R+'1-2',0,0,(0,1,.10,.86),0),
 'rondelle-m6-allongee-montee':(R+'2-2',0,0,(0,1,.12,.82),0),
 'rondelle-m6-allongee-platine':(R+'2-4',0,0,(0,1,.02,1),0),
 'rondelle-m8-standard':(R+'3-1',0,1,(.03,.93,.355,.89),0),
 'rondelle-m8-standard-montee':(R+'3-2',0,0,(0,1,.14,.92),0),
 # la voile
 'nacra-spi-bleu':('voile-nacra-spi-bleu',0,0,(0,1,0,1),0),
 'nacra-spi-rouge':('voile-nacra-spi-rouge',0,0,(.06,.94,.0,.88),0),
 'nacra-toulon':('voile-nacra-toulon',0,0,(0,1,.05,.80),0),
 'wing-foil-vol':('voile-wing-foil',0,0,(.02,.98,.04,1),0),
 'foil-cale-montee':('voile-foil-cale',0,0,(0,1,.33,.60),0),
 'foil-planche':('voile-foil-planche',0,0,(0,1,.47,.84),0),
 'plage-saint-barth':('voile-saint-barth',0,0,(0,1,.44,.86),0),
 'lac-spi-rouge':('voile-lac-spi-rouge',0,0,(0,1,0,1),0),
 'trapeze':('voile-trapeze',0,0,(0,1,0,1),0),
 'rappel':('voile-rappel',0,0,(0,1,0,1),0),
 'vue-du-ciel':('voile-vue-du-ciel',0,0,(0,1,0,1),0),
 'f18-trapeze':('voile-f18-trapeze',0,0,(0,1,0,1),0),
 'f18-spi':('voile-f18-spi',0,0,(0,1,0,1),0),
 'f18-falaise':('voile-f18-falaise',0,0,(0,1,0,1),0),
 'flotte-haut':('voile-flotte-haut',0,0,(0,1,0,1),0),
 'flotte':('voile-flotte',0,0,(0,1,0,1),0),
 'portrait':('voile-portrait',0,0,(0,1,0,1),0),
 'etrave':('voile-etrave',0,0,(0,1,.57,1),0),
 # les réalisations (photos des publications Instagram, dessins retirés)
 'realisation-hobie-cat':('realisation-hobie-cat',0,0,(0,1,.38,.96),0),
 'realisation-trophees-duc-albe':('realisation-trophees-duc-albe',0,0,(0,1,.31,.90),0),
 'realisation-classe-a':('realisation-classe-a',0,0,(.13,.91,.486,.94),0),
 'realisation-classe-a-avant-apres':('realisation-classe-a-avant-apres',0,0,(.03,.97,.27,.56),0),
 'realisation-f18-goodall':('realisation-f18-goodall',0,0,(.05,.97,.30,.76),0),
 'realisation-girouette-hobie-16':('realisation-girouette-hobie-16',0,0,(0,1,.30,.86),0),
 'realisation-support-gopro':('realisation-support-gopro',0,0,(0,.80,.30,.71),0),
}
def _neutre(F):
    g=F.mean(2,keepdims=True); t=((g-70)/100).clip(0,1); k=.7*(1-t*t*(3-2*t)); return (F*(1-k)+g*k).clip(0,255).astype(np.uint8)
def vue(nom,rot,blanc,cadre,deg):
    im=ouvrir(nom,rot); im=_neutre(fond_blanc(im)) if blanc else im
    if deg: im=redresse(im,deg)
    h,w=im.shape[:2]; x0,x1,y0,y1=cadre; return im[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
if __name__=='__main__':
    os.makedirs(SORTIE,exist_ok=True)
    for k in (sys.argv[1:] or VUES): cv2.imwrite(SORTIE+k+'.webp',vue(*VUES[k]),[cv2.IMWRITE_WEBP_QUALITY,94])
