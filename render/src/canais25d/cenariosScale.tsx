// Scale Shock Facts: laboratório de escala, Lua, salar, estádio e telhado. Azul-marinho com âmbar e verde-água.
import React from "react";
import { Brilho, Estrelinhas, Grad, Grao, Longe, Manchas, Nevoa, Piso, Predios, serra, SombraChao, Vinheta, W, H, rnd } from "./pintura";

const AMBAR = "#FFB400", AGUA = "#00E0C6";

export const ss_laboratorio = () => { const h = 0.68 * H; return (<g>
  <Grad cores={[[0, "#071634"], [0.55, "#123F7A"], [1, "#1B4E8F"]]} y1={h} />
  {/* régua gigante na parede, de 1 a 1 000 000 */}
  <g transform={`translate(0 ${h - 620})`}><rect x={-10} y={0} width={W + 20} height={150} fill="#F3E6C4" /><rect x={-10} y={136} width={W + 20} height={14} fill="#C9B88E" />
    {[...Array(54)].map((_, i) => <rect key={i} x={i * 24} y={0} width={5} height={i % 10 === 0 ? 92 : i % 5 === 0 ? 62 : 34} fill="#3B3426" />)}
    {["1", "10", "100", "1K", "10K", "100K"].map((t, i) => <text key={t} x={i * 240 + 10} y={128} fontFamily="Poppins" fontWeight={900} fontSize={34} fill="#3B3426">{t}</text>)}</g>
  {/* prateleiras nas bordas com potes de tamanhos diferentes */}
  {[0, 1].map((l) => <g key={l} transform={l ? `translate(${W} 0) scale(-1 1)` : undefined}>
    <rect x={0} y={h - 420} width={230} height={420} fill="#0B2552" /><rect x={0} y={h - 420} width={14} height={420} fill="#163A73" />
    {[h - 330, h - 180].map((y, k) => <g key={y}><rect x={0} y={y} width={240} height={18} fill="#2A5DA3" />
      {[0, 1, 2].map((j) => { const r = 18 + j * 14 + k * 6; return <g key={j}><rect x={30 + j * 70} y={y - r * 2.2} width={r * 1.6} height={r * 2.2} rx={10} fill={j % 2 ? AGUA : AMBAR} opacity={0.75} /><rect x={30 + j * 70} y={y - r * 2.2} width={r * 1.6} height={12} fill="#E9F2FF" opacity={0.6} /></g>; })}</g>)}</g>)}
  {/* luminárias */}
  {[W * 0.28, W * 0.72].map((x, i) => <g key={i}><rect x={x - 3} y={0} width={6} height={260} fill="#0A1A38" /><path d={`M${x - 90} 330 L${x + 90} 330 L${x + 50} 260 L${x - 50} 260 Z`} fill="#0F2B5C" /><Brilho x={x} y={340} r={340} cor="#FFE6A8" op={0.55} /></g>)}
  <Nevoa y={h} h={140} cor="#2A6CC0" op={0.45} />
  <Piso h={h} cores={["#2C5C9C", "#0E2A57"]} fuga={7} corFuga="#9CC6FF" opFuga={0.1} ladrilho={8} />
  {/* fita métrica no chão, saindo da borda */}
  <path d={`M${W + 20} ${h + 120} L${W * 0.62} ${h + 170} L${W * 0.58} ${h + 196} L${W + 20} ${h + 156} Z`} fill={AMBAR} opacity={0.9} />
  <g transform={`translate(${W - 150} ${h + 120})`}><SombraChao x={0} y={150} rx={150} /><circle r={120} fill="#E09A00" /><circle r={80} fill="#FFCF4D" /><circle r={26} fill="#7A5400" /></g>
  {/* reflexo das luzes no piso */}
  <Brilho x={W * 0.28} y={h + 220} r={260} cor="#FFE6A8" op={0.12} /><Brilho x={W * 0.72} y={h + 220} r={260} cor="#FFE6A8" op={0.12} />
  <Manchas y0={h + 60} y1={H} cor="#000" n={10} sem={4} op={0.12} r={200} />
  <Grao /><Vinheta op={0.4} /></g>); };

