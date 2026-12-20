// Cópia de engine/remotion-teste/src/kit/Toon2.tsx (Cacador aceita cores). Kit toon v2: personagens ilustrados por peças (traço contínuo, sombra em faixa, borda de luz) e palco 2.5D com câmera 3D (CSS 3D).
// Referência de nível: docs/pesquisa/animacao-orbita-2026-12-20.md. Ângulos em graus a partir de "para baixo".
import React from "react";
import { Easing, interpolate } from "remotion";

export const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export type P = [number, number];
export const rad = (g: number) => (g * Math.PI) / 180;
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const fim = ([x, y]: P, g: number, l: number): P => [x + Math.sin(rad(g)) * l, y + Math.cos(rad(g)) * l];
export const rnd = (i: number) => { const v = Math.sin(i * 12.9898 + 4.1) * 43758.5453; return v - Math.floor(v); };
export const add = (a: P, b: P): P => [a[0] + b[0], a[1] + b[1]];
const pts = (ps: P[]) => ps.map((p) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" L");

// ---------- geometria ----------
// tubo de largura variável que passa pelas juntas, com curva suave no cotovelo/joelho e pontas redondas
export const tubo = (js: P[], ws: number[], n = 8): string => {
  let p: P[] = [], w: number[] = [];
  for (let i = 0; i < js.length - 1; i++) for (let k = 0; k < n; k++) { const u = k / n; p.push([lerp(js[i][0], js[i + 1][0], u), lerp(js[i][1], js[i + 1][1], u)]); w.push(lerp(ws[i], ws[i + 1], u)); }
  p.push(js[js.length - 1]); w.push(ws[ws.length - 1]);
  for (let it = 0; it < 3; it++) p = p.map((q, i) => (i === 0 || i === p.length - 1 ? q : [(p[i - 1][0] + 2 * q[0] + p[i + 1][0]) / 4, (p[i - 1][1] + 2 * q[1] + p[i + 1][1]) / 4]));
  const L: P[] = [], R: P[] = [];
  p.forEach((q, i) => {
    const a = p[Math.max(0, i - 1)], b = p[Math.min(p.length - 1, i + 1)];
    let tx = b[0] - a[0], ty = b[1] - a[1]; const l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l;
    const h = w[i] / 2; L.push([q[0] - ty * h, q[1] + tx * h]); R.push([q[0] + ty * h, q[1] - tx * h]);
  });
  const tampa = (c: P, de: P, h: number): P[] => { const a0 = Math.atan2(de[1] - c[1], de[0] - c[0]); return [...Array(7)].map((_, k) => [c[0] + Math.cos(a0 - (Math.PI * (k + 1)) / 8) * h, c[1] + Math.sin(a0 - (Math.PI * (k + 1)) / 8) * h] as P); };
  const fimP = p[p.length - 1], iniP = p[0];
  return `M${pts([...L, ...tampa(fimP, L[L.length - 1], w[w.length - 1] / 2), ...R.slice().reverse(), ...tampa(iniP, R[0], w[0] / 2)])} Z`;
};
// elipse deformável (cabeça com queixo, nariz em bola)
export const elipse = (c: P, rx: number, ry: number, rot = 0, queixo = 0, n = 36): string => {
  const ps: P[] = [...Array(n)].map((_, i) => {
    const a = (i / n) * Math.PI * 2, bx = Math.cos(a), by = Math.sin(a);
    const q = 1 + queixo * Math.max(0, bx) * Math.max(0, by);
    const x = bx * rx * q, y = by * ry * (1 + queixo * 0.5 * Math.max(0, by));
    return [c[0] + x * Math.cos(rad(-rot)) - y * Math.sin(rad(-rot)), c[1] + x * Math.sin(rad(-rot)) + y * Math.cos(rad(-rot))];
  });
  return `M${pts(ps)} Z`;
};
export const poli = (ps: P[]) => `M${pts(ps)} Z`;
// polígono com cantos arredondados (curvas quadráticas pelos pontos médios)
export const suave = (ps: P[]) => {
  const m = (a: P, b: P): P => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  let d = `M${m(ps[ps.length - 1], ps[0]).join(" ")}`;
  ps.forEach((q, i) => { const nx = ps[(i + 1) % ps.length]; d += ` Q${q[0]} ${q[1]} ${m(q, nx).join(" ")}`; });
  return d + " Z";
};

