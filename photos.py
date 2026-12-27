"""Traitement des photos Saileau : redressement, fond blanc régulier, détourage des pièces (avec leur ombre)."""
import sys, os, cv2, numpy as np
ICI=os.path.dirname(os.path.abspath(__file__)); SRC=ICI+'/photos/'; SORTIE=ICI+'/pieces/'; BL=250.0
MODELE=os.environ.get('ISNET','/tmp/isnet.onnx')   # https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx

def ouvrir(nom, rot=0):
    im=cv2.imread(SRC+nom+'.jpg')
    return {0:im,90:cv2.rotate(im,cv2.ROTATE_90_COUNTERCLOCKWISE),-90:cv2.rotate(im,cv2.ROTATE_90_CLOCKWISE)}[rot]

def redresse(im, deg):
    h,w=im.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),deg,1); return cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)

def fond_blanc(im, ordre=3, seuil=0.72, blanc=BL, it=6):
    """Estime l'éclairage du fond (surface polynomiale) et divise : fond blanc régulier, ombres naturelles gardées."""
    h,w=im.shape[:2]; k=360/max(h,w); s=cv2.resize(im,(int(w*k),int(h*k)),interpolation=cv2.INTER_AREA).astype(np.float32)
    H,W=s.shape[:2]; y,x=np.mgrid[0:H,0:W].astype(np.float32); x=x/W*2-1; y=y/H*2-1
    A=np.stack([x**i*y**j for i in range(ordre+1) for j in range(ordre+1-i)],-1).reshape(H*W,-1); lum=s.mean(2)
    m=cv2.erode((lum>np.percentile(lum,60)*seuil).astype(np.uint8),np.ones((5,5),np.uint8))>0
    for _ in range(it):
        C=np.stack([np.linalg.lstsq(A[m.ravel()],s[...,c][m],rcond=None)[0] for c in range(3)],-1); B=(A@C).reshape(H,W,3); r=lum-B.mean(2)
        m2=cv2.erode(((r>-6)&(r<14)).astype(np.uint8),np.ones((3,3),np.uint8))>0
        if m2.sum()<0.05*H*W: break
        m=m2
    return (im.astype(np.float32)/cv2.resize(B,(w,h),interpolation=cv2.INTER_CUBIC).clip(40,255)*blanc).clip(0,255)