export const ss_espaco = () => { const h = 0.64 * H; return (<g>
  <rect width={W} height={H} fill="#030814" /><Estrelinhas y1={h} n={160} sem={9} />
  <Brilho x={W * 0.9} y={330} r={620} cor="#3D8BFF" op={0.35} />
  <g transform={`translate(${W * 0.92} 360)`}><circle r={250} fill="#1D5FD6" /><path d="M-170 -120 Q-80 -190 10 -140 Q60 -60 -40 -20 Q-150 10 -190 -60 Z M40 40 Q140 0 200 60 Q170 160 90 180 Q20 120 40 40 Z" fill="#3FBF6E" /><circle r={250} fill="none" stroke="#9FD0FF" strokeWidth={14} opacity={0.6} /><path d="M-250 0 A250 250 0 0 0 250 0 A250 180 0 0 1 -250 0" fill="#000" opacity={0.35} /></g>
  <Longe blur={1.5}><path d={serra(h + 40, h - 120, h - 30, 9, 13)} fill="#3A3F52" /></Longe>
  <Nevoa y={h} h={60} cor="#6E7896" op={0.35} />
  <Piso h={h} cores={["#7D8296", "#3A3D4C"]} />
  {/* crateras no chão, menores longe */}
  {[...Array(9)].map((_, i) => { const u = rnd(i * 3.1), y = h + 60 + (H - h - 120) * u * u, s = 0.25 + u * 1.2, x = (i % 2 ? 0.08 : 0.8) * W + rnd(i) * 220; return <g key={i}><ellipse cx={x} cy={y} rx={140 * s} ry={38 * s} fill="#4B4F61" /><ellipse cx={x} cy={y - 6 * s} rx={120 * s} ry={28 * s} fill="#2F3241" /></g>; })}
  <Manchas y0={h + 40} y1={H} cor="#FFFFFF" n={12} sem={21} op={0.08} r={220} />
  <Grao op={0.07} /><Vinheta op={0.5} /></g>); };

export const ss_salar = () => { const h = 0.6 * H; return (<g>
  <Grad cores={[[0, "#0A1F44"], [0.45, "#3B3A8A"], [0.8, "#E58A5A"], [1, "#FFC27A"]]} y1={h} />
  <Estrelinhas y1={h * 0.45} n={40} sem={2} />
  <Longe blur={2}><path d={serra(h + 2, h - 90, h - 20, 12, 31)} fill="#5A4A8C" opacity={0.85} /></Longe>
  <Nevoa y={h} h={70} cor="#FFD7A0" op={0.6} />
  {/* espelho d'água: o céu repetido de ponta-cabeça */}
  <Grad y0={h} y1={H} cores={[[0, "#FFC88A"], [0.25, "#C98A9A"], [0.7, "#3B3A8A"], [1, "#0F2350"]]} />
  {/* rachaduras hexagonais do sal, maiores perto */}
  <g stroke="#FFF3E0" strokeWidth={4} fill="none" opacity={0.3}>{[...Array(9)].map((_, r) => { const u = (r + 1) / 9, y = h + (H - h) * u * u, a = 30 + 260 * u * u; return [...Array(Math.ceil(W / a) + 2)].map((_, c) => { const x = c * a - (r % 2) * a / 2; return <path key={`${r}-${c}`} d={`M${x} ${y} l${a / 2} ${-a * 0.12} l${a / 2} ${a * 0.12}`} />; }); })}</g>
  <Brilho x={W * 0.5} y={h + 10} r={420} cor="#FFE2B0" op={0.35} />
  <Grao op={0.08} /><Vinheta op={0.35} /></g>); };

