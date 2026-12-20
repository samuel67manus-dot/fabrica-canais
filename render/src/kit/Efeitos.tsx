// Efeitos do kit toon v1 (engine/remotion-teste/src/kit/Toon.tsx): partículas, grão e vinheta.
import React from "react";
import { rnd } from "./Toon2";

export const Particulas = ({ s, t0, t1, x, y, n = 40, cor = "#FFC85A", vel = 160, abre = 120, vida = 1.4, tam = 7, sem = 1 }: {
  s: number; t0: number; t1: number; x: number; y: number; n?: number; cor?: string; vel?: number; abre?: number; vida?: number; tam?: number; sem?: number;
}) => <g style={{ mixBlendMode: "screen" }}>{[...Array(n)].map((_, i) => {
  const nasce = t0 + (t1 - t0) * rnd(i + sem * 100), idade = s - nasce, v = vida * (0.6 + 0.8 * rnd(i + 7 + sem));
  if (idade < 0 || idade > v) return null;
  const u = idade / v, dx = (rnd(i + 3 + sem) - 0.5) * abre * 2 + Math.sin(idade * 3 + i) * 20;
  return <circle key={i} cx={x + dx * (0.3 + u)} cy={y - vel * idade * (0.6 + rnd(i + 11)) } r={tam * (0.5 + rnd(i + 5)) * (1 - u * 0.6)} fill={cor} opacity={(1 - u) * Math.min(1, idade * 8)} />;
})}</g>;

// grão de filme que "ferve" a cada 2 quadros + vinheta (dão textura de pintura ao vetor liso)
export const Grao = ({ f }: { f: number }) => (
  <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: 0.16, pointerEvents: "none" }}>
    <filter id="grao"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={Math.floor(f / 2)} /><feColorMatrix type="saturate" values="0" /></filter>
    <rect width={1080} height={1920} filter="url(#grao)" />
  </svg>
);
export const Vinheta = () => <div style={{ position: "absolute", inset: 0, pointerEvents: "none", background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(8,4,24,0.7) 100%)" }} />;
