// Composição de um quadro só: pinta um cenário dos canais de fatos em 1296 x 2268 para public/fundos/orbita/<id>.jpg
// (render/pintar_cenarios.mjs). O motor Órbita usa o JPG como qualquer fundo pintado.
import React from "react";
import { AbsoluteFill, staticFile } from "remotion";
import { loadFont } from "@remotion/fonts";
import { W, H } from "./pintura";
import { CENARIOS_25D } from "./todos";

for (const peso of [800, 900] as const) loadFont({ family: "Poppins", url: staticFile(`fontes/poppins-${peso}.woff2`), weight: String(peso) });

export const PintaCenario: React.FC<{ id: string }> = ({ id }) => {
  const C = CENARIOS_25D[id];
  return <AbsoluteFill style={{ background: "#000" }}><svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>{C ? <C /> : <text x={40} y={200} fill="#fff" fontSize={80}>sem {id}</text>}</svg></AbsoluteFill>;
};
