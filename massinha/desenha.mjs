#!/usr/bin/env node
// desenha.mjs <trabalho.json>: desenha poses de vários planos num processo só (as esculturas repetidas ficam na memória).
// trabalho: { props, poses (poses.ts), largura, altura, tarefas: [{ plano, tempos: [s], saida: "p%03d.png" | null }], confere: bool }. Uma linha JSON por plano na saída.
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib';
process.env.CLAY_SCULPT_CACHE = '1'; globalThis.self = globalThis;
const J = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), props = JSON.parse(fs.readFileSync(J.props, 'utf8')), W = J.largura || 1080, H = J.altura || 1920;
const THREE = await import('three'), glm = await import('gl'), createGL = glm.default;
if (glm.WebGLRenderingContext) globalThis.WebGLRenderingContext = glm.WebGLRenderingContext; if (glm.WebGL2RenderingContext) globalThis.WebGL2RenderingContext = glm.WebGL2RenderingContext;
const { createStage } = await import('./claymation/assets/lib/claystage.js'), { killWasmPool } = await import('./claymation/assets/lib/claywasm.js');
const { monta, meta, amostras } = await import('./cena.js'), { lePoses } = await import('./gente.js'), poses = lePoses(fs.readFileSync(J.poses, 'utf8'));
const encomendas = Object.fromEntries(Object.entries(props.encomendas || {}).map(([n, c]) => [n, new Function(`"use strict"; return (${typeof c === 'string' ? c : c.massinha || c.js});`)()]));
const gl = createGL(W, H, { alpha: true, preserveDrawingBuffer: true, antialias: false }, { contextType: 'webgl2' }) || createGL(W, H, { alpha: true, preserveDrawingBuffer: true });
if (!gl) { console.error('sem WebGL'); process.exit(3); }
const canvas = { width: W, height: H, style: {}, addEventListener() {}, removeEventListener() {}, getContext: () => gl }, renderer = new THREE.WebGLRenderer({ canvas, context: gl, antialias: false }); renderer.setSize(W, H, false);
const crc = (b) => zlib.crc32(b) >>> 0, bloco = (t, d) => { const b = Buffer.allocUnsafe(12 + d.length); b.writeUInt32BE(d.length, 0); b.write(t, 4, 'ascii'); d.copy(b, 8); b.writeUInt32BE(crc(b.subarray(4, 8 + d.length)), 8 + d.length); return b; };
const png = (px) => { const l = W * 3, raw = Buffer.allocUnsafe(H * (l + 1)); for (let y = 0; y < H; y++) { let o = y * (l + 1), s = (H - 1 - y) * W * 4; raw[o++] = 0; for (let x = 0; x < W; x++, s += 4) { raw[o++] = px[s]; raw[o++] = px[s + 1]; raw[o++] = px[s + 2]; } } const h = Buffer.alloc(13); h.writeUInt32BE(W, 0); h.writeUInt32BE(H, 4); h[8] = 8; h[9] = 2; return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), bloco('IHDR', h), bloco('IDAT', zlib.deflateSync(raw, { level: 1 })), bloco('IEND', Buffer.alloc(0))]); };
// filtro de borda (FXAA) no processador: acha o degrau pela diferença de luz e mistura ao longo dele; ~0,1 s por pose. O limiar passa por cima do grão do filme
const luz = new Uint8Array(W * H), fonte = Buffer.allocUnsafe(W * H * 4);
const suaviza = (px) => { px.copy(fonte); for (let i = 0, j = 0; i < luz.length; i++, j += 4) luz[i] = (px[j] * 77 + px[j + 1] * 150 + px[j + 2] * 29) >> 8;
  const le = (x, y, c) => { const x0 = x | 0, y0 = y | 0, fx = x - x0, fy = y - y0, a = (y0 * W + x0) * 4 + c, b = a + W * 4; return (fonte[a] * (1 - fx) + fonte[a + 4] * fx) * (1 - fy) + (fonte[b] * (1 - fx) + fonte[b + 4] * fx) * fy; };
  for (let y = 4; y < H - 5; y++) for (let x = 4, i = y * W + 4; x < W - 5; x++, i++) { const m = luz[i], nw = luz[i - W - 1], ne = luz[i - W + 1], sw = luz[i + W - 1], se = luz[i + W + 1], mi = Math.min(m, nw, ne, sw, se), ma = Math.max(m, nw, ne, sw, se); if (ma - mi < Math.max(22, ma * .14)) continue;
    let dx = -(nw + ne - sw - se), dy = nw + sw - ne - se; const k = 1 / (Math.min(Math.abs(dx), Math.abs(dy)) + Math.max((nw + ne + sw + se) * .03125, 1)); dx = Math.max(-3.5, Math.min(3.5, dx * k)); dy = Math.max(-3.5, Math.min(3.5, dy * k));
    const p = [0, 1, 2].map((c) => (le(x - dx / 6, y - dy / 6, c) + le(x + dx / 6, y + dy / 6, c)) / 2), q = p.map((v, c) => v / 2 + (le(x - dx / 2, y - dy / 2, c) + le(x + dx / 2, y + dy / 2, c)) / 4), l = q[0] * .3 + q[1] * .586 + q[2] * .113, r = l < mi || l > ma ? p : q, j = i * 4; px[j] = r[0]; px[j + 1] = r[1]; px[j + 2] = r[2]; } };
const buf = Buffer.allocUnsafe(W * H * 4), ms = () => performance.now(); let ruim = 0;
const limpa = (st) => { const v = new Set(); st.scene.traverse((o) => { if (o.geometry) v.add(o.geometry); for (const m of [o.material].flat()) if (m) { v.add(m); if (m.map) v.add(m.map); if (m.bumpMap) v.add(m.bumpMap); } if (o.shadow?.map) v.add(o.shadow.map); }); st.lens?.composer.dispose(); v.forEach((o) => { try { o.dispose(); } catch {} }); };
let velho = null; for (const T of J.tarefas) { try { const a = ms(); const p = props.planos[T.plano], st = await createStage({ meta: meta(p), build: (ctx) => monta(ctx, props, T.plano, { poses, encomendas }) }, { renderer, width: W, height: H, headless: true }); const b = ms(), problemas = J.confere ? st.live.confere() : [], ocupa = J.confere ? st.live.ocupa() : null; const c = ms(), arqs = [];
    if (T.saida) for (let k = 0; k < T.tempos.length; k++) { st.shoot(T.tempos[k]); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, buf); if (!amostras()) suaviza(buf); const f = T.saida.replace('%03d', String(k).padStart(3, '0')); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, png(buf)); arqs.push(f); }
    if (velho) limpa(velho); velho = st; const tri = renderer.info.render.triangles; console.log(JSON.stringify({ ok: true, plano: T.plano, arquivos: arqs, problemas, ocupa, monta_ms: Math.round(b - a), confere_ms: Math.round(c - b), pose_ms: arqs.length ? Math.round((ms() - c) / arqs.length) : 0 })); }
  catch (e) { ruim++; console.log(JSON.stringify({ ok: false, plano: T.plano, erro: String(e?.message || e), onde: String(e?.stack || '').split('\n').slice(1, 4).join(' | ') })); } }
try { killWasmPool?.(); } catch {} process.exit(ruim ? 1 : 0);
