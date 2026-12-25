// Tiny Big Facts: quarto do Bit à noite, quintal de dia, cozinha, bancada de experimento e campo ao entardecer.
// Roxo-azulado profundo com amarelo e verde-água. Nenhum texto: o centro de baixo fica livre para o Bit e o objeto.
import React from "react";
import { Azulejo, Brilho, Estrelinhas, Grad, Grao, Longe, Manchas, Nevoa, Nuvem, Piso, SombraChao, Vinheta, Xadrez, W, H, rnd, serra } from "./pintura";

const ROXO = "#1B1464", UVA = "#6A1B9A", AMA = "#FFD23F", AGUA = "#3BCEAC", ROSA = "#FF7AA8", LILAS = "#C9BEFF";

/** Pote de vidro com tampa (y é a base). */
const Pote = ({ x, y, w, hh, cor }: { x: number; y: number; w: number; hh: number; cor: string }) => (<g transform={`translate(${x} ${y})`}>
  <rect x={-w / 2} y={-hh} width={w} height={hh} rx={w * 0.18} fill="#DDEBFF" opacity={0.4} />
  <rect x={-w / 2 + 5} y={-hh * 0.62} width={w - 10} height={hh * 0.62 - 5} rx={w * 0.14} fill={cor} opacity={0.92} />
  <rect x={-w / 2 - 4} y={-hh - 14} width={w + 8} height={20} rx={6} fill="#E8B020" />
  <rect x={-w / 2 + 9} y={-hh + 12} width={7} height={hh * 0.5} rx={3} fill="#FFFFFF" opacity={0.55} /></g>);

/** Tufo de capim. */
const Tufo = ({ x, y, s = 1, cor }: { x: number; y: number; s?: number; cor: string }) =>
  <path transform={`translate(${x} ${y}) scale(${s})`} d="M-30 0 Q-34 -50 -44 -80 Q-18 -50 -10 0 Q-4 -70 6 -110 Q12 -60 14 0 Q24 -50 44 -70 Q34 -30 32 0 Z" fill={cor} />;

/** Cubo de brinquedo visto de frente, com tampo e lateral. */
const Cubo = ({ x, y, l, cor }: { x: number; y: number; l: number; cor: string }) => { const topo = `M0 ${-l} l${l * 0.25} ${-l * 0.2} h${l} l${-l * 0.25} ${l * 0.2} Z`, lado = `M${l} ${-l} l${l * 0.25} ${-l * 0.2} v${l} l${-l * 0.25} ${l * 0.2} Z`;
  return (<g transform={`translate(${x} ${y})`}><rect x={0} y={-l} width={l} height={l} fill={cor} /><path d={topo} fill={cor} /><path d={topo} fill="#FFFFFF" opacity={0.38} /><path d={lado} fill={cor} /><path d={lado} fill="#000000" opacity={0.24} /></g>); };

