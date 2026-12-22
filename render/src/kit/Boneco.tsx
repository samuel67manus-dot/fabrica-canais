// Boneco v6: personagem de frente em 3/4 no estilo da referência Órbita (docs/pesquisa/receita-orbita.md no projeto-mãe).
// Braço em tubo sem cotovelo, sombra dura grande em roxo do lado oposto à luz, fio creme do lado da luz.
// O corpo é simétrico: para olhar ao outro lado use v negativo, nunca scale(-1) (inverteria a luz).
import React from "react";
import { suave, elipse, tubo, poli, P, lerp } from "./Toon2";

export const K = "#150D22";
export const mix = (a: string, b: string, t: number) => {
  const p = (h: string) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
  const x = p(a), y = p(b);
  return `#${x.map((v, i) => Math.round(lerp(v, y[i], t)).toString(16).padStart(2, "0")).join("")}`;
};
export type Amb = { lado: 1 | -1; rim: string; sombra: string; tinta: string; forca: number; sil?: string };
export const NOITE: Amb = { lado: -1, rim: "#FFEFC9", sombra: "#231444", tinta: "#4A3A8C", forca: 0.14 };
export const AmbCtx = React.createContext<Amb>(NOITE);

let seq = 0;
// w = largura da peça: a sombra cobre cerca de um terço dela
export const Pc = ({ d, cor, w = 100, rim = 11, k = 8, semSombra = false }: { d: string; cor: string; w?: number; rim?: number; k?: number; semSombra?: boolean }) => {
  const A = React.useContext(AmbCtx);
  const id = React.useMemo(() => `bn${seq++}`, []);
  if (A.sil) return <path d={d} fill={A.sil} stroke={A.sil} strokeWidth={k} strokeLinejoin="round" />;
  const c = mix(cor, A.tinta, A.forca);
  return (<g>
    <clipPath id={`${id}c`}><path d={d} /></clipPath>
    <mask id={`${id}m`} maskUnits="userSpaceOnUse" x={-3000} y={-3000} width={6000} height={6000}><path d={d} fill="#fff" /><path d={d} fill="#000" transform={`translate(${-A.lado * rim} ${rim * 0.45})`} /></mask>
    <g clipPath={`url(#${id}c)`}>
      <path d={d} fill={semSombra ? c : mix(c, A.sombra, 0.62)} />
      {!semSombra && <path d={d} fill={c} transform={`translate(${A.lado * w * 0.32} ${-w * 0.06})`} />}
    </g>
    {rim > 0 && <path d={d} fill={A.rim} mask={`url(#${id}m)`} />}
    <path d={d} fill="none" stroke={K} strokeWidth={k} strokeLinejoin="round" />
  </g>);
};
const Traco = ({ d, w = 6, cor = K, op = 1 }: { d: string; w?: number; cor?: string; op?: number }) => React.useContext(AmbCtx).sil ? null : <path d={d} stroke={cor} strokeWidth={w} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={op} />;

export type Mao = "aberta" | "punho" | "aponta";
export type BocaT = "fala" | "riso" | "maroto" | "seria" | "grito" | "tremida" | "bico" | "triste";
export type PoseB = {
  x: number; y: number; rot: number; ex: number; ey: number; // corpo inteiro: posição, giro, esticar
  v: number; inc: number; cab: number; ag: number;           // giro do rosto (-1..1), tronco, cabeça, agachar (px)
  ex1: number; ey1: number; b1: number; ex2: number; ey2: number; b2: number; // mãos (relativas ao ombro) e curva do braço; 1 = esquerda da tela
  p1x: number; p1y: number; p2x: number; p2y: number;        // pés
  mx: number; my: number; pal: number; pal2: number; raiva: number; sob: number; // olhar, pálpebras (0 aberta, 1 fechada), sobrancelha
  h1: Mao; h2: Mao; boca: BocaT;
};
export const BASE: PoseB = { x: 0, y: 0, rot: 0, ex: 1, ey: 1, v: 0.4, inc: 0, cab: 0, ag: 0, ex1: -40, ey1: 215, b1: 30, ex2: 40, ey2: 215, b2: -30,
  p1x: -62, p1y: 0, p2x: 62, p2y: 0, mx: 0.4, my: 0, pal: 0.12, pal2: 0.12, raiva: 0, sob: 0, h1: "aberta", h2: "aberta", boca: "seria" };
