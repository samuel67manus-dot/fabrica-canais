// TESTE (não entra em vídeo): folha com objetos 2.5D lado a lado para conferir o desenho a olho.
// npx remotion still src/folha-objetos-teste.tsx FolhaObjetosTeste saida.jpg --props='{"nomes":["carro","gota"]}'
import React from "react";
import { AbsoluteFill, Composition, registerRoot } from "remotion";
import { OBJETOS_25D } from "./orbita/objetos25d";

const COL = 6, CEL = 400;
const Folha: React.FC<{ nomes?: string[]; s?: number }> = ({ nomes, s = 0.4 }) => {
  const ns = nomes?.length ? nomes : Object.keys(OBJETOS_25D);
  return <AbsoluteFill style={{ background: "#BFD8EA" }}><svg width={COL * CEL} height={Math.ceil(ns.length / COL) * CEL}>
    {ns.map((n, i) => <g key={n} transform={`translate(${(i % COL) * CEL + CEL / 2} ${Math.floor(i / COL) * CEL + CEL / 2 - 14})`}>
      <g transform="scale(0.6)">{OBJETOS_25D[n]?.({ s, t: s })}</g><text y={186} textAnchor="middle" fontSize={24} fontFamily="sans-serif" fill="#234">{n}</text></g>)}
  </svg></AbsoluteFill>;
};
registerRoot(() => <Composition id="FolhaObjetosTeste" component={Folha as unknown as React.FC<Record<string, unknown>>} width={COL * CEL} height={4 * CEL} fps={30} durationInFrames={1} defaultProps={{}}
  calculateMetadata={({ props }) => ({ height: Math.ceil((((props as { nomes?: string[] }).nomes?.length) || Object.keys(OBJETOS_25D).length) / COL) * CEL })} />);