// ---------- peça com sombra em faixa e borda de luz ----------
export const Luz = React.createContext({ sx: 9, sy: -4, rim: 4, corRim: "#F4EEFF", sil: "" as string, k: 7 });
let seq = 0;
export const Peca = ({ d, cor, sombra, k = "#140B22", semRim = false, op = 1 }: { d: string; cor: string; sombra: string; k?: string; semRim?: boolean; op?: number }) => {
  const L = React.useContext(Luz);
  const id = React.useMemo(() => `pc${seq++}`, []);
  if (L.sil) return <path d={d} fill={L.sil} stroke={L.sil} strokeWidth={L.k} strokeLinejoin="round" />;
  return (
    <g opacity={op}>
      <clipPath id={`${id}c`}><path d={d} /></clipPath>
      <mask id={`${id}m`}><path d={d} fill="#fff" /><path d={d} fill="#000" transform={`translate(${L.rim} ${L.rim * 0.4})`} /></mask>
      <g clipPath={`url(#${id}c)`}>
        <path d={d} fill={sombra} />
        <path d={d} fill={cor} transform={`translate(${-L.sx} ${-L.sy})`} />
      </g>
      {!semRim && <path d={d} fill={L.corRim} mask={`url(#${id}m)`} />}
      <path d={d} fill="none" stroke={k} strokeWidth={L.k} strokeLinejoin="round" />
    </g>
  );
};

// ---------- poses ----------
export type Pose = { t: number; c: number; bt1: number; bt2: number; bf1: number; bf2: number; pt1: number; pt2: number; pf1: number; pf2: number; y: number; e: number };
export const POSE: Record<string, Pose> = {
  parado: { t: 3, c: 0, bt1: 10, bt2: 14, bf1: -8, bf2: 18, pt1: -5, pt2: 4, pf1: 7, pf2: -3, y: 0, e: 100 },
  ergue: { t: -4, c: -6, bt1: 22, bt2: 30, bf1: 118, bf2: 6, pt1: -12, pt2: 8, pf1: 14, pf2: -6, y: 4, e: 50 },
  guarda: { t: 12, c: -6, bt1: 40, bt2: 60, bf1: 70, bf2: 55, pt1: -26, pt2: 34, pf1: 30, pf2: -12, y: 26, e: 55 },
  arma: { t: 26, c: -8, bt1: 60, bt2: 50, bf1: -120, bf2: -30, pt1: -34, pt2: 50, pf1: 42, pf2: -22, y: 52, e: 70 },
  golpe: { t: -16, c: 8, bt1: -50, bt2: 30, bf1: 115, bf2: 8, pt1: -44, pt2: 22, pf1: 54, pf2: -34, y: 34, e: 4 },
  garra: { t: 10, c: -10, bt1: 95, bt2: 45, bf1: 115, bf2: 35, pt1: -16, pt2: 12, pf1: 18, pf2: -8, y: 8, e: 0 },
  salto: { t: 18, c: -16, bt1: 80, bt2: 20, bf1: 100, bf2: 12, pt1: -40, pt2: 60, pf1: 20, pf2: 50, y: -10, e: 0 },
  cai: { t: -40, c: 25, bt1: 150, bt2: 20, bf1: 170, bf2: 30, pt1: -20, pt2: 40, pf1: 30, pf2: 50, y: 0, e: 0 },
};
export const mistura = (a: Pose, b: Pose, u: number): Pose => Object.fromEntries(Object.keys(a).map((k) => [k, lerp(a[k as keyof Pose], b[k as keyof Pose], u)])) as Pose;
export const poseEm = (s: number, ch: [number, Pose][], ease = Easing.bezier(0.45, 0, 0.2, 1.18)) => {
  let i = 0;
  while (i < ch.length - 1 && s >= ch[i + 1][0]) i++;
  const [ta, a] = ch[i], [tb, b] = ch[Math.min(i + 1, ch.length - 1)];
  return tb === ta ? a : mistura(a, b, interpolate(s, [ta, tb], [0, 1], { ...C, easing: ease }));
};
export const anda = (base: Pose, ciclo: number): Pose => {
  const f = ciclo * Math.PI * 2, sn = Math.sin(f);
  return { ...base, pt1: base.pt1 - 30 * sn, pf1: base.pf1 + 30 * sn, pt2: Math.max(0, 50 * Math.sin(f + 1.3)), pf2: -Math.max(0, 50 * Math.sin(f + 1.3 + Math.PI)),
    bt1: base.bt1 + 26 * sn, bf1: base.bf1 - 26 * sn, y: base.y - Math.abs(Math.cos(f)) * 12 + 8, t: base.t + 5, c: base.c + Math.sin(f * 2) * 2 };
};
// respiração por cima de qualquer pose
export const respira = (p: Pose, s: number): Pose => ({ ...p, t: p.t + Math.sin(s * 2.2) * 1.5, y: p.y + Math.sin(s * 2.2) * 3, bt2: p.bt2 + Math.sin(s * 2.2 + 1) * 3 });

