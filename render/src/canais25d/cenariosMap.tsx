// Map Twist: sala de mapas, fronteira na estrada, vila de tijolo (Baarle), ilha minúscula e passo de montanha.
// Verde-petróleo com laranja e creme de papel de mapa.
import React from "react";
import { Brilho, Estrelinhas, Grad, Grao, Longe, Manchas, Nevoa, Piso, serra, SombraChao, Vinheta, W, H, rnd } from "./pintura";

const PAPEL = "#F7E9C4", LARANJA = "#FF6B35", PETROLEO = "#0F5C57";

export const mt_sala_mapas = () => { const h = 0.72 * H; return (<g>
  <Grad cores={[[0, "#06302E"], [1, "#0F5C57"]]} y1={h} />
  {/* mapa-múndi enorme na parede, com fronteiras tracejadas */}
  <g transform={`translate(${W / 2} ${h - 560})`}><rect x={-560} y={-380} width={1120} height={640} fill="#3A2A1C" /><rect x={-530} y={-350} width={1060} height={580} fill={PAPEL} />
    <Manchas x0={-520} x1={520} y0={-340} y1={220} cor="#C9A66B" n={10} sem={5} op={0.35} r={160} />
    <g fill="#8FB89A" stroke="#4E6E58" strokeWidth={4}><path d="M-450 -250 Q-380 -310 -280 -270 Q-220 -200 -260 -120 Q-330 -60 -300 20 Q-360 60 -420 -20 Q-470 -120 -450 -250 Z" /><path d="M-230 40 Q-170 20 -150 90 Q-170 190 -220 200 Q-260 120 -230 40 Z" /><path d="M-40 -280 Q60 -320 140 -270 Q120 -200 60 -180 Q0 -120 -30 -170 Q-80 -220 -40 -280 Z" /><path d="M-10 -130 Q60 -150 90 -60 Q80 60 20 120 Q-40 40 -10 -130 Z" /><path d="M140 -260 Q320 -300 450 -220 Q470 -120 380 -80 Q260 -60 200 -130 Q150 -180 140 -260 Z" /><path d="M330 60 Q420 40 460 100 Q420 160 340 140 Z" /></g>
    <g stroke={LARANJA} strokeWidth={5} strokeDasharray="14 10" fill="none"><path d="M-300 -200 L-340 -80" /><path d="M40 -250 L70 -190" /><path d="M260 -240 L300 -120" /></g>
    {[[-360, -150], [30, -60], [320, -170]].map(([x, y], i) => <g key={i} transform={`translate(${x} ${y})`}><path d="M0 0 C-22 -30 -22 -54 0 -60 C22 -54 22 -30 0 0 Z" fill={LARANJA} stroke="#7A2E10" strokeWidth={4} /><circle cy={-42} r={8} fill={PAPEL} /></g>)}</g>
  {/* globo numa mesa à esquerda, estante à direita */}
  <g transform={`translate(160 ${h - 60})`}><rect x={-140} y={-20} width={300} height={40} fill="#5A3A22" /><rect x={-120} y={20} width={20} height={200} fill="#3A2416" /><rect x={120} y={20} width={20} height={200} fill="#3A2416" /><rect x={-6} y={-150} width={12} height={130} fill="#C9A24A" /><circle cy={-250} r={115} fill="#2E86A8" /><path d="M-80 -300 Q-20 -340 40 -300 Q10 -250 -50 -250 Z M10 -220 Q70 -240 90 -190 Q50 -160 10 -180 Z" fill="#7FBF7A" /><path d="M-130 -250 A130 130 0 0 1 130 -250" fill="none" stroke="#C9A24A" strokeWidth={10} /></g>
  <g transform={`translate(${W - 180} ${h - 520})`}><rect x={-80} y={0} width={260} height={520} fill="#2A1C12" />{[90, 220, 350].map((y) => <g key={y}><rect x={-80} y={y} width={260} height={14} fill="#4A3020" />{[0, 1, 2, 3, 4].map((j) => <rect key={j} x={-66 + j * 42} y={y - 80 + (j % 2) * 14} width={34} height={80 - (j % 2) * 14} fill={["#B5472E", PAPEL, "#2E6E68", "#C9A24A", "#6B3A2A"][j]} />)}</g>)}</g>
  <Brilho x={W / 2} y={h - 900} r={600} cor="#FFE9B8" op={0.3} />
  <Piso h={h} cores={["#6B4A2E", "#3A2616"]} fuga={6} corFuga="#1E120A" opFuga={0.25} />
  {/* tapete com rosa dos ventos */}
  <g transform={`translate(${W / 2} ${h + 260}) scale(1 0.28)`}><circle r={420} fill="#7A2E1C" /><circle r={380} fill="none" stroke={PAPEL} strokeWidth={10} /><path d="M0 -360 L40 -40 L360 0 L40 40 L0 360 L-40 40 L-360 0 L-40 -40 Z" fill={PAPEL} opacity={0.85} /></g>
  <Grao /><Vinheta op={0.45} /></g>); };