export type Chave = [number, Partial<PoseB>];
const misturaP = (a: PoseB, b: PoseB, u: number): PoseB => {
  const o = { ...(u >= 0.5 ? b : a) } as Record<string, unknown>;
  (Object.keys(a) as (keyof PoseB)[]).forEach((c) => { if (typeof a[c] === "number") o[c] = lerp(a[c] as number, b[c] as number, u); });
  return o as unknown as PoseB;
};
// pose, estalo, pose: recua 2 quadros, troca em 3, passa 9% e assenta. Fora disso a pose fica PARADA de propósito.
export const estalo = (t: number, chaves: Chave[], fps = 30): { p: PoseB; rastro: PoseB[]; dt: number } => {
  const ps = chaves.map(([, p]) => ({ ...BASE, ...p }));
  const q = (i: number) => Math.round((t - chaves[i][0]) * fps);
  let i = 0;
  while (i < chaves.length - 1 && q(i + 1) >= 0) i++;
  if (i < chaves.length - 1 && q(i + 1) >= -2) return { p: misturaP(ps[i], ps[i + 1], -0.1), rastro: [], dt: 9 };
  if (i === 0) return { p: ps[0], rastro: [], dt: t };
  const f = q(i), u = [0.42, 0.88, 1.1, 1.05, 1.02][f] ?? 1;
  return { p: misturaP(ps[i - 1], ps[i], u), rastro: f < 2 ? [u - 0.32, u - 0.16].map((x) => misturaP(ps[i - 1], ps[i], Math.max(0, x))) : [], dt: f / fps };
};

export type Fig = {
  tipo: "saci" | "viajante" | "escritor";
  pele: string; cabelo: string; corpo: string; camisa: string; calca: string; pe: string; chapeu: string;
  perna: number; tr: number; lt: number; bw: number;
};
export const SACI: Fig = { tipo: "saci", pele: "#8A5230", cabelo: "#1D1220", corpo: "#D9962E", camisa: "#8A5230", calca: "#D32F2A", pe: "#8A5230", chapeu: "#E0312C", perna: 250, tr: 215, lt: 88, bw: 44 };
export const VIAJANTE: Fig = { tipo: "viajante", pele: "#D39A6A", cabelo: "#3A241C", corpo: "#4F7A78", camisa: "#EADFC6", calca: "#5B4636", pe: "#3B2620", chapeu: "#A48A5C", perna: 330, tr: 300, lt: 128, bw: 60 };
export const ESCRITOR: Fig = { ...VIAJANTE, tipo: "escritor", pele: "#DDAA80", corpo: "#4A4458", camisa: "#F2EBDD", cabelo: "#1C141C" };

const curva = (a: P, m: P, b: P): P[] => { const c: P = [2 * m[0] - (a[0] + b[0]) / 2, 2 * m[1] - (a[1] + b[1]) / 2];
  return [...Array(7)].map((_, i) => { const u = i / 6, v = 1 - u; return [v * v * a[0] + 2 * u * v * c[0] + u * u * b[0], v * v * a[1] + 2 * u * v * c[1] + u * u * b[1]] as P; }); };
const MaoD = ({ de, em, t, cor, h, lado }: { de: P; em: P; t: Mao; cor: string; h: number; lado: 1 | -1 }) => {
  const a = (Math.atan2(em[1] - de[1], em[0] - de[0]) * 180) / Math.PI;
  const dedo = (g: number, l: number, w = 0.66) => { const r = (g * Math.PI) / 180; return tubo([[Math.cos(r) * h * 0.4, Math.sin(r) * h * 0.4], [Math.cos(r) * h * l, Math.sin(r) * h * l]], [h * w, h * w * 0.86], 3); };
  return (<g transform={`translate(${em[0]} ${em[1]}) rotate(${a}) scale(1 ${lado})`}>
    {t === "aberta" && [-40, -8, 24].map((g) => <Pc key={g} d={dedo(g, 2)} cor={cor} w={12} rim={0} k={6} />)}
    {t === "aberta" && <Pc d={dedo(82, 1.6)} cor={cor} w={12} rim={0} k={6} />}
    {t === "aponta" && <Pc d={dedo(-6, 2.6, 0.7)} cor={cor} w={12} rim={0} k={6} />}
    <Pc d={elipse([h * 0.35, 0], h * 0.98, h * 0.86)} cor={cor} w={h} rim={5} k={7} />
    {t !== "aberta" && <Traco d={`M${h * 0.9} ${-h * 0.35} q${h * 0.3} ${h * 0.16} 0 ${h * 0.34} M${h * 0.95} ${h * 0.1} q${h * 0.26} ${h * 0.16} 0 ${h * 0.32}`} w={5} />}
  </g>);
};

