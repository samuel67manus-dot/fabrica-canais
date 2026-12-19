import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont } from "@remotion/fonts";
import { Cena, Canal, Palavra, Props } from "./tipos";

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
const TextoGrande: React.FC<{ texto: string; destaque?: string; canal: Canal; tamanho?: number; atraso?: number }> = ({
  texto,
  destaque,
  canal,
  tamanho = 110,
  atraso = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const palavras = texto.split(/\s+/).filter(Boolean);
  const alvo = (destaque || "").toLowerCase();
  return (
    <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "0 28px", padding: "0 70px" }}>
      {palavras.map((w, i) => {
        const s = pulso(frame, fps, atraso + i * 3);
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
              opacity: s,
              display: "inline-block",
              textTransform: "uppercase",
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
  const tremor = frame < 12 ? (ruido(frame, 2) - 0.5) * 30 : 0;
  const flash = interpolate(frame, [0, 6], [0.8, 0], clamp);
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
      <div style={{ transform: `scale(${3 - s * 2}) translate(${tremor}px, ${tremor / 2}px)` }}>
        <TextoGrande texto={c.texto} destaque={c.destaque} canal={canal} tamanho={190} />
      </div>
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
    </AbsoluteFill>
  );
};

const formatar = (v: number, casas = 0) =>
  v.toLocaleString("en-US", { minimumFractionDigits: casas, maximumFractionDigits: casas });

const CenaNumero: React.FC<{ c: Cena; canal: Canal }> = ({ c, canal }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const n = c.numero || { valor: 0 };
  const prog = interpolate(frame, [0, Math.min(durationInFrames * 0.6, 50)], [0, 1], {
    ...clamp,
    easing: Easing.out(Easing.cubic),
  });
  const valor = n.valor * prog;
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
              fontSize: String(formatar(n.valor, n.casas)).length > 6 ? 120 : 170,
              color: canal.paleta.texto,
              WebkitTextStroke: "7px #111",
              paintOrder: "stroke fill",
            }}
          >
            {(n.prefixo || "") + formatar(valor, n.casas)}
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
      <svg width={width} height={1920} style={{ position: "absolute", opacity: s }}>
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
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = pulso(frame, fps, 6);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 40 }}>
      <TextoGrande texto={c.texto} destaque={c.destaque} canal={canal} tamanho={120} />
      <div
        style={{
          transform: `scale(${s * (1 + Math.sin(frame / 5) * 0.04)})`,
          background: canal.paleta.acento,
          border: "8px solid #111",
          borderRadius: 999,
          padding: "26px 60px",
          fontFamily: FONTE,
          fontWeight: 900,
          fontSize: 52,
          lineHeight: 1.15,
          textAlign: "center",
          maxWidth: 940,
          color: "#111",
          boxShadow: "0 12px 0 rgba(0,0,0,0.3)",
        }}
      >
        {canal.cta}
      </div>
      <div style={{ fontFamily: FONTE, fontWeight: 700, fontSize: 48, color: canal.paleta.texto, opacity: s }}>{canal.handle}</div>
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
const Camera: React.FC<{ children: React.ReactNode; idx: number }> = ({ children, idx }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const zoom = interpolate(frame, [0, durationInFrames], [1, 1.07], clamp);
  const entrada = interpolate(frame, [0, 7], [idx % 2 ? 1.18 : 0.86, 1], { ...clamp, easing: Easing.out(Easing.back(2)) });
  const deriva = Math.sin(frame / 35 + idx) * 8;
  const b = Math.floor(frame / BATIDA);
  const de = ENQUADRES[(b + idx + ENQUADRES.length - 1) % ENQUADRES.length];
  const para = ENQUADRES[(b + idx) % ENQUADRES.length];
  const k = b === 0 ? 1 : interpolate(frame - b * BATIDA, [0, 9], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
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
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 270 }}>
      <div style={{ display: "flex", gap: "8px 40px", flexWrap: "wrap", justifyContent: "center", maxWidth: 980 }}>
        {grupo.map((p, i) => {
          const ativo = ini + i === idx;
          const s = spring({ frame: frame - Math.round(p.t * fps), fps, config: { damping: 10, stiffness: 260 } });
          return (
            <span
              key={ini + i}
              style={{
                fontFamily: FONTE,
                fontWeight: 900,
                fontSize: 82,
                textTransform: "uppercase",
                color: ativo ? canal.paleta.acento : "#fff",
                WebkitTextStroke: "8px #000",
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

export const Short: React.FC<Props> = ({ canal, cenas, palavras, audio, musica }) => {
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
        return (
          <Sequence key={i} from={Math.round(c.inicio * fps)} durationInFrames={Math.max(1, Math.round(c.duracao * fps))}>
            <Camera idx={i}>
              <C c={c} canal={canal} />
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
      <Progresso canal={canal} />
      {audio ? <Audio src={staticFile(audio)} /> : null}
      {musica?.arquivo ? <Audio src={staticFile(musica.arquivo)} volume={musica.volume ?? 0.12} loop /> : null}
    </AbsoluteFill>
  );
};
