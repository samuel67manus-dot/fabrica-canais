// Kit de pintura em código dos cenários 2.5D dos canais de fatos (motor Órbita). Sem contorno preto e com névoa de
// distância: o fundo fica "pintado" e o boneco de traço grosso (kit/Boneco) salta na frente, como no Saci v6.
// Tela da pintura: 1296 x 2268 (o Palco corta para 1080 x 1920). Chão liso no terço de baixo, detalhe nas bordas.
import React from "react";

export const W = 1296, H = 2268;
export const rnd = (i: number) => { const v = Math.sin(i * 12.9898 + 78.233) * 43758.5453; return v - Math.floor(v); };
let uid = 0;
const novoId = (p: string) => `${p}${uid++}`;

/** Gradiente vertical simples (de cima para baixo). */
export const Grad = ({ y0 = 0, y1 = H, x0 = 0, x1 = W, cores }: { y0?: number; y1?: number; x0?: number; x1?: number; cores: [number, string][] }) => {
  const id = React.useMemo(() => novoId("g"), []);
  return (<g><defs><linearGradient id={id} x1="0" y1="0" x2="0" y2="1">{cores.map(([o, c], i) => <stop key={i} offset={o} stopColor={c} />)}</linearGradient></defs>
    <rect x={x0} y={y0} width={x1 - x0} height={y1 - y0} fill={`url(#${id})`} /></g>);
};

/** Brilho redondo (sol, lâmpada, holofote) com queda suave. */
export const Brilho = ({ x, y, r, cor, op = 1 }: { x: number; y: number; r: number; cor: string; op?: number }) => {
  const id = React.useMemo(() => novoId("b"), []);
  return (<g><defs><radialGradient id={id}><stop offset="0" stopColor={cor} stopOpacity={op} /><stop offset="0.35" stopColor={cor} stopOpacity={op * 0.45} /><stop offset="1" stopColor={cor} stopOpacity={0} /></radialGradient></defs>
    <circle cx={x} cy={y} r={r} fill={`url(#${id})`} /></g>);
};

/** Faixa de névoa: cor do ar entre a câmera e o horizonte. */
export const Nevoa = ({ y, h, cor, op = 0.7 }: { y: number; h: number; cor: string; op?: number }) =>
  <Grad y0={y - h} y1={y + h} cores={[[0, `${cor}00`], [0.5, cor + Math.round(op * 255).toString(16).padStart(2, "0")], [1, `${cor}00`]]} />;

/** Perfil de serra/colina: n pontos entre y0 e y1 acima da base. */
export const serra = (base: number, y0: number, y1: number, n: number, sem: number, x0 = -40, x1 = W + 40, agudo = false) => {
  const pts: [number, number][] = [...Array(n + 1)].map((_, i) => [x0 + ((x1 - x0) * i) / n, y0 + (y1 - y0) * rnd(sem + i * 3.1)]);
  if (agudo) return `M${x0} ${base} L${pts.map((p) => p.join(" ")).join(" L")} L${x1} ${base} Z`;
  let d = `M${x0} ${base} L${pts[0][0]} ${pts[0][1]}`;
  for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i]; d += ` Q${a[0] + (b[0] - a[0]) / 2} ${Math.min(a[1], b[1]) - 20} ${b[0]} ${b[1]}`; }
  return d + ` L${x1} ${base} Z`;
};

/** Grão de tinta por cima de tudo (tira o aspecto de vetor chapado). */
export const Grao = ({ op = 0.09, sem = 3 }: { op?: number; sem?: number }) => {
  const id = React.useMemo(() => novoId("n"), []);
  return (<g style={{ mixBlendMode: "overlay" }}><defs><filter id={id} x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={sem} /><feColorMatrix type="saturate" values="0" /></filter></defs>
    <rect width={W} height={H} filter={`url(#${id})`} opacity={op} /></g>);
};

