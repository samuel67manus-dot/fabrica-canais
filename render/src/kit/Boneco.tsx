// Boneco v6: personagem de frente em 3/4 no estilo da referência Órbita (docs/pesquisa/receita-orbita.md no projeto-mãe).
// Braço em tubo sem cotovelo, sombra dura grande em roxo do lado oposto à luz, fio creme do lado da luz.
// O corpo é simétrico: para olhar ao outro lado use v negativo, nunca scale(-1) (inverteria a luz).
import React from "react";
import { suave, elipse, tubo, poli, P, lerp } from "./Toon2";
import { Atras, Cabeca, MASCARA, Peito, type Traje } from "./Trajes";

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
export type BocaT = "fala" | "fala_tensa" | "reta" | "riso" | "maroto" | "seria" | "grito" | "tremida" | "bico" | "triste";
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
  tipo: "saci" | "viajante" | "escritor" | "livre"; // "livre" = montado por l (vocabulário fechado, usado pela fábrica)
  pele: string; cabelo: string; corpo: string; camisa: string; calca: string; pe: string; chapeu: string;
  perna: number; tr: number; lt: number; bw: number; l?: Livre;
};
export const SACI: Fig = { tipo: "saci", pele: "#8A5230", cabelo: "#1D1220", corpo: "#D9962E", camisa: "#8A5230", calca: "#D32F2A", pe: "#8A5230", chapeu: "#E0312C", perna: 250, tr: 215, lt: 88, bw: 44 };
export const VIAJANTE: Fig = { tipo: "viajante", pele: "#D39A6A", cabelo: "#3A241C", corpo: "#4F7A78", camisa: "#EADFC6", calca: "#5B4636", pe: "#3B2620", chapeu: "#A48A5C", perna: 330, tr: 300, lt: 128, bw: 60 };
export const ESCRITOR: Fig = { ...VIAJANTE, tipo: "escritor", pele: "#DDAA80", corpo: "#4A4458", camisa: "#F2EBDD", cabelo: "#1C141C" };

export type CabeloL = "curto" | "longo" | "coque" | "careca" | "fogo" | "coroa" | "capacete" | "chifres" | "gorro" | "chapeu" | "turbante" | "palha" | "lenco" | "cartola" | "prato";
export type RoupaL = "colete" | "tunica" | "quimono" | "manto" | "vestido" | "armadura" | "folhas" | "cauda" | "pelo";
export type Livre = { cabelo: CabeloL; roupa: RoupaL; barba: "nenhuma" | "bigode" | "cheia" | "longa"; cor2: string; capa?: string | null; ciclope?: boolean; orelhas?: boolean; umaPerna?: boolean; garras?: boolean; bocaBarriga?: boolean; pesTras?: boolean; traje?: Traje; mascara?: string; luva?: string };

const curva = (a: P, m: P, b: P): P[] => { const c: P = [2 * m[0] - (a[0] + b[0]) / 2, 2 * m[1] - (a[1] + b[1]) / 2];
  return [...Array(7)].map((_, i) => { const u = i / 6, v = 1 - u; return [v * v * a[0] + 2 * u * v * c[0] + u * u * b[0], v * v * a[1] + 2 * u * v * c[1] + u * u * b[1]] as P; }); };
