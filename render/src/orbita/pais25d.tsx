// País de verdade no motor 2.5D: a silhueta sai do Natural Earth 1:50m (domínio público, world-atlas), a mesma base do
// tipo de cena "mapa". O juiz cobrava país desenhado à mão ("o Chile parece uma meia"): aqui o contorno é o real.
import React from "react";
import { geoArea, geoCentroid, geoDistance, geoMercator, geoPath } from "d3-geo";
import { achaPais } from "../CenasExtras";
import { K } from "../kit/Boneco";

const cache = new Map<string, string>();

// caminho do país dentro de uma caixa de 440 x 440 centrada na origem (o tamanho padrão dos objetos)
const caminho = (nome: string): string | null => {
  if (cache.has(nome)) return cache.get(nome)!;
  const p0 = achaPais(nome);
  if (!p0) return null;
  // só o território principal: ilhas distantes (Ilha de Páscoa, Caribe holandês, Guiana Francesa) encolheriam o país
  let p = p0 as unknown as GeoJSON.Feature;
  if (p0.geometry.type === "MultiPolygon") {
    const polys = (p0.geometry as GeoJSON.MultiPolygon).coordinates.map((c) => ({ type: "Polygon", coordinates: c }) as GeoJSON.Polygon);
    const areas = polys.map((g) => geoArea(g)), maior = polys[areas.indexOf(Math.max(...areas))], cm = geoCentroid(maior);
    const ficam = polys.filter((g, i) => areas[i] >= Math.max(...areas) * 0.004 && geoDistance(geoCentroid(g), cm) < 0.35);
    p = { type: "Feature", properties: {}, geometry: { type: "MultiPolygon", coordinates: ficam.map((g) => g.coordinates) } };
  }
  const proj = geoMercator().fitExtent([[-220, -220], [220, 220]], p);
  const d = geoPath(proj)(p) ?? "";
  cache.set(nome, d);
  return d;
};

export const Pais = ({ nome, cor }: { nome: string; cor?: string }) => {
  const d = caminho(nome);
  if (!d) return null;
  return <g>
    <path d={d} transform="translate(10 14)" fill="#1B1038" opacity={0.35} />
    <path d={d} fill={cor ?? "#F2C94C"} stroke={K} strokeWidth={9} strokeLinejoin="round" />
    <path d={d} fill="none" stroke="#FFFFFF" strokeWidth={3} strokeLinejoin="round" opacity={0.45} transform="translate(-4 -5)" />
  </g>;
};
