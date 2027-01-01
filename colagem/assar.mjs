// junta as peças citadas nas pranchetas e assa só as que faltam
import {build} from 'esbuild'; import fs from 'fs'; import {execSync} from 'child_process'; import path from 'path';
fs.mkdirSync('tmpi',{recursive:true});
const ids=new Set(['bust-in-silhouette']);
const pega=o=>{ if(Array.isArray(o)) o.forEach(pega); else if(o&&typeof o==='object'){ if(o.y0==='ic') ids.add(o.id); if(o.nome==='mural') o.fichas.forEach(c=>ids.add(c[1])); if(o.nome==='turba') o.ids.forEach(i=>ids.add(i)); if(o.nome==='jornal'&&o.foto) ids.add(o.foto); Object.values(o).forEach(pega);} };
pega(JSON.parse(fs.readFileSync('obra/tudo.json')));
const tam=fs.existsSync('public/bk/tam.json')?JSON.parse(fs.readFileSync('public/bk/tam.json')):{}; const FO=fs.existsSync('fotos/opcoes.json')?JSON.parse(fs.readFileSync('fotos/opcoes.json')):{};
await build({entryPoints:['src/desenhos.tsx'],bundle:true,format:'esm',platform:'node',outfile:'tmpi/des.mjs',logLevel:'error',jsx:'automatic',external:['react','react-dom','react-dom/server','remotion','react/jsx-runtime']}); const D=(await import(path.resolve('tmpi/des.mjs'))).DES;
if(fs.existsSync('obra/desenhos.json')) Object.assign(D,JSON.parse(fs.readFileSync('obra/desenhos.json')));
const L={icones:{},recortes:{},cartoes:{},prontas:[]}; for(const id of ids){ if(tam[id]) continue; if(id.startsWith('p_')){ L.prontas.push(id); continue; } if(id.startsWith('r_')) L.recortes[id.slice(2)]=FO.r?.[id.slice(2)]??{}; else if(id.startsWith('f_')) L.cartoes[id.slice(2)]=FO.f?.[id.slice(2)]??{}; else if(id.startsWith('k_')||id.startsWith('d_')){ if(id==='k_mao'){L.mao=1;continue;} if(!D[id]) throw new Error('desenho '+id); L.icones[id]=D[id]; } else L.icones[id]=id; }
fs.writeFileSync('tmpi/lista.json',JSON.stringify(L)); console.log(Object.keys(L.icones).length,'icones',Object.keys(L.recortes).length,'recortes',Object.keys(L.cartoes).length,'cartoes'); execSync('python3 pecas.py tmpi/lista.json',{stdio:'inherit'});
