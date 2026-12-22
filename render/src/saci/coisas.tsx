// Objetos e efeitos dos planos do Saci (tudo em código; os fundos são imagem).
import React from "react";
import { elipse, poli, rnd, suave, tubo, P } from "../kit/Toon2";
import { Amb, AmbCtx, Boneco, Chave, estalo, Fig, K, Pc } from "../kit/Boneco";

export const Brilhos = () => (<defs>
  <filter id="b8" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="8" /></filter>
  <filter id="b30" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="30" /></filter>
</defs>);
export const Lua = ({ x = 540, y = 800, r = 440, cor = "#FFEBCB" }: { x?: number; y?: number; r?: number; cor?: string }) => (<g transform={`translate(${x} ${y}) scale(${r / 440})`}><Brilhos />
  <circle r={470} fill="#C9B6FF" opacity={0.45} filter="url(#b30)" /><circle r={440} fill={cor} />
  {([[-20, -250, 58], [200, -170, 92], [-175, -230, 32], [100, -330, 28], [290, 20, 44], [230, 190, 52], [-300, 60, 60], [-240, 250, 34]] as const).map(([a, b, c], i) => (<g key={i}><circle cx={a} cy={b} r={c} fill="#E9CDA0" /><circle cx={a + c * 0.12} cy={b + c * 0.16} r={c * 0.86} fill="#F6DDB6" /></g>))}
</g>);
export const Estrelas = ({ n = 40 }: { n?: number }) => <g>{[...Array(n)].map((_, i) => <circle key={i} cx={rnd(i) * 1080} cy={rnd(i + 40) * 900} r={1.5 + rnd(i + 9) * 2.5} fill="#fff" opacity={0.4 + 0.5 * rnd(i + 3)} />)}</g>;

export type AtorP = { fig: Fig; ch: Chave[]; t: number; x?: number; y?: number; e?: number; ab?: number; sombra?: [number, number] | null; costas?: boolean; semChapeu?: boolean; semBraco2?: boolean; naMao1?: React.ReactNode; naMao2?: React.ReactNode };
export const Ator = ({ fig, ch, t, x = 540, y = 1560, e = 1.15, ab = 0, sombra = [-0.3, 0.42], ...r }: AtorP) => {
  const A = React.useContext(AmbCtx), { p, rastro, dt } = estalo(t, ch);
  return (<g transform={`translate(${x} ${y}) scale(${e})`}>
    {sombra && <AmbCtx.Provider value={{ ...A, sil: "#1B1038" }}><g opacity={0.62} transform={`matrix(1 0 ${sombra[0]} ${-sombra[1]} 0 0)`}><Boneco fig={fig} p={p} costas={r.costas} semChapeu={r.semChapeu} /></g></AmbCtx.Provider>}
    {rastro.map((q, i) => <g key={i} opacity={0.32 + i * 0.16}><Boneco fig={fig} p={q} {...r} /></g>)}
    <Boneco fig={fig} p={p} ab={ab} dt={dt} {...r} />
  </g>);
};