// ---------- personagens ----------
export type Rosto = { olhos?: "normal" | "bravo" | "fechado" | "susto"; boca?: "seria" | "grito" | "sorriso" };
type Ctx = { p: Pose; s: number; vento: number; rosto: Rosto };
export const juntas = (p: Pose, magro = 1, pl = 1) => { // pl: comprimento da perna (1 = adulto)
  const H: P = [0, -250 * pl + p.y], S = fim(H, 180 + p.t, 150 * magro), N = fim(S, 180 + p.t, 18), Cb = fim(N, 180 + p.t + p.c, 58);
  const braco = (a1: number, a2: number, o: P): P[] => { const e = fim(o, a1 + p.t, 102 * magro); return [o, e, fim(e, a1 + a2 + p.t, 96 * magro)]; };
  const perna = (a1: number, a2: number, h: P): P[] => { const j = fim(h, a1, 124 * pl); return [h, j, fim(j, a1 + a2, 120 * pl)]; };
  return { H, S, N, Cb, BT: braco(p.bt1, p.bt2, add(S, [-12, 16])), BF: braco(p.bf1, p.bf2, add(S, [10, 18])), PT: perna(p.pt1, p.pt2, add(H, [-12, 0])), PF: perna(p.pf1, p.pf2, add(H, [12, 0])) };
};
export const Bota = ({ a, cor, sombra, k }: { a: P[]; cor: string; sombra: string; k: string }) => {
  const t = a[2], ang = Math.atan2(a[2][1] - a[1][1], a[2][0] - a[1][0]) * 57.3 - 90;
  const r = Math.max(-25, Math.min(25, ang * 0.5));
  const q = (x: number, y: number): P => [t[0] + x * Math.cos(rad(r)) - y * Math.sin(rad(r)), t[1] + x * Math.sin(rad(r)) + y * Math.cos(rad(r))];
  return <Peca d={suave([q(-26, -26), q(20, -24), q(40, -8), q(62, 4), q(60, 18), q(-30, 18)])} cor={cor} sombra={sombra} k={k} />;
};
export const Luva = ({ c, ang, cor, k, punho = true }: { c: P; ang: number; cor: string; k: string; punho?: boolean }) => {
  const d = elipse(c, punho ? 24 : 22, punho ? 21 : 26, -ang);
  return <><Peca d={d} cor={cor} sombra="#B7AFC8" k={k} />{!punho && <Peca d={elipse(fim(c, ang + 70, 18), 9, 14, -ang - 40)} cor={cor} sombra="#B7AFC8" k={k} />}</>;
};
export const Olhos = ({ Cb, rosto, k, iris = "#1A1030", brilhoOlho = false, dx = 20 }: { Cb: P; rosto: Rosto; k: string; iris?: string; brilhoOlho?: boolean; dx?: number }) => {
  const o = rosto.olhos ?? "normal";
  return <g>{[0, 1].map((i) => {
    const c: P = [Cb[0] + dx + i * 26, Cb[1] - 8 - i * 2], ry = o === "fechado" ? 2 : o === "susto" ? 17 : 14;
    return <g key={i}>
      <ellipse cx={c[0]} cy={c[1]} rx={10} ry={ry} fill={o === "fechado" ? k : "#fff"} stroke={k} strokeWidth={4} />
      {o !== "fechado" && <circle cx={c[0] + 3} cy={c[1] + 1} r={o === "susto" ? 4 : 5.5} fill={iris} />}
      {brilhoOlho && o !== "fechado" && <circle cx={c[0] + 3} cy={c[1] + 1} r={14} fill={iris} opacity={0.35} filter="url(#brilho)" />}
      {o === "bravo" && <path d={`M${c[0] - 13} ${c[1] - 16 + i * 8} L${c[0] + 12} ${c[1] - 8 - i * 6}`} stroke={k} strokeWidth={6} strokeLinecap="round" />}
    </g>;
  })}</g>;
};

