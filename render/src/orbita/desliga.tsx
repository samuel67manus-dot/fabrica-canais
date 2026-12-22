// Sumiço de TV velha: o corpo achata numa linha branca, a linha fecha num ponto e apaga.
import React from "react";
export const Desliga = ({ x, y, alto, u, children }: { x: number; y: number; alto: number; u: number; children: React.ReactNode }) => {
  if (u <= 0) return <>{children}</>;
  const a = Math.min(1, u / 0.4), b = Math.max(0, Math.min(1, (u - 0.4) / 0.35)), c = Math.max(0, (u - 0.75) / 0.25), cy = y - alto / 2, sy = Math.max(0.012, 1 - a * a * a), sx = 1 + 0.55 * a * a;
  return (<g>{a < 1 && <g transform={`translate(${x} ${cy}) scale(${sx} ${sy}) translate(${-x} ${-cy})`} style={{ filter: `brightness(${1 + a * 3})` }}>{children}</g>}
    {a >= 0.6 && c < 1 && <g transform={`translate(${x} ${cy})`} opacity={1 - c}><ellipse rx={(1 - b) * 520 + 34} ry={34 + b * 26} fill="#8CFFE1" opacity={0.4} /><ellipse rx={(1 - b) * 480 + 14} ry={9 + b * 9} fill="#fff" /></g>}</g>);
};