export const tbf_quarto = () => { const h = 0.7 * H, jx = W * 0.57, jy = h - 1060; return (<g>
  <Grad cores={[[0, "#120C4A"], [0.6, "#2A1E82"], [1, "#4B2FA0"]]} y1={h} />
  <Manchas y0={150} y1={h - 150} cor={UVA} n={10} sem={4} op={0.3} r={260} />
  {/* bandeirinhas no alto */}
  <path d={`M-10 40 Q${W / 2} 200 ${W + 10} 40`} stroke={LILAS} strokeWidth={5} fill="none" opacity={0.7} />
  {[...Array(11)].map((_, i) => { const u = (i + 0.5) / 11, x = -10 + (W + 20) * u, y = 40 + 320 * u * (1 - u); return <path key={i} d={`M${x - 42} ${y} L${x + 42} ${y} L${x} ${y + 92} Z`} fill={[AMA, AGUA, ROSA][i % 3]} opacity={0.9} />; })}
  {/* janela com lua, cortina verde-água */}
  <g transform={`translate(${jx} ${jy})`}>
    <Grad x0={-260} x1={260} y0={-320} y1={300} cores={[[0, "#070B33"], [1, "#2B2F9A"]]} />
    {[...Array(26)].map((_, i) => <circle key={i} cx={-240 + 480 * rnd(i + 2)} cy={-300 + 420 * rnd(i * 3.7 + 1)} r={2 + 4 * rnd(i * 5.3)} fill="#FFFFFF" opacity={0.5 + 0.5 * rnd(i)} />)}
    <Brilho x={110} y={-130} r={300} cor="#FFF2B8" op={0.55} /><circle cx={110} cy={-130} r={84} fill="#FFF6D8" /><circle cx={84} cy={-150} r={16} fill="#E8DCB0" /><circle cx={136} cy={-104} r={11} fill="#E8DCB0" />
    <path d="M-260 300 L-260 190 Q-120 110 20 180 Q150 120 260 200 L260 300 Z" fill="#161A5E" />
    <rect x={-260} y={-320} width={520} height={620} fill="none" stroke="#9A86E8" strokeWidth={30} /><line x1={0} y1={-320} x2={0} y2={300} stroke="#9A86E8" strokeWidth={18} /><line x1={-260} y1={-20} x2={260} y2={-20} stroke="#9A86E8" strokeWidth={18} />
    <rect x={-310} y={300} width={620} height={36} rx={10} fill="#B8A6F4" />
    {[-1, 1].map((s) => <path key={s} d={`M${s * 290} -370 Q${s * 170} -100 ${s * 250} 300 L${s * 340} 300 L${s * 340} -370 Z`} fill="#2FA890" />)}
    <rect x={-360} y={-392} width={720} height={28} rx={14} fill={AMA} /></g>
  {/* estante à esquerda: potes em cima, livros e lupa embaixo */}
  {[h - 1190, h - 880].map((y, r) => <g key={r}><rect x={40} y={y} width={430} height={22} rx={6} fill="#B8A6F4" /><rect x={40} y={y + 22} width={430} height={10} fill={ROXO} opacity={0.4} />
    {r === 0 ? <><Pote x={150} y={y} w={90} hh={150} cor={AGUA} /><Pote x={265} y={y} w={70} hh={110} cor={AMA} /><Pote x={385} y={y} w={100} hh={170} cor={ROSA} /></>
      : <>{[0, 1, 2, 3].map((i) => <rect key={i} x={120 + i * 44} y={y - 150 - 24 * rnd(i)} width={38} height={150 + 24 * rnd(i)} rx={4} fill={[AMA, ROSA, AGUA, LILAS][i]} />)}
        <line x1={412} y1={y - 62} x2={452} y2={y - 4} stroke="#E8B020" strokeWidth={18} strokeLinecap="round" /><circle cx={380} cy={y - 108} r={62} fill="#BFE9FF" opacity={0.35} /><circle cx={380} cy={y - 108} r={62} fill="none" stroke={AMA} strokeWidth={14} /></>}</g>)}
  <Nevoa y={h} h={90} cor="#7A5AD0" op={0.4} />
  <Piso h={h} cores={["#9E8EE4", "#4A3A9A"]} fuga={6} corFuga={ROXO} opFuga={0.2} />
  <g transform={`translate(${W / 2} ${h + 300}) scale(1 0.28)`}><circle r={440} fill={LILAS} opacity={0.75} /><circle r={400} fill="none" stroke={AGUA} strokeWidth={26} opacity={0.8} /><Brilho x={0} y={0} r={420} cor="#FFF6D8" op={0.35} /></g>
  {/* estante baixa com pote de vaga-lumes e globo, à esquerda */}
  <g transform={`translate(190 ${h + 40})`}><SombraChao x={0} y={0} rx={230} cor={ROXO} /><rect x={-230} y={-360} width={380} height={360} rx={12} fill="#34258F" /><rect x={-210} y={-340} width={340} height={150} fill="#17104F" /><rect x={-210} y={-170} width={340} height={150} fill="#17104F" />
    {[0, 1].map((r) => [...Array(6)].map((_, c) => { const a = 96 + 44 * rnd(r * 7 + c); return <rect key={`${r}-${c}`} x={-150 + c * 46} y={-190 + r * 170 - a} width={38} height={a} fill={[AMA, AGUA, ROSA, LILAS][(r + c) % 4]} />; }))}
    <Brilho x={-40} y={-430} r={320} cor={AMA} op={0.6} /><Pote x={-40} y={-360} w={110} hh={150} cor={AMA} />
    <rect x={64} y={-384} width={56} height={24} rx={8} fill="#B8A6F4" /><circle cx={92} cy={-440} r={58} fill={AGUA} /><path d="M60 -470 q30 20 20 50 q30 -10 44 14" stroke="#2A9A60" strokeWidth={16} fill="none" /></g>
  {/* luneta no tripé, à direita, apontada para a janela */}
  <g transform={`translate(${W - 200} ${h + 80})`}><SombraChao x={0} y={0} rx={170} cor={ROXO} /><g stroke={LILAS} strokeWidth={14} strokeLinecap="round"><line x1={0} y1={-330} x2={-110} y2={0} /><line x1={0} y1={-330} x2={110} y2={0} /><line x1={0} y1={-330} x2={10} y2={-20} /></g>
    <g transform="translate(0 -340) rotate(38)"><rect x={-230} y={-38} width={330} height={76} rx={14} fill={AMA} /><rect x={-270} y={-50} width={60} height={100} rx={10} fill="#E8B020" /><rect x={100} y={-24} width={90} height={48} rx={8} fill="#34258F" /></g></g>
  <Grao /><Vinheta op={0.45} cor="#0A0630" /></g>); };

