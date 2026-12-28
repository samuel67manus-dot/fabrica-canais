import React from "react";
import { Composition } from "remotion";
import { Maquete3D } from "./Maquete3D";
export const Root3D: React.FC = () => <Composition id="Maquete3D" component={Maquete3D} durationInFrames={90} fps={30} width={1080} height={1920} />;