export const CORES = {
  cacador: { pele: "#B77548", peleS: "#86502E", casaco: "#B08A48", casacoS: "#7C5C2A", calca: "#4A3B33", calcaS: "#2F241F", bota: "#3A261A", botaS: "#231610", chapeu: "#7A5A34", chapeuS: "#53391E", luva: "#EDE7F4", k: "#1C1022", camisa: "#E9DFC9" },
  vampiro: { pele: "#A9A3DA", peleS: "#7C74B8", terno: "#1E1832", ternoS: "#110C20", capaF: "#1B1030", capaD: "#A8162E", capaDS: "#6E0C1E", cabelo: "#120E22", luva: "#EDE7F4", k: "#0C0716", camisa: "#E9E4F4" },
};

// caçador: chapéu de aba larga, casaco curto, bigode; origem no chão entre os pés, olhando para a direita
export const Cacador = ({ p, s, vento = 0, rosto = {}, espada = 0, aco = 1, cores }: Ctx & { espada?: number; aco?: number; cores?: Partial<typeof CORES.cacador> }) => {
  const K = { ...CORES.cacador, ...cores }, k = K.k, j = juntas(p);
  const { H, S, Cb, BT, BF, PT, PF } = j;
  const balanço = Math.sin(s * 5) * 6 + vento;
  const ang = p.bf1 + p.bf2 + p.t, angE = ang + p.e, mao = BF[2], ponta = fim(mao, angE, 270), base = fim(mao, angE, 18);
  const lamina = tubo([base, fim(mao, angE, 150), ponta], [22, 18, 4], 4);
  const casaco = suave([add(S, [-44, 4]), add(S, [40, 6]), add(H, [44, 8]), add(H, [50 + p.pf1 * 0.5, 70]), add(H, [0, 84]), add(H, [-52 - balanço + p.pt1 * 0.5, 72]), add(H, [-46, 6])]);
  return (<g>
    <Peca d={tubo(BT, [26, 22, 18])} cor={K.casacoS} sombra="#4E3818" k={k} semRim />
    <Luva c={BT[2]} ang={p.bt1 + p.bt2 + p.t} cor={K.luva} k={k} />
    <Peca d={tubo(PT, [34, 30, 24])} cor={K.calcaS} sombra="#1E1714" k={k} semRim />
    <Bota a={PT} cor={K.botaS} sombra="#140C08" k={k} />
    <Peca d={tubo(PF, [34, 30, 24])} cor={K.calca} sombra={K.calcaS} k={k} />
    <Bota a={PF} cor={K.bota} sombra={K.botaS} k={k} />
    <Peca d={tubo([H, fim(H, 180 + p.t, 75), S], [74, 70, 82])} cor={K.camisa} sombra="#B9AD95" k={k} />
    <Peca d={casaco} cor={K.casaco} sombra={K.casacoS} k={k} />
    <path d={`M${S[0] + 22} ${S[1] + 10} L${H[0] + 20} ${H[1] + 40}`} stroke={k} strokeWidth={4} opacity={0.7} />
    <Peca d={elipse(add(Cb, [-14, 10]), 13, 18)} cor={K.pele} sombra={K.peleS} k={k} />
    <Peca d={elipse(Cb, 56, 62, p.t + p.c, 0.18)} cor={K.pele} sombra={K.peleS} k={k} />
    <Olhos Cb={Cb} rosto={rosto} k={k} />
    <Peca d={elipse(add(Cb, [56, 8]), 15, 13)} cor={K.pele} sombra={K.peleS} k={k} semRim />
    <path d={`M${Cb[0] + 26} ${Cb[1] + 28} q16 -12 34 -2 q8 6 14 0 q-8 16 -22 10 q-14 8 -26 -8 Z`} fill="#20130C" stroke={k} strokeWidth={3} />
    {rosto.boca === "grito" && <ellipse cx={Cb[0] + 40} cy={Cb[1] + 44} rx={12} ry={9} fill="#3A0C12" stroke={k} strokeWidth={4} />}
    <g transform={`rotate(${-(p.t + p.c) * 0.6} ${Cb[0]} ${Cb[1]})`}>
      <Peca d={elipse(add(Cb, [8, -40]), 104, 19, 4)} cor={K.chapeu} sombra={K.chapeuS} k={k} />
      <Peca d={suave([add(Cb, [-50, -44]), add(Cb, [-46, -100]), add(Cb, [4, -92]), add(Cb, [58, -104]), add(Cb, [60, -44])])} cor={K.chapeu} sombra={K.chapeuS} k={k} />
      <path d={`M${Cb[0] - 49} ${Cb[1] - 58} L${Cb[0] + 59} ${Cb[1] - 58}`} stroke="#2C1C10" strokeWidth={14} />
    </g>
    <Peca d={tubo(BF, [27, 23, 19])} cor={K.casaco} sombra={K.casacoS} k={k} />
    {/* espada: brilho somado + lâmina que vai de aço frio a sol */}
    {espada > 0 && <path d={lamina} fill="#FFB347" opacity={Math.min(1, espada)} filter="url(#brilhoG)" stroke="#FFB347" strokeWidth={30} style={{ mixBlendMode: "screen" }} />}
    <path d={lamina} fill={espada > 0.05 ? "#FFD98A" : "#C9C6D8"} stroke={k} strokeWidth={6} opacity={aco} />
    {espada > 0.05 && <path d={tubo([base, fim(mao, angE, 150), ponta], [8, 6, 1], 4)} fill="#fff" opacity={espada} />}
    <path d={`M${fim(mao, angE + 90, 22).join(" ")} L${fim(mao, angE - 90, 22).join(" ")}`} stroke={k} strokeWidth={14} strokeLinecap="round" opacity={aco} />
    <path d={`M${fim(mao, angE + 90, 20).join(" ")} L${fim(mao, angE - 90, 20).join(" ")}`} stroke="#8A6234" strokeWidth={7} strokeLinecap="round" opacity={aco} />
    <Luva c={mao} ang={ang} cor={K.luva} k={k} />
  </g>);
};
export const pontaCacador = (p: Pose): P => { const j = juntas(p), ang = p.bf1 + p.bf2 + p.t; return fim(j.BF[2], ang + p.e, 270); };
export const maoCacador = (p: Pose): P => juntas(p).BF[2];

