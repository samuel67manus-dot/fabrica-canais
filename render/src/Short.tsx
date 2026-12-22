import React from "react";
import { Lottie, LottieAnimationData } from "@remotion/lottie";
import {
  continueRender,
  delayRender,
  AbsoluteFill,
  Audio,
  Easing,
  Freeze,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont } from "@remotion/fonts";
import { Cena, Canal, Palavra, Props } from "./tipos";
import { CenaCorrida, CenaGrafico, CenaMapa, CenaPersonagem } from "./CenasExtras";

// Poppins (licença OFL) guardada no próprio projeto: o render não depende de baixar fonte
for (const peso of ["700", "800", "900"]) {
  loadFont({ family: "Poppins", url: staticFile(`fontes/poppins-${peso}.woff2`), weight: peso });
}
const FONTE = "Poppins, 'Arial Black', Arial, sans-serif";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// ---------- utilidades ----------
const ruido = (x: number, semente = 1) => {
  const s = Math.sin(x * 12.9898 + semente * 78.233) * 43758.5453;
  return s - Math.floor(s);
};

const pulso = (frame: number, fps: number, atraso = 0, rigidez = 180) =>
  spring({ frame: frame - atraso, fps, config: { damping: 12, stiffness: rigidez, mass: 0.6 } });

