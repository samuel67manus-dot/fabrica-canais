"""Cacos dos vãos do Texas (somam cinco Bélgicas na área real), ladrilhos da parte livre do Alasca e a melhor posição do Texas nele; grava em mapas.json.
Precisa de shapely (só para refazer os dados; a cena não usa).
O Texas não cabe inteiro no Alasca continental: o melhor encaixe (giro 114,25) deixa 0,28% da área dele, no máximo 7,7 km, para fora da fronteira."""
import json,numpy as np,random
from shapely.geometry import Polygon,MultiPolygon,Point,MultiPoint
from shapely.affinity import rotate,translate
from shapely.ops import unary_union,voronoi_diagram
from shapely import constrained_delaunay_triangles as cdt, maximum_inscribed_circle as mic
import pathlib; P=pathlib.Path(__file__).with_name('mapas.json'); M=json.load(open(P))
pol=lambda ms: unary_union([Polygon(z['p']).buffer(0) for z in ms])
T,B,A=pol(M['texas']),pol(M['belgica']),pol(M['alasca'])
U=unary_union([pol(p['m']) for p in M['pecas']]); G=T.difference(U)
lo,hi=0,.01
for _ in range(30):
    m_=(lo+hi)/2; G=T.difference(U.buffer(m_)); lo,hi=(m_,hi) if G.area>5*B.area else (lo,m_)
print('folga',m_)
print('vaos/belgica',G.area/B.area,'belgica lx',[round(v,4) for v in B.bounds],'texas/pecas',U.area/T.area)
for p in M['pecas']:
    if p['n'] in('Rwanda','Albania','Armenia','Cyprus','Qatar'): b=pol(p['m']).bounds; print(p['n'],p['g'],[round(v,3) for v in b])
v=[114.2517,.2282,.1553]; TA=translate(rotate(T,v[0],origin=(0,0)),v[1],v[2]); L=A.difference(TA.buffer(.004))
print('livre/alasca',L.area/A.area, 'solto', TA.difference(A).area/T.area)
c=mic(L); print('centro livre',c.coords[0],'raio',c.length)
cc=mic(L.intersection(Polygon([(-.2,-.2),(.25,-.2),(.25,.1),(-.2,.1)]))); print(cc.coords[0],cc.length)
ps=[]
for X in np.arange(-.15,.5,.01):
    for Y in np.arange(-.2,.48,.01):
        q=Point(X,Y)
        if L.contains(q): ps.append((round(L.exterior.distance(q) if L.geom_type=='Polygon' else L.boundary.distance(q),4),round(TA.distance(q),3),round(X,2),round(Y,2)))
ps.sort(reverse=True); print(ps[:4]); print([p for p in ps if p[2]<.05][:4]); print([p for p in ps if p[3]<-.1][:3])
def tri(g):
    out=[]
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        if q.geom_type!='Polygon' or q.area<2e-6: continue
        pts=[];ix={};ts=[]
        for t in cdt(q).geoms:
            t=t if Polygon(t.exterior).exterior.is_ccw else Polygon(list(t.exterior.coords)[::-1]); k=[]
            for x in list(t.exterior.coords)[:3]:
                x=(round(x[0],5),round(x[1],5)); k.append(ix.setdefault(x,len(ix))); 
            if len(set(k))==3: ts.append(k)
        out.append(dict(p=[list(x) for x in ix],t=ts,c=[[round(x,5),round(y,5)] for x,y in q.exterior.coords[:-1]]))
    return out
def cel(g,n,sem):
    r=np.random.default_rng(sem); b=g.bounds; s=[]
    while len(s)<n*6:
        q=(r.uniform(b[0],b[2]),r.uniform(b[1],b[3]))
        if g.contains(Point(q)): s.append(q)
    s=np.array(s); c=s[:n].copy()
    for _ in range(12):
        d=((s[:,None]-c[None])**2).sum(2).argmin(1); c=np.array([s[d==k].mean(0) if (d==k).any() else c[k] for k in range(n)])
    return [v.intersection(g) for v in voronoi_diagram(MultiPoint([tuple(x) for x in c]),envelope=g.envelope).geoms]
sh=[x for x in cel(G,30,4) if x.area>1e-6]; print('cacos',len(sh),sum(x.area for x in sh)/B.area)
# 5 grupos de área parecida, pela ordem do x
sh.sort(key=lambda x:x.centroid.x+x.centroid.y*.3); gr=[[] for _ in range(5)]; so=[0]*5
for x in sorted(sh,key=lambda x:-x.area): k=min(range(5),key=lambda k:so[k]); gr[k].append(x); so[k]+=x.area
print('grupos em belgicas',[round(s/B.area,2) for s in so])
M['cacos']=[[dict(c=[round(x.centroid.x,4),round(x.centroid.y,4)],m=tri(x)) for x in g] for g in gr]
ce=cel(L,34,2); tc=TA.centroid; ce.sort(key=lambda x:x.centroid.distance(tc)); M['livre']=[tri(x) for x in ce]; M['texas_no_alasca']=v
json.dump(M,open(P,'w'),separators=(',',':'),ensure_ascii=False)