export const tbf_quintal = () => { const h = 0.64 * H; const copa: [number, number, number, string][] = [[-220, -900, 230, "#2E8A5A"], [60, -980, 290, "#2E8A5A"], [-80, -1150, 260, "#37A068"], [180, -820, 220, "#2A7E52"], [-200, -1050, 180, "#49B87A"], [40, -1220, 190, "#5ACB8A"], [-120, -960, 150, "#5ACB8A"]]; return (<g>
  <Grad cores={[[0, "#3FA4E8"], [0.6, "#9BDFF2"], [1, "#E6FBE9"]]} y1={h} />
  <Brilho x={W * 0.24} y={330} r={560} cor="#FFF2B0" op={0.9} /><circle cx={W * 0.24} cy={330} r={92} fill="#FFE36A" />
  <Nuvem x={W * 0.6} y={470} s={1.3} /><Nuvem x={W * 0.3} y={800} s={0.9} op={0.75} />
  <Longe blur={3}><path d={serra(h, h - 400, h - 250, 6, 11)} fill="#8ED6B4" /></Longe>
  <path d={serra(h, h - 330, h - 250, 12, 23)} fill="#3F9E6A" />
  <Manchas y0={h - 300} y1={h - 40} cor="#2E7A54" n={14} sem={9} op={0.35} r={90} />
  <Nevoa y={h - 270} h={120} cor="#E6FBE9" op={0.4} />
  {/* girassóis atrás da cerca, à esquerda */}
  {[230, 370].map((x, i) => <g key={x} transform={`translate(${x} ${h - 330 - i * 60})`}><rect x={-7} y={0} width={14} height={340} fill="#2E8A54" />{[...Array(12)].map((_, k) => <ellipse key={k} cx={0} cy={-62} rx={16} ry={34} fill={AMA} transform={`rotate(${k * 30})`} />)}<circle r={36} fill="#6A3A1A" /></g>)}
  {/* cerca de ripas */}
  <rect x={-10} y={h - 200} width={W + 20} height={26} fill="#CDBFF0" /><rect x={-10} y={h - 80} width={W + 20} height={26} fill="#CDBFF0" />
  {[...Array(18)].map((_, i) => { const x = -30 + i * 78; return <g key={i}><path d={`M${x} ${h + 8} L${x} ${h - 232} L${x + 29} ${h - 272} L${x + 58} ${h - 232} L${x + 58} ${h + 8} Z`} fill="#F6F1FF" /><rect x={x + 44} y={h - 232} width={14} height={240} fill="#D9CDF6" /></g>; })}
  {/* grama */}
  <Grad y0={h} y1={H} cores={[[0, "#A6E584"], [1, "#3F9A58"]]} />
  <Grad y0={h} y1={h + 70} cores={[[0, "#1E6A4466"], [1, "#1E6A4400"]]} />
  <Manchas y0={h + 40} y1={H} cor="#2E7A4A" n={12} sem={5} op={0.22} r={200} /><Manchas y0={h + 60} y1={H - 200} x0={320} x1={980} cor="#E4FFB0" n={8} sem={8} op={0.3} r={220} />
  {[...Array(46)].map((_, i) => { const u = rnd(i * 2.7 + 1), x = i % 2 ? W - 400 * rnd(i + 3) : 400 * rnd(i + 3); return <Tufo key={i} x={x} y={h + 70 + (H - h - 70) * u} s={0.5 + 1.1 * u} cor={i % 3 ? "#2F8F54" : "#57B870"} />; })}
  {/* arbusto florido à esquerda */}
  <g transform={`translate(170 ${h + 70})`}><SombraChao x={0} y={0} rx={240} ry={30} op={0.25} cor="#0B3A2A" />{[[-110, -60, 110], [0, -110, 140], [120, -50, 110]].map(([x, y, r], i) => <circle key={i} cx={x} cy={y} r={r} fill={["#2E8A5A", "#37A068", "#2E8A5A"][i]} />)}
    {[...Array(9)].map((_, i) => <circle key={i} cx={-170 + 340 * rnd(i + 40)} cy={-30 - 150 * rnd(i * 3 + 41)} r={14} fill={i % 2 ? AMA : ROSA} />)}</g>
  {/* árvore com casinha de passarinho, à direita */}
  <g transform={`translate(${W - 200} ${h + 120})`}><SombraChao x={-60} y={0} rx={320} ry={40} op={0.3} cor="#0B3A2A" />
    <path d="M-70 0 Q-40 -300 -56 -780 L60 -780 Q50 -300 90 0 Z" fill="#7A4E2E" /><path d="M10 0 Q20 -300 14 -780 L60 -780 Q50 -300 90 0 Z" fill="#5E3A20" />
    {copa.map(([x, y, r, c], i) => <circle key={i} cx={x} cy={y} r={r} fill={c} />)}
    <g transform="translate(-4 -470)"><rect x={-60} y={-60} width={120} height={120} rx={8} fill="#F6F1FF" /><path d="M-84 -56 L0 -130 L84 -56 Z" fill={AMA} /><circle cy={-6} r={26} fill="#34258F" /><rect x={-8} y={34} width={16} height={34} fill="#B8A6F4" /></g></g>
  <Grao op={0.08} /><Vinheta op={0.25} cor="#0B2A3A" /></g>); };