export const ss_estadio = () => { const h = 0.62 * H; return (<g>
  <Grad cores={[[0, "#061430"], [1, "#163E7A"]]} y1={h} />
  {/* refletores */}
  {[0.08, 0.92].map((x, i) => <g key={i}><rect x={W * x - 8} y={h - 760} width={16} height={560} fill="#0A1A38" /><rect x={W * x - 90} y={h - 820} width={180} height={80} rx={10} fill="#DDE8FF" /><Brilho x={W * x} y={h - 780} r={520} cor="#E8F1FF" op={0.6} /></g>)}
  {/* arquibancada com público em pontos */}
  <Longe blur={1.5}><path d={`M-20 ${h - 260} Q${W / 2} ${h - 330} ${W + 20} ${h - 260} L${W + 20} ${h} L-20 ${h} Z`} fill="#0E2A57" />
    {[...Array(260)].map((_, i) => <circle key={i} cx={W * rnd(i * 1.3)} cy={h - 240 + 220 * rnd(i * 2.9)} r={5} fill={[AMBAR, AGUA, "#FFFFFF", "#FF6B6B"][i % 4]} opacity={0.55} />)}</Longe>
  <rect x={-10} y={h - 24} width={W + 20} height={24} fill={AMBAR} opacity={0.85} />
  <Piso h={h} cores={["#2F8A47", "#1A5A2C"]} />
  {/* faixas do gramado e linhas do campo */}
  {[...Array(7)].map((_, i) => { const u0 = i / 7, u1 = (i + 0.5) / 7, y0 = h + (H - h) * u0 * u0, y1 = h + (H - h) * u1 * u1; return <rect key={i} x={0} y={y0} width={W} height={y1 - y0} fill="#000" opacity={0.08} />; })}
  {/* linhas de jarda de ponta a ponta, com os números: o campo se lê como campo de futebol americano mesmo atrás do apresentador */}
  {[...Array(9)].map((_, i) => { const u = 0.2 + (0.8 * (i + 0.5)) / 9, y = h + (H - h) * u ** 1.7, num = [10, 20, 30, 40, 50, 40, 30, 20, 10][i], fs = 26 + 70 * u; return <g key={i}><line x1={-40} y1={y} x2={W + 40} y2={y} stroke="#F2FFF4" strokeWidth={3 + 7 * u} opacity={0.8} />
    {[0.13, 0.87].map((x) => <text key={x} x={W * x} y={y - 8 - 6 * u} fontFamily="Poppins" fontWeight={800} fontSize={fs} fill="#F2FFF4" opacity={0.85} textAnchor="middle">{num}</text>)}</g>; })}
  <g stroke="#F2FFF4" strokeWidth={8} fill="none" opacity={0.85}><line x1={W / 2 - 60} y1={h} x2={-200} y2={H} /><line x1={W / 2 + 60} y1={h} x2={W + 200} y2={H} /></g>
  <Brilho x={W * 0.5} y={h + 300} r={700} cor="#E8F1FF" op={0.12} />
  <Grao op={0.08} /><Vinheta op={0.45} /></g>); };

export const ss_cidade = () => { const h = 0.7 * H; return (<g>
  <Grad cores={[[0, "#0A1F44"], [0.5, "#2C3F86"], [0.85, "#D9775A"], [1, "#FFB46A"]]} y1={h} />
  <Brilho x={W * 0.3} y={h - 120} r={480} cor="#FFB46A" op={0.6} />
  <Longe blur={2.5}><Predios base={h - 120} alt={[200, 560]} cor="#3A3E7A" sem={4} n={12} janelas="#FFD27A" opJ={0.5} /></Longe>
  <Longe blur={1}><Predios base={h - 40} alt={[300, 900]} cor="#1E2A5C" sem={11} n={7} janelas="#FFC24A" x0={-200} x1={W + 200} /></Longe>
  <Nevoa y={h - 80} h={120} cor="#FF9F6A" op={0.35} />
  {/* parapeito do telhado e caixa d'água */}
  <rect x={-10} y={h - 50} width={W + 20} height={60} fill="#3C4A6E" /><rect x={-10} y={h - 50} width={W + 20} height={12} fill="#8EA0C8" />
  <g transform={`translate(${W - 210} ${h - 430})`}><rect x={-20} y={200} width={14} height={190} fill="#22284A" /><rect x={150} y={200} width={14} height={190} fill="#22284A" /><path d="M-40 200 L180 200 L170 0 Q70 -60 -30 0 Z" fill="#6B4A3A" />{[40, 100, 160].map((y) => <rect key={y} x={-34} y={y} width={208} height={8} fill="#3A2820" />)}</g>
  <Piso h={h} cores={["#5A6688", "#2B3150"]} ladrilho={6} corFuga="#0B1230" opFuga={0.25} />
  <Manchas y0={h + 30} y1={H} cor="#000" n={9} sem={8} op={0.18} r={200} />
  <Grao /><Vinheta op={0.4} /></g>); };

export const SCALE = { ss_laboratorio, ss_espaco, ss_salar, ss_estadio, ss_cidade };
export const H_SCALE = { ss_laboratorio: 0.68, ss_espaco: 0.64, ss_salar: 0.6, ss_estadio: 0.62, ss_cidade: 0.7 };