// vampiro: alto e magro, capa de gola alta (vermelha por dentro), olhos vermelhos
export const Vampiro = ({ p, s, vento = 0, rosto = {} }: Ctx) => {
  const K = CORES.vampiro, k = K.k, j = juntas(p, 1.1);
  const { H, S, Cb, BT, BF, PT, PF } = j;
  const w = Math.sin(s * 6) * 14 + vento;
  const capa = suave([add(S, [-30, -4]), add(S, [30, 0]), add(H, [60 - w * 0.3, 120]), add(H, [-20 - w, 240]), add(H, [-110 - w * 0.9, 220]), add(H, [-80 - w * 0.6, 40])]);
  const dentro = suave([add(S, [-26, 6]), add(H, [-20 - w, 232]), add(H, [-100 - w * 0.9, 212]), add(H, [-70 - w * 0.6, 40])]);
  return (<g>
    <Peca d={capa} cor={K.capaF} sombra="#0C0618" k={k} />
    <Peca d={dentro} cor={K.capaD} sombra={K.capaDS} k={k} semRim />
    <Peca d={tubo(BT, [22, 19, 16])} cor={K.ternoS} sombra="#08050F" k={k} semRim />
    <Luva c={BT[2]} ang={p.bt1 + p.bt2 + p.t} cor={K.luva} k={k} punho={false} />
    <Peca d={tubo(PT, [26, 22, 18])} cor={K.ternoS} sombra="#08050F" k={k} semRim />
    <Bota a={PT} cor="#0A0712" sombra="#05030A" k={k} />
    <Peca d={tubo(PF, [26, 22, 18])} cor={K.terno} sombra={K.ternoS} k={k} />
    <Bota a={PF} cor="#151022" sombra="#0A0712" k={k} />
    <Peca d={tubo([H, fim(H, 180 + p.t, 75), S], [58, 54, 70])} cor={K.terno} sombra={K.ternoS} k={k} />
    <Peca d={poli([add(S, [-6, 6]), add(S, [26, 8]), add(H, [16, -20])])} cor={K.camisa} sombra="#B3ABC8" k={k} semRim />
    <path d={`M${S[0] + 8} ${S[1] + 14} l-10 -8 l0 16 Z M${S[0] + 8} ${S[1] + 14} l10 -8 l0 16 Z`} fill="#A8162E" />
    {/* gola alta atrás da cabeça */}
    <Peca d={poli([add(S, [-44, 4]), add(Cb, [-60, -60]), add(Cb, [-10, -10]), add(S, [30, 0])])} cor={K.capaD} sombra={K.capaDS} k={k} semRim />
    <Peca d={poli([add(Cb, [-24, -6]), add(Cb, [-70, -34]), add(Cb, [-30, 18])])} cor={K.pele} sombra={K.peleS} k={k} />
    <Peca d={elipse(Cb, 48, 66, p.t + p.c, 0.22)} cor={K.pele} sombra={K.peleS} k={k} />
    <Peca d={suave([add(Cb, [-50, 10]), add(Cb, [-54, -50]), add(Cb, [0, -72]), add(Cb, [40, -58]), add(Cb, [52, -26]), add(Cb, [22, -44]), add(Cb, [8, -26]), add(Cb, [-14, -44]), add(Cb, [-26, 0])])} cor={K.cabelo} sombra="#05030A" k={k} />
    <Olhos Cb={Cb} rosto={rosto} k={k} iris="#FF2E46" brilhoOlho dx={14} />
    <path d={`M${Cb[0] + 46} ${Cb[1] - 2} l22 18 l-20 6`} fill={K.pele} stroke={k} strokeWidth={4} strokeLinejoin="round" />
    {rosto.boca === "grito"
      ? <g><ellipse cx={Cb[0] + 30} cy={Cb[1] + 36} rx={16} ry={12} fill="#2A0610" stroke={k} strokeWidth={4} /><path d={`M${Cb[0] + 20} ${Cb[1] + 26} l4 12 l4 -12 M${Cb[0] + 34} ${Cb[1] + 26} l4 12 l4 -12`} fill="#fff" /></g>
      : <path d={`M${Cb[0] + 16} ${Cb[1] + 34} q16 6 30 -4`} stroke={k} strokeWidth={4} fill="none" />}
    <Peca d={tubo(BF, [22, 19, 16])} cor={K.terno} sombra={K.ternoS} k={k} />
    <Luva c={BF[2]} ang={p.bf1 + p.bf2 + p.t} cor={K.luva} k={k} punho={false} />
  </g>);
};

