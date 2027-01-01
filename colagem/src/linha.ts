// linha do tempo: transforma a prancheta + os tempos da narração em planos e eventos de som
export type El = any; export type Plano = { f?: string; bg?: string; el?: El[]; sub?: any[]; tr?: string; cam?: any; cap?: string; pausa?: number; [k: string]: any };
export const FPS = 30;
const limpa = (s: string) => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
export const quando = (at: any, fala: string, dur: number): number => { // segundos dentro da fala
  if (at === undefined) return 0; if (typeof at === "number") return at;
  const [p, d] = String(at).split("+"); const i = limpa(fala).indexOf(limpa(p)); if (i < 0) { throw new Error(`palavra fora da fala: "${p}" em "${fala}"`); }
  return Math.max(0, (i / fala.length) * dur - 0.08 + (d ? +d : 0)); };
export const linha = (planos: Plano[], voz: { inicio: number; fim: number }[]) => {
  const out: any[] = []; planos.forEach((p, i) => { const ini = i === 0 ? 0 : voz[i].inicio - 0.1; const fim = i + 1 < planos.length ? voz[i + 1].inicio - 0.1 : voz[i].fim + (p.cauda ?? 0.35); const dv = voz[i].fim - voz[i].inicio, off = voz[i].inicio - ini;
    const cenas = p.sub ? p.sub : [p]; const ts = cenas.map((c: any, k: number) => (k === 0 ? 0 : off + quando(c.em, p.f || "", dv) - 0.05));
    cenas.forEach((c: any, k: number) => { const a = ini + ts[k], b = k + 1 < cenas.length ? ini + ts[k + 1] : fim; out.push({ ...c, bg: c.bg ?? p.bg, n: i, k, a: Math.round(a * FPS), b: Math.round(b * FPS), el: (c.el || []).map((e: any) => ({ ...e, t: Math.max(0, Math.min(Math.round((b - a) * FPS) - (typeof e.at === "string" ? 27 : 14), Math.round((e.at === undefined ? 0 : off + quando(e.at, p.f || "", dv) - ts[k]) * FPS))), ts: e.sai === undefined ? undefined : Math.round((off + quando(e.sai, p.f || "", dv) - ts[k]) * FPS) })) }); }); });
  // quadro 0 é a capa: o que entra em 0 já está lá; e nenhum plano começa vazio
  out.forEach((c, j) => { c.el.forEach((e: any) => { if (e.ja) e.t = -25; else if (j === 0 && e.at === 0) e.t = 0; else if (e.at === 0 && e.t <= 5) e.t = -3; }); if (!c.el.some((e: any) => e.t <= 5)) { const p = c.el.filter((e: any) => e.y0 === "ic" || e.y0 === "cp").sort((a: any, b: any) => a.t - b.t)[0]; if (p) p.t = 1; } });
  // plano longo parado: corte de câmera (aproxima) na peça que entra perto do meio
  out.forEach((c) => { const d = c.b - c.a; if (d < 150 || c.cam) return; const alvo = d * 0.55; const es = c.el.filter((e: any) => e.y0 !== "risco" && e.y0 !== "seta" && e.t > d * 0.3 && e.t < d * 0.8); const e = es.sort((a: any, b: any) => Math.abs(a.t - alvo) - Math.abs(b.t - alvo))[0]; c.corte = e ? e.t : Math.round(alvo); c.cx = e ? 50 + (e.x - 50) * 0.7 : 50; c.cy = e ? 46 + (e.y - 46) * 0.5 : 44; });
  return out; };
export const sons = (cenas: any[]) => { const ev: [number, string, number][] = []; cenas.forEach((c) => { if (c.tr) ev.push([c.a, "zas", 0.3]); let u = -99; c.el.forEach((e: any, i: number) => { if (e.mudo) return; const q = c.a + e.t; const s = e.som ?? ({ cb: "impacto", nu: "numero", tx: "corte" } as any)[e.y0] ?? (e.a === "esq" || e.a === "dir" ? "zas" : e.t > 4 ? "pop" : null); if (!s) return; if (q - u < 5 && e.y0 !== "cb") return; u = q; ev.push([q, s, ({ impacto: 0.5, pop: 0.4, zas: 0.22, corte: 0.3, numero: 0.35, tique: 0.4, queda: 0.35 } as any)[s] ?? 0.35]); }); }); return ev; };