const Olho = ({ x, y, r, p, pal, lado, pele }: { x: number; y: number; r: number; p: PoseB; pal: number; lado: 1 | -1; pele: string }) => {
  const A = React.useContext(AmbCtx), id = React.useMemo(() => `ol${seq++}`, []);
  const c = mix(pele, A.tinta, A.forca), yl = -r + 2 * r * pal, g = p.raiva * 16 * lado;
  if (pal > 0.92) return <Traco d={`M${x - r} ${y + 4} Q${x} ${y + r * 0.75} ${x + r} ${y + 4}`} w={9} />;
  return (<g transform={`translate(${x} ${y})`}>
    <clipPath id={id}><circle r={r} /></clipPath>
    <circle r={r} fill="#FFFDF6" />
    <g clipPath={`url(#${id})`}>
      <circle cx={p.mx * r * 0.42} cy={p.my * r * 0.42} r={r * 0.5} fill="#5A3318" />
      <circle cx={p.mx * r * 0.42} cy={p.my * r * 0.42} r={r * 0.3} fill={K} />
      <circle cx={p.mx * r * 0.42 - r * 0.16} cy={p.my * r * 0.42 - r * 0.2} r={r * 0.13} fill="#fff" />
      <g transform={`rotate(${g})`}><rect x={-r * 1.6} y={-r * 2.4} width={r * 3.2} height={r * 2.4 + yl} fill={mix(c, A.sombra, 0.3)} /><line x1={-r * 1.6} x2={r * 1.6} y1={yl} y2={yl} stroke={K} strokeWidth={8} /></g>
    </g>
    <circle r={r} fill="none" stroke={K} strokeWidth={7} />
  </g>);
};

const BocaF = ({ b, ab, x }: { b: BocaT; ab: number; x: number }) => {
  const esc = "#3A0D16", id = React.useMemo(() => `bc${seq++}`, []);
  const aberta = (d: string, dentes = true, ly = 104) => (<g><clipPath id={id}><path d={d} /></clipPath><path d={d} fill={esc} />
    <g clipPath={`url(#${id})`}><ellipse cx={4} cy={ly} rx={34} ry={20} fill="#D8574E" />{dentes && <rect x={-70} y={36} width={140} height={27} fill="#fff" />}</g>
    <path d={d} fill="none" stroke={K} strokeWidth={7} strokeLinejoin="round" /></g>);
  const c = (() => {
    switch (b) {
      case "riso": return aberta("M-58 48 Q0 62 58 44 Q54 108 4 112 Q-50 108 -58 48 Z");
      case "fala": return ab < 0.12 ? <Traco d="M-34 64 Q4 78 42 58" w={8} /> : aberta(`M-38 58 Q2 ${56 - 6 * ab} 42 54 Q40 ${66 + 44 * ab} 4 ${70 + 44 * ab} Q-32 ${66 + 44 * ab} -38 58 Z`, ab > 0.4, 80 + 38 * ab);
      case "maroto": return (<g><path d="M-46 58 Q4 78 56 40 Q50 88 6 92 Q-34 90 -46 58 Z" fill="#fff" stroke={K} strokeWidth={7} strokeLinejoin="round" /><Traco d="M-38 74 Q8 88 52 62 M-14 70 v18 M12 71 v20 M34 62 v20" w={4} /><Traco d="M48 32 q12 4 14 18" w={7} /></g>);
      case "grito": return aberta("M-34 52 Q2 40 38 52 Q48 118 2 122 Q-44 118 -34 52 Z", true, 116);
      case "tremida": return <Traco d="M-44 72 q11 -14 22 0 t22 0 t22 0 t22 0" w={8} />;
      case "bico": return <ellipse cx={8} cy={68} rx={13} ry={15} fill={esc} stroke={K} strokeWidth={7} />;
      case "triste": return <Traco d="M-32 80 Q4 52 40 78" w={8} />;
      default: return <Traco d="M-32 68 Q4 74 40 64" w={8} />;
    }
  })();
  return <g transform={`translate(${x} 0)`}>{c}</g>;
};

