// Todos os cenários pintados em código dos canais de fatos (motor 2.5D). O nome começa pela sigla do canal.
import React from "react";
import { SCALE, H_SCALE } from "./cenariosScale";
import { MAP, H_MAP } from "./cenariosMap";
import { PRICE, H_PRICE } from "./cenariosPrice";
import { MIND, H_MIND } from "./cenariosMind";
import { TINY, H_TINY } from "./cenariosTiny";
import { CORTE, H_CORTE } from "./cenariosCorte";

export const CENARIOS_25D: Record<string, () => React.ReactElement> = { ...SCALE, ...MAP, ...PRICE, ...MIND, ...TINY, ...CORTE };
export const HORIZONTES_25D: Record<string, number> = { ...H_SCALE, ...H_MAP, ...H_PRICE, ...H_MIND, ...H_TINY, ...H_CORTE };
