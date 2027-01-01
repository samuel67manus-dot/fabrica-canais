// obra/tudo.json é escrito pela fábrica (fabrica/colagem.py): {id: {planos, voz, short}} e as capas {id: {bg, el}}
import obra from "../obra/tudo.json";
export const TUDO: any = (obra as any).videos ?? {}; export const CAPAS: any = (obra as any).capas ?? {};
