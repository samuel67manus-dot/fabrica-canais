// Movimento contínuo do boneco: cada pose é um degrau suavizado (antecipa, passa, assenta), somado por canal com atrasos
// diferentes (olho chega antes, mão e cabelo depois). Nada fica 100% parado e o pé de apoio nunca escorrega.
import React from "react";
import { AmbCtx, BASE, Boneco, Fig, PoseB } from "../kit/Boneco";
import { CICLOS, CORPOS, NO_AR, ROSTOS } from "./poses";

// w = rapidez da mola, z = freio (menor balança mais), a = preparo em s, resp = respiração, inc/ag = postura, passada = tamanho do passo
export type Jeito = { w: number; z: number; a: number; resp: number; f: number; inc: number; ag: number; passada: number; quica: number; ginga: number };
export const JEITOS: Record<string, Jeito> = {
  malandro: { w: 23, z: 0.56, a: 0.1, resp: 0.012, f: 0.8, inc: 0, ag: 0, passada: 0.5, quica: 14, ginga: 3 },
  pesado: { w: 14, z: 0.72, a: 0.16, resp: 0.022, f: 0.45, inc: 4, ag: 18, passada: 0.62, quica: 26, ginga: 5 },
  nervoso: { w: 31, z: 0.46, a: 0.06, resp: 0.016, f: 2.1, inc: 2, ag: 8, passada: 0.38, quica: 10, ginga: 1.2 },
  sereno: { w: 14, z: 0.9, a: 0.12, resp: 0.014, f: 0.5, inc: 0, ag: 0, passada: 0.46, quica: 5, ginga: 1.6 },
  fantasma: { w: 11, z: 0.8, a: 0.08, resp: 0.02, f: 0.4, inc: 0, ag: 0, passada: 0.4, quica: 0, ginga: 5 },
  bicho: { w: 25, z: 0.6, a: 0.12, resp: 0.02, f: 1.3, inc: 13, ag: 55, passada: 0.6, quica: 34, ginga: 2 },
};
export const degrau = (x: number, J: Jeito) => {
  if (x <= -J.a) return 0;
  if (x < 0) return -0.09 * Math.sin((Math.PI / 2) * ((x + J.a) / J.a)) ** 2;
  const wd = J.w * Math.sqrt(1 - J.z * J.z);
  return 1 - 1.09 * Math.exp(-J.z * J.w * x) * (Math.cos(wd * x) + ((J.z * J.w) / wd) * Math.sin(wd * x));
};
const pulso = (x: number, dur: number) => (x <= 0 || x >= dur ? 0 : Math.sin((Math.PI * x) / dur));
const batida = (x: number) => (x < 0 ? 0 : Math.exp(-9 * x) * Math.cos(x * 20)); // assentar depois de cair no chão
type CP = { q: number; corpo: string; rosto: string; vira: number; olha_x: number; olha_y: number };
const ATRASO: Partial<Record<keyof PoseB, number>> = { mx: -0.05, my: -0.05, pal: -0.02, pal2: -0.02, sob: -0.02, v: 0, cab: 0.04 };
// mão em ângulo e raio a partir do ombro: a troca faz arco por fora em vez de atravessar o corpo
const polar = (x: number, y: number, lado: 1 | -1): [number, number] => { let g = Math.atan2(lado * x, y); if (g < -1.75) g += Math.PI * 2; return [g, Math.hypot(x, y)]; };