const MaoD = ({ de, em, t, cor, h, lado, garras }: { de: P; em: P; t: Mao; cor: string; h: number; lado: 1 | -1; garras?: boolean }) => {
  const a = (Math.atan2(em[1] - de[1], em[0] - de[0]) * 180) / Math.PI;
  const dedo = (g: number, l: number, w = 0.66) => { const r = (g * Math.PI) / 180; return tubo([[Math.cos(r) * h * 0.4, Math.sin(r) * h * 0.4], [Math.cos(r) * h * l, Math.sin(r) * h * l]], [h * w, h * w * 0.86], 3); };
  return (<g transform={`translate(${em[0]} ${em[1]}) rotate(${a}) scale(1 ${lado})`}>
    {t === "aberta" && [-40, -8, 24].map((g) => <Pc key={g} d={dedo(g, 2)} cor={cor} w={12} rim={0} k={6} />)}
    {t === "aberta" && <Pc d={dedo(82, 1.6)} cor={cor} w={12} rim={0} k={6} />}
    {garras && t !== "punho" && (t === "aberta" ? [-40, -8, 24] : [-6]).map((g) => <g key={`g${g}`} transform={`rotate(${g}) translate(${h * (t === "aberta" ? 1.9 : 2.5)} 0)`}><Pc d={poli([[-4, -h * 0.34], [h * 1.05, 0], [-4, h * 0.34]])} cor="#F3E7CF" w={12} rim={0} k={6} /></g>)}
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
      // 01/01/2027: a boca de "fala" fechada é um sorriso; esta fecha virada para baixo e abre redonda
      case "fala_tensa": return ab < 0.12 ? <Traco d="M-30 76 Q4 60 38 74" w={8} /> : aberta(`M-26 62 Q4 ${52 - 6 * ab} 34 60 Q${40 + 4 * ab} ${74 + 30 * ab} 4 ${80 + 40 * ab} Q${-32 - 4 * ab} ${74 + 30 * ab} -26 62 Z`, false, 92 + 34 * ab);
      case "reta": return <Traco d="M-30 72 Q4 67 36 72" w={8} />;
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

// roupa e cabeça do personagem "livre". Tudo no espaço do quadril (roupa) ou do centro da cabeça (touca).
const VesteL = ({ L, fig, lat, ag, v, costas }: { L: Livre; fig: Fig; lat: number; ag: number; v: number; costas: boolean }) => {
  const { lt, tr, perna } = fig, saia = (y: number, ab: number, cor: string) => <Pc d={suave([[-lt * 0.98, -56], [lt * 0.98, -56], [lt * ab - v * 8, y * 0.6], [lt * ab * 1.06 - v * 14, y], [0, y + 16], [-lt * ab * 1.06 - v * 14, y], [-lt * ab - v * 8, y * 0.6]])} cor={cor} w={lt * 2.3} />;
  const cinto = <Pc d={poli([[-lt * 0.99, -62], [lt * 0.99, -62], [lt * 0.98, -26], [-lt * 0.98, -26]])} cor={L.cor2} w={lt * 2} rim={0} k={6} />;
  const gola = !costas && <Pc d={poli([[lat * 0.6 - 48, -tr - 12], [lat * 0.6 + 48, -tr - 12], [lat * 0.7, -tr + 62]])} cor={fig.pele} w={60} rim={0} k={6} />;
  switch (L.roupa) {
    case "folhas": return (<g>{[-1, -0.66, -0.33, 0, 0.33, 0.66, 1].map((g, i) => <Pc key={g} d={suave([[-26, 0], [0, -14], [26, 0], [32, 66], [0, 140 - (i % 2) * 26], [-32, 66]])} cor={i % 2 ? fig.corpo : L.cor2} w={50} rim={5} k={6} />).map((n, i) => <g key={i} transform={`translate(${(i - 3) * lt * 0.31} -36) rotate(${(3 - i) * 5})`}>{n}</g>)}
      {!costas && <Traco d={`M${lat - 46} ${-tr + 84} q22 14 40 2 M${lat + 12} ${-tr + 86} q20 12 38 -2`} w={5} op={0.5} />}</g>);
    case "cauda": return costas ? null : <g>{[-1, 1].map((l) => <Pc key={l} d={elipse([lat + l * lt * 0.42, -tr * 0.62], lt * 0.42, lt * 0.36)} cor={L.cor2} w={60} rim={5} />)}{cinto}</g>;
    case "tunica": return <g>{saia(perna * 0.4 - ag * 0.4, 1.2, fig.corpo)}{cinto}{gola}</g>;
    case "vestido": return <g>{saia(perna * 0.88 - ag, 1.42, fig.corpo)}{cinto}{gola}</g>;
    case "manto": return <g>{saia(perna * 0.9 - ag, 1.3, fig.corpo)}{!costas && <Pc d={poli([[lat - 26, -tr + 4], [lat + 26, -tr + 4], [lat * 0.6 + 34 - v * 10, perna * 0.88 - ag], [lat * 0.6 - 34 - v * 10, perna * 0.88 - ag]])} cor={L.cor2} w={50} rim={0} k={6} />}{gola}</g>;
    case "quimono": return <g>{saia(perna * 0.72 - ag, 1.16, fig.corpo)}{!costas && <Pc d={poli([[lat - 62, -tr - 10], [lat - 30, -tr - 14], [lat + 40, -70], [lat + 6, -58]])} cor={L.cor2} w={40} rim={0} k={6} />}{!costas && <Pc d={poli([[lat + 62, -tr - 10], [lat + 30, -tr - 14], [lat - 40, -70], [lat - 6, -58]])} cor={L.cor2} w={40} rim={0} k={6} />}{cinto}</g>;
    case "armadura": return (<g>{[-0.72, -0.24, 0.24, 0.72].map((g) => <Pc key={g} d={poli([[g * lt - lt * 0.27, -34], [g * lt + lt * 0.27, -34], [g * lt * 1.16 + lt * 0.26, 86], [g * lt * 1.16 - lt * 0.26, 86]])} cor={L.cor2} w={50} rim={5} k={6} />)}{cinto}
      {!costas && <Traco d={`M${lat} ${-tr + 20} V-66 M${lat - lt * 0.6} ${-tr + 74} q${lt * 0.3} 40 ${lt * 0.6} 6 q${lt * 0.3} 34 ${lt * 0.6} -6`} w={6} op={0.5} />}
      {[-1, 1].map((l) => <Pc key={l} d={elipse([l * lt * 0.9, -tr + 20], lt * 0.38, lt * 0.32)} cor={L.cor2} w={70} rim={8} />)}</g>);
    case "pelo": { const n = 11, franja = (y: number, larg: number, alt: number, cor: string) => <Pc d={poli([[-larg, y], [larg, y], ...[...Array(n * 2 + 1)].map((_, i): P => [larg * 1.08 - (i / (n * 2)) * larg * 2.16, y + (i % 2 ? alt : alt * 0.45)])])} cor={cor} w={larg * 2} rim={8} />;
      return (<g>{franja(-60, lt * 1.02, perna * 0.42, fig.corpo)}{franja(-tr * 0.62, lt * 1.06, 74, fig.corpo)}{franja(-tr + 6, lt * 1.0, 62, fig.corpo)}
        {[-1, 1].map((l) => <Pc key={l} d={poli([[l * lt * 0.5, -tr - 14], [l * lt * 1.3, -tr - 4], [l * lt * 1.12, -tr + 34], [l * lt * 1.34, -tr + 66], [l * lt * 0.9, -tr + 60]])} cor={fig.corpo} w={70} rim={8} />)}
        {!costas && !L.bocaBarriga && <Pc d={suave([[lat - lt * 0.5, -tr * 0.62], [lat, -tr * 0.74], [lat + lt * 0.5, -tr * 0.62], [lat + lt * 0.52, -20], [lat, 24], [lat - lt * 0.52, -20]])} cor={L.cor2} w={lt} rim={0} />}</g>); }
    default: return null;
  }
};
const BocaBarriga = ({ fig, lat, ab }: { fig: Fig; lat: number; ab: number }) => { const w = fig.lt * 0.66, y = -fig.tr * 0.1, h = 34 + 44 * ab; return (<g transform={`translate(${lat} ${y})`}>
  <path d={`M${-w} -14 Q0 ${-h * 0.7} ${w} -14 Q${w * 0.8} ${h} 0 ${h * 1.15} Q${-w * 0.8} ${h} ${-w} -14 Z`} fill="#3A0D16" stroke={K} strokeWidth={9} strokeLinejoin="round" />
  {[-0.6, -0.2, 0.2, 0.6].map((u) => <path key={u} d={`M${u * w - 15} ${-h * 0.36} h30 l-15 30 Z M${u * w - 14} ${h * 0.86 - Math.abs(u) * 22} h28 l-14 -28 Z`} fill="#FFFDF6" stroke={K} strokeWidth={5} strokeLinejoin="round" />)}</g>); };
const ToucaL = ({ L, fig, sw }: { L: Livre; fig: Fig; sw: number }) => {
  const c = fig.cabelo, h = fig.chapeu;
  switch (L.cabelo) {
    case "coque": return <Pc d={elipse([0, -168], 52, 46)} cor={c} w={90} />;
    case "longo": return <g><Pc d={suave([[-122, -96], [-92, -104], [-104, 0], [-112, 120], [-142, 150], [-152, 20]])} cor={c} w={40} rim={6} k={7} /><Pc d={suave([[122, -96], [92, -104], [104, 0], [112, 120], [142, 150], [152, 20]])} cor={c} w={40} rim={0} k={7} /></g>;
    case "fogo": return <Pc d={poli([[-126, -40], [-150, -130], [-104, -120], [-112, -218], [-54, -164], [-20, -268 + sw * 0.3], [22, -170], [78, -236], [84, -140], [150, -160], [126, -40], [70, -92], [0, -104], [-70, -92]])} cor={c} w={230} />;
    case "coroa": return <g><Pc d={poli([[-112, -92], [-128, -206], [-62, -152], [0, -230], [62, -152], [128, -206], [112, -92], [0, -76]])} cor={h} w={220} />{[-1, 0, 1].map((l) => <circle key={l} cx={l * 62} cy={-116 + (l ? 0 : 8)} r={13} fill={L.cor2} stroke={K} strokeWidth={5} />)}</g>;
    case "capacete": return <g><Pc d={suave([[-26, -196], [-60, -262], [30, -300], [124, -240], [150, -120], [100, -150], [30, -210]])} cor={L.cor2} w={150} /><Pc d={suave([[-134, 40], [-138, -80], [-80, -188], [0, -208], [80, -188], [138, -80], [134, 40], [96, 30], [92, -62], [0, -80], [-92, -62], [-96, 30]])} cor={h} w={250} /></g>;
    case "chifres": return <g>{[-1, 1].map((l) => <Pc key={l} d={suave([[l * 60, -118], [l * 116, -96], [l * 190, -150], [l * 196, -256], [l * 150, -190], [l * 96, -168]])} cor={h} w={60} />)}</g>;
    case "gorro": return <Gorro cor={h} sw={sw} />;
    case "chapeu": return <Chapeu cor={h} />;
    case "turbante": return <g><Pc d={suave([[-140, -40], [-156, -130], [-80, -214], [0, -230], [80, -214], [156, -130], [140, -40], [0, -84]])} cor={h} w={260} /><Traco d="M-146 -96 Q0 -150 128 -62 M-120 -160 Q20 -170 150 -110" w={7} op={0.6} /><Pc d={elipse([0, -118], 24, 30)} cor={L.cor2} w={40} rim={4} k={6} /></g>;
    case "palha": return <g><Pc d={poli([[0, -270], [220, -72], [0, -44], [-220, -72]])} cor={h} w={330} /><Traco d="M0 -262 L-96 -58 M0 -262 L96 -58 M-116 -164 Q0 -140 116 -164" w={6} op={0.5} /></g>;
    case "lenco": return <g><Pc d={suave([[-128, 60], [-142, -60], [-90, -150], [0, -168], [90, -150], [142, -60], [128, 60], [104, 0], [84, -76], [0, -98], [-84, -76], [-104, 0]])} cor={h} w={260} />{[[-80, -112], [0, -134], [80, -112]].map(([x, y]) => <circle key={x} cx={x} cy={y} r={11} fill={L.cor2} />)}</g>;
    case "cartola": return <g><Pc d={poli([[-92, -80], [-108, -268], [108, -268], [92, -80]])} cor={h} w={210} /><Pc d={poli([[-95, -84], [-99, -132], [99, -132], [95, -84]])} cor={K} w={200} rim={0} /><Pc d={poli([[-28, -140], [28, -140], [28, -78], [-28, -78]])} cor={L.cor2} w={40} rim={4} k={7} /><Pc d={elipse([0, -78], 168, 24)} cor={h} w={150} /></g>;
    case "prato": return <g><Pc d={poli([...Array(18)].map((_, i) => { const a = Math.PI + (i / 17) * Math.PI, r = i % 2 ? 126 : 168; return [Math.cos(a) * r, -62 + Math.sin(a) * r * 0.62] as P; }))} cor={c} w={260} /><Pc d={elipse([0, -138], 96, 28)} cor={h} w={150} /><ellipse cx={0} cy={-140} rx={72} ry={16} fill="#8FE0F0" stroke={K} strokeWidth={5} /></g>;
    default: return null;
  }
};

// origem no chão entre os pés. ab = abertura da boca (só vale com boca "fala")
export const Boneco = ({ fig, p, ab = 0, dt = 9, sw: sw0, costas = false, semChapeu = false, semBraco2 = false, naMao1, naMao2 }: { fig: Fig; p: PoseB; ab?: number; dt?: number; sw?: number; costas?: boolean; semChapeu?: boolean; semBraco2?: boolean; naMao1?: React.ReactNode; naMao2?: React.ReactNode }) => {
  const sil = React.useContext(AmbCtx).sil, { tr, lt, bw, l: L } = fig, saci = fig.tipo === "saci", nu = saci || L?.roupa === "folhas" || L?.roupa === "cauda", umaPerna = saci || !!L?.umaPerna;
  const hy = -fig.perna + p.ag, sw = sw0 ?? 46 * Math.exp(-6 * dt) * Math.cos(dt * 24); // ponta do gorro segue depois
  const perna = (hx: number, px: number, py: number, w: number, cor: string): string => { const dobra = p.ag * 0.55 + Math.max(0, -py) * 0.5;
    return tubo([[hx, hy], [(hx + px) / 2 + (px >= 0 ? 1 : -1) * dobra, (hy + py) / 2], [px, py - 24]], [w * 1.12, w, w * 0.86]); };
  // pé virado para trás (Curupira): o calcanhar fica do lado para onde o rosto olha e os dedos saem para o outro
  const avesso = (px: number, py: number) => { const l = p.v < 0 ? 1 : -1, x = (u: number) => px + l * u;
    return (<g><Pc d={suave([[x(-44), py - 10], [x(-46), py - 52], [x(-6), py - 66], [x(70), py - 46], [x(118), py - 26], [x(116), py + 6], [x(30), py + 10]])} cor={fig.pele} w={120} />
      {[0, 1, 2].map((k) => <Pc key={k} d={elipse([x(124 - k * 4), py - 34 + k * 19], 19 - k * 2, 14 - k)} cor={fig.pele} w={34} rim={3} k={6} />)}</g>); };
  const sapato = (px: number, py: number) => L?.pesTras ? avesso(px, py) : <Pc d={suave([[px - 66 + p.v * 26, py - 8], [px - 52 + p.v * 26, py - 50], [px + 6 + p.v * 20, py - 60], [px + 62 + p.v * 34, py - 42], [px + 76 + p.v * 34, py - 6], [px + p.v * 26, py + 8]])} cor={fig.pe} w={110} />;
  const braco = (lado: 1 | -1) => {
    const o: P = [lado * (lt - bw * 0.32), -tr + bw * 0.62], m: P = lado < 0 ? [o[0] + p.ex1, o[1] + p.ey1] : [o[0] + p.ex2, o[1] + p.ey2], b = lado < 0 ? p.b1 : p.b2;
    const l = Math.hypot(m[0] - o[0], m[1] - o[1]) || 1, meio: P = [(o[0] + m[0]) / 2 - ((m[1] - o[1]) / l) * b * 1.7, (o[1] + m[1]) / 2 + ((m[0] - o[0]) / l) * b * 1.7];
    const manga = nu || L?.roupa === "tunica" ? fig.pele : fig.corpo, na = lado < 0 ? naMao1 : naMao2;
    const pu = (u: number): P => [lerp(meio[0], m[0], u), lerp(meio[1], m[1], u)];
    return (<g>
      {na && <g transform={`translate(${m[0]} ${m[1]})`}>{na}</g>}
      <Pc d={tubo(curva(o, meio, m), [1.06, 1.04, 1.02, 1, 0.96, 0.9, 0.82].map((x) => x * bw), 3)} cor={manga} w={bw} rim={9} />
      {!nu && L?.roupa !== "tunica" && L?.roupa !== "pelo" && <Pc d={tubo([pu(0.86), pu(1)], [bw * 0.98, bw * 0.98], 2)} cor={L ? L.cor2 : fig.camisa} w={bw} rim={0} k={6} />}
      {L?.roupa === "tunica" && <Pc d={tubo(curva(o, meio, m).slice(0, 4), [1.18, 1.2, 1.24, 1.3].map((x) => x * bw), 3)} cor={fig.corpo} w={bw} rim={9} />}
      <MaoD de={meio} em={m} lado={lado} t={lado < 0 ? p.h1 : p.h2} cor={L?.roupa === "pelo" ? fig.corpo : L?.luva ?? fig.pele} h={bw * 0.66} garras={L?.garras} />
    </g>);
  };
  const alto1 = p.ey1 < 40, alto2 = p.ey2 < 40, vx = p.v * 40;
  const lat = costas ? 0 : p.v * lt * 0.3; // linha do meio do corpo acompanha o giro
  const tronco = suave([[-lt, -tr + 26], [-lt * 0.62, -tr - 8], [lt * 0.62, -tr - 8], [lt, -tr + 26], [lt * 1.04, -tr * 0.4], [lt * 0.86, 14], [-lt * 0.86, 14], [-lt * 1.04, -tr * 0.4]]);
  return (<g transform={`translate(${p.x} ${p.y}) rotate(${p.rot}) scale(${p.ex} ${p.ey})`}>
    {L?.capa && <g transform={`translate(0 ${hy}) rotate(${p.inc})`}><Pc d={suave([[-lt * 0.9, -tr], [lt * 0.9, -tr], [lt * 1.5 - p.v * 30, fig.perna * 0.55], [lt * 1.3 - p.v * 40, fig.perna * 0.82 - p.ag], [0, fig.perna * 0.74 - p.ag], [-lt * 1.3 - p.v * 40, fig.perna * 0.82 - p.ag], [-lt * 1.5 - p.v * 30, fig.perna * 0.55]])} cor={L.capa} w={lt * 2.6} /></g>}
    {L?.cabelo === "longo" && <g transform={`translate(0 ${hy}) rotate(${p.inc}) translate(${p.v * 12} ${-tr - 26}) rotate(${p.cab}) translate(${sw * 0.4} -122)`}><Pc d={suave([[-128, -80], [0, -140], [128, -80], [156, 80], [150 + sw, 250], [96 + sw, 330], [0, 280], [-96 + sw, 330], [-150 + sw, 250], [-156, 80]])} cor={fig.cabelo} w={260} /></g>}
    {L?.roupa === "cauda" ? (<g>
      <Pc d={poli([[20 + p.v * 30, -84], [-60, -96], [-170, -70], [-120, -10], [-96, 34], [-20, -4], [20 + p.v * 30, -26], [70, -2], [150, 36], [160, -16], [204, -80], [90, -98]])} cor={L.cor2} w={200} />
      <Pc d={tubo([[0, hy], [-lt * 0.5 * (p.v || 0.4), hy * 0.62], [lt * 0.3, hy * 0.3], [20 + p.v * 30, -46]], [lt * 1.9, lt * 1.75, lt * 1.15, lt * 0.42], 4)} cor={fig.corpo} w={lt * 2} />
      {!sil && [0.72, 0.5, 0.32].map((u) => <Traco key={u} d={`M${-lt * u * 0.8} ${hy * u} q${lt * 0.28} 26 ${lt * 0.55} 0 q${lt * 0.28} 26 ${lt * 0.55} 0`} w={6} op={0.4} />)}
    </g>) : umaPerna ? (<g><Pc d={perna(0, p.p1x + 62, p.p1y, 56, fig.pele)} cor={fig.pele} w={56} />{sapato(p.p1x + 62, p.p1y)}</g>)
      : (<g><Pc d={perna(-lt * 0.44, p.p1x, p.p1y, 76, fig.calca)} cor={fig.calca} w={76} />{sapato(p.p1x, p.p1y)}<Pc d={perna(lt * 0.44, p.p2x, p.p2y, 76, fig.calca)} cor={fig.calca} w={76} />{sapato(p.p2x, p.p2y)}</g>)}
    <g transform={`translate(0 ${hy}) rotate(${p.inc})`}>
      {saci && <Pc d={suave([[-lt * 0.98, -44], [lt * 0.98, -44], [lt * 0.96, 40], [62, 92], [58, 150], [-58, 150], [-62, 92], [-lt * 0.96, 40]])} cor={fig.calca} w={lt * 2} />}
      <Pc d={tronco} cor={nu ? fig.pele : L && L.roupa !== "colete" ? fig.corpo : fig.camisa} w={lt * 2} />
      {L && <VesteL L={L} fig={fig} lat={lat} ag={p.ag} v={p.v} costas={costas} />}
      {L?.traje && !costas && !sil && <Peito tj={L.traje} lt={lt} tr={tr} lat={lat} cor2={L.cor2} />}
      {L?.bocaBarriga && !costas && !sil && <BocaBarriga fig={fig} lat={lat} ab={ab} />}
      {!costas && saci && <Traco d={`M${lat - 6} -58 q8 8 14 0 M${lat - 46} ${-tr + 84} q22 14 40 2 M${lat + 12} ${-tr + 86} q20 12 38 -2`} w={5} op={0.55} />}
      {/* colete ou paletó aberto: duas abas que acompanham o giro */}
      {L && L.roupa !== "colete" ? null : costas ? <Pc d={tronco} cor={fig.corpo} w={lt * 2} /> : (<g>
        <Pc d={suave([[-lt * 1.03, -tr + 22], [-lt * 0.55, -tr - 10], [lat - lt * 0.3, -tr + 6], [lat - lt * (saci ? 0.42 : 0.2), -tr * 0.4], [lat - lt * 0.34, saci ? -34 : 44], [-lt * 1.02, saci ? -30 : 40], [-lt * 1.1, -tr * 0.4]])} cor={fig.corpo} w={lt} />
        <Pc d={suave([[lt * 1.03, -tr + 22], [lt * 0.55, -tr - 10], [lat + lt * 0.3, -tr + 6], [lat + lt * (saci ? 0.42 : 0.2), -tr * 0.4], [lat + lt * 0.34, saci ? -34 : 44], [lt * 1.02, saci ? -30 : 40], [lt * 1.1, -tr * 0.4]])} cor={fig.corpo} w={lt} />
        {fig.tipo === "escritor" && <Pc d={poli([[lat - 16, -tr + 8], [lat + 16, -tr + 8], [lat + 22, -tr * 0.45], [lat, -tr * 0.36], [lat - 22, -tr * 0.45]])} cor="#A33A3A" w={40} rim={0} />}
      </g>)}
      {!alto1 && braco(-1)}{!alto2 && !semBraco2 && braco(1)}
      <Pc d={tubo([[p.v * 4, -tr + 14], [p.v * 8, -tr - 40]], [62, 58], 2)} cor={fig.pele} w={90} rim={7} />
      {!saci && !costas && (!L || L.roupa === "colete") && <Pc d={poli([[lat * 0.6 - 62, -tr - 22], [lat * 0.6, -tr + 12], [lat * 0.6 + 62, -tr - 22], [lat * 0.6 + 76, -tr + 16], [lat * 0.6 + 26, -tr + 44], [lat * 0.6, -tr + 16], [lat * 0.6 - 26, -tr + 44], [lat * 0.6 - 76, -tr + 16]])} cor={fig.camisa} w={60} rim={0} />}
      <g transform={`translate(${p.v * 12} ${-tr - 26}) rotate(${p.cab})`}><g transform="translate(0 -122)">
        {L?.traje && <Atras tj={L.traje} cor2={L.cor2} />}
        {[-1, 1].map((l) => <Pc key={l} d={L?.orelhas ? poli([[l * 96 - p.v * 16, -26], [l * 196 - p.v * 16, -66], [l * 112 - p.v * 16, 42]]) : elipse([l * 112 - p.v * 16, 10], 24 - l * p.v * -7, 32)} cor={fig.pele} w={40} rim={7} />)}
        <Pc d={suave([[-70, -124], [70, -124], [122, -60], [120, 40], [78, 112], [0, 136], [-78, 112], [-120, 40], [-122, -60]])} cor={fig.pele} w={235} rim={12} />
        {costas ? <Pc d={suave([[-70, -124], [70, -124], [122, -60], [118, 30], [84, 78], [0, 92], [-84, 78], [-118, 30], [-122, -60]])} cor={fig.cabelo} w={235} rim={8} /> : !sil && (<g>
                    {!(L?.traje && MASCARA.includes(L.traje)) && (<g>
          {(L ? !["careca", "prato"].includes(L.cabelo) : !saci) && (<g>
            <Pc d={suave([[-124, -70], [-88, -92], [-100, -20], [-108, 40], [-128, 20]])} cor={fig.cabelo} w={30} rim={0} k={6} />
            <Pc d={suave([[124, -70], [88, -92], [100, -20], [108, 40], [128, 20]])} cor={fig.cabelo} w={30} rim={0} k={6} />
            {semChapeu && <Traco d="M-14 -120 q-22 -44 -52 -34 M6 -122 q2 -48 36 -54 M20 -118 q30 -30 52 -14" w={7} cor={fig.cabelo} />}
          </g>)}
          {L && (L.barba === "cheia" || L.barba === "longa") && <Pc d={suave([[-122, -10], [-96, 44], [vx * 0.5 - 40, 40], [vx * 0.5 + 40, 40], [96, 44], [122, -10], [112, 90], [L.barba === "longa" ? 74 : 70, L.barba === "longa" ? 230 : 150], [0, L.barba === "longa" ? 330 : 178], [L.barba === "longa" ? -74 : -70, L.barba === "longa" ? 230 : 150], [-112, 90]])} cor={fig.cabelo} w={220} />}
          {(fig.tipo === "escritor" || (L && ["curto", "coque", "coroa", "chifres", "longo"].includes(L.cabelo))) && <Pc d={suave([[-124, -40], [-120, -110], [-40, -150], [60, -148], [122, -104], [124, -40], [96, -82], [20, -104], [-60, -92]])} cor={fig.cabelo} w={200} />}
          {!(L && (L.barba === "cheia" || L.barba === "longa" || L.garras || L.bocaBarriga)) && <g><ellipse cx={vx - 74} cy={44} rx={26} ry={15} fill="#E8604A" opacity={0.28} /><ellipse cx={vx + 74} cy={44} rx={26} ry={15} fill="#E8604A" opacity={0.28} /></g>}
          {L?.ciclope ? <g><Olho x={vx} y={-22} r={58} p={p} pal={Math.min(p.pal, p.pal2 < 0.95 ? p.pal2 : p.pal)} lado={1} pele={fig.pele} /><Traco d={`M${vx - 70} ${-98 - p.sob + p.raiva * 10} Q${vx} ${-122 - p.sob + p.raiva * 34} ${vx + 70} ${-98 - p.sob + p.raiva * 10}`} w={20} cor={fig.cabelo} /></g> : <g>
          <Olho x={vx - 45} y={-14} r={37 + Math.min(0, p.v) * -2 - Math.max(0, -p.v) * 6} p={p} pal={p.pal} lado={1} pele={L?.mascara ?? fig.pele} />
          <Olho x={vx + 45} y={-14} r={37 - Math.max(0, p.v) * 5} p={p} pal={p.pal2} lado={-1} pele={L?.mascara ?? fig.pele} />
          {[-1, 1].map((l) => <Traco key={l} d={`M${vx + l * 45 - 34} ${-64 - p.sob + (l < 0 ? -8 : 14) * p.raiva} Q${vx + l * 45} ${-80 - p.sob * 1.2 + p.raiva * 12} ${vx + l * 45 + 34} ${-64 - p.sob + (l < 0 ? 14 : -8) * p.raiva}`} w={fig.tipo === "escritor" ? 24 : 14} cor={fig.cabelo} />)}</g>}
          <BocaF b={p.boca} ab={ab} x={vx * 1.05} />
          {(L ? L.barba !== "nenhuma" : !saci) && <Pc d={suave([[vx * 1.2 - 62, 62], [vx * 1.2 - 22, 34], [vx * 1.2, 42], [vx * 1.2 + 22, 34], [vx * 1.2 + 62, 62], [vx * 1.2 + 20, 60], [vx * 1.2, 54], [vx * 1.2 - 20, 60]])} cor={fig.cabelo} w={70} rim={0} k={6} />}
          {(() => { const n = vx * 1.45, s = p.v >= 0 ? 1 : -1; return <Pc d={suave([[n - s * 6, 8], [n + s * 12, 12], [n + s * 32, 38], [n + s * 10, 54], [n - s * 20, 48], [n - s * 14, 24]])} cor={fig.pele} w={34} rim={5} k={7} />; })()}
          </g>)}
        </g>)}
        {L?.traje && !costas && !sil && <Cabeca tj={L.traje} p={p} cor={L.mascara ?? fig.corpo} cor2={L.cor2} />}
        {L && !semChapeu ? <ToucaL L={L} fig={fig} sw={sw} /> : !semChapeu && (fig.tipo === "saci" ? <Gorro cor={fig.chapeu} sw={sw} /> : fig.tipo === "viajante" ? <Chapeu cor={fig.chapeu} /> : null)}
      </g></g>
      {alto1 && braco(-1)}{alto2 && braco(1)}
    </g>
  </g>);
};