export const tbf_cozinha = () => { const h = 0.68 * H, az = h - 920, bal = h - 330; const fruta: [number, number, string][] = [[-50, -90, "#FF8C42"], [10, -108, AMA], [62, -86, "#E8443A"], [-6, -74, "#7AC74F"]]; return (<g>
  <Grad cores={[[0, "#3D1E86"], [1, "#6A3AB0"]]} y1={az} />
  <rect x={0} y={az} width={W} height={bal - az} fill="#EEF9F4" />
  {[...Array(7)].map((_, r) => [...Array(15)].map((_, c) => rnd(r * 17 + c * 5 + 2) > 0.8 ? <rect key={`${r}-${c}`} x={c * 90} y={az + r * 90} width={90} height={90} fill={rnd(r + c) > 0.5 ? AGUA : AMA} opacity={0.45} /> : null))}
  <Azulejo y0={az} y1={bal} t={90} cor="#7CCDB8" op={0.55} />
  <rect x={0} y={az - 16} width={W} height={22} fill="#F6F1FF" />
  {/* janela de dia com sanefa amarela e vasinho */}
  <g transform={`translate(${W / 2} ${h - 1130})`}><Grad x0={-230} x1={230} y0={-270} y1={250} cores={[[0, "#8ED8FF"], [1, "#E8FBFF"]]} /><Nuvem x={-40} y={-80} s={0.7} /><path d="M-230 250 L-230 150 Q-80 80 60 150 Q150 110 230 160 L230 250 Z" fill="#7CCFA0" />
    <rect x={-230} y={-270} width={460} height={520} fill="none" stroke="#F6F1FF" strokeWidth={30} /><line x1={0} y1={-270} x2={0} y2={250} stroke="#F6F1FF" strokeWidth={16} />
    <rect x={-280} y={250} width={560} height={34} rx={8} fill="#F6F1FF" />
    {[...Array(6)].map((_, i) => <path key={i} d={`M${-270 + i * 90} -300 h90 v70 a45 45 0 0 1 -90 0 Z`} fill={i % 2 ? AMA : "#FFE38A"} />)}
    <g transform="translate(130 250)">{[-30, 0, 30].map((a) => <ellipse key={a} cx={0} cy={-120} rx={18} ry={56} fill="#2FA890" transform={`rotate(${a} 0 -70)`} />)}<path d="M-40 0 L-30 -70 L30 -70 L40 0 Z" fill={ROSA} /></g></g>
  <Brilho x={W / 2} y={h - 1130} r={760} cor="#FFFFFF" op={0.3} />
  {/* armário de cima à esquerda, prateleira aberta à direita */}
  <rect x={-10} y={h - 1420} width={410} height={470} fill="#34258F" />{[0, 1].map((i) => <g key={i}><rect x={10 + i * 192} y={h - 1400} width={176} height={430} rx={10} fill="#4A38B0" /><circle cx={i ? 226 : 162} cy={h - 1010} r={12} fill={AMA} /></g>)}
  {[h - 1250, h - 990].map((y, r) => <g key={r}><rect x={890} y={y} width={W - 880} height={22} rx={6} fill="#F6F1FF" /><rect x={890} y={y + 22} width={W - 880} height={8} fill={ROXO} opacity={0.25} />
    {r === 0 ? <><Pote x={960} y={y} w={84} hh={140} cor={AMA} /><Pote x={1070} y={y} w={84} hh={170} cor={ROSA} /><Pote x={1170} y={y} w={84} hh={120} cor={AGUA} /></>
      : <>{[0, 1, 2, 3].map((i) => <ellipse key={i} cx={980} cy={y - 10 - i * 14} rx={70} ry={12} fill={i % 2 ? "#F6F1FF" : LILAS} />)}
        {[1080, 1168].map((x, i) => <g key={x}><path d={`M${x + 30} ${y - 62} q34 0 34 22 q0 22 -34 22`} stroke={i ? AGUA : AMA} strokeWidth={10} fill="none" /><rect x={x - 34} y={y - 80} width={68} height={80} rx={12} fill={i ? AGUA : AMA} /></g>)}</>}</g>)}
  {/* bancada corrida no fundo */}
  <rect x={-10} y={bal} width={W + 20} height={340} fill="#4B2C9A" />
  {[...Array(6)].map((_, i) => <g key={i}><rect x={14 + i * 216} y={bal + 60} width={196} height={230} rx={10} fill="#6344B8" /><circle cx={14 + i * 216 + (i % 2 ? 30 : 166)} cy={bal + 110} r={11} fill={AMA} /></g>)}
  <rect x={-10} y={h - 34} width={W + 20} height={40} fill={ROXO} opacity={0.55} />
  <rect x={-10} y={bal - 34} width={W + 20} height={46} rx={8} fill="#F6F1FF" /><rect x={-10} y={bal + 12} width={W + 20} height={14} fill={ROXO} opacity={0.25} />
  <g transform={`translate(240 ${bal - 34})`}><path d="M-60 -140 Q-150 -160 -120 -60" stroke="#34258F" strokeWidth={16} fill="none" strokeLinecap="round" /><path d="M76 -90 L140 -130 L132 -100 L80 -50 Z" fill={AMA} /><path d="M-80 0 Q-90 -130 -50 -150 L50 -150 Q90 -130 80 0 Z" fill={AMA} /><rect x={-30} y={-176} width={60} height={28} rx={10} fill="#E8B020" /></g>
  <g transform={`translate(410 ${bal - 34})`}>{[-18, 0, 20].map((a, i) => <g key={i} transform={`rotate(${a})`}><rect x={-5} y={-210} width={10} height={150} fill="#B8A6F4" /><ellipse cy={-220} rx={20} ry={30} fill={[ROSA, "#F6F1FF", AGUA][i]} /></g>)}<rect x={-46} y={-110} width={92} height={110} rx={12} fill={UVA} /></g>
  <g transform={`translate(1070 ${bal - 34})`}>{fruta.map(([x, y, c], i) => <circle key={i} cx={x} cy={y} r={40} fill={c} />)}<path d="M-120 -70 Q-110 0 -50 0 L50 0 Q110 0 120 -70 Z" fill={UVA} /></g>
  <Nevoa y={h} h={60} cor="#FFFFFF" op={0.3} />
  <Xadrez h={h} a="#F6F1FF" b="#BDAEF0" />
  <Grad y0={h} y1={H} cores={[[0, "#1B146440"], [0.25, "#6A1B9A10"], [1, "#1B146455"]]} />
  <g transform={`translate(${W / 2} ${h + 280}) scale(1 0.35)`}><Brilho x={0} y={0} r={600} cor="#FFFFFF" op={0.4} /></g>
  <Grao op={0.07} /><Vinheta op={0.35} cor={ROXO} /></g>); };

