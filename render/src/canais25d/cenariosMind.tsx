// Mind Bugs: quarto à noite, auditório, palco com holofote, dentro do cérebro e rua de néon. Roxo com rosa e ciano.
import React from "react";
import { Brilho, Estrelinhas, Grad, Grao, Longe, Manchas, Nevoa, Piso, Predios, SombraChao, Vinheta, W, H, rnd } from "./pintura";

const ROSA = "#FF4F8B", CIANO = "#7EE0FF";

export const mb_quarto = () => { const h = 0.72 * H; return (<g>
  <Grad cores={[[0, "#160B28"], [1, "#2E1A4E"]]} y1={h} />
  {/* janela com lua e cidade, quadro torto, luminária */}
  <g transform={`translate(${W / 2} ${h - 1000})`}><rect x={-300} y={-260} width={600} height={480} fill="#0A1630" /><Estrelinhas y1={400} n={0} /><circle cx={140} cy={-120} r={60} fill="#F2EEFF" /><Brilho x={140} y={-120} r={200} cor="#C8B8FF" op={0.4} />
    <Predios base={220} alt={[60, 200]} cor="#1A1440" sem={3} n={6} x0={-300} x1={300} janelas="#FFD27A" opJ={0.6} />
    <rect x={-300} y={-260} width={600} height={480} fill="none" stroke="#4A3A6E" strokeWidth={30} /><line x1={0} y1={-260} x2={0} y2={220} stroke="#4A3A6E" strokeWidth={18} /></g>
  <g transform={`translate(190 ${h - 1040}) rotate(-7)`}><rect x={-90} y={-70} width={180} height={140} fill="#6E4A2E" /><rect x={-70} y={-50} width={140} height={100} fill={CIANO} opacity={0.7} /></g>
  {/* cama à esquerda, mesinha com abajur à direita */}
  <g transform={`translate(150 ${h - 40})`}><rect x={-200} y={-180} width={70} height={240} fill="#3A2A5E" /><rect x={-200} y={-60} width={480} height={120} rx={20} fill="#6E5AAE" /><rect x={-150} y={-110} width={150} height={70} rx={30} fill="#E8E0FF" /><path d="M0 -70 Q200 -100 300 -50 L300 40 L0 40 Z" fill={ROSA} opacity={0.85} /></g>
  <g transform={`translate(${W - 170} ${h - 20})`}><rect x={-90} y={-160} width={180} height={180} fill="#3A2A5E" /><rect x={-6} y={-300} width={12} height={140} fill="#C8B8E8" /><path d="M-80 -300 L80 -300 L50 -400 L-50 -400 Z" fill="#FFD27A" /><Brilho x={0} y={-330} r={360} cor="#FFD27A" op={0.5} /></g>
  <Nevoa y={h} h={80} cor="#5A3A8E" op={0.35} />
  <Piso h={h} cores={["#4A3470", "#1E1236"]} fuga={6} corFuga="#000" opFuga={0.2} />
  <g transform={`translate(${W / 2} ${h + 280}) scale(1 0.3)`}><ellipse rx={420} ry={300} fill="#6E3A7E" opacity={0.6} /></g>
  <Grao /><Vinheta op={0.5} /></g>); };

export const mb_auditorio = () => { const h = 0.7 * H; return (<g>
  <Grad cores={[[0, "#120A22"], [1, "#2A1648"]]} y1={h} />
  {/* lousa com gráfico e fórmula, fileiras de cadeiras subindo dos dois lados */}
  <g transform={`translate(${W / 2} ${h - 960})`}><rect x={-420} y={-230} width={840} height={420} fill="#1E3A34" stroke="#8A6A4A" strokeWidth={22} />
    <path d="M-360 120 L-200 40 L-60 80 L80 -60 L220 -20 L360 -160" stroke={CIANO} strokeWidth={10} fill="none" /><text x={-370} y={-140} fontFamily="Poppins" fontWeight={800} fontSize={60} fill="#E8F2EE" opacity={0.85}>? !</text><circle cx={240} cy={110} r={46} fill="none" stroke="#E8F2EE" strokeWidth={8} opacity={0.6} /></g>
  {[0, 1].map((l) => <g key={l} transform={l ? `translate(${W} 0) scale(-1 1)` : undefined}>{[...Array(5)].map((_, r) => <g key={r}>{[...Array(3)].map((_, c) => { const y = h - 60 - r * 120, x = 30 + c * 120 + r * 18, s = 1 - r * 0.12; return <g key={c} transform={`translate(${x} ${y}) scale(${s})`}><rect x={-46} y={-80} width={92} height={80} rx={14} fill="#5A2E6E" /><rect x={-50} y={-8} width={100} height={26} rx={10} fill="#7A3E8E" /></g>; })}</g>)}</g>)}
  <Brilho x={W / 2} y={h - 960} r={560} cor={CIANO} op={0.18} />
  <Nevoa y={h} h={80} cor="#4A2E6E" op={0.4} />
  <Piso h={h} cores={["#3A2458", "#140A26"]} ladrilho={6} corFuga="#000" opFuga={0.25} />
  <Grao /><Vinheta op={0.5} /></g>); };