_S=None
def matte(bgr):
    global _S
    import onnxruntime as ort
    if _S is None: _S=ort.InferenceSession(MODELE,providers=['CPUExecutionProvider'])
    h,w=bgr.shape[:2]; x=cv2.resize(bgr[...,::-1].astype(np.float32),(1024,1024)); x=x/x.max()-.5
    y=_S.run(None,{_S.get_inputs()[0].name:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]; y=(y-y.min())/(y.max()-y.min()+1e-6)
    return cv2.resize(y,(w,h)).clip(0,1)

def _lisse(v,a,b):
    t=((v-a)/(b-a)).clip(0,1); return t*t*(3-2*t)

def piece(nom, rot=0, plein=0.5, pres=(40,190), garde=None, sans_ombre=None, ombre=None, force=1.0, bruit=0.03, noir=False, opaque=None, flou=4, fin=None, sn=(.10,.40)):
    """Renvoie une image BGRA : pièce détourée + ombre du fond blanc.
    Polygones en coordonnées relatives : garde (zone conservée), sans_ombre, opaque (métal clair à garder plein).
    noir=True : les trous d'une pièce noire redeviennent transparents."""
    im=ouvrir(nom,rot); h,w=im.shape[:2]
    def poly(ps, f=None):
        z=np.zeros((h,w),np.uint8)
        for p in ps: cv2.fillPoly(z,[(np.array(p)*[w,h]).astype(np.int32)],255,cv2.LINE_AA)
        f=flou if f is None else f
        return (cv2.GaussianBlur(z,(0,0),f) if f else z).astype(np.float32)/255
    if ombre is None:
        F=fond_blanc(im); M=matte(F)
        if garde: M=M*poly(garde)
        a=((1-F.min(2)/BL)-bruit).clip(0,1)/(1-bruit)*force
        d=cv2.distanceTransform((M<plein).astype(np.uint8),cv2.DIST_L2,5); prox=(1-(d-pres[0])/(pres[1]-pres[0])).clip(0,1); a*=prox*prox*(3-2*prox)
        if garde: a*=poly(garde)
        if sans_ombre: a*=1-poly(sans_ombre)
        yy,xx=np.mgrid[0:h,0:w]; bord=np.minimum.reduce([xx,yy,w-1-xx,h-1-yy]).astype(np.float32); a*=_lisse(bord,2,.12*min(h,w))   # l'ombre s'efface avant le bord
        Mp=((M-.12)/.76).clip(0,1)
        if noir: sat=(F.max(2)-F.min(2))/255; Mp=Mp*np.maximum(_lisse(1-F.min(2)/BL,*sn),_lisse(sat,.07,.17))
        if opaque: Mp=np.maximum(Mp,poly(opaque,6))
        A=np.maximum(a,Mp); C=((F-(1-A[...,None])*BL)/np.maximum(A[...,None],.02)).clip(0,255)
        C=np.where(Mp[...,None]>.98,F,C)
        g=C.mean(2,keepdims=True); k=.72*(1-_lisse(g,70,170)); C=C*(1-k)+g*k*.97                              # noirs neutres
    else:
        M=matte(im); M=M*poly(garde) if garde else M; A=((M-.18)/.7).clip(0,1); C=im.astype(np.float32)
        g=C.mean(2,keepdims=True); C=(g*.55+C*.45)*.96            # neutralise les reflets du bois
        s=np.zeros((h,w),np.float32)
        for cx,cy,rx,ry,f in ombre:
            e=np.zeros((h,w),np.float32); cv2.ellipse(e,((cx*w,cy*h),(2*rx*w,2*ry*h),0),1,-1); s=np.maximum(s,cv2.GaussianBlur(e,(0,0),max(3,ry*h*.8))*f)
        T=A+(1-A)*s; C=C*(A/np.maximum(T,1e-3))[...,None]; A=T
    # contours : la couleur du bord vient de l'intérieur de la pièce, pour éviter un liseré clair
    Z=Mp if ombre is None else ((M-.18)/.7).clip(0,1)
    noyau=cv2.erode((Z>.97).astype(np.uint8),np.ones((5,5),np.uint8)); dist,lab=cv2.distanceTransformWithLabels(1-noyau,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    ys,xs=np.where(noyau>0); lut=np.zeros((lab.max()+1,2),np.int32); lut[lab[ys,xs]]=np.stack([ys,xs],1); pr=lut[lab]; bord=(noyau==0)&(Z>.03)&(dist<9)
    C=C.copy(); base=C[pr[...,0],pr[...,1]]; C[bord]=base[bord]
    if ombre is not None: C[bord]*=(Z/np.maximum(A,1e-3))[bord][:,None].clip(0,1)
    if fin: x0,y0,dg=fin; t=np.deg2rad(dg); yy,xx=np.mgrid[0:h,0:w]; A=A*(1-_lisse((xx-x0*w)*np.cos(t)-(yy-y0*h)*np.sin(t),-1,1.5))
    out=np.dstack([C,A*255]).clip(0,255).astype(np.uint8)
    ys,xs=np.where(A>.05); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max(); p=6
    return out[max(0,y0-p):y1+p,max(0,x0-p):x1+p]

PIECES={
 'anneau-friction-20mm':dict(nom='anneau-friction-20mm-2',rot=90),
 'anneau-friction-gorge-10x7mm':dict(nom='anneau-friction-gorge-10x7mm-3',rot=90,fin=(.022,.515,168),opaque=[
    [(.595,.455),(.61,.432),(.65,.415),(.74,.406),(.83,.418),(.875,.44),(.887,.465),(.875,.492),(.85,.512),(.855,.57),(.80,.592),(.74,.588),(.70,.55),(.62,.515),(.60,.485)],
    [(.16,.545),(.30,.555),(.325,.565),(.30,.61),(.27,.625),(.20,.605)]]),
 'cache-ecrou-ridoire-staymaster':dict(nom='cache-ecrou-ridoire-staymaster-1',noir=True,sn=(.04,.20)),
 'cache-ecrou-ridoire-corde':dict(nom='cache-ecrou-ridoire-staymaster-3',rot=90,noir=True),
 'cale-rake-wing-foil-boitier-us':dict(nom='cale-rake-wing-foil-boitier-us-4',pres=(6,46),flou=1.2,noir=True,garde=[[
    (.085,.40),(.12,.375),(.20,.345),(.27,.32),(.45,.262),(.58,.226),(.62,.212),(.655,.2085),(.672,.206),(.690,.2075),(.70,.2127),(.72,.2242),(.74,.2355),(.76,.247),(.78,.262),
    (.80,.283),(.83,.32),(.87,.376),(.90,.416),(.915,.436),(.925,.462),(.926,.49),(.93,.53),(.90,.575),(.70,.64),(.45,.74),(.27,.81),(.16,.82),(.13,.79),(.135,.74),(.09,.45)]]),
 'cle-serrage-vis-gopro':dict(nom='cle-serrage-vis-gopro-4',rot=90,sans_ombre=[[(0,.8),(1,.8),(1,1),(0,1)]]),
 'poulie-16mm-bout-5mm':dict(nom='poulie-16mm-bout-5mm-4',rot=90),
 'protection-crochet-trapeze':dict(nom='protection-crochet-trapeze-1',rot=90,opaque=[
    [(.468,.81),(.50,.745),(.545,.70),(.60,.672),(.66,.66),(.74,.657),(.74,.668),(.66,.675),(.60,.69),(.55,.73),(.515,.775),(.495,.83),(.476,.835)]]),
 'sifflet-plat':dict(nom='sifflet-plat-1',rot=90,noir=True,fin=(.975,.482,22)),
 'rondelle-transition-tete-fraisee-wing-foil':dict(nom='rondelle-transition-tete-fraisee-wing-foil-2-1',noir=True,opaque=[
    [(.265,.74),(.275,.655),(.300,.600),(.318,.605),(.335,.665),(.44,.70),(.598,.768),(.602,.79),(.585,.865),(.565,.87),(.44,.80),(.335,.755),(.305,.785),(.275,.785)],
    [(.682,.17),(.688,.132),(.72,.124),(.752,.132),(.756,.17),(.747,.485),(.715,.492),(.678,.485)]]),
 'cache-poulie-winch-harken-57c':dict(nom='cache-poulie-winch-harken-57c-2',garde=[[(0,.42),(1,.42),(1,.78),(0,.78)]],ombre=[(.30,.688,.16,.011,.62),(.74,.708,.10,.010,.62)]),
}
if __name__=='__main__':
    os.makedirs(SORTIE,exist_ok=True); choix=sys.argv[1:] or PIECES
    for k in choix:
        o=piece(**PIECES[k]); cv2.imwrite(SORTIE+k+'.webp',o,[cv2.IMWRITE_WEBP_QUALITY,101]); print(k,o.shape)