/** Pinceladas largas e suaves: manchas de cor que quebram superfícies grandes. */
export const Manchas = ({ x0 = 0, x1 = W, y0, y1, cor, n = 14, sem = 1, op = 0.16, r = 120 }: { x0?: number; x1?: number; y0: number; y1: number; cor: string; n?: number; sem?: number; op?: number; r?: number }) => {
  const id = React.useMemo(() => novoId("m"), []);
  return (<g opacity={op}><defs><filter id={id}><feGaussianBlur stdDeviation={r / 4} /></filter></defs><g filter={`url(#${id})`}>
    {[...Array(n)].map((_, i) => <ellipse key={i} cx={x0 + (x1 - x0) * rnd(sem + i)} cy={y0 + (y1 - y0) * rnd(sem + i * 7.7)} rx={r * (0.6 + rnd(sem + i * 2.3))} ry={r * 0.35 * (0.6 + rnd(sem + i * 5.1))} fill={cor} />)}</g></g>);
};

/** Chão em perspectiva: faixas da linha do horizonte até a base, com linhas de fuga opcionais. */
export const Piso = ({ h, cores, fuga = 0, corFuga = "#000", opFuga = 0.12, ladrilho = 0, ponto = W / 2 }: { h: number; cores: [string, string]; fuga?: number; corFuga?: string; opFuga?: number; ladrilho?: number; ponto?: number }) => (
  <g><Grad y0={h} y1={H} cores={[[0, cores[0]], [1, cores[1]]]} />
    {fuga > 0 && <g stroke={corFuga} strokeWidth={3} opacity={opFuga}>{[...Array(fuga * 2 + 1)].map((_, i) => { const k = i - fuga; return <line key={i} x1={ponto + k * 30} y1={h} x2={ponto + k * 420} y2={H} />; })}</g>}
    {ladrilho > 0 && <g stroke={corFuga} strokeWidth={3} opacity={opFuga}>{[...Array(ladrilho)].map((_, i) => { const u = (i + 1) / ladrilho, y = h + (H - h) * u * u; return <line key={i} x1={0} y1={y} x2={W} y2={y} />; })}</g>}
  </g>);

/** Bloco de prédios em silhueta, com janelas acesas opcionais. */
export const Predios = ({ base, alt, cor, sem, n = 9, janelas, x0 = -30, x1 = W + 30, opJ = 0.8 }: { base: number; alt: [number, number]; cor: string; sem: number; n?: number; janelas?: string; x0?: number; x1?: number; opJ?: number }) => {
  const larg = (x1 - x0) / n;
  return (<g>{[...Array(n)].map((_, i) => { const w = larg * (0.75 + 0.5 * rnd(sem + i)), x = x0 + i * larg + (larg - w) / 2, h = alt[0] + (alt[1] - alt[0]) * rnd(sem + i * 4.4), y = base - h;
    const cols = Math.max(2, Math.floor(w / 46)), rows = Math.floor(h / 70);
    return (<g key={i}><rect x={x} y={y} width={w} height={h + 4} fill={cor} />{rnd(sem + i * 9) > 0.6 && <rect x={x + w * 0.4} y={y - 60} width={8} height={60} fill={cor} />}
      {janelas && [...Array(rows)].map((_, r) => [...Array(cols)].map((_, c) => rnd(sem + i * 31 + r * 7 + c * 3) > 0.55 ? <rect key={`${r}-${c}`} x={x + 14 + c * ((w - 28) / cols)} y={y + 24 + r * 70} width={(w - 28) / cols - 14} height={34} fill={janelas} opacity={opJ * (0.5 + 0.5 * rnd(i + r + c))} /> : null))}</g>); })}</g>);
};

/** Estrelas pequenas no céu. */
export const Estrelinhas = ({ y1, n = 90, sem = 5, cor = "#FFFFFF" }: { y1: number; n?: number; sem?: number; cor?: string }) => (
  <g>{[...Array(n)].map((_, i) => <circle key={i} cx={W * rnd(sem + i)} cy={y1 * rnd(sem + i * 3.3) ** 1.3} r={1.5 + 3 * rnd(sem + i * 7.1) ** 3} fill={cor} opacity={0.35 + 0.6 * rnd(sem + i * 1.7)} />)}</g>);

