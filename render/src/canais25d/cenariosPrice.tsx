// Price Time Machine: a máquina do tempo, armazém de 1900, lanchonete dos anos 50, supermercado de hoje e cofre.
// Verde-garrafa com dourado.
import React from "react";
import { Brilho, Grad, Grao, Longe, Manchas, Nevoa, Piso, Predios, SombraChao, Vinheta, W, H, rnd } from "./pintura";

const OURO = "#F2C14E", VERDE = "#1F5135", MENTA = "#9BE7A5";

export const ptm_maquina = () => { const h = 0.7 * H; return (<g>
  <Grad cores={[[0, "#071810"], [1, "#163B28"]]} y1={h} />
  {/* portal de anéis com engrenagens e o relógio no topo */}
  <g transform={`translate(${W / 2} ${h - 520})`}><Brilho x={0} y={0} r={620} cor={MENTA} op={0.45} />
    {[440, 360, 280].map((r, i) => <circle key={r} r={r} fill="none" stroke={i === 1 ? OURO : "#B8862E"} strokeWidth={i === 1 ? 34 : 18} strokeDasharray={i === 0 ? "40 22" : undefined} />)}
    <circle r={250} fill="#0B2A1C" /><circle r={250} fill={MENTA} opacity={0.16} />
    {[...Array(12)].map((_, i) => <rect key={i} x={-8} y={-430} width={16} height={46} fill={OURO} transform={`rotate(${i * 30})`} />)}
    <g transform="translate(0 -560)"><circle r={110} fill="#F7EBC8" stroke={OURO} strokeWidth={18} /><line x1={0} y1={0} x2={0} y2={-74} stroke="#2A2A2A" strokeWidth={12} strokeLinecap="round" /><line x1={0} y1={0} x2={54} y2={20} stroke="#2A2A2A" strokeWidth={10} strokeLinecap="round" /></g></g>
  {/* engrenagens nas bordas */}
  {[[60, h - 900, 160], [W - 80, h - 640, 200], [W - 40, h - 1100, 110]].map(([x, y, r], i) => <g key={i} transform={`translate(${x} ${y})`} opacity={0.8}>{[...Array(10)].map((_, k) => <rect key={k} x={-r * 0.14} y={-r - 30} width={r * 0.28} height={60} fill="#8A6A2A" transform={`rotate(${k * 36})`} />)}<circle r={r} fill="#8A6A2A" /><circle r={r * 0.35} fill="#3A2A12" /></g>)}
  <Nevoa y={h} h={100} cor="#2E7A54" op={0.4} />
  <Piso h={h} cores={["#2E4A3A", "#0E1E16"]} fuga={6} corFuga={MENTA} opFuga={0.08} ladrilho={7} />
  <Brilho x={W / 2} y={h + 260} r={460} cor={MENTA} op={0.18} />
  <Grao /><Vinheta op={0.45} /></g>); };

export const ptm_armazem = () => { const h = 0.72 * H; return (<g>
  <Grad cores={[[0, "#2A1A0E"], [1, "#5A3A20"]]} y1={h} />
  {/* prateleiras de madeira cheias de latas e sacos, placa de preço 5¢ */}
  {[...Array(4)].map((_, r) => <g key={r}><rect x={-10} y={h - 300 - r * 260} width={W + 20} height={18} fill="#7A5230" />
    {[...Array(14)].map((_, c) => { const x = 20 + c * 92, w = 60 + 20 * rnd(r * 9 + c), hh = 80 + 90 * rnd(r * 5 + c * 2); return <g key={c}><rect x={x} y={h - 300 - r * 260 - hh} width={w} height={hh} rx={6} fill={["#B5472E", "#E8C98A", "#2E6E4A", "#C9A24A", "#6B3A2A"][(r + c) % 5]} /><rect x={x + 6} y={h - 300 - r * 260 - hh * 0.65} width={w - 12} height={hh * 0.3} fill="#F7EBC8" opacity={0.8} /></g>; })}</g>)}
  <g transform={`translate(${W / 2} ${h - 1300})`}><rect x={-420} y={-80} width={840} height={160} rx={14} fill="#1F3A28" stroke={OURO} strokeWidth={10} /><text y={30} textAnchor="middle" fontFamily="Poppins" fontWeight={900} fontSize={84} fill={OURO}>GENERAL STORE</text></g>
  <Brilho x={W * 0.5} y={h - 1100} r={700} cor="#FFD48A" op={0.35} />
  {/* balcão na frente à esquerda e barril à direita */}
  <Nevoa y={h} h={90} cor="#C9A270" op={0.3} />
  <Piso h={h} cores={["#8A6038", "#4A301A"]} fuga={0} />
  <g stroke="#2A1A0E" strokeWidth={4} opacity={0.35}>{[...Array(9)].map((_, i) => <line key={i} x1={W / 2 + (i - 4) * 40} y1={h} x2={W / 2 + (i - 4) * 520} y2={H} />)}</g>
  <g transform={`translate(${W - 160} ${h + 160})`}><SombraChao x={0} y={150} rx={150} /><path d="M-120 -160 Q-150 0 -120 150 L120 150 Q150 0 120 -160 Z" fill="#8A5630" />{[-100, 0, 100].map((y) => <rect key={y} x={-138} y={y - 8} width={276} height={16} fill="#3A3A3A" />)}<ellipse cy={-160} rx={120} ry={30} fill="#A86A3A" /></g>
  <Manchas y0={h} y1={H} cor="#000" n={8} sem={3} op={0.2} r={220} />
  <Grao op={0.1} /><Vinheta op={0.5} /></g>); };

