import fs from 'fs'; import {Resvg} from '@resvg/resvg-js';
const j=JSON.parse(fs.readFileSync('node_modules/@iconify-json/fluent-emoji-flat/icons.json')); const L=JSON.parse(fs.readFileSync('tmpi/l.json'));
for(const [n,v] of Object.entries(L)){ let b,vb='0 0 32 32'; if(v.startsWith('<')){vb=v.match(/^<!--(.*?)-->/)[1]; b=v.replace(/^<!--.*?-->/,'');} else { const i=j.icons[v]||j.icons[j.aliases?.[v]?.parent]; if(!i){console.error('falta',v);continue} b=i.body; }
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb}">${b}</svg>`; const r=new Resvg(svg,{fitTo:{mode:'height',value:620},font:{fontFiles:['public/BigShoulders-Bold.ttf','public/Outfit-Bold.ttf'],loadSystemFonts:false}}); fs.writeFileSync(`tmpi/${n}.png`,r.render().asPng()); }
