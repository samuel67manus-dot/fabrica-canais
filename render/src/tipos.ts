export type Palavra = { t: number; d: number; w: string };
export type Cena = {
  tipo: "gancho" | "numero" | "comparacao" | "lista" | "passos" | "revelacao" | "mascote" | "final";
  texto: string;
  destaque?: string;
  numero?: { valor: number; unidade?: string; prefixo?: string; casas?: number };
  a?: { rotulo: string; valor: number };
  b?: { rotulo: string; valor: number };
  itens?: string[];
  inicio: number;
  duracao: number;
};
export type Canal = {
  nome: string;
  handle: string;
  cta: string;
  paleta: { fundo1: string; fundo2: string; acento: string; acento2: string; texto: string };
  mascote: boolean;
};
export type Props = {
  canal: Canal;
  cenas: Cena[];
  palavras: Palavra[];
  audio: string; // arquivo em public/
  duracao: number; // segundos
  musica?: { arquivo: string; volume?: number } | null;
};
