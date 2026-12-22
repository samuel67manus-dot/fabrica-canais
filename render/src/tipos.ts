export type Palavra = { t: number; d: number; w: string };
export type Cena = {
  tipo: "gancho" | "numero" | "comparacao" | "lista" | "passos" | "revelacao" | "mascote" | "final"
    | "mapa" | "corrida" | "grafico" | "personagem"; // os 4 últimos: cenas próprias dos canais novos (CenasExtras.tsx)
  texto: string;
  destaque?: string;
  numero?: { valor: number; unidade?: string; prefixo?: string; casas?: number };
  a?: { rotulo: string; valor: number };
  b?: { rotulo: string; valor: number };
  itens?: string[];
  icone?: string;
  lottie?: string; // emoji animado do Noto (public/lottie/<codepoint>.json), no lugar do emoji parado
  paises?: string[]; // mapa: nomes em inglês (Natural Earth), o 1º em destaque
  pino?: { lat: number; lon: number; rotulo?: string };
  barras?: { rotulo: string; valor: number; unidade?: string }[]; // corrida
  serie?: { pontos: { rotulo: string; valor: number }[]; prefixo?: string; unidade?: string }; // grafico
  humor?: "feliz" | "vergonha" | "pensando" | "surpreso"; // personagem
  plateia?: number; // personagem: bonecos de costas em volta (0 a 6) // emoji do objeto/animal da cena (19/12: o juiz viu vídeo inteiro sem o objeto na tela)
  inicio: number;
  duracao: number;
};
export type Canal = {
  nome: string;
  handle: string;
  cta: string;
  paleta: { fundo1: string; fundo2: string; acento: string; acento2: string; texto: string };
  mascote: boolean;
  // identidade visual própria de cada canal (19/12: os 3 canais saíam do mesmo molde)
  visual?: {
    fundo?: "bolhas" | "listras" | "grade" | "regua" | "meridianos" | "cedulas" | "sinapses";
    caixa_alta?: boolean;
    legenda?: "contorno" | "caixa";
    barra_progresso?: boolean;
    batida_s?: number; // a câmera troca de enquadramento a cada batida_s segundos (ritmo do canal)
    zoom_total?: number; // zoom lento da cena (1 = parado); ajustado por fabrica/ajuste.py
    entrada?: number; // força do "soco" de câmera na entrada da cena
    deriva_px?: number; // balanço lateral da câmera
    legenda_px?: number;
    icone_px?: number; // tamanho do objeto da cena (22/12: o juiz achou o emoji pequeno nos canais novos) // tamanho da legenda palavra a palavra
  };
};
export type Props = {
  canal: Canal;
  cenas: Cena[];
  palavras: Palavra[];
  audio: string; // arquivo em public/
  duracao: number; // segundos
  musica?: { arquivo: string; volume?: number } | null;
};
