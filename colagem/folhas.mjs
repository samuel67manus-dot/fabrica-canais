// node folhas.mjs <comp> [de] [ate] [frac] : um quadro por cena -> tmpi/fl/<comp>/NNN.jpg
import {bundle} from '@remotion/bundler'; import {selectComposition,renderStill,openBrowser} from '@remotion/renderer'; import path from 'path'; import fs from 'fs';
const CH=process.env.FABRICA_CHROME||undefined;
const [id,de='0',ate='999',frac='0.8',lista]=process.argv.slice(2); const t0=Date.now();
const url=await bundle({entryPoint:path.resolve('src/index.tsx'),outDir:path.resolve('tmpi/bundle'+(process.env.B??'')),publicDir:path.resolve('public')}); 
const br=await openBrowser('chrome',{browserExecutable:CH}); const c=await selectComposition({serveUrl:url,id,puppeteerInstance:br,browserExecutable:CH});
const cs=c.props.cenas; const dir=`tmpi/fl/${id}`; fs.mkdirSync(dir,{recursive:true}); let q=[]; if(lista) q=lista.split(',').map(f=>[+f,`q${String(f).padStart(5,'0')}`]); else cs.forEach((x,i)=>{ if(i>=+de&&i<=+ate) q.push([Math.min(x.b-2,Math.round(x.a+(x.b-x.a)*+frac)),String(i).padStart(3,'0')]); });
let k=0; const w=async()=>{ while(k<q.length){ const [f,n]=q[k++]; await renderStill({composition:c,serveUrl:url,output:`${dir}/${n}.jpg`,frame:f,imageFormat:'jpeg',jpegQuality:80,scale:+(process.env.S??0.34),puppeteerInstance:br,browserExecutable:CH,overwrite:true,logLevel:'error'}); } }; await Promise.all(Array.from({length:+(process.env.C??4)}).map(()=>w())); await br.close({silent:true}); console.log(q.length,'quadros',((Date.now()-t0)/1000).toFixed(0),'s'); process.exit(0);