export const tbf_bancada = () => { const h = 0.66 * H; return (<g>
  <Grad cores={[[0, "#120C4A"], [0.55, "#2B2090"], [1, "#5B4ACB"]]} y1={h} />
  <Brilho x={W * 0.52} y={h - 620} r={980} cor="#9B88FF" op={0.6} />
  <Manchas y0={200} y1={h - 200} cor={ROXO} n={8} sem={12} op={0.25} r={300} />
  <path d={`M590 ${h - 854} L${W * 0.95} ${h + 60} L${W * 0.22} ${h + 60} L377 ${h - 705} Z`} fill="#FFF2B8" opacity={0.1} />
  <Nevoa y={h} h={150} cor="#9B88FF" op={0.55} />
  {/* tampo claro com malha de medir (sem número) */}
  <Piso h={h} cores={["#F1EBFF", "#A898E8"]} fuga={7} corFuga="#2FA890" opFuga={0.32} ladrilho={8} />
  <rect x={0} y={h} width={W} height={8} fill="#FFFFFF" opacity={0.8} />
  <g transform={`translate(${W / 2} ${h + 250}) scale(1 0.32)`}><Brilho x={0} y={0} r={640} cor="#FFF6D0" op={0.8} /></g>
  {/* luminária articulada à esquerda */}
  <g transform={`translate(170 ${h + 90})`}><SombraChao x={10} y={6} rx={150} op={0.3} cor={ROXO} /><ellipse rx={120} ry={34} fill="#34258F" /><ellipse cy={-12} rx={120} ry={34} fill="#4A38B0" />
    <path d="M0 -20 L70 -560 L210 -1017" stroke="#E8B020" strokeWidth={24} strokeLinecap="round" strokeLinejoin="round" fill="none" /><circle cx={70} cy={-560} r={28} fill="#34258F" />
    <Brilho x={320} y={-850} r={440} cor="#FFF2B8" op={0.65} />
    <g transform="translate(250 -960) rotate(-35)"><path d="M-40 -60 L40 -60 L130 110 L-130 110 Z" fill={AMA} /><ellipse cy={110} rx={130} ry={30} fill="#FFF6D0" /><circle cy={-70} r={30} fill="#34258F" /></g></g>
  {/* cubos de brinquedo à direita, para comparar tamanho */}
  <g transform={`translate(${W - 230} ${h + 150})`}><SombraChao x={40} y={0} rx={240} op={0.3} cor={ROXO} /><Cubo x={-120} y={0} l={150} cor={AGUA} /><Cubo x={45} y={0} l={150} cor={ROSA} /><Cubo x={-40} y={-150} l={150} cor={AMA} /></g>
  <Grao /><Vinheta op={0.5} cor="#0A0630" /></g>); };

