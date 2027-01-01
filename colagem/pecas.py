"""Assa as peças de papel: foto recortada, cartão de foto e ícone viram PNG/WebP com borda rasgada e sombra (3 variações)."""
import os,sys,json,subprocess,numpy as np
from PIL import Image, ImageFilter, ImageOps
from scipy import ndimage as nd
from multiprocessing import Pool
OUT='public/bk'; os.makedirs(OUT,exist_ok=True)
CREME=(251,245,230); TINTA=(30,27,34)
PAL={k:tuple(int(v[i:i+2],16) for i in (1,3,5)) for k,v in dict(papel="#EFE5CF",creme="#FBF5E6",tinta="#1E1B22",tomate="#E5432D",verde="#17605A",ceu="#A9CFD0",rosa="#F0B7A4",azul="#26406B",cinza="#B9B1A0",pele="#C98F68",pele2="#8A5A3C",mostarda="#D9973A").items()}
def lab(rgb):
    c=np.asarray(rgb,float)/255; c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92)
    x=c@np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]).T/np.array([.9505,1,1.089]); f=np.where(x>.008856,np.cbrt(x),7.787*x+16/116)
    return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def reticula(h,w,p=7,ang=45):
    y,x=np.mgrid[0:h,0:w].astype(float); a=np.deg2rad(ang); u=(x*np.cos(a)+y*np.sin(a))*2*np.pi/p; v=(-x*np.sin(a)+y*np.cos(a))*2*np.pi/p
    return (np.cos(u)+np.cos(v))/4+.5
def foto_tom(im,cor=TINTA,luz=CREME,p=6,forca=.55,contraste=1.0):
    g=ImageOps.autocontrast(im.convert('L'),cutoff=1); g=np.asarray(g.filter(ImageFilter.UnsharpMask(3,80,2)),float)/255
    g=np.clip((g-.5)*1.15*contraste+.56,0,1); r=reticula(*g.shape,p=p); dot=(g>r*.82+.06)*1.0; dot=nd.gaussian_filter(dot,.6)
    t=np.clip(g*(1-forca)+dot*forca,0,1)[...,None]
    return (np.array(cor)*(1-t)+np.array(luz)*t).astype(np.uint8)