export const ptm_lanchonete = () => { const h = 0.7 * H; return (<g>
  <Grad cores={[[0, "#0F2A1D"], [1, "#1F5135"]]} y1={h} />
  {/* letreiro de néon, janela com a rua e o balcão cromado */}
  <g transform={`translate(${W / 2} ${h - 1200})`}><Brilho x={0} y={0} r={460} cor="#FF5A8A" op={0.5} /><text y={30} textAnchor="middle" fontFamily="Poppins" fontWeight={900} fontSize={150} fill="none" stroke="#FFB8D0" strokeWidth={12}>DINER</text><text y={30} textAnchor="middle" fontFamily="Poppins" fontWeight={900} fontSize={150} fill="none" stroke="#FFFFFF" strokeWidth={4}>DINER</text></g>
  <rect x={120} y={h - 900} width={W - 240} height={420} rx={20} fill="#9BD8E8" opacity={0.5} /><g opacity={0.5}><Predios base={h - 480} alt={[90, 300]} cor="#2E5A6E" sem={7} n={6} x0={130} x1={W - 130} /></g><rect x={120} y={h - 900} width={W - 240} height={420} rx={20} fill="none" stroke="#D8E0E8" strokeWidth={18} />
  <rect x={-10} y={h - 340} width={W + 20} height={250} fill="#C8D0D8" /><rect x={-10} y={h - 340} width={W + 20} height={40} fill="#F2F6FA" /><rect x={-10} y={h - 120} width={W + 20} height={30} fill="#E8443A" />
  {[0.12, 0.32, 0.68, 0.88].map((x, i) => <g key={i} transform={`translate(${W * x} ${h - 80})`}><rect x={-8} y={0} width={16} height={90} fill="#A8B0B8" /><ellipse cy={0} rx={70} ry={22} fill="#E8443A" /><ellipse cy={-6} rx={64} ry={16} fill="#FF6A5A" /></g>)}
  <Nevoa y={h} h={60} cor="#FFB8D0" op={0.25} />
  {/* piso xadrez em perspectiva */}
  <rect x={0} y={h} width={W} height={H - h} fill="#F2F2F2" />
  {[...Array(9)].map((_, r) => { const u0 = r / 9, u1 = (r + 1) / 9, y0 = h + (H - h) * u0 * u0, y1 = h + (H - h) * u1 * u1; return [...Array(16)].map((_, c) => { if ((r + c) % 2) return null; const k = c - 8, xa = (u: number) => W / 2 + k * (30 + 330 * u * u), xb = (u: number) => W / 2 + (k + 1) * (30 + 330 * u * u); return <path key={`${r}-${c}`} d={`M${xa(u0)} ${y0} L${xb(u0)} ${y0} L${xb(u1)} ${y1} L${xa(u1)} ${y1} Z`} fill="#1E1E2A" />; }); })}
  <Grad y0={h} y1={H} cores={[[0, "#1F5135aa"], [1, "#0F2A1D88"]]} />
  <Grao /><Vinheta op={0.4} /></g>); };