export const tbf_ceu = () => { const h = 0.72 * H, sx = W * 0.68; const nuv: [number, number, number, number, string, number][] = [[760, 380, 300, 36, "#4A2E9E", 0.6], [260, 520, 360, 46, "#6A3AB0", 0.6], [900, 700, 420, 54, "#B04AA8", 0.55], [380, 980, 460, 50, ROSA, 0.6], [1050, 1120, 380, 40, "#FFA07A", 0.65], [200, 1280, 340, 34, "#FFC08A", 0.6]]; return (<g>
  <Grad cores={[[0, "#120C4A"], [0.3, "#3A1E8A"], [0.55, "#8A2E9E"], [0.75, "#E8608A"], [0.9, "#FFA85A"], [1, "#FFD98A"]]} y1={h} />
  <Estrelinhas y1={620} n={70} sem={9} />
  <Brilho x={sx} y={h - 130} r={820} cor={AMA} op={0.85} /><circle cx={sx} cy={h - 130} r={120} fill="#FFF3C0" />
  <Longe blur={5}>{nuv.map(([x, y, rx, ry, c, o], i) => <g key={i} transform={`translate(${x} ${y}) scale(${rx / 170} ${ry / 60})`}><Nuvem x={0} y={0} cor={c} op={o + 0.2} /><ellipse cx={20} cy={30} rx={150} ry={22} fill="#FFD9B0" opacity={0.35} /></g>)}</Longe>
  <Longe blur={3}><path d={serra(h, h - 230, h - 110, 6, 31)} fill="#6A3A9E" /></Longe>
  <path d={serra(h + 4, h - 120, h - 40, 9, 47)} fill="#3A2A7A" />
  <g transform={`translate(210 ${h - 70})`} fill="#2A1E66"><rect x={-12} y={-150} width={24} height={170} /><circle cy={-210} r={96} /><circle cx={-66} cy={-160} r={60} /><circle cx={70} cy={-170} r={64} /></g>
  <Nevoa y={h - 10} h={90} cor="#FFC88A" op={0.45} />
  {/* campo aberto dourado perto do sol, esfriando para a frente */}
  <Piso h={h} cores={["#E2CF78", "#3C8088"]} fuga={6} corFuga="#FFF3C0" opFuga={0.16} ponto={sx} />
  <Manchas y0={h + 30} y1={H} cor="#2E6A7A" n={12} sem={6} op={0.25} r={220} />
  <g transform={`translate(${sx} ${h + 150}) scale(1 0.3)`}><Brilho x={0} y={0} r={600} cor="#FFE9A0" op={0.6} /></g>
  {[...Array(40)].map((_, i) => { const u = rnd(i * 2.7 + 1), x = i % 2 ? W - 380 * rnd(i + 3) : 380 * rnd(i + 3), y = h + 90 + (H - h - 90) * u; return <g key={i}><Tufo x={x} y={y} s={0.5 + 1.2 * u} cor={i % 3 ? "#2B6F78" : "#57A890"} />{i % 4 === 0 && <circle cx={x + 30} cy={y - 60 * u - 30} r={8 + 8 * u} fill={AMA} />}</g>; })}
  <Grao /><Vinheta op={0.42} cor={ROXO} /></g>); };

export const TINY = { tbf_quarto, tbf_quintal, tbf_cozinha, tbf_bancada, tbf_ceu };
export const H_TINY = { tbf_quarto: 0.7, tbf_quintal: 0.64, tbf_cozinha: 0.68, tbf_bancada: 0.66, tbf_ceu: 0.72 };
