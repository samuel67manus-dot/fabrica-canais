"""Mede cada fundo (horizonte, luz, cor) e recorta o que passa na frente do personagem. Rode dentro de render/ ao acrescentar um fundo:
ponha o horizonte em H (fração da altura onde o chão encontra o fundo). Precisa de opencv-python e numpy."""
import cv2,json,glob,os,numpy as np
B='public/fundos/orbita/'
H=dict(aldeia_mali=.66,aldeia_medieval=.69,amazonia=.57,arena=.5,babilonia=.72,bazar=.62,biblioteca=.62,bosque=.75,canion=.62,capim=.63,castelo=.68,caverna=.7,cerca=.68,ceu=.85,chao=.38,china_montanha=.85,china_palacio=.7,clareira=.8,colina_verde=.7,deserto=.7,deserto_sol=.68,estrada=.48,floresta_russa=.68,forja=.74,fundo_mar=.62,galinheiro=.72,japao_rio=.48,japao_sala=.74,japao_vila=.68,labirinto=.66,lago_andes=.58,mar=.55,mata=.72,morro=.62,navio=.58,nevada=.58,nilo=.57,nuvens=.72,palacio_grego=.68,pampa=.57,penhasco=.55,pinheiros=.75,ponte=.68,praia=.63,quarto=.74,redacao=.74,rio=.6,rua=.66,salao_nordico=.7,savana=.68,templo_egito=.75,templo_grego=.76,terreiro=.72,vale_andes=.6,varanda=.75,vila=.63,vila_grega=.72,
  # cenários pintados em código dos canais de fatos (pintar_cenarios.py)
  ss_laboratorio=.68,ss_espaco=.64,ss_salar=.6,ss_gelo=.6,ss_estadio=.62,ss_cidade=.7,mt_sala_mapas=.72,mt_fronteira=.62,mt_vila=.66,mt_ilha=.58,mt_montanha=.62,ptm_maquina=.7,ptm_armazem=.72,ptm_lanchonete=.7,ptm_mercado=.66,ptm_cofre=.7,mb_quarto=.72,mb_auditorio=.7,mb_palco=.68,mb_cerebro=.66,mb_rua=.66)
LADO=dict(mb_quarto=1,ptm_cofre=1,mt_ilha=-1,ss_cidade=-1,mt_vila=1,biblioteca=1,forja=-1,japao_sala=-1,japao_vila=-1,mata=-1,quarto=-1,redacao=-1,varanda=1,templo_egito=-1,templo_grego=-1,vila=-1)
# recortes: base (onde o objeto toca o chão, fração da altura; 1.2 = sempre na frente) e polígono em décimos da grade
R=dict(floresta_russa=[(.775,[(1.5,0),(2.2,0),(2.05,3),(2.0,5),(1.7,7),(2.1,7.9),(.6,7.9),(.85,6.5),(1.1,4)],-1),(.755,[(8.1,0),(8.7,0),(8.65,3),(9.0,6),(9.3,7.55),(8.0,7.6),(8.3,5),(8.0,2)],1)],
 biblioteca=[(1.2,[(2.6,7.25),(9.3,6.95),(9.3,7.7),(10,7.7),(10,10),(6.6,10),(4.3,10),(3.3,8.6),(3.2,8.0),(2.6,7.6)],1)],
 redacao=[(.94,[(0,6.3),(2.3,6.2),(8.2,6.5),(8.0,8.8),(5.4,9.5),(4.8,9.2),(0,8.5)],-1)],
 mata=[(.79,[(8.0,0),(10,0),(10,8.0),(6.2,7.9),(7.6,7.1),(7.8,4),(7.4,2)],1)])
out={}
for f in sorted(glob.glob(B+'*.jpg')):
    n=os.path.basename(f)[:-4]; im=cv2.imread(f); h,w=im.shape[:2]
    hz=int(H[n]*h); chao=im[hz:].reshape(-1,3).mean(0); longe=im[max(0,hz-int(.08*h)):hz].reshape(-1,3).mean(0)
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); bright=im[g>=np.percentile(g,98)].mean(0)
    hexa=lambda c:'#%02X%02X%02X'%tuple(int(max(0,min(255,v))) for v in c[::-1])
    out[n]=dict(h=H[n],lado=LADO.get(n,0),chao=hexa(chao),longe=hexa(longe),luz=hexa(bright*.45+np.array([215,240,255])*.55),sombra=hexa(chao*.3+np.array([52,18,30])*.35))
    if n in R:
        out[n]['frente']=[]
        for i,(base,pol,lado) in enumerate(R[n]):
            P=np.array([(x/10*w,y/10*h) for x,y in pol],np.int32); m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[P],1)
            gc=np.where(cv2.dilate(m,np.ones((9,9)))>0,cv2.GC_PR_FGD,cv2.GC_BGD).astype(np.uint8); gc[cv2.erode(m,np.ones((3,3)),iterations=14 if n!='floresta_russa' else 8)>0]=cv2.GC_FGD
            if n!='biblioteca': cv2.grabCut(im,gc,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
            a=((gc==1)|(gc==3)).astype(np.uint8); a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((9,9)))
            k,lab,st,_=cv2.connectedComponentsWithStats(a); a=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)*255
            a=cv2.GaussianBlur(a,(3,3),0); cv2.imwrite(f'{B}frente/{n}{i}.webp',np.dstack([im,a]),[cv2.IMWRITE_WEBP_QUALITY,88]); out[n]['frente'].append(dict(img=f'{n}{i}',base=base,lado=lado,cx=round(float(np.average(np.arange(w),weights=(a>0).sum(0)+1e-6))/w,3),perto=n in('floresta_russa','mata')))
json.dump(out,open('src/orbita/cenarios.json','w'),indent=0); print(len(out),out['floresta_russa'],out['biblioteca'])