/** Sombra de contato macia (objeto apoiado no chão). */
export const SombraChao = ({ x, y, rx, ry = 26, op = 0.35, cor = "#000" }: { x: number; y: number; rx: number; ry?: number; op?: number; cor?: string }) => {
  const id = React.useMemo(() => novoId("s"), []);
  return <g><defs><filter id={id}><feGaussianBlur stdDeviation={14} /></filter></defs><ellipse cx={x} cy={y} rx={rx} ry={ry} fill={cor} opacity={op} filter={`url(#${id})`} /></g>;
};

/** Vinheta leve nos cantos. */
export const Vinheta = ({ cor = "#000", op = 0.35 }: { cor?: string; op?: number }) => {
  const id = React.useMemo(() => novoId("v"), []);
  return <g><defs><radialGradient id={id} cx="0.5" cy="0.45" r="0.75"><stop offset="0.55" stopColor={cor} stopOpacity={0} /><stop offset="1" stopColor={cor} stopOpacity={op} /></radialGradient></defs><rect width={W} height={H} fill={`url(#${id})`} /></g>;
};

/** Desfoque para camadas de longe (profundidade de campo leve). */
export const Longe = ({ blur = 2, children }: { blur?: number; children: React.ReactNode }) => {
  const id = React.useMemo(() => novoId("l"), []);
  return <g><defs><filter id={id}><feGaussianBlur stdDeviation={blur} /></filter></defs><g filter={`url(#${id})`}>{children}</g></g>;
};

/** Parede de azulejo: malha reta de rejunte entre y0 e y1. */
export const Azulejo = ({ y0, y1, t = 100, cor = "#000", op = 0.25 }: { y0: number; y1: number; t?: number; cor?: string; op?: number }) => (
  <g stroke={cor} strokeWidth={4} opacity={op}>{[...Array(Math.ceil(W / t) + 1)].map((_, i) => <line key={`v${i}`} x1={i * t} y1={y0} x2={i * t} y2={y1} />)}
    {[...Array(Math.floor((y1 - y0) / t) + 1)].map((_, i) => <line key={`h${i}`} x1={0} y1={y0 + i * t} x2={W} y2={y0 + i * t} />)}</g>);

/** Piso xadrez em perspectiva (a conta da lanchonete, cobrindo a largura toda); larg < 1 dá ladrilho miúdo. */
export const Xadrez = ({ h, a, b, n = 9, larg = 1 }: { h: number; a: string; b: string; n?: number; larg?: number }) => {
  const m = Math.ceil(W / 2 / (30 * larg)) + 1, x = (k: number, u: number) => W / 2 + k * (30 + 330 * u * u) * larg;
  return (<g><rect x={0} y={h} width={W} height={H - h} fill={a} />
    {[...Array(n)].map((_, r) => { const u0 = r / n, u1 = (r + 1) / n, y0 = h + (H - h) * u0 * u0, y1 = h + (H - h) * u1 * u1;
      return [...Array(2 * m)].map((_, c) => { const k = c - m; if ((r + c) % 2 || x(k + 1, u1) < 0 || x(k, u1) > W) return null;
        return <path key={`${r}-${c}`} d={`M${x(k, u0)} ${y0} L${x(k + 1, u0)} ${y0} L${x(k + 1, u1)} ${y1} L${x(k, u1)} ${y1} Z`} fill={b} />; }); })}</g>);
};

/** Nuvem fofa de dia. */
export const Nuvem = ({ x, y, s = 1, cor = "#FFFFFF", op = 0.9 }: { x: number; y: number; s?: number; cor?: string; op?: number }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} fill={cor} opacity={op}><ellipse rx={150} ry={50} /><ellipse cx={-60} cy={-36} rx={70} ry={50} /><ellipse cx={40} cy={-52} rx={90} ry={64} /><ellipse cx={120} cy={-16} rx={70} ry={40} /></g>);
