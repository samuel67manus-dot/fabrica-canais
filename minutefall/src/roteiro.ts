// Prova 1 (10 s): "The Package That Ticks Backwards". Tudo aqui é dado; o motor (mundo.ts) só interpreta.
import type { V3 } from "./kit";

export const TOTAL = 300;
export const TITULO = { texto: "THE PACKAGE THAT TICKS BACKWARDS", ate: 36 };

/** postes do cais (x); o z é fixo no motor */
export const POSTES = [-12, -6, 0, 6];
/** quadros em que um poste pisca e apaga: [poste, início, apaga] */
export const APAGA: [number, number, number][] = [[2, 100, 118]];

export type Acao = "andar" | "congelar" | "parado" | "sumida" | "deslizar" | "oferecer" | "virar";
export type Chave = { f: number; x: number; z: number; ry: number; acao: Acao };

export const NIA: Chave[] = [
  { f: 0, x: -4.6, z: 0.4, ry: 1.2, acao: "andar" },
  { f: 100, x: -1.0, z: 0.4, ry: 1.2, acao: "congelar" },
  { f: 150, x: -1.0, z: 0.4, ry: 1.45, acao: "congelar" },
  { f: 238, x: -1.0, z: 0.4, ry: 1.45, acao: "sumida" },
  { f: 250, x: -12.4, z: 0.5, ry: 0.9, acao: "parado" },
  { f: 300, x: -12.4, z: 0.5, ry: 0.9, acao: "parado" },
];
/** salto de luz: entra no poste `de` e sai no poste `para` */
export const SALTO = { f: 238, de: 1, para: 0 };

export const LANDLORD: Chave[] = [
  { f: 0, x: 10.5, z: 0.2, ry: -1.4, acao: "sumida" },
  { f: 138, x: 10.5, z: 0.2, ry: -1.4, acao: "deslizar" },
  { f: 185, x: 6.3, z: 0.2, ry: -1.3, acao: "deslizar" },
  { f: 196, x: 6.3, z: 0.2, ry: -1.0, acao: "oferecer" },
  { f: 240, x: 6.3, z: 0.2, ry: -1.0, acao: "virar" },
  { f: 300, x: 5.2, z: 0.2, ry: -1.9, acao: "deslizar" },
];

export type Plano = { a: number; b: number; segue?: "nia" | "landlord"; local?: boolean; pos: [V3, V3]; mira: [V3, V3]; fov?: number };
/** cada plano de 1 a 2,2 s, câmera sempre em movimento; com `segue`, pos e mira somam à posição do personagem;
 *  com `local`, giram junto com ele (x = direita dele, z = frente dele) */
export const PLANOS: Plano[] = [
  { a: 0, b: 30, segue: "nia", local: true, pos: [[-0.55, 1.45, 1.75], [-0.4, 1.4, 1.5]], mira: [[0, 1.12, 0.2], [0, 1.1, 0.2]], fov: 36 },
  { a: 30, b: 98, segue: "nia", pos: [[-2.5, 2.6, 11], [0.5, 2.8, 10]], mira: [[0.8, 2.6, -4], [1.2, 2.8, -4]], fov: 40 },
  { a: 98, b: 140, segue: "nia", pos: [[1.1, 0.45, 2.1], [0.9, 0.4, 1.7]], mira: [[0, 1.35, 0], [0, 1.45, 0]], fov: 38 },
  { a: 140, b: 196, pos: [[-2.9, 1.45, 1.9], [-2.6, 1.35, 1.6]], mira: [[6, 1.7, 0], [6.2, 1.8, 0]], fov: 36 },
  { a: 196, b: 236, segue: "landlord", local: true, pos: [[0.9, 1.5, 2.9], [0.7, 1.55, 2.5]], mira: [[0, 1.95, 0.3], [0, 2.0, 0.3]], fov: 38 },
  { a: 236, b: 251, pos: [[-2.0, 2.0, 8.5], [-4.5, 2.2, 8.5]], mira: [[-2.6, 1.7, 0], [-5.5, 2.4, -1]], fov: 42 },
  { a: 251, b: 276, pos: [[-10.2, 1.5, 4.6], [-10.9, 1.35, 4.0]], mira: [[-12.0, 1.2, 0.3], [-12.3, 1.1, 0.4]], fov: 40 },
  { a: 276, b: 300, segue: "nia", local: true, pos: [[-0.5, 1.42, 1.65], [-0.55, 1.45, 1.75]], mira: [[0, 1.1, 0.2], [0, 1.12, 0.2]], fov: 36 },
];