export const ptm_mercado = () => { const h = 0.66 * H; return (<g>
  <Grad cores={[[0, "#DDE8E0"], [1, "#F4F8F4"]]} y1={h} />
  {[...Array(6)].map((_, i) => <rect key={i} x={0} y={120 + i * 150} width={W} height={20} fill="#FFFFFF" opacity={0.9} />)}
  {/* corredor: duas gôndolas que fogem para o fundo */}
  {[0, 1].map((l) => <g key={l} transform={l ? `translate(${W} 0) scale(-1 1)` : undefined}>
    <path d={`M-10 ${h - 1100} L${W / 2 - 90} ${h - 260} L${W / 2 - 90} ${h} L-10 ${h + 360} Z`} fill="#E8ECEE" />
    {[...Array(5)].map((_, r) => { const a = h - 1050 + r * 290, b = h - 250 + r * 50; return <g key={r}><path d={`M-10 ${a} L${W / 2 - 90} ${b} L${W / 2 - 90} ${b + 10} L-10 ${a + 40} Z`} fill="#9AA4AC" />
      {[...Array(9)].map((_, c) => { const u = c / 9, x = -10 + (W / 2 - 80) * u, y = a + (b - a) * u, s = 1 - u * 0.85; return <rect key={c} x={x} y={y - 150 * s} width={60 * s} height={150 * s} rx={6 * s} fill={["#E8443A", OURO, "#2E8A54", "#3A7ACA", "#F28A2E"][(r * 3 + c) % 5]} />; })}</g>; })}</g>)}
  {/* placa de preço pendurada */}
  <g transform={`translate(${W / 2} ${h - 700})`}><line x1={0} y1={-500} x2={0} y2={-80} stroke="#9AA4AC" strokeWidth={6} /><rect x={-190} y={-80} width={380} height={140} rx={16} fill="#FFD24A" stroke="#E8443A" strokeWidth={10} /><text y={22} textAnchor="middle" fontFamily="Poppins" fontWeight={900} fontSize={80} fill="#E8443A">SALE</text></g>
  <Nevoa y={h} h={70} cor="#FFFFFF" op={0.5} />
  <Piso h={h} cores={["#D8DEE0", "#A8B0B4"]} fuga={5} corFuga="#FFFFFF" opFuga={0.35} />
  <Brilho x={W / 2} y={h + 300} r={500} cor="#FFFFFF" op={0.3} />
  <Grao op={0.06} /><Vinheta op={0.25} /></g>); };

export const ptm_cofre = () => { const h = 0.7 * H; return (<g>
  <Grad cores={[[0, "#0C1A12"], [1, "#22382A"]]} y1={h} />
  {/* porta redonda de cofre aberta e pilhas de ouro */}
  <g transform={`translate(${W * 0.62} ${h - 700})`}><Brilho x={0} y={0} r={620} cor={OURO} op={0.35} /><circle r={430} fill="#4A5A52" /><circle r={380} fill="#6E7E76" /><circle r={300} fill="#151F19" />
    {[...Array(4)].map((_, r) => [...Array(6 - r)].map((_, c) => <path key={`${r}-${c}`} d={`M${-200 + c * 76 + r * 38} ${190 - r * 46} l20 -40 h44 l20 40 Z`} fill={OURO} stroke="#8A6A1E" strokeWidth={4} />))}
    {[...Array(8)].map((_, i) => <rect key={i} x={-20} y={-420} width={40} height={60} fill="#3A463F" transform={`rotate(${i * 45})`} />)}</g>
  <g transform={`translate(${W * 0.12} ${h - 760})`}><rect x={-60} y={-60} width={200} height={760} fill="#3A463F" />{[...Array(5)].map((_, i) => <circle key={i} cx={40} cy={i * 140} r={22} fill="#8A9A92" />)}</g>
  <Nevoa y={h} h={90} cor="#C9A24A" op={0.25} />
  <Piso h={h} cores={["#3A4A40", "#151F19"]} ladrilho={7} fuga={6} corFuga="#000" opFuga={0.25} />
  <Brilho x={W * 0.62} y={h + 200} r={420} cor={OURO} op={0.15} />
  <Grao /><Vinheta op={0.5} /></g>); };

export const PRICE = { ptm_maquina, ptm_armazem, ptm_lanchonete, ptm_mercado, ptm_cofre };
export const H_PRICE = { ptm_maquina: 0.7, ptm_armazem: 0.72, ptm_lanchonete: 0.7, ptm_mercado: 0.66, ptm_cofre: 0.7 };