export type Quadro = { p: PoseB; ar: number; sw: number };
/** Pose no instante t. `anda` = distância andada (px locais, com sinal) e rapidez 0..1; `ab` = voz; `semPulo` = quantas das primeiras poses não pulam. */
export const pose = (fig: Fig, chaves: CP[], d: number, t: number, J: Jeito, ab: number, semPulo = 0, anda?: { dist: number; v: number; corre: boolean; livre: boolean }): Quadro => {
  const ks = chaves.map((k) => { const c = CORPOS[k.corpo] ?? {}, r = ROSTOS[k.rosto] ?? {}; return { T: k.q * d, k, P: { ...BASE, ...c, ...r, cab: (c.cab ?? 0) + (r.cab ?? 0), v: k.vira, mx: k.olha_x, my: k.olha_y } as PoseB }; });
  const g = (i: number, at: number) => (i === 0 ? 1 : i >= ks.length ? 0 : degrau(t - ks[i].T - at, J));
  const soma = (val: (p: PoseB) => number, at: number) => ks.reduce((a, k, i) => (i ? a + (val(k.P) - val(ks[i - 1].P)) * g(i, at) : val(k.P)), 0);
  const atual = ks.reduce((a, k, i) => (t >= k.T + 0.05 || !i ? i : a), 0);
  const o = { ...ks[atual].P } as PoseB, n = o as unknown as Record<string, number>;
  (Object.keys(BASE) as (keyof PoseB)[]).forEach((c) => { if (typeof BASE[c] === "number") n[c] = soma((p) => p[c] as number, ATRASO[c] ?? 0); });
  ([[-1, "ex1", "ey1", "b1", 0.05], [1, "ex2", "ey2", "b2", 0.07]] as const).forEach(([l, x, y, b, at]) => {
    const a = soma((p) => polar(p[x], p[y], l)[0], at), r = soma((p) => polar(p[x], p[y], l)[1], at);
    n[x] = l * Math.sin(a) * r; n[y] = Math.cos(a) * r; n[b] = soma((p) => p[b], at + 0.03);
  });
  // pulo de verdade: agacha antes, sobe e desce em parábola, amassa ao cair. Pose no ar nunca fica pendurada
  let ar = 0;
  ks.forEach(({ T, k }, i) => { const alt = NO_AR[k.corpo]; if (!alt || i < semPulo) return; const T0 = i ? T : T + 0.1, livre = (ks[i + 1]?.T ?? d) - T0, dur = Math.max(0.36, Math.min(0.62, livre)) * Math.sqrt(alt), u = (t - T0) / dur;
    if (u < 0) n.ag += 70 * pulso(t - T0 + 0.16, 0.24) * alt;
    else if (u < 1) { const y = 4 * u * (1 - u); ar = Math.max(ar, 780 * dur * dur * y); n.ey += 0.09 * Math.sin(Math.PI * u) * alt; n.p1y -= 46 * y; n.p2y -= 78 * y; }
    else { n.ey -= 0.13 * batida(t - T0 - dur) * alt; n.ag += 46 * Math.exp(-8 * (t - T0 - dur)) * alt; }
  });
  n.y -= ar;
  // andar: o pé de apoio recua na mesma medida em que o corpo avança
  if (anda && anda.v > 0.01) { const { dist, v, corre, livre } = anda, S = fig.perna * J.passada * (corre ? 1.9 : 1), dir = Math.sign(dist) || 1, fase = Math.abs(dist) / (2 * S);
    if (livre) { const h = Math.abs(Math.sin(Math.PI * fase * 1.6)); ar = Math.max(ar, 110 * h * v); n.y -= 110 * h * v; n.ey += (0.07 * h - 0.06 * (1 - h)) * v; }
    else {
      ([["p1x", "p1y", 0], ["p2x", "p2y", 0.5]] as const).forEach(([x, y, f0], i) => { const u = (((fase + f0) % 1) + 1) % 1, ap = u < 0.5, w = (u - 0.5) * 2, e = w * w * (3 - 2 * w);
        n[x] = n[x] * (1 - v) + ((i ? 14 : -14) + dir * (ap ? S / 2 - S * 2 * u : -S / 2 + S * e)) * v; n[y] = n[y] * (1 - v) - (ap ? 0 : Math.sin(Math.PI * w) * fig.perna * (corre ? 0.34 : 0.2)) * v; });
      n.y -= Math.abs(Math.sin(2 * Math.PI * fase)) * J.quica * v; n.inc += (dir * (corre ? 13 : 4) + Math.sin(2 * Math.PI * fase) * J.ginga) * v;
      const b = Math.sin(2 * Math.PI * fase) * (corre ? 60 : 38) * v; if (n.ey1 > 40) n.ex1 += b; if (n.ey2 > 40) n.ex2 -= b;
    } }
  // gesto que se repete enquanto a pose dura (dançar, chamar, rir, tremer)
  ks.forEach(({ k, T }, i) => { const peso = Math.max(0, Math.min(1, g(i, 0) - g(i + 1, 0))); if (peso < 0.02) return;
    for (const c of [CICLOS[k.corpo], CICLOS[k.rosto]]) if (c) for (const [ch, v] of Object.entries(c(t - T))) n[ch] += (v as number) * peso; });
  const f = 2 * Math.PI * J.f * t, vive = 1 - Math.min(1, ar / 60);
  n.ey += Math.sin(f) * J.resp - 0.03 * batida(t) * (anda ? 0 : 1); n.ex -= Math.sin(f) * J.resp * 0.5; n.inc += J.inc * (n.v < 0 ? -1 : 1) * 0.6 + Math.sin(f * 0.5 + 1) * J.ginga * 0.4 * vive; n.ag += J.ag;
  n.cab += Math.sin(f * 0.5) * 1.6 + (o.boca === "fala" || o.boca === "fala_tensa" ? ab * 4 - 1.5 : 0); n.ey1 += Math.sin(f - 0.7) * 7; n.ey2 += Math.sin(f - 1.1) * 7; n.y -= o.boca === "fala" || o.boca === "fala_tensa" ? ab * 5 : 0;
  // pisca quando vira o rosto; olho fechado por 3 quadros
  if (ks.some((k, i) => i && Math.abs(k.P.v - ks[i - 1].P.v) > 0.35 && t > k.T - 0.02 && t < k.T + 0.08)) { n.pal = Math.max(n.pal, 0.95); n.pal2 = Math.max(n.pal2, 0.95); }
  const lim = (c: string, a: number, b: number) => { n[c] = Math.max(a, Math.min(b, n[c])); };
  lim("v", -1, 1); lim("mx", -1, 1); lim("my", -1, 1); lim("pal", 0, 1); lim("pal2", 0, 1);
  // cabelo e gorro atrasam em relação ao corpo
  const sw = ks.reduce((a, k, i) => { const x = t - k.T; if (!i || x < 0) return a; const F = (k.P.v - ks[i - 1].P.v) * -26 + (k.P.inc - ks[i - 1].P.inc) * -1.5; return a + F * Math.exp(-5 * x) * Math.sin(x * 13) * 1.6; }, Math.sin(f * 0.5 - 0.6) * 5) - (anda ? Math.sign(anda.dist) * anda.v * 34 : 0);
  return { p: o, ar, sw };
};