export const Chapeu = ({ cor }: { cor: string }) => (<g>
  <Pc d={suave([[-112, -70], [-108, -172], [-52, -216], [0, -186], [52, -216], [108, -172], [112, -70]])} cor={cor} w={200} />
  <Pc d={suave([[-116, -62], [-114, -106], [0, -96], [114, -106], [116, -62], [0, -52]])} cor="#4A2B22" w={200} rim={0} />
  <Pc d={elipse([0, -64], 196, 30)} cor={cor} w={150} />
</g>);
export const Gorro = ({ cor, sw = 0 }: { cor: string; sw?: number }) => (<g>
  <Pc d={suave([[-126, -26], [-122, -96], [-78, -178], [4, -246], [96, -250 + sw * 0.4], [168 + sw * 0.3, -186 + sw], [176 + sw * 0.3, -132 + sw], [138, -146 + sw * 0.8], [104, -176], [112, -110], [126, -26], [0, -66]])} cor={cor} w={230} />
  <Traco d="M-52 -160 Q-20 -140 10 -168 M96 -176 Q70 -196 40 -200" w={6} op={0.75} />
</g>);

// origem no chão entre os pés. ab = abertura da boca (só vale com boca "fala")
export const Boneco = ({ fig, p, ab = 0, dt = 9, costas = false, semChapeu = false, semBraco2 = false, naMao1, naMao2 }: { fig: Fig; p: PoseB; ab?: number; dt?: number; costas?: boolean; semChapeu?: boolean; semBraco2?: boolean; naMao1?: React.ReactNode; naMao2?: React.ReactNode }) => {
  const sil = React.useContext(AmbCtx).sil, { tr, lt, bw } = fig, saci = fig.tipo === "saci";
  const hy = -fig.perna + p.ag, sw = 46 * Math.exp(-6 * dt) * Math.cos(dt * 24); // ponta do gorro segue depois
  const perna = (hx: number, px: number, py: number, w: number, cor: string): string => { const dobra = p.ag * 0.55 + Math.max(0, -py) * 0.5;
    return tubo([[hx, hy], [(hx + px) / 2 + (px >= 0 ? 1 : -1) * dobra, (hy + py) / 2], [px, py - 24]], [w * 1.12, w, w * 0.86]); };
  const sapato = (px: number, py: number) => <Pc d={suave([[px - 66 + p.v * 26, py - 8], [px - 52 + p.v * 26, py - 50], [px + 6 + p.v * 20, py - 60], [px + 62 + p.v * 34, py - 42], [px + 76 + p.v * 34, py - 6], [px + p.v * 26, py + 8]])} cor={fig.pe} w={110} />;
  const braco = (lado: 1 | -1) => {
    const o: P = [lado * (lt - bw * 0.32), -tr + bw * 0.62], m: P = lado < 0 ? [o[0] + p.ex1, o[1] + p.ey1] : [o[0] + p.ex2, o[1] + p.ey2], b = lado < 0 ? p.b1 : p.b2;
    const l = Math.hypot(m[0] - o[0], m[1] - o[1]) || 1, meio: P = [(o[0] + m[0]) / 2 - ((m[1] - o[1]) / l) * b * 1.7, (o[1] + m[1]) / 2 + ((m[0] - o[0]) / l) * b * 1.7];
    const manga = saci ? fig.pele : fig.corpo, na = lado < 0 ? naMao1 : naMao2;
    const pu = (u: number): P => [lerp(meio[0], m[0], u), lerp(meio[1], m[1], u)];
    return (<g>
      {na && <g transform={`translate(${m[0]} ${m[1]})`}>{na}</g>}
      <Pc d={tubo(curva(o, meio, m), [1.06, 1.04, 1.02, 1, 0.96, 0.9, 0.82].map((x) => x * bw), 3)} cor={manga} w={bw} rim={9} />
      {!saci && <Pc d={tubo([pu(0.86), pu(1)], [bw * 0.98, bw * 0.98], 2)} cor={fig.camisa} w={bw} rim={0} k={6} />}
      <MaoD de={meio} em={m} lado={lado} t={lado < 0 ? p.h1 : p.h2} cor={fig.pele} h={bw * 0.66} />
    </g>);
  };
  const alto1 = p.ey1 < 40, alto2 = p.ey2 < 40, vx = p.v * 40;
  const lat = costas ? 0 : p.v * lt * 0.3; // linha do meio do corpo acompanha o giro
  const tronco = suave([[-lt, -tr + 26], [-lt * 0.62, -tr - 8], [lt * 0.62, -tr - 8], [lt, -tr + 26], [lt * 1.04, -tr * 0.4], [lt * 0.86, 14], [-lt * 0.86, 14], [-lt * 1.04, -tr * 0.4]]);
  return (<g transform={`translate(${p.x} ${p.y}) rotate(${p.rot}) scale(${p.ex} ${p.ey})`}>
    {saci ? (<g><Pc d={perna(0, p.p1x + 62, p.p1y, 56, fig.pele)} cor={fig.pele} w={56} />{sapato(p.p1x + 62, p.p1y)}</g>)
      : (<g><Pc d={perna(-lt * 0.44, p.p1x, p.p1y, 76, fig.calca)} cor={fig.calca} w={76} />{sapato(p.p1x, p.p1y)}<Pc d={perna(lt * 0.44, p.p2x, p.p2y, 76, fig.calca)} cor={fig.calca} w={76} />{sapato(p.p2x, p.p2y)}</g>)}
    <g transform={`translate(0 ${hy}) rotate(${p.inc})`}>
      {saci && <Pc d={suave([[-lt * 0.98, -44], [lt * 0.98, -44], [lt * 0.96, 40], [62, 92], [58, 150], [-58, 150], [-62, 92], [-lt * 0.96, 40]])} cor={fig.calca} w={lt * 2} />}
      <Pc d={tronco} cor={saci ? fig.pele : fig.camisa} w={lt * 2} />
      {!costas && saci && <Traco d={`M${lat - 6} -58 q8 8 14 0 M${lat - 46} ${-tr + 84} q22 14 40 2 M${lat + 12} ${-tr + 86} q20 12 38 -2`} w={5} op={0.55} />}
      {/* colete ou paletó aberto: duas abas que acompanham o giro */}
      {costas ? <Pc d={tronco} cor={fig.corpo} w={lt * 2} /> : (<g>
        <Pc d={suave([[-lt * 1.03, -tr + 22], [-lt * 0.55, -tr - 10], [lat - lt * 0.3, -tr + 6], [lat - lt * (saci ? 0.42 : 0.2), -tr * 0.4], [lat - lt * 0.34, saci ? -34 : 44], [-lt * 1.02, saci ? -30 : 40], [-lt * 1.1, -tr * 0.4]])} cor={fig.corpo} w={lt} />
        <Pc d={suave([[lt * 1.03, -tr + 22], [lt * 0.55, -tr - 10], [lat + lt * 0.3, -tr + 6], [lat + lt * (saci ? 0.42 : 0.2), -tr * 0.4], [lat + lt * 0.34, saci ? -34 : 44], [lt * 1.02, saci ? -30 : 40], [lt * 1.1, -tr * 0.4]])} cor={fig.corpo} w={lt} />
        {fig.tipo === "escritor" && <Pc d={poli([[lat - 16, -tr + 8], [lat + 16, -tr + 8], [lat + 22, -tr * 0.45], [lat, -tr * 0.36], [lat - 22, -tr * 0.45]])} cor="#A33A3A" w={40} rim={0} />}
      </g>)}
      {!alto1 && braco(-1)}{!alto2 && !semBraco2 && braco(1)}
      <Pc d={tubo([[p.v * 4, -tr + 14], [p.v * 8, -tr - 40]], [62, 58], 2)} cor={fig.pele} w={90} rim={7} />
      {!saci && !costas && <Pc d={poli([[lat * 0.6 - 62, -tr - 22], [lat * 0.6, -tr + 12], [lat * 0.6 + 62, -tr - 22], [lat * 0.6 + 76, -tr + 16], [lat * 0.6 + 26, -tr + 44], [lat * 0.6, -tr + 16], [lat * 0.6 - 26, -tr + 44], [lat * 0.6 - 76, -tr + 16]])} cor={fig.camisa} w={60} rim={0} />}
      <g transform={`translate(${p.v * 12} ${-tr - 26}) rotate(${p.cab})`}><g transform="translate(0 -122)">
        {[-1, 1].map((l) => <Pc key={l} d={elipse([l * 112 - p.v * 16, 10], 24 - l * p.v * -7, 32)} cor={fig.pele} w={40} rim={7} />)}
        <Pc d={suave([[-70, -124], [70, -124], [122, -60], [120, 40], [78, 112], [0, 136], [-78, 112], [-120, 40], [-122, -60]])} cor={fig.pele} w={235} rim={12} />
        {costas ? <Pc d={suave([[-70, -124], [70, -124], [122, -60], [118, 30], [84, 78], [0, 92], [-84, 78], [-118, 30], [-122, -60]])} cor={fig.cabelo} w={235} rim={8} /> : !sil && (<g>
          {fig.tipo !== "saci" && (<g>
            <Pc d={suave([[-124, -70], [-88, -92], [-100, -20], [-108, 40], [-128, 20]])} cor={fig.cabelo} w={30} rim={0} k={6} />
            <Pc d={suave([[124, -70], [88, -92], [100, -20], [108, 40], [128, 20]])} cor={fig.cabelo} w={30} rim={0} k={6} />
            {semChapeu && <Traco d="M-14 -120 q-22 -44 -52 -34 M6 -122 q2 -48 36 -54 M20 -118 q30 -30 52 -14" w={7} cor={fig.cabelo} />}
          </g>)}
          {fig.tipo === "escritor" && <Pc d={suave([[-124, -40], [-120, -110], [-40, -150], [60, -148], [122, -104], [124, -40], [96, -82], [20, -104], [-60, -92]])} cor={fig.cabelo} w={200} />}
          <ellipse cx={vx - 74} cy={44} rx={26} ry={15} fill="#E8604A" opacity={0.28} /><ellipse cx={vx + 74} cy={44} rx={26} ry={15} fill="#E8604A" opacity={0.28} />
          <Olho x={vx - 45} y={-14} r={37 + Math.min(0, p.v) * -2 - Math.max(0, -p.v) * 6} p={p} pal={p.pal} lado={1} pele={fig.pele} />
          <Olho x={vx + 45} y={-14} r={37 - Math.max(0, p.v) * 5} p={p} pal={p.pal2} lado={-1} pele={fig.pele} />
          {[-1, 1].map((l) => <Traco key={l} d={`M${vx + l * 45 - 34} ${-64 - p.sob + (l < 0 ? -8 : 14) * p.raiva} Q${vx + l * 45} ${-80 - p.sob * 1.2 + p.raiva * 12} ${vx + l * 45 + 34} ${-64 - p.sob + (l < 0 ? 14 : -8) * p.raiva}`} w={fig.tipo === "escritor" ? 24 : 14} cor={fig.cabelo} />)}
          <BocaF b={p.boca} ab={ab} x={vx * 1.05} />
          {fig.tipo !== "saci" && <Pc d={suave([[vx * 1.2 - 62, 62], [vx * 1.2 - 22, 34], [vx * 1.2, 42], [vx * 1.2 + 22, 34], [vx * 1.2 + 62, 62], [vx * 1.2 + 20, 60], [vx * 1.2, 54], [vx * 1.2 - 20, 60]])} cor={fig.cabelo} w={70} rim={0} k={6} />}
          {(() => { const n = vx * 1.45, s = p.v >= 0 ? 1 : -1; return <Pc d={suave([[n - s * 6, 8], [n + s * 12, 12], [n + s * 32, 38], [n + s * 10, 54], [n - s * 20, 48], [n - s * 14, 24]])} cor={fig.pele} w={34} rim={5} k={7} />; })()}
        </g>)}
        {!semChapeu && (fig.tipo === "saci" ? <Gorro cor={fig.chapeu} sw={sw} /> : fig.tipo === "viajante" ? <Chapeu cor={fig.chapeu} /> : null)}
      </g></g>
      {alto1 && braco(-1)}{alto2 && braco(1)}
    </g>
  </g>);
};