// vistas de cima (para a câmera em grua): sprites deitados no chão
export const CacadorTopo = ({ giro, espada }: { giro: number; espada: number }) => {
  const K = CORES.cacador, k = K.k, ponta = fim([0, 0], giro, 300);
  return (<g>
    {espada > 0 && <line x1={0} y1={0} x2={ponta[0]} y2={ponta[1]} stroke="#FFB347" strokeWidth={40} filter="url(#brilhoG)" opacity={0.8} />}
    <line x1={0} y1={0} x2={ponta[0]} y2={ponta[1]} stroke="#FFF1C2" strokeWidth={14} strokeLinecap="round" />
    <Peca d={elipse([0, 0], 62, 40, -giro + 90)} cor={K.casaco} sombra={K.casacoS} k={k} />
    <Peca d={elipse([0, 0], 70, 70)} cor={K.chapeu} sombra={K.chapeuS} k={k} />
    <Peca d={elipse([0, 0], 38, 38)} cor={K.chapeu} sombra={K.chapeuS} k={k} />
  </g>);
};
export const VampiroTopo = ({ ang, abre = 1 }: { ang: number; abre?: number }) => {
  const K = CORES.vampiro, k = K.k, f = (x: number, y: number): P => { const a = rad(ang); return [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)]; };
  const asa = (sg: number) => poli([f(0, -10), f(sg * 70 * abre, -40), f(sg * 150 * abre, -10), f(sg * 120 * abre, 30), f(sg * 140 * abre, 70), f(sg * 60 * abre, 50), f(0, 40)]);
  return (<g>
    <Peca d={asa(1)} cor={K.capaD} sombra={K.capaDS} k={k} /><Peca d={asa(-1)} cor={K.capaD} sombra={K.capaDS} k={k} />
    <Peca d={elipse(f(0, 10), 38, 52, -ang)} cor={K.terno} sombra={K.ternoS} k={k} />
    <Peca d={elipse(f(0, -20), 30, 30)} cor={K.cabelo} sombra="#05030A" k={k} />
  </g>);
};

