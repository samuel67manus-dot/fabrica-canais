import React from "react";
import { Composition } from "remotion";
import { Short } from "./Short";
import { Props } from "./tipos";
import exemplo from "./exemplo.json";
import { Lenda, LendaProps } from "./Lenda";
import { LendaV6, V6Props } from "./LendaV6";
import { Orbita, OrbitaProps } from "./orbita/Orbita";
import exemploLenda from "./exemplo-lenda.json";

export const FPS = 30;
export const Root: React.FC = () => (
  <>
  <Composition
    id="Short"
    component={Short as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={Math.ceil((exemplo as Props).duracao * FPS)}
    defaultProps={exemplo as unknown as Record<string, unknown>}
    calculateMetadata={({ props }) => ({
      durationInFrames: Math.max(30, Math.ceil(((props as unknown as Props).duracao || 1) * FPS)),
    })}
  />
  <Composition
    id="Lenda"
    component={Lenda as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={Math.ceil((exemploLenda as unknown as LendaProps).duracao * FPS)}
    defaultProps={exemploLenda as unknown as Record<string, unknown>}
    calculateMetadata={({ props }) => ({
      durationInFrames: Math.max(30, Math.ceil(((props as unknown as LendaProps).duracao || 1) * FPS)),
    })}
  />
  <Composition
    id="LendaV6"
    component={LendaV6 as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={30}
    defaultProps={exemploLenda as unknown as Record<string, unknown>}
    calculateMetadata={({ props }) => { const p = props as unknown as V6Props; return { durationInFrames: Math.max(1, Math.round(((p.ate ?? p.duracao) - (p.de ?? 0)) * FPS)) }; }}
  />
  <Composition
    id="Orbita"
    component={Orbita as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={30}
    defaultProps={exemploLenda as unknown as Record<string, unknown>}
    calculateMetadata={({ props }) => ({ durationInFrames: Math.max(30, Math.ceil(((props as unknown as OrbitaProps).duracao || 1) * FPS)) })}
  />
  </>
);