// redemoinho: anéis achatados que giram, com poeira e folhas; origem na ponta de baixo
export const Redemoinho = ({ s, h = 900, larg = 300, cor = "#E9E2FF", escuro = "#9C8BD0", atras = false }: { s: number; h?: number; larg?: number; cor?: string; escuro?: string; atras?: boolean }) => {
  const n = 11, q = Math.floor(s * 15) / 15; // anda em dois: um desenho a cada 2 quadros
  return (<g>{[...Array(n)].map((_, i) => {
    const u = i / (n - 1), y = -20 - u * h, w = 34 + Math.pow(u, 1.25) * larg, cx = Math.sin(q * 9 - i * 0.7) * (12 + 34 * u), a = 24 + 34 * u;
    const arco = (baixo: boolean) => `M${cx - w} ${y} A${w} ${a} 0 0 ${baixo ? 0 : 1} ${cx + w} ${y}`;
    return <g key={i} strokeLinecap="round" fill="none">
      {atras ? <path d={arco(false)} stroke={escuro} strokeWidth={20 + 22 * u} opacity={0.85} />
        : (<g><path d={arco(true)} stroke={K} strokeWidth={36 + 26 * u} opacity={0.9} /><path d={arco(true)} stroke={i % 2 ? cor : "#C5B8EE"} strokeWidth={22 + 26 * u} />
          <path d={arco(true)} stroke="#fff" strokeWidth={6} strokeDasharray={`${w * 0.5} ${w * 0.9}`} strokeDashoffset={-q * 1500 - i * 70} opacity={0.95} /></g>)}
    </g>; })}
    {!atras && [...Array(12)].map((_, i) => { const u = (rnd(i) + q * 0.9) % 1, a = q * 11 + i * 2.1, w = 60 + u * larg * 1.25; return <path key={i} d={suave([[-18, 0], [0, -11], [20, 0], [0, 11]])} transform={`translate(${Math.cos(a) * w} ${-40 - u * h + Math.sin(a) * 30}) rotate(${a * 60})`} fill={i % 3 ? "#8BA34A" : "#C98A3A"} stroke={K} strokeWidth={5} />; })}
  </g>);
};
export const Peneira = ({ r = 150 }: { r?: number }) => { const id = React.useMemo(() => `pn${Math.round(rnd(r) * 1e6)}`, [r]); return (<g>
  <Pc d={elipse([0, 0], r, r)} cor="#D9A65A" w={r * 1.4} /><clipPath id={id}><circle r={r * 0.8} /></clipPath>
  <g clipPath={`url(#${id})`}><circle r={r} fill="#A9763A" />{[...Array(13)].map((_, i) => { const o = (i - 6) * r * 0.14; return <g key={i} stroke="#EBC583" strokeWidth={r * 0.06}><line x1={o} x2={o} y1={-r} y2={r} /><line y1={o} y2={o} x1={-r} x2={r} /></g>; })}
    <circle r={r * 0.8} fill="none" stroke="#5E3A1C" strokeWidth={r * 0.12} opacity={0.55} transform={`translate(${-r * 0.07} ${-r * 0.05})`} /></g>
  <circle r={r * 0.8} fill="none" stroke={K} strokeWidth={6} /></g>); };