// ---------- palco 2.5D ----------
export type Cam = { tx: number; ty: number; tz: number; pitch: number; yaw: number; zoom: number };
export type ChaveCam = Cam & { t: number; corte?: boolean };
export const camEm = (s: number, ch: ChaveCam[]): Cam => {
  let i = 0;
  while (i < ch.length - 1 && s >= ch[i + 1].t) i++;
  const a = ch[i], b = ch[i + 1];
  if (!b || b.corte) { const dt = s - a.t; return { ...a, zoom: a.zoom * (1 + 0.015 * dt) }; } // nunca parada
  const u = interpolate(s, [a.t, b.t], [0, 1], { ...C, easing: Easing.bezier(0.65, 0, 0.35, 1) });
  return { tx: lerp(a.tx, b.tx, u), ty: lerp(a.ty, b.ty, u), tz: lerp(a.tz, b.tz, u), pitch: lerp(a.pitch, b.pitch, u), yaw: lerp(a.yaw, b.yaw, u), zoom: lerp(a.zoom, b.zoom, u) };
};
export const CamCtx = React.createContext<Cam>({ tx: 0, ty: 0, tz: 0, pitch: 0, yaw: 0, zoom: 1 });
export const Mundo = ({ cam, cx = 540, cy = 1150, persp = 1500, tremor = [0, 0], children }: { cam: Cam; cx?: number; cy?: number; persp?: number; tremor?: P; children: React.ReactNode }) => (
  <div style={{ position: "absolute", inset: 0, perspective: persp, perspectiveOrigin: `${cx}px ${cy}px`, overflow: "hidden" }}>
    <div style={{ position: "absolute", left: cx + tremor[0], top: cy + tremor[1], width: 0, height: 0, transformStyle: "preserve-3d",
      transform: `scale(${cam.zoom}) rotateX(${-cam.pitch}deg) rotateY(${cam.yaw}deg) translate3d(${-cam.tx}px, ${-cam.ty}px, ${-cam.tz}px)` }}>
      <CamCtx.Provider value={cam}>{children}</CamCtx.Provider>
    </div>
  </div>
);
// profundidade de (x,z) na vista da câmera (maior = mais perto), igual à transformação de Mundo
export const prof = (cam: Cam, x: number, z: number) => { const r = (cam.yaw * Math.PI) / 180; return -(x - cam.tx) * Math.sin(r) + (z - cam.tz) * Math.cos(r); };
// pintor: cada objeto em pé num palco próprio, do mais longe ao mais perto (a ordenação 3D do Chrome corta planos grandes)
export const Pintor = ({ cam, tremor, itens }: { cam: Cam; tremor?: P; itens: { x: number; z: number; el: React.ReactNode }[] }) => (
  <>{itens.map((it, i) => ({ ...it, i, d: prof(cam, it.x, it.z) })).sort((u, v) => u.d - v.d || u.i - v.i)
    .map((it) => <Mundo key={it.i} cam={cam} tremor={tremor}>{it.el}</Mundo>)}</>
);
// objeto em pé (billboard) com origem no pé; vira para a câmera no giro e até `ate` graus na inclinação
export const Obj = ({ x, y = 0, z, w = 900, h = 1100, ate = 20, op = 1, children }: { x: number; y?: number; z: number; w?: number; h?: number; ate?: number; op?: number; children: React.ReactNode }) => {
  const cam = React.useContext(CamCtx);
  return (
    <div style={{ position: "absolute", left: -w / 2, top: -h, width: w, height: h, transformOrigin: "50% 100%", opacity: op, transformStyle: "preserve-3d",
      transform: `translate3d(${x}px, ${y}px, ${z}px) rotateY(${-cam.yaw}deg) rotateX(${Math.min(cam.pitch, ate)}deg)` }}>
      <svg width={w} height={h} viewBox={`${-w / 2} ${-h} ${w} ${h}`} style={{ overflow: "visible" }}>{children}</svg>
    </div>
  );
};
// objeto deitado no chão (vista de cima), centro em (x,z), altura acima do chão y (negativo = acima)
export const Deitado = ({ x, y = 0, z, w = 900, op = 1, children }: { x: number; y?: number; z: number; w?: number; op?: number; children: React.ReactNode }) => (
  <div style={{ position: "absolute", left: -w / 2, top: -w / 2, width: w, height: w, opacity: op, transform: `translate3d(${x}px, ${y - 1}px, ${z}px) rotateX(90deg)` }}>
    <svg width={w} height={w} viewBox={`${-w / 2} ${-w / 2} ${w} ${w}`} style={{ overflow: "visible" }}>{children}</svg>
  </div>
);

export const Defs2 = () => (
  <svg width={0} height={0} style={{ position: "absolute" }}><defs>
    <filter id="brilhoG" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="16" /></filter>
    <filter id="brilho" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="6" /></filter>
    <filter id="nuvem" x="-50%" y="-50%" width="200%" height="200%"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves={3} seed={4} /><feDisplacementMap in="SourceGraphic" scale="60" /><feGaussianBlur stdDeviation="6" /></filter>
    <radialGradient id="luzQ"><stop offset="0" stopColor="#FFD27A" stopOpacity="0.95" /><stop offset="0.4" stopColor="#E9B45A" stopOpacity="0.45" /><stop offset="1" stopColor="#E9B45A" stopOpacity="0" /></radialGradient>
    <radialGradient id="haloL"><stop offset="0.45" stopColor="#F4EBC8" stopOpacity="0.45" /><stop offset="1" stopColor="#F4EBC8" stopOpacity="0" /></radialGradient>
  </defs></svg>
);
