// Prova 3 (placas): cenário renderizado uma vez no Cycles e o boneco em quadros com fundo transparente (sombra junto),
// montados no Remotion. A câmera anda por zoom e deslize da imagem inteira, sem novo render 3D por vídeo.
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, Easing } from "remotion";

export const Placa3D: React.FC = () => {
  const f = useCurrentFrame();
  const k = interpolate(f, [0, 89], [1, 1.14], { easing: Easing.inOut(Easing.cubic), extrapolateRight: "clamp" });
  const dx = interpolate(f, [0, 89], [0, 40], { easing: Easing.inOut(Easing.cubic), extrapolateRight: "clamp" });
  const n = String(Math.min(90, f + 1)).padStart(4, "0");
  return <AbsoluteFill style={{ background: "#151318", overflow: "hidden" }}>
    <AbsoluteFill style={{ transform: `translateX(${dx}px) scale(${k})`, transformOrigin: "35% 45%" }}>
      <Img src={staticFile("teste_placa/fundo_0001.jpg")} style={{ width: 1080, height: 1920 }} />
      <Img src={staticFile(`teste_placa/b_${n}.png`)} style={{ position: "absolute", inset: 0, width: 1080, height: 1920 }} />
    </AbsoluteFill>
  </AbsoluteFill>;
};