type AtorP = { fig: Fig; q: Quadro; x: number; y: number; e: number; ab: number; sombra: [number, number] | null; chao: boolean; costas?: boolean; semChapeu?: boolean; naMao1?: React.ReactNode; naMao2?: React.ReactNode };
export const AtorVivo = ({ fig, q, x, y, e, ab, sombra, chao, ...r }: AtorP) => {
  const A = React.useContext(AmbCtx), { p, ar, sw } = q, longe = Math.max(0.35, 1 - ar / 520), pes = (p.p1x + p.p2x) / 2, larg = fig.lt * 1.1 + Math.abs(p.p1x - p.p2x) * 0.42;
  return (<g transform={`translate(${x} ${y}) scale(${e})`}>
    {sombra && <AmbCtx.Provider value={{ ...A, sil: "#1B1038" }}><g opacity={0.5 * longe} transform={`matrix(1 0 ${sombra[0]} ${-sombra[1]} 0 0)`}><Boneco fig={fig} p={{ ...p, y: p.y + ar }} costas={r.costas} semChapeu={r.semChapeu} /></g></AmbCtx.Provider>}
    {chao && !A.sil && <ellipse cx={pes} cy={2} rx={larg * longe} ry={24 * longe} fill="#120A26" opacity={0.55 * longe} />}
    <Boneco fig={fig} p={p} ab={ab} sw={sw} {...r} />
  </g>);
};