// ---------- fundo vivo ----------
const Fundo: React.FC<{ canal: Canal; cena: number }> = ({ canal, cena }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const p = canal.paleta;
  const ang = 135 + Math.sin(frame / 90) * 25 + cena * 40;
  const bolhas = Array.from({ length: 7 }, (_, i) => {
    const x = (ruido(i, 3) * width + Math.sin(frame / (60 + i * 9) + i) * 140) % width;
    const y = (ruido(i, 7) * height + Math.cos(frame / (70 + i * 11) + i) * 180) % height;
    const r = 120 + ruido(i, 11) * 260;
    return (
      <circle key={i} cx={x} cy={y} r={r} fill={i % 2 ? p.acento : p.acento2} opacity={0.12} />
    );
  });
  const pontos = Array.from({ length: 40 }, (_, i) => {
    const vel = 0.4 + ruido(i, 5) * 1.6;
    const y = height - ((frame * vel * 4 + ruido(i, 9) * height) % (height + 40));
    const x = ruido(i, 13) * width + Math.sin(frame / 30 + i) * 12;
    return <circle key={"p" + i} cx={x} cy={y} r={3 + ruido(i, 17) * 5} fill={p.texto} opacity={0.18} />;
  });
  const tipo = canal.visual?.fundo ?? "bolhas";
  if (tipo === "listras") {
    // listras diagonais que correm (Corte das Coisas): cara de "corte" de objeto, bem diferente das bolhas
    const passo = 120;
    const desl = (frame * 3) % (passo * 2);
    const listras = Array.from({ length: 30 }, (_, i) => (
      <rect key={i} x={i * passo * 2 - height + desl} y={-200} width={passo} height={height + 400}
        fill={i % 3 ? p.acento2 : p.acento} opacity={0.1} transform={`rotate(-24 ${width / 2} ${height / 2})`} />
    ));
    return (
      <AbsoluteFill style={{ background: `linear-gradient(${180 + cena * 25}deg, ${p.fundo1}, ${p.fundo2})` }}>
        <svg width={width} height={height} style={{ position: "absolute" }}>{listras}</svg>
      </AbsoluteFill>
    );
  }
  if (tipo === "regua") {
    // Scale Shock (22/12): régua com marcas que deslizam e um horizonte que se afasta (sensação de escala)
    const passo = 60;
    const off = (frame * 6) % passo;
    const marcas = Array.from({ length: Math.ceil(height / passo) + 2 }, (_, i) => {
      const y = i * passo - off;
      const grande = (i + Math.floor((frame * 6) / passo)) % 5 === 0;
      return <line key={"m" + i} x1={0} y1={y} x2={grande ? 90 : 45} y2={y} stroke={p.acento} strokeWidth={grande ? 6 : 3} opacity={0.35} />;
    });
    const aneis = Array.from({ length: 6 }, (_, i) => {
      const fase = ((frame / 90 + i / 6) % 1);
      return <circle key={"a" + i} cx={width / 2} cy={height * 0.42} r={60 + fase * width} fill="none" stroke={p.acento2} strokeWidth={4} opacity={0.18 * (1 - fase)} />;
    });
    return (
      <AbsoluteFill style={{ background: `linear-gradient(${170 + cena * 15}deg, ${p.fundo1}, ${p.fundo2})` }}>
        <svg width={width} height={height} style={{ position: "absolute" }}>{aneis}{marcas}</svg>
      </AbsoluteFill>
    );
  }
  if (tipo === "meridianos") {
    // Map Twist (22/12): globo de linhas (paralelos e meridianos) girando devagar atrás do conteúdo
    const cx = width / 2, cy = height * 0.45, r = width * 0.62;
    const giro = frame / 3;
    const meridianos = Array.from({ length: 9 }, (_, i) => {
      const lon = ((i * 20 + giro) % 180) - 90;
      const rx = Math.abs(Math.cos((lon * Math.PI) / 180)) * r;
      return <ellipse key={"lon" + i} cx={cx} cy={cy} rx={rx} ry={r} fill="none" stroke={p.acento2} strokeWidth={3} opacity={0.16} />;
    });
    const paralelos = Array.from({ length: 7 }, (_, i) => {
      const lat = -67.5 + i * 22.5;
      const y = cy + Math.sin((lat * Math.PI) / 180) * r;
      const rx = Math.cos((lat * Math.PI) / 180) * r;
      return <ellipse key={"lat" + i} cx={cx} cy={y} rx={rx} ry={rx * 0.08} fill="none" stroke={p.acento2} strokeWidth={3} opacity={0.16} />;
    });
    return (
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 45%, ${p.fundo2}, ${p.fundo1})` }}>
        <svg width={width} height={height} style={{ position: "absolute" }}>
          <circle cx={cx} cy={cy} r={r} fill="none" stroke={p.acento} strokeWidth={6} opacity={0.22} />
          {meridianos}{paralelos}
        </svg>
      </AbsoluteFill>
    );
  }
  if (tipo === "cedulas") {
    // Price Time Machine (22/12): linhas onduladas de cédula (guilhoché) e moedas que sobem
    const ondas = Array.from({ length: 14 }, (_, i) => {
      const y0 = (i / 13) * height;
      let d = `M 0 ${y0}`;
      for (let x = 0; x <= width; x += 40) {
        d += ` L ${x} ${y0 + Math.sin(x / 70 + frame / 25 + i) * 22}`;
      }
      return <path key={"o" + i} d={d} fill="none" stroke={i % 2 ? p.acento : p.acento2} strokeWidth={3} opacity={0.13} />;
    });
    const moedas = Array.from({ length: 12 }, (_, i) => {
      const vel = 0.6 + ruido(i, 4) * 1.2;
      const y = height + 80 - ((frame * vel * 3 + ruido(i, 8) * height) % (height + 160));
      const x = ruido(i, 12) * width;
      return <circle key={"c" + i} cx={x} cy={y} r={18 + ruido(i, 16) * 22} fill="none" stroke={p.acento} strokeWidth={5} opacity={0.22} />;
    });
    return (
      <AbsoluteFill style={{ background: `linear-gradient(${160 + cena * 20}deg, ${p.fundo1}, ${p.fundo2})` }}>
        <svg width={width} height={height} style={{ position: "absolute" }}>{ondas}{moedas}</svg>
      </AbsoluteFill>
    );
  }
  if (tipo === "sinapses") {
    // Mind Bugs (22/12): rede de neurônios (pontos ligados) com um pulso que corre pelas ligações
    const nos = Array.from({ length: 16 }, (_, i) => ({
      x: ruido(i, 21) * width + Math.sin(frame / (50 + i * 5) + i) * 40,
      y: ruido(i, 23) * height + Math.cos(frame / (60 + i * 4) + i) * 50,
    }));
    const ligacoes = [];
    for (let i = 0; i < nos.length; i++) {
      const j = (i * 7 + 3) % nos.length;
      const k = (i * 5 + 1) % nos.length;
      for (const o of [j, k]) {
        ligacoes.push(<line key={`l${i}-${o}`} x1={nos[i].x} y1={nos[i].y} x2={nos[o].x} y2={nos[o].y} stroke={p.acento2} strokeWidth={3} opacity={0.14} />);
      }
    }
    const ativo = Math.floor(frame / 12) % nos.length;
    return (
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% ${45 + Math.sin(frame / 70) * 8}%, ${p.fundo2}, ${p.fundo1})` }}>
        <svg width={width} height={height} style={{ position: "absolute" }}>
          {ligacoes}
          {nos.map((n, i) => (
            <circle key={"n" + i} cx={n.x} cy={n.y} r={i === ativo ? 22 : 10} fill={i === ativo ? p.acento : p.texto} opacity={i === ativo ? 0.55 : 0.2} />
          ))}
        </svg>
      </AbsoluteFill>
    );
  }
  if (tipo === "grade") {
    // grade de mapa/planta com uma rota tracejada que anda (Clean Gateway: briefing de assalto)
    const passo = 90;
    const off = (frame * 1.5) % passo;
    const linhas = [];
    for (let x = -passo; x < width + passo; x += passo) {
      linhas.push(<line key={"v" + x} x1={x + off} y1={0} x2={x + off} y2={height} stroke={p.acento2} strokeWidth={2} opacity={0.12} />);
    }
    for (let y = -passo; y < height + passo; y += passo) {
      linhas.push(<line key={"h" + y} x1={0} y1={y + off} x2={width} y2={y + off} stroke={p.acento2} strokeWidth={2} opacity={0.12} />);
    }
    const rota = `M ${-50} ${height * 0.8} C ${width * 0.3} ${height * 0.55}, ${width * 0.6} ${height * 0.95}, ${width + 50} ${height * 0.25 + cena * 40}`;
    return (
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% ${40 + Math.sin(frame / 80) * 10}%, ${p.fundo2}, ${p.fundo1})` }}>
        <svg width={width} height={height} style={{ position: "absolute" }}>
          {linhas}
          <path d={rota} fill="none" stroke={p.acento} strokeWidth={10} strokeDasharray="34 26" strokeDashoffset={-frame * 4} opacity={0.35} />
        </svg>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{ background: `linear-gradient(${ang}deg, ${p.fundo1}, ${p.fundo2})` }}>
      <svg width={width} height={height} style={{ position: "absolute", filter: "blur(40px)" }}>
        {bolhas}
      </svg>
      <svg width={width} height={height} style={{ position: "absolute" }}>
        {pontos}
      </svg>
    </AbsoluteFill>
  );
};

// ---------- mascote (bolinha com olhos que fala) ----------
const Mascote: React.FC<{ canal: Canal; falando: boolean; tamanho: number; pulo?: number }> = ({
  canal,
  falando,
  tamanho,
  pulo = 0,
}) => {
  const frame = useCurrentFrame();
  const piscar = frame % 96 > 90 ? 0.1 : 1;
  const respira = 1 + Math.sin(frame / 8) * 0.03;
  const boca = falando ? 10 + Math.abs(Math.sin(frame / 2.3)) * 26 : 6;
  const olhar = Math.sin(frame / 40) * 6;
  const p = canal.paleta;
  return (
    <svg width={tamanho} height={tamanho} viewBox="0 0 200 200" style={{ transform: `translateY(${-pulo}px) scale(${respira}, ${2 - respira})` }}>
      <ellipse cx="100" cy="188" rx={60 - pulo / 6} ry="10" fill="#000" opacity="0.25" />
      <path
        d="M100 18 C 160 18 185 70 182 112 C 178 160 145 182 100 182 C 55 182 22 160 18 112 C 15 70 40 18 100 18 Z"
        fill={p.acento}
        stroke="#111"
        strokeWidth="7"
      />
      <ellipse cx="70" cy="60" rx="22" ry="12" fill="#fff" opacity="0.35" transform="rotate(-25 70 60)" />
      <g transform={`translate(${olhar},0)`}>
        <ellipse cx="72" cy="92" rx="17" ry={20 * piscar} fill="#fff" stroke="#111" strokeWidth="5" />
        <ellipse cx="128" cy="92" rx="17" ry={20 * piscar} fill="#fff" stroke="#111" strokeWidth="5" />
        <circle cx="76" cy="95" r={8 * piscar} fill="#111" />
        <circle cx="132" cy="95" r={8 * piscar} fill="#111" />
      </g>
      <ellipse cx="100" cy="138" rx="22" ry={boca / 2} fill="#3a0d12" stroke="#111" strokeWidth="5" />
      <circle cx="52" cy="122" r="9" fill="#ff6b8b" opacity="0.6" />
      <circle cx="148" cy="122" r="9" fill="#ff6b8b" opacity="0.6" />
    </svg>
  );
};

// ---------- texto grande com palavra destacada ----------
const TextoGrande: React.FC<{ texto: string; destaque?: string; canal: Canal; tamanho?: number; atraso?: number; imediato?: boolean }> = ({
  texto,
  destaque,
  canal,
  tamanho = 110,
  atraso = 0,
  imediato = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const palavras = texto.split(/\s+/).filter(Boolean);
  const alvo = (destaque || "").toLowerCase();
  // 19/12: palavra longa ("OCTOPUSES", "EXTRAORDINÁRIO") estourava os 1080 px. Cabe em ~880 px
  // (largura média do Poppins 900 em caixa alta ~0,72 em; com folga para a escala do gancho).
  const maior = Math.max(1, ...palavras.map((w) => w.length));
  tamanho = Math.min(tamanho, Math.floor(780 / (maior * 0.72)));
  return (
    <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "0 28px", padding: "0 70px" }}>
      {palavras.map((w, i) => {
        // imediato (gancho): o texto já está legível no quadro 0, que o feed mostra antes do som
        const s = imediato ? 0.88 + 0.12 * pulso(frame, fps, 0) : pulso(frame, fps, atraso + i * 3);
        const eh = alvo && alvo.split(/\s+/).some((a) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "") === a.replace(/[^\p{L}\p{N}]/gu, ""));
        return (
          <span
            key={i}
            style={{
              fontFamily: FONTE,
              fontWeight: 900,
              fontSize: tamanho,
              lineHeight: 1.12,
              color: eh ? canal.paleta.acento : canal.paleta.texto,
              WebkitTextStroke: "6px #111",
              paintOrder: "stroke fill",
              textShadow: "0 10px 0 rgba(0,0,0,0.35)",
              transform: `translateY(${(1 - s) * 80}px) scale(${0.6 + s * 0.4}) rotate(${eh ? Math.sin(frame / 6) * 3 : 0}deg)`,
              opacity: imediato ? 1 : s,
              display: "inline-block",
              textTransform: canal.visual?.caixa_alta === false ? "none" : "uppercase",
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

// ---------- cenas ----------
const CenaGancho: React.FC<{ c: Cena; canal: Canal }> = ({ c, canal }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 9, stiffness: 120 } });
  const tremor = frame < 12 ? (ruido(frame, 2) - 0.5) * 24 : 0;
  // 19/12: antes o quadro 0 era um clarão branco com o texto 3x maior e invisível. Agora o gancho já
  // aparece inteiro no quadro 0 e só "assenta" (de 1,18x para 1x), com um anel de cor batendo atrás.
  // 19/12: o juiz viu o anel passando atrás das letras no quadro 0 em 3 vídeos. Ele agora nasce fora do texto
  // (1.035 px, maior que o bloco de letras) e só cresce para fora.
  const anel = interpolate(frame, [0, 18], [1.15, 1.9], clamp);
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
      <div style={{ position: "absolute", width: 900, height: 900, borderRadius: 999, border: `28px solid ${canal.paleta.acento}`,
        opacity: interpolate(frame, [0, 18], [0.45, 0], clamp), transform: `scale(${anel})` }} />
      <div style={{ transform: `scale(${1.18 - s * 0.18}) translate(${tremor}px, ${tremor / 2}px)` }}>
        <TextoGrande texto={c.texto} destaque={c.destaque} canal={canal} tamanho={170} imediato />
      </div>
    </AbsoluteFill>
  );
};

const formatar = (v: number, casas = 0, ano = false) =>
  ano ? String(Math.round(v)) : v.toLocaleString("en-US", { minimumFractionDigits: casas, maximumFractionDigits: casas });

// 19/12: o juiz viu "1,893" para o ano 1893 (lê-se "um vírgula oito"). Ano: sem separador e contando só o fim.
const ehAno = (n: { valor: number; unidade?: string; casas?: number }) =>
  !n.casas && Number.isInteger(n.valor) && n.valor >= 1000 && n.valor <= 2100 &&
  (!n.unidade || /^(ano|anos|year|years|ad|a\.?c\.?|d\.?c\.?)$/i.test(n.unidade.trim()));

// Objeto da cena: emoji grande que entra, balança e respira. No gancho já aparece no quadro 0.
// 22/12: emoji animado (Noto, CC BY 4.0) quando existe; o juiz cobrava objeto parado e genérico no quadro 0
const EmojiAnimado: React.FC<{ arquivo: string; tamanho: number }> = ({ arquivo, tamanho }) => {
  const [dados, setDados] = React.useState<LottieAnimationData | null>(null);
  const [handle] = React.useState(() => delayRender("lottie " + arquivo));
  React.useEffect(() => {
    fetch(staticFile(arquivo))
      .then((r) => r.json())
      .then((j) => { setDados(j); continueRender(handle); })
      .catch(() => continueRender(handle));
  }, [arquivo, handle]);
  if (!dados) return null;
  return <Lottie animationData={dados} loop style={{ width: tamanho * 1.15, height: tamanho * 1.15 }} />;
};

const Icone: React.FC<{ icone?: string; lottie?: string; imediato?: boolean; tamanho?: number }> = ({ icone, lottie, imediato = false, tamanho = 230 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!icone) return null;
  const s = imediato ? 1 : spring({ frame, fps, config: { damping: 8, stiffness: 160 } });
  const bob = Math.sin(frame / 7) * 14;
  const gira = Math.sin(frame / 11) * 8;
  return (
    <div style={{ position: "absolute", top: 150, left: 0, right: 0, display: "flex", justifyContent: "center", pointerEvents: "none" }}>
      <div style={{ fontSize: tamanho, lineHeight: 1, transform: `translateY(${bob + (1 - s) * -260}px) rotate(${gira}deg) scale(${0.4 + 0.6 * s})`,
        filter: "drop-shadow(0 16px 0 rgba(0,0,0,0.35))",
        fontFamily: "'Noto Color Emoji', 'Apple Color Emoji', 'Segoe UI Emoji', sans-serif" }}>
        {lottie ? <EmojiAnimado arquivo={lottie} tamanho={tamanho} /> : icone}
      </div>
    </div>
  );
};

const CenaNumero: React.FC<{ c: Cena; canal: Canal }> = ({ c, canal }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const n = c.numero || { valor: 0 };
  const prog = interpolate(frame, [0, Math.min(durationInFrames * 0.6, 50)], [0, 1], {
    ...clamp,
    easing: Easing.out(Easing.cubic),
  });
  const ano = ehAno(n);
  const valor = ano ? n.valor - 60 * (1 - prog) : n.valor * prog;
  const s = pulso(frame, fps);
  const R = 300;
  const circ = 2 * Math.PI * R;
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 40 }}>
      <div style={{ position: "relative", width: 720, height: 720, transform: `scale(${s})` }}>
        <svg width={720} height={720} style={{ position: "absolute", transform: `rotate(${-90 + frame}deg)` }}>
          <circle cx={360} cy={360} r={R} stroke="rgba(0,0,0,0.25)" strokeWidth={46} fill="none" />
          <circle
            cx={360}
            cy={360}
            r={R}
            stroke={canal.paleta.acento}
            strokeWidth={46}
            fill="none"
            strokeLinecap="round"
            strokeDasharray={circ}
            strokeDashoffset={circ * (1 - prog * 0.92)}
          />
        </svg>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column" }}>
          <div
            style={{
              fontFamily: FONTE,
              fontWeight: 900,
              fontSize: String(formatar(n.valor, n.casas, ano)).length > 6 ? 120 : 170,
              color: canal.paleta.texto,
              WebkitTextStroke: "7px #111",
              paintOrder: "stroke fill",
            }}
          >
            {(n.prefixo || "") + formatar(valor, n.casas, ano)}
          </div>
          {n.unidade ? (
            <div style={{ fontFamily: FONTE, fontWeight: 800, fontSize: 64, color: canal.paleta.acento, WebkitTextStroke: "4px #111", paintOrder: "stroke fill", textTransform: "uppercase" }}>
              {n.unidade}
            </div>
          ) : null}
        </AbsoluteFill>
      </div>
      <TextoGrande texto={c.texto} destaque={c.destaque} canal={canal} tamanho={96} atraso={10} />
    </AbsoluteFill>
  );
};

const CenaComparacao: React.FC<{ c: Cena; canal: Canal }> = ({ c, canal }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const a = c.a || { rotulo: "A", valor: 1 };
  const b = c.b || { rotulo: "B", valor: 1 };
  const max = Math.max(Math.abs(a.valor), Math.abs(b.valor), 1e-9);
  const barra = (item: { rotulo: string; valor: number }, i: number, cor: string) => {
    const s = spring({ frame: frame - 6 - i * 10, fps, config: { damping: 14, stiffness: 90 } });
    const h = 640 * (Math.abs(item.valor) / max) * s + 40;
    return (
      <div key={i} style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "flex-end", width: 340 }}>
        <div style={{ fontFamily: FONTE, fontWeight: 900, fontSize: 72, color: canal.paleta.texto, WebkitTextStroke: "5px #111", paintOrder: "stroke fill", opacity: s }}>
          {formatar(item.valor * s, Number.isInteger(item.valor) ? 0 : 1)}
        </div>
        <div style={{ width: 260, height: h, background: cor, border: "8px solid #111", borderRadius: 28, boxShadow: "0 14px 0 rgba(0,0,0,0.3)" }} />
        <div style={{ fontFamily: FONTE, fontWeight: 800, fontSize: 52, color: canal.paleta.texto, marginTop: 18, textAlign: "center", WebkitTextStroke: "4px #111", paintOrder: "stroke fill", textTransform: "uppercase" }}>
          {item.rotulo}
        </div>
      </div>
    );
  };
  return (
    <AbsoluteFill style={{ alignItems: "center", paddingTop: 170, gap: 50 }}>
      <TextoGrande texto={c.texto} destaque={c.destaque} canal={canal} tamanho={100} />
      <div style={{ display: "flex", gap: 60, alignItems: "flex-end", height: 900 }}>
        {barra(a, 0, canal.paleta.acento2)}
        {barra(b, 1, canal.paleta.acento)}
      </div>
    </AbsoluteFill>
  );
};

const CenaLista: React.FC<{ c: Cena; canal: Canal }> = ({ c, canal }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const itens = (c.itens || []).slice(0, 5);
  const passo = Math.max(8, Math.floor((durationInFrames * 0.7) / Math.max(itens.length, 1)));
  return (
    <AbsoluteFill style={{ alignItems: "center", paddingTop: 200, gap: 36 }}>
      <TextoGrande texto={c.texto} destaque={c.destaque} canal={canal} tamanho={100} />
      {itens.map((it, i) => {
        const s = pulso(frame, fps, 8 + i * passo);
        return (
          <div
            key={i}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 30,
              width: 900,
              padding: "26px 36px",
              background: i % 2 ? canal.paleta.acento2 : canal.paleta.acento,
              border: "8px solid #111",
              borderRadius: 36,
              boxShadow: "0 12px 0 rgba(0,0,0,0.3)",
              transform: `translateX(${(1 - s) * (i % 2 ? 1200 : -1200)}px) rotate(${(1 - s) * 8}deg)`,
            }}
          >
            <div style={{ fontFamily: FONTE, fontWeight: 900, fontSize: 70, color: "#111", width: 80 }}>{i + 1}</div>
            <div style={{ fontFamily: FONTE, fontWeight: 800, fontSize: 58, color: "#111", lineHeight: 1.1 }}>{it}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const CenaPassos: React.FC<{ c: Cena; canal: Canal }> = ({ c, canal }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const itens = (c.itens || []).slice(0, 4);
  const n = Math.max(itens.length, 1);
  const total = 1100;
  const prog = interpolate(frame, [5, durationInFrames * 0.8], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ alignItems: "center", paddingTop: 180 }}>
      <TextoGrande texto={c.texto} destaque={c.destaque} canal={canal} tamanho={100} />
      <div style={{ position: "relative", width: 900, height: total, marginTop: 40 }}>
        <svg width={900} height={total} style={{ position: "absolute" }}>
          <path
            d={`M450 60 L450 ${total - 60}`}
            stroke="#111"
            strokeWidth={22}
            strokeLinecap="round"
            strokeDasharray={total}
            strokeDashoffset={total * (1 - prog)}
          />
        </svg>
        {itens.map((it, i) => {
          const y = 40 + (i * (total - 160)) / Math.max(n - 1, 1);
          const s = pulso(frame, fps, 5 + (i / n) * durationInFrames * 0.8);
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                top: y,
                left: 90,
                width: 720,
                padding: "22px 30px",
                textAlign: "center",
                background: canal.paleta.texto,
                border: "8px solid #111",
                borderRadius: 30,
                transform: `scale(${s})`,
                fontFamily: FONTE,
                fontWeight: 800,
                fontSize: 54,
                color: "#111",
              }}
            >
              {it}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const CenaRevelacao: React.FC<{ c: Cena; canal: Canal }> = ({ c, canal }) => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const virada = 14;
  const s = pulso(frame, fps, virada, 140);
  const raios = Array.from({ length: 16 }, (_, i) => (
    <polygon key={i} points="540,960 520,-400 560,-400" fill={canal.paleta.texto} opacity={0.12} transform={`rotate(${i * 22.5 + frame * 0.8} 540 960)`} />
  ));
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
      <svg width={width} height={1920} style={{ position: "absolute", top: "50%", marginTop: -960, opacity: s }}>
        {raios}
      </svg>
      {frame < virada ? (
        <div style={{ fontFamily: FONTE, fontWeight: 900, fontSize: 420, color: canal.paleta.acento, WebkitTextStroke: "12px #111", paintOrder: "stroke fill", transform: `rotate(${Math.sin(frame) * 10}deg) scale(${1 + frame / 30})` }}>
          ?
        </div>
      ) : (
        <div style={{ transform: `scale(${0.5 + s * 0.5})` }}>
          <TextoGrande texto={c.texto} destaque={c.destaque} canal={canal} tamanho={150} />
        </div>
      )}
    </AbsoluteFill>
  );
};

const CenaMascote: React.FC<{ c: Cena; canal: Canal }> = ({ c, canal }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = pulso(frame, fps);
  const pulo = Math.abs(Math.sin(frame / 6)) * 40 * Math.max(0, 1 - frame / 40);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 30 }}>
      <div style={{ background: canal.paleta.texto, border: "8px solid #111", borderRadius: 50, padding: "36px 46px", maxWidth: 900, transform: `scale(${s})`, boxShadow: "0 14px 0 rgba(0,0,0,0.3)" }}>
        <div style={{ fontFamily: FONTE, fontWeight: 800, fontSize: 66, color: "#111", textAlign: "center", lineHeight: 1.15 }}>{c.texto}</div>
      </div>
      {canal.mascote ? <Mascote canal={canal} falando tamanho={560} pulo={pulo} /> : null}
    </AbsoluteFill>
  );
};

const CenaFinal: React.FC<{ c: Cena; canal: Canal }> = ({ c, canal }) => {
  // 19/12: sem cartão de "siga" e sem @: o fim emenda no gancho (loop). Quem quer seguir acha o botão.
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 40 }}>
      <TextoGrande texto={c.texto} destaque={c.destaque} canal={canal} tamanho={130} />
    </AbsoluteFill>
  );
};

const RENDER: Record<Cena["tipo"], React.FC<{ c: Cena; canal: Canal }>> = {
  gancho: CenaGancho,
  numero: CenaNumero,
  comparacao: CenaComparacao,
  lista: CenaLista,
  passos: CenaPassos,
  revelacao: CenaRevelacao,
  mascote: CenaMascote,
  final: CenaFinal,
  mapa: CenaMapa,
  corrida: CenaCorrida,
  grafico: CenaGrafico,
  personagem: CenaPersonagem,
};

// ---------- câmera: zoom lento + "punch-in" a cada corte + reenquadre a cada 2,5 s ----------
// A auditoria pediu a tela mudando a cada 2 a 3 s; as cenas duram 3 a 6 s, então dentro de cada
// cena a câmera troca de enquadramento (mais perto / mais longe / de lado) a cada BATIDA quadros.
const BATIDA = 75; // 2,5 s a 30 fps
const ENQUADRES = [
  { s: 1, x: 0, y: 0 },
  { s: 1.09, x: -28, y: -24 },
  { s: 1.03, x: 26, y: 12 },
  { s: 1.12, x: 0, y: -36 },
];
// zoom, entrada e deriva vêm de canal.visual (fabrica/ajuste.py ajusta pelas métricas); sem valor, o padrão
const Camera: React.FC<{ children: React.ReactNode; idx: number; batida?: number; zoomTotal?: number; forca?: number; derivaPx?: number }> = ({
  children, idx, batida = BATIDA, zoomTotal = 1.07, forca = 0.16, derivaPx = 8,
}) => {
  const BATIDA_C = Math.max(30, Math.round(batida));
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const zoom = interpolate(frame, [0, durationInFrames], [1, zoomTotal], clamp);
  const entrada = interpolate(frame, [0, 7], [idx % 2 ? 1 + forca : 1 - forca, 1], { ...clamp, easing: Easing.out(Easing.back(2)) });
  const deriva = Math.sin(frame / 35 + idx) * derivaPx;
  const b = Math.floor(frame / BATIDA_C);
  const de = ENQUADRES[(b + idx + ENQUADRES.length - 1) % ENQUADRES.length];
  const para = ENQUADRES[(b + idx) % ENQUADRES.length];
  const k = b === 0 ? 1 : interpolate(frame - b * BATIDA_C, [0, 9], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const base = b === 0 ? ENQUADRES[idx % ENQUADRES.length] : para;
  const s = b === 0 ? base.s : de.s + (para.s - de.s) * k;
  const x = b === 0 ? base.x : de.x + (para.x - de.x) * k;
  const y = b === 0 ? base.y : de.y + (para.y - de.y) * k;
  return (
    <AbsoluteFill style={{ transform: `scale(${zoom * entrada * s}) translate(${deriva + x}px, ${y}px)` }}>{children}</AbsoluteFill>
  );
};

// ---------- legendas palavra a palavra ----------
const Legendas: React.FC<{ palavras: Palavra[]; canal: Canal }> = ({ palavras, canal }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const idx = palavras.findIndex((p) => t >= p.t && t < p.t + p.d + 0.15);
  if (idx < 0) return null;
  const ini = Math.floor(idx / 3) * 3;
  const grupo = palavras.slice(ini, ini + 3);
  const caixa = canal.visual?.legenda === "caixa";
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: caixa ? 330 : 270 }}>
      <div style={{ display: "flex", gap: caixa ? "8px 22px" : "8px 40px", flexWrap: "wrap", justifyContent: "center", maxWidth: 980,
        ...(caixa ? { background: "rgba(0,0,0,0.72)", borderRadius: 28, padding: "18px 34px" } : {}) }}>
        {grupo.map((p, i) => {
          const ativo = ini + i === idx;
          const s = spring({ frame: frame - Math.round(p.t * fps), fps, config: { damping: 10, stiffness: 260 } });
          return (
            <span
              key={ini + i}
              style={{
                fontFamily: FONTE,
                fontWeight: 900,
                fontSize: Math.round((canal.visual?.legenda_px ?? 82) * (caixa ? 70 / 82 : 1)),
                textTransform: canal.visual?.caixa_alta === false ? "none" : "uppercase",
                color: ativo ? canal.paleta.acento : "#fff",
                WebkitTextStroke: caixa ? "0px #000" : "8px #000",
                paintOrder: "stroke fill",
                transform: `translateY(${ativo ? -10 * s : 0}px)`,
                display: "inline-block",
              }}
            >
              {p.w}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const Progresso: React.FC<{ canal: Canal }> = ({ canal }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return (
    <div style={{ position: "absolute", top: 0, left: 0, height: 16, width: `${(frame / durationInFrames) * 100}%`, background: canal.paleta.acento, boxShadow: "0 0 20px " + canal.paleta.acento }} />
  );
};

// Tudo o que se vê (sem o áudio). O Short usa isso normal e, nos últimos LOOP_QUADROS quadros (silêncio
// que a voz já deixa no fim), congela no quadro 0: o último quadro fica igual ao primeiro e o loop não "pula".
const Corpo: React.FC<Props> = ({ canal, cenas, palavras }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const falando = palavras.some((p) => t >= p.t && t < p.t + p.d);
  const cenaAtual = Math.max(0, cenas.findIndex((c) => t >= c.inicio && t < c.inicio + c.duracao));
  const tipoAtual = cenas[cenaAtual]?.tipo;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Fundo canal={canal} cena={cenaAtual} />
      {cenas.map((c, i) => {
        const C = RENDER[c.tipo] || CenaGancho;
        // a 1ª cena começa no quadro 0, mesmo com o respiro de 0,25 s antes da voz: o feed mostra o quadro 0
        const de = i === 0 ? 0 : Math.round(c.inicio * fps);
        const ate = Math.round((c.inicio + c.duracao) * fps);
        return (
          <Sequence key={i} from={de} durationInFrames={Math.max(1, ate - de)}>
            <Camera idx={i} batida={(canal.visual?.batida_s ?? 2.5) * fps} zoomTotal={canal.visual?.zoom_total}
              forca={canal.visual?.entrada} derivaPx={canal.visual?.deriva_px}>
              {/* o conteúdo fica entre o objeto (topo) e a legenda (base), sem um cobrir o outro */}
              {/* 22/12: icone_px (canais novos) deixa o objeto maior; a área do conteúdo desce junto */}
              <div style={{ position: "absolute", left: 0, right: 0, top: c.icone ? 160 + (canal.visual?.icone_px ?? 220) : 120, bottom: 500 }}>
                <C c={c} canal={canal} />
              </div>
              <Icone icone={c.icone} lottie={c.lottie} imediato={i === 0} tamanho={(canal.visual?.icone_px ?? 220) + (i === 0 ? 40 : 0)} />
            </Camera>
          </Sequence>
        );
      })}
      {canal.mascote && tipoAtual !== "mascote" ? (
        <div style={{ position: "absolute", left: 440, bottom: 30 }}>
          <Mascote canal={canal} falando={falando} tamanho={200} pulo={Math.abs(Math.sin(frame / 9)) * 10} />
        </div>
      ) : null}
      <Legendas palavras={palavras} canal={canal} />
      {canal.visual?.barra_progresso ? <Progresso canal={canal} /> : null}
    </AbsoluteFill>
  );
};

export const LOOP_QUADROS = 6; // 0,2 s; a voz deixa 0,3 s de silêncio no fim (fabrica/voz.py CAUDA)

export const Short: React.FC<Props> = (props) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const { audio, musica } = props;
  const loop = durationInFrames > LOOP_QUADROS * 4 && frame >= durationInFrames - LOOP_QUADROS;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {loop ? (
        <Freeze frame={0}>
          <Corpo {...props} />
        </Freeze>
      ) : (
        <Corpo {...props} />
      )}
      {audio ? <Audio src={staticFile(audio)} /> : null}
      {musica?.arquivo ? <Audio src={staticFile(musica.arquivo)} volume={musica.volume ?? 0.12} loop /> : null}
    </AbsoluteFill>
  );
};
