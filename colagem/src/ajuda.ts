// atalhos da prancheta. x,y em % do quadro; s = altura em px (base 1080)
export const ic = (id: string, x: number, y: number, s: number, o: any = {}) => ({ y0: "ic", id, x, y, s, ...o });
export const tx = (txt: string, x: number, y: number, s: number, o: any = {}) => ({ y0: "tx", txt, x, y, s, ...o });
export const cb = (txt: string, x: number, y: number, s: number, o: any = {}) => ({ y0: "cb", txt, x, y, s, ...o });
export const nu = (de: number, ate: number, x: number, y: number, s: number, o: any = {}) => ({ y0: "nu", de, ate, x, y, s, ...o });
export const cp = (nome: string, x: number, y: number, s: number, o: any = {}) => ({ y0: "cp", nome, x, y, s, ...o });
export const risco = (x: number, y: number, w: number, h: number, o: any = {}) => ({ y0: "risco", x, y, w, h, som: "tique", ...o });
export const seta = (x1: number, y1: number, x2: number, y2: number, o: any = {}) => ({ y0: "seta", x: x1, y: y1, x2, y2, som: "tique", ...o });