def assa(nome,rgb,a,borda=11,des=8,qual=88):
    m=40; h,w=a.shape; R=np.zeros((h+2*m,w+2*m,3),np.uint8); A=np.zeros((h+2*m,w+2*m)); R[m:-m,m:-m]=rgb; A[m:-m,m:-m]=a
    H,W=A.shape; dist=nd.distance_transform_edt(A<.5)
    for s in range(3):
        rng=np.random.default_rng(s+7*len(nome)); n=nd.zoom(rng.normal(0,1,(H//14+3,W//14+3)),14,order=1)[:H,:W]*.5+nd.zoom(rng.normal(0,1,(H//5+3,W//5+3)),5,order=1)[:H,:W]*.28
        b=np.clip(borda+n*des*.55-dist,0,1); som=nd.gaussian_filter(np.roll(np.roll(b,13,0),9,1),5)*.42
        al=b+(1-b)*som; c=np.array(CREME)*b[...,None]+np.array([20,15,20])*(1-b[...,None])*(som[...,None]>0)
        aa=A[...,None]*b[...,None]; c=np.where(al[...,None]>0,(np.array(CREME)*(b[...,None]-aa)+R*aa+np.array([20,15,20])*((1-b)*som)[...,None])/np.maximum(al[...,None],1e-3),0)
        Image.fromarray(np.dstack([np.clip(c,0,255),al*255]).astype(np.uint8),'RGBA').save(f'{OUT}/{nome}-{s}.webp',quality=qual,method=2)
    return nome,(W,H)
def icone(arg):
    nome,arq=arg; im=Image.open(arq).convert('RGBA'); x=np.asarray(im,float); a=x[...,3]/255; rgb=x[...,:3]
    ks=[k for k in PAL if not(k=='cinza' and 0)]; P=np.array([PAL[k] for k in ks]); q=(rgb//4*4).reshape(-1,3); u,inv=np.unique(q,axis=0,return_inverse=True)
    d=((lab(u)[:,None]-lab(P)[None])**2*np.array([.7,1,1])).sum(-1); c=P[d.argmin(1)][inv.reshape(-1)].reshape(rgb.shape).astype(float)
    for i in range(3): c[...,i]=nd.gaussian_filter(c[...,i],.8)
    h,w=a.shape; ys,xs=np.where(a>.5); g=np.clip((np.mgrid[0:h,0:w][1]-xs.mean())/(np.ptp(xs)/2),0,1); r=reticula(h,w,p=13); s=((1-r)<g*.62)*.26*(g>.05); c=c*(1-s[...,None])+np.array(TINTA)*s[...,None]
    y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    return assa(nome,c[y0:y1,x0:x1],a[y0:y1,x0:x1],borda=13)
def recorte(arg):
    nome,arq,o=arg; import onnxruntime as ort
    im=Image.open(arq).convert('RGB'); 
    if o.get('crop'): im=im.crop([int(v*k) for v,k in zip(o['crop'],im.size*2)])
    k=o.get('alt',900)/im.height; 
    if o.get('flip'): im=ImageOps.mirror(im)
    so=ort.SessionOptions(); so.intra_op_num_threads=1; ss=ort.InferenceSession('modelos/isnet-general-use.onnx',so)
    t=np.asarray(im.resize((1024,1024),Image.LANCZOS),np.float32)/255-.5; y=ss.run(None,{ss.get_inputs()[0].name:t.transpose(2,0,1)[None]})[0][0,0]; y=(y-y.min())/(np.ptp(y)+1e-6)
    im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS); a=np.asarray(Image.fromarray((y*255).astype(np.uint8)).resize(im.size,Image.BICUBIC),float)/255
    b=nd.binary_closing(a>.5,iterations=6); b=nd.binary_opening(b,iterations=3); l,n=nd.label(b)
    if n>1: z=nd.sum(b,l,range(1,n+1)); b=np.isin(l,[i+1 for i,v in enumerate(z) if v>z.max()*o.get('min',.08)])
    b=nd.binary_fill_holes(b) if o.get('cheio',1) else b; b=nd.gaussian_filter(b.astype(float),2.5)>.5; a=nd.gaussian_filter(b.astype(float),.8)
    rgb=foto_tom(im,contraste=o.get('c',1.0)); ys,xs=np.where(b); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    return assa('r_'+nome,rgb[y0:y1,x0:x1],a[y0:y1,x0:x1])
def cartao(arg):
    nome,arq,o=arg; im=Image.open(arq).convert('RGB')
    if o.get('crop'): im=im.crop([int(v*k) for v,k in zip(o['crop'],im.size*2)])
    k=o.get('larg',1100)/im.width; im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS); rgb=foto_tom(im,contraste=o.get('c',1.0),cor=PAL[o.get('cor','tinta')])
    h,w,_=rgb.shape; return assa('f_'+nome,rgb,np.ones((h,w)),borda=20,des=9)
def pronta(nome):   # objeto em meio-tom já pronto (prontas/p_*.webp): só ganha a borda rasgada e a sombra
    im=np.asarray(Image.open(f'prontas/{nome}.webp').convert('RGBA'),float); return assa(nome,im[...,:3].astype(np.uint8),im[...,3]/255,borda=3 if nome=='p_jornal' else 5,des=3)
if __name__=='__main__':
    L=json.load(open(sys.argv[1])); tam=json.load(open('public/bk/tam.json')) if os.path.exists('public/bk/tam.json') else {}
    if L.get('icones'):
        os.makedirs('tmpi',exist_ok=True); json.dump(L['icones'],open('tmpi/l.json','w')); subprocess.run(['node','icones.mjs'],check=True)
    with Pool(4) as p:
        for f,xs in ((icone,[(n,f'tmpi/{n}.png') for n in L.get('icones',{})]),(recorte,[(n,f'fotos/{o.get("de",n)}.png',o) for n,o in L.get('recortes',{}).items()]),(cartao,[(n,f'fotos/{o.get("de",n)}.png',o) for n,o in L.get('cartoes',{}).items()])):
            for n,t in p.imap_unordered(f,xs): tam[n]=t
        for n,t in p.imap_unordered(pronta,L.get('prontas',[])): tam[n]=t
    if L.get('mao'):
        im=Image.open('public/mao_r.png').convert('RGBA'); im=im.crop(im.getbbox()); im.thumbnail((900,900)); x=np.asarray(im); tam['k_mao']=assa('k_mao',x[...,:3],x[...,3]/255.)[1]
    json.dump(tam,open('public/bk/tam.json','w')); print(len(tam))
