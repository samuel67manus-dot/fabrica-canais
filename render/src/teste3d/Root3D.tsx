import React from "react";
import { Composition } from "remotion";
import { Maquete3D } from "./Maquete3D";
import { Placa3D } from "./Placa3D";
export const Root3D: React.FC = () => <><Composition id="Maquete3D" component={Maquete3D} durationInFrames={90} fps={30} width={1080} height={1920} /><Composition id="Placa3D" component={Placa3D} durationInFrames={90} fps={30} width={1080} height={1920} /></>;