export const mt_fronteira = () => { const h = 0.62 * H; return (<g>
  <Grad cores={[[0, "#5FB7C8"], [0.7, "#BFE6E0"], [1, "#F7E9C4"]]} y1={h} />
  {[...Array(5)].map((_, i) => <g key={i} opacity={0.9} transform={`translate(${W * rnd(i * 2.2)} ${180 + 420 * rnd(i * 5.3)})`}><ellipse rx={150} ry={46} fill="#FFFFFF" /><ellipse cx={60} cy={-30} rx={90} ry={50} fill="#FFFFFF" /></g>)}
  <Longe blur={2}><path d={serra(h + 4, h - 200, h - 80, 8, 7)} fill="#6FA8A0" /><path d={serra(h + 4, h - 110, h - 30, 10, 19)} fill="#4F8C6E" /></Longe>
  <Nevoa y={h} h={80} cor="#E8F4E8" op={0.5} />
  {/* campos dos dois lados, com cores diferentes: país A e país B */}
  <path d={`M-10 ${h} L${W / 2 - 40} ${h} L${W / 2 - 360} ${H} L-10 ${H} Z`} fill="#8CBF5A" />
  <path d={`M${W / 2 + 40} ${h} L${W + 10} ${h} L${W + 10} ${H} L${W / 2 + 360} ${H} Z`} fill="#D9B85A" />
  {[...Array(6)].map((_, i) => { const u = (i + 1) / 7; return <g key={i} stroke="#000" opacity={0.1} strokeWidth={5}><line x1={-10} y1={h + (H - h) * u * u} x2={W / 2 - 40 - 320 * u * u} y2={h + (H - h) * u * u} /><line x1={W / 2 + 40 + 320 * u * u} y1={h + (H - h) * u * u} x2={W + 10} y2={h + (H - h) * u * u} /></g>; })}
  {/* estrada e a linha da fronteira pintada no asfalto */}
  <path d={`M${W / 2 - 40} ${h} L${W / 2 + 40} ${h} L${W / 2 + 360} ${H} L${W / 2 - 360} ${H} Z`} fill="#5E6670" />
  <path d={`M${W / 2 - 34} ${h + 300} L${W / 2 + 70} ${h + 300} L${W / 2 + 92} ${h + 330} L${W / 2 - 60} ${h + 330} Z`} fill="#FFFFFF" opacity={0.9} />
  {[...Array(7)].map((_, i) => <rect key={i} x={W / 2 - 3 - i * 1.5} y={h + 40 + i * i * 22} width={6 + i * 3} height={14 + i * 8} fill="#FFD24A" />)}
  {/* placas e postes de fronteira */}
  {[-1, 1].map((l) => <g key={l} transform={`translate(${W / 2 + l * 250} ${h + 150})`}><rect x={-5} y={-170} width={10} height={170} fill="#3A3A3A" /><rect x={-70} y={-230} width={140} height={70} rx={8} fill={l < 0 ? "#2E6E9A" : "#C23A2E"} stroke="#FFFFFF" strokeWidth={6} /><SombraChao x={0} y={4} rx={40} ry={10} /></g>)}
  <Grao op={0.07} /><Vinheta op={0.25} /></g>); };