export const Carta = ({ selo = true }: { selo?: boolean }) => (<g><Pc d={poli([[-80, -52], [80, -52], [80, 52], [-80, 52]])} cor="#F3E7CF" w={70} rim={5} k={7} /><path d="M-78 -50 L0 12 L78 -50" fill="none" stroke={K} strokeWidth={6} strokeLinejoin="round" />{selo && <circle cy={14} r={15} fill="#D32F2A" stroke={K} strokeWidth={5} />}</g>);
export const Raios = ({ s, cor = "#FFD27A", n = 14, op = 0.5 }: { s: number; cor?: string; n?: number; op?: number }) => <g opacity={op}>{[...Array(n)].map((_, i) => <path key={i} d="M0 0 L-90 -1700 L90 -1700 Z" fill={cor} transform={`rotate(${(i * 360) / n + s * 12})`} />)}</g>;
// nuvem de poeira que nasce de uma vez e some
export const Poeira = ({ t, x, y, e = 1, cor = "#CDBCE6", n = 9 }: { t: number; x: number; y: number; e?: number; cor?: string; n?: number }) => {
  if (t < 0 || t > 0.3) return null; const u = 1 - Math.pow(1 - t / 0.6, 3);
  const bolas = [...Array(n * 2)].map((_, j) => { const i = j % n, dentro = j < n ? 0.5 : 1, a = Math.PI * (1.02 + (0.96 * i) / (n - 1)), d = dentro * (70 + 150 * u * (0.6 + 0.6 * rnd(i))); return [Math.cos(a) * d * 1.35, Math.sin(a) * d * 0.55, (40 + 80 * rnd(i + 5)) * (1 - Math.pow(t / 0.4, 2.2)) + 2]; });
  return <g transform={`translate(${x} ${y}) scale(${e})`}>{bolas.map(([a, b, r], i) => <circle key={i} cx={a} cy={b} r={r + 7} fill={K} />)}{bolas.map(([a, b, r], i) => <circle key={i} cx={a} cy={b} r={r} fill="#8F7FB8" />)}{bolas.map(([a, b, r], i) => <circle key={i} cx={a - r * 0.14} cy={b - r * 0.16} r={r * 0.82} fill={cor} />)}</g>;
};
export const Velocidade = ({ s, n = 16, cor = "#fff", op = 0.55 }: { s: number; n?: number; cor?: string; op?: number }) => { const q = Math.floor(s * 15); return <g opacity={op}>{[...Array(n)].map((_, i) => { const y = rnd(i + q * 3) * 1920, x = rnd(i * 7 + q) * 1080, l = 200 + rnd(i + q) * 500; return <line key={i} x1={x - l} x2={x + l} y1={y} y2={y} stroke={cor} strokeWidth={4 + rnd(i) * 10} strokeLinecap="round" />; })}</g>; };
export const Estrela = ({ x, y, r, s = 0, cor = "#FFF3C4" }: { x: number; y: number; r: number; s?: number; cor?: string }) => <path d={poli([...Array(8)].map((_, i) => { const a = (i * Math.PI) / 4, q = i % 2 ? r * 0.24 : r; return [Math.sin(a) * q, -Math.cos(a) * q] as P; }))} transform={`translate(${x} ${y}) rotate(${s * 40})`} fill={cor} stroke={K} strokeWidth={5} strokeLinejoin="round" />;
export const Galinha = ({ susto = false }: { susto?: boolean }) => (<g>
  <Pc d={tubo([[-24, 120], [-24, 172]], [16, 14], 2)} cor="#F0A030" w={14} rim={0} /><Pc d={tubo([[34, 120], [34, 172]], [16, 14], 2)} cor="#F0A030" w={14} rim={0} />
  <Pc d={suave([[-190, -50], [-150, -10], [-90, -30], [20, -60], [60, -150], [130, -150], [150, -60], [130, 70], [50, 136], [-70, 126], [-140, 70], [-200, 0]])} cor="#F4EBDD" w={260} />
  <Pc d={suave([[-96, 0], [10, -14], [40, 30], [-20, 82], [-100, 60]])} cor="#E4D3BE" w={120} rim={0} />
  <Pc d={suave([[60, -150], [56, -214], [96, -250], [140, -214], [140, -150], [100, -120]])} cor="#F4EBDD" w={80} />
  <Pc d={poli([[134, -200], [184, -182], [134, -164]])} cor="#F0A030" w={30} rim={0} /><Pc d={elipse([140, -146], 14, 24)} cor="#D32F2A" w={20} rim={0} k={6} />
  <circle cx={108} cy={-200} r={susto ? 22 : 17} fill="#fff" stroke={K} strokeWidth={6} /><circle cx={112} cy={-199} r={susto ? 5 : 8} fill={K} />
</g>);
export const Mato = ({ x, y, e = 1, cor = "#170F33" }: { x: number; y: number; e?: number; cor?: string }) => <g transform={`translate(${x} ${y}) scale(${e})`}>{[-64, -40, -18, 4, 26, 48, 70].map((g, i) => <path key={g} d={`M-26 40 Q-30 -180 0 ${-380 - rnd(i) * 160} Q34 -170 26 40 Z`} transform={`rotate(${g})`} fill={cor} stroke="#2E2260" strokeWidth={5} />)}</g>;
export const Impacto = ({ cor = "#FFD23A", children }: { cor?: string; children: React.ReactNode }) => (<g><rect x={-200} y={-200} width={1480} height={2320} fill="#120A22" /><g transform="translate(540 900)"><Raios s={0} cor={cor} n={22} op={1} /></g><AmbCtx.Provider value={{ lado: -1, rim: "#fff", sombra: K, tinta: K, forca: 0, sil: "#120A22" } as Amb}>{children}</AmbCtx.Provider></g>);
// estrelas girando em volta da cabeça: quem caiu está tonto, não morto
export const Tonto = ({ t, x, y, e = 1 }: { t: number; x: number; y: number; e?: number }) => (<g transform={`translate(${x} ${y}) scale(${e})`}>
  {[0, 1, 2, 3].map((i) => { const a = t * 6 + (i * Math.PI) / 2; return <Estrela key={i} x={Math.cos(a) * 170} y={Math.sin(a) * 50} r={34 + 10 * Math.sin(a)} s={t * 3} cor="#FFD84A" />; })}
</g>);