export const mb_palco = () => { const h = 0.68 * H; return (<g>
  <rect width={W} height={H} fill="#0B0614" />
  {/* cortinas vermelhas e o cone do holofote vindo de cima */}
  {[0, 1].map((l) => <g key={l} transform={l ? `translate(${W} 0) scale(-1 1)` : undefined}><path d={`M-10 -10 L300 -10 Q220 ${h * 0.4} 260 ${h} L-10 ${h + 40} Z`} fill="#8A1E3E" />{[60, 140, 220].map((x) => <path key={x} d={`M${x} -10 Q${x - 30} ${h * 0.5} ${x + 10} ${h}`} stroke="#5A0E26" strokeWidth={14} fill="none" opacity={0.6} />)}</g>)}
  <path d={`M-10 -10 L${W + 10} -10 L${W + 10} 140 Q${W / 2} 220 -10 140 Z`} fill="#A82A4E" />
  <path d={`M${W / 2 - 70} -10 L${W / 2 + 70} -10 L${W / 2 + 430} ${h + 220} L${W / 2 - 430} ${h + 220} Z`} fill="#FFF2C8" opacity={0.18} />
  <Brilho x={W / 2} y={h + 200} r={520} cor="#FFF2C8" op={0.5} />
  {/* plateia em silhueta no escuro, embaixo nas bordas */}
  <Piso h={h} cores={["#3A1E2A", "#120810"]} />
  <ellipse cx={W / 2} cy={h + 220} rx={430} ry={90} fill="#FFF2C8" opacity={0.35} />
  <g fill="#060308">{[...Array(9)].map((_, i) => <g key={i} transform={`translate(${i * 160 + 10 * rnd(i)} ${H - 70 + 30 * rnd(i * 2)})`}><circle cy={-140} r={62} /><rect x={-90} y={-90} width={180} height={200} rx={70} /></g>)}</g>
  <Grao /><Vinheta op={0.55} /></g>); };

export const mb_cerebro = () => { const h = 0.66 * H; return (<g>
  <Grad cores={[[0, "#3A0E3A"], [0.6, "#8A2E6E"], [1, "#C84E8A"]]} y1={h} />
  {/* dobras do cérebro como colinas macias e neurônios acesos ligados por fios */}
  {[...Array(14)].map((_, i) => <path key={i} d={`M${-100 + (i % 7) * 230} ${200 + Math.floor(i / 7) * 520 + 140 * rnd(i)} q90 -120 180 0 q90 120 180 0`} stroke="#FF8AB8" strokeWidth={34} fill="none" opacity={0.25} strokeLinecap="round" />)}
  {[...Array(10)].map((_, i) => { const x = W * rnd(i * 1.9), y = 160 + (h - 400) * rnd(i * 3.7); return <g key={i}><Brilho x={x} y={y} r={90} cor={CIANO} op={0.8} /><circle cx={x} cy={y} r={14} fill="#FFFFFF" />{i > 0 && <line x1={x} y1={y} x2={W * rnd((i - 1) * 1.9)} y2={160 + (h - 400) * rnd((i - 1) * 3.7)} stroke={CIANO} strokeWidth={4} opacity={0.4} />}</g>; })}
  <Longe blur={2}><path d={`M-20 ${h} Q${W * 0.25} ${h - 220} ${W * 0.5} ${h - 60} Q${W * 0.75} ${h - 260} ${W + 20} ${h} Z`} fill="#A8366E" /></Longe>
  <Nevoa y={h} h={100} cor="#FF9AC8" op={0.35} />
  <Piso h={h} cores={["#D86A9E", "#6E1E4A"]} />
  <g stroke="#FFC8E0" strokeWidth={14} fill="none" opacity={0.3} strokeLinecap="round">{[...Array(6)].map((_, i) => { const u = (i + 1) / 7, y = h + (H - h) * u * u; return <path key={i} d={`M-40 ${y} q${W / 6} ${-40 * u} ${W / 3} 0 t${W / 3} 0 t${W / 3} 0`} />; })}</g>
  <Grao /><Vinheta op={0.45} /></g>); };

export const mb_rua = () => { const h = 0.66 * H; return (<g>
  <Grad cores={[[0, "#0B0618"], [1, "#2A1648"]]} y1={h} />
  <Longe blur={2}><Predios base={h - 30} alt={[300, 800]} cor="#1E1236" sem={21} n={8} janelas="#FF9AD0" opJ={0.45} /></Longe>
  {/* letreiros de néon nas fachadas laterais */}
  {[0, 1].map((l) => <g key={l} transform={l ? `translate(${W} 0) scale(-1 1)` : undefined}><path d={`M-10 ${h - 1300} L280 ${h - 1060} L280 ${h + 40} L-10 ${h + 260} Z`} fill="#160C2A" />
    <g transform={`translate(110 ${h - 760})`}><Brilho x={0} y={0} r={240} cor={l ? CIANO : ROSA} op={0.6} /><rect x={-60} y={-130} width={120} height={260} rx={20} fill="none" stroke={l ? CIANO : ROSA} strokeWidth={14} /><text y={20} textAnchor="middle" fontFamily="Poppins" fontWeight={900} fontSize={70} fill="#FFFFFF" transform={l ? "scale(-1 1)" : undefined}>{l ? "?" : "!"}</text></g></g>)}
  <Nevoa y={h} h={120} cor="#6E3A9E" op={0.45} />
  <Piso h={h} cores={["#2E2246", "#0E0818"]} fuga={4} corFuga="#FFFFFF" opFuga={0.05} />
  {/* asfalto molhado refletindo os néons */}
  <Brilho x={110} y={h + 400} r={300} cor={ROSA} op={0.25} /><Brilho x={W - 110} y={h + 400} r={300} cor={CIANO} op={0.25} />
  <Manchas y0={h + 80} y1={H} cor="#7E5AC8" n={10} sem={12} op={0.18} r={160} />
  <Grao /><Vinheta op={0.5} /></g>); };

export const MIND = { mb_quarto, mb_auditorio, mb_palco, mb_cerebro, mb_rua };
export const H_MIND = { mb_quarto: 0.72, mb_auditorio: 0.7, mb_palco: 0.68, mb_cerebro: 0.66, mb_rua: 0.66 };