export const mt_vila = () => { const h = 0.66 * H; return (<g>
  <Grad cores={[[0, "#2B6E9E"], [0.7, "#E8B98A"], [1, "#F6D7A8"]]} y1={h} />
  <Brilho x={W * 0.75} y={h - 400} r={500} cor="#FFE2A8" op={0.45} />
  {/* casas de tijolo com empena escalonada, dos dois lados da rua */}
  {[0, 1].map((l) => <g key={l} transform={l ? `translate(${W} 0) scale(-1 1)` : undefined}>{[0, 1, 2].map((k) => { const s = 1.45 - k * 0.42, x = k * 190 * s - 40, base = h + 40 - k * 40, w = 330 * s, hh = 620 * s; return (<g key={k}>
    <path d={`M${x} ${base} L${x} ${base - hh} L${x + w * 0.2} ${base - hh} L${x + w * 0.2} ${base - hh - 60 * s} L${x + w * 0.4} ${base - hh - 60 * s} L${x + w * 0.4} ${base - hh - 120 * s} L${x + w * 0.6} ${base - hh - 120 * s} L${x + w * 0.6} ${base - hh - 60 * s} L${x + w * 0.8} ${base - hh - 60 * s} L${x + w * 0.8} ${base - hh} L${x + w} ${base - hh} L${x + w} ${base} Z`} fill={["#A8502E", "#8E3E26", "#B8653A"][k]} />
    {[0, 1].map((r) => [0, 1].map((c) => <rect key={`${r}${c}`} x={x + w * (0.18 + c * 0.42)} y={base - hh + 90 * s + r * 200 * s} width={w * 0.22} height={130 * s} fill="#2E3A4A" stroke={PAPEL} strokeWidth={8 * s} />))}
    <rect x={x + w * 0.38} y={base - 230 * s} width={w * 0.24} height={230 * s} fill={["#2E6E68", "#2B4E8A", "#6B3A2A"][k]} /></g>); })}</g>)}
  <Nevoa y={h} h={100} cor="#F6D7A8" op={0.4} />
  <Piso h={h} cores={["#B39A86", "#6E5A4A"]} />
  {/* calçamento de pedra e a fronteira marcada com cruzes brancas no chão (como em Baarle) */}
  <g stroke="#3A2E26" strokeWidth={3} opacity={0.25}>{[...Array(10)].map((_, i) => { const u = (i + 1) / 10, y = h + (H - h) * u * u; return <line key={i} x1={0} y1={y} x2={W} y2={y} />; })}</g>
  <g stroke="#FFFFFF" strokeWidth={10} opacity={0.9}>{[...Array(6)].map((_, i) => { const u = (i + 0.5) / 6, y = h + (H - h) * u * u, x = W / 2 + (u - 0.5) * 160, s = 0.3 + u * 1.3; return <g key={i} transform={`translate(${x} ${y}) scale(${s} ${s * 0.4})`}><line x1={-30} y1={0} x2={30} y2={0} /><line x1={0} y1={-30} x2={0} y2={30} /></g>; })}</g>
  <Grao /><Vinheta op={0.3} /></g>); };

export const mt_ilha = () => { const h = 0.58 * H; return (<g>
  <Grad cores={[[0, "#1F6FA8"], [0.75, "#9ED8E8"], [1, "#E8F7F2"]]} y1={h} />
  <Brilho x={W * 0.2} y={330} r={360} cor="#FFF4C8" op={0.8} /><circle cx={W * 0.2} cy={330} r={90} fill="#FFF8DC" />
  {[...Array(4)].map((_, i) => <g key={i} opacity={0.85} transform={`translate(${W * rnd(i * 4.4 + 1)} ${380 + 500 * rnd(i * 2.6)})`}><ellipse rx={170} ry={44} fill="#FFFFFF" /><ellipse cx={-40} cy={-34} rx={90} ry={50} fill="#FFFFFF" /></g>)}
  {/* mar até o horizonte, ondas que crescem perto */}
  <Grad y0={h} y1={H} cores={[[0, "#3FA8C8"], [0.5, "#1F7FA8"], [1, "#0F4E78"]]} />
  <g stroke="#E8FBFF" strokeWidth={5} fill="none" opacity={0.45}>{[...Array(10)].map((_, r) => { const u = (r + 1) / 10, y = h + (H - h) * u * u, a = 60 + 260 * u; return [...Array(Math.ceil(W / a) + 1)].map((_, c) => <path key={`${r}-${c}`} d={`M${c * a + (r % 2) * a / 2} ${y} q${a / 4} ${-12 * u - 4} ${a / 2} 0`} />); })}</g>
  {/* ilhota com uma palmeira só, no meio-fundo à direita */}
  <g transform={`translate(${W * 0.72} ${h + 200})`}><ellipse rx={230} ry={46} fill="#7FD0D8" opacity={0.7} /><path d="M-190 0 Q-110 -70 0 -76 Q120 -70 190 0 Z" fill="#F2D58A" /><path d="M10 -70 Q20 -220 60 -330" stroke="#7A5230" strokeWidth={22} fill="none" strokeLinecap="round" />
    {[-160, -100, -40, 20, 80].map((a, i) => <path key={i} d={`M60 -330 q${Math.cos((a * Math.PI) / 180) * 90} ${Math.sin((a * Math.PI) / 180) * 60 - 20} ${Math.cos((a * Math.PI) / 180) * 170} ${Math.sin((a * Math.PI) / 180) * 120 + 40}`} stroke="#3F9A4A" strokeWidth={30} fill="none" strokeLinecap="round" />)}</g>
  <Grao op={0.06} /><Vinheta op={0.25} /></g>); };

export const mt_montanha = () => { const h = 0.62 * H; return (<g>
  <Grad cores={[[0, "#0F3E5C"], [0.6, "#6FA8C8"], [1, "#E8EEF2"]]} y1={h} />
  <Estrelinhas y1={h * 0.3} n={30} sem={14} />
  <Longe blur={2}><path d={serra(h, h - 820, h - 420, 6, 3, -40, W + 40, true)} fill="#5E7E9E" /><path d={serra(h, h - 820, h - 420, 6, 3, -40, W + 40, true)} fill="#FFFFFF" opacity={0.55} transform={`translate(0 0)`} clipPath="" /></Longe>
  <path d={serra(h + 2, h - 520, h - 200, 7, 9, -40, W + 40, true)} fill="#3E5E7E" />
  <path d={serra(h + 2, h - 520, h - 200, 7, 9, -40, W + 40, true)} fill="#F2F6FA" opacity={0.35} />
  <Nevoa y={h} h={120} cor="#E8EEF2" op={0.65} />
  <Piso h={h} cores={["#E8EEF4", "#A8B8C8"]} />
  <Manchas y0={h + 40} y1={H} cor="#7E94AC" n={12} sem={6} op={0.35} r={200} />
  {/* marco de fronteira de pedra e trilha */}
  <path d={`M${W / 2 - 30} ${h} Q${W / 2 + 120} ${h + 400} ${W / 2 - 200} ${H}`} stroke="#C8D2DC" strokeWidth={90} fill="none" opacity={0.7} />
  <g transform={`translate(${W * 0.22} ${h + 330})`}><SombraChao x={0} y={8} rx={90} ry={18} op={0.25} /><path d="M-60 0 L-50 -240 Q0 -280 50 -240 L60 0 Z" fill="#9AA4B0" /><path d="M-50 -240 Q0 -280 50 -240 L50 -220 Q0 -250 -50 -220 Z" fill="#FFFFFF" /><text y={-120} textAnchor="middle" fontFamily="Poppins" fontWeight={900} fontSize={60} fill="#4A5260">A|B</text></g>
  <Grao op={0.06} /><Vinheta op={0.3} /></g>); };

export const MAP = { mt_sala_mapas, mt_fronteira, mt_vila, mt_ilha, mt_montanha };
export const H_MAP = { mt_sala_mapas: 0.72, mt_fronteira: 0.62, mt_vila: 0.66, mt_ilha: 0.58, mt_montanha: 0.62 };
