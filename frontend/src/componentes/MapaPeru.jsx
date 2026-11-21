import { useEffect, useMemo, useRef, useState } from "react";
import { geoIdentity, geoPath } from "d3-geo";
import { nombre, num } from "../formato.js";

// Clases de incidencia (casos confirmados por 100 000 hab.) -> rampa secuencial azul de 7 pasos.
export const CLASES = [
  [0, 0, "var(--seq-0)", "Sin casos"],
  [0, 10, "var(--seq-1)", "< 10"],
  [10, 50, "var(--seq-2)", "10–50"],
  [50, 150, "var(--seq-3)", "50–150"],
  [150, 400, "var(--seq-4)", "150–400"],
  [400, 800, "var(--seq-5)", "400–800"],
  [800, 1500, "var(--seq-6)", "800–1500"],
  [1500, Infinity, "var(--seq-7)", "≥ 1500"],
];
export function colorIncidencia(v) {
  if (v == null) return "var(--seq-0)";
  if (v <= 0) return CLASES[0][2];
  return CLASES.find(([a, b], i) => i > 0 && v > a && v <= b)?.[2] || CLASES[7][2];
}

let cacheGeo = null;

export default function MapaPeru({ valores, seleccionado, onSeleccionar }) {
  const [geo, setGeo] = useState(cacheGeo);
  const [hover, setHover] = useState(null);
  const caja = useRef(null);

  useEffect(() => {
    if (cacheGeo) return;
    fetch("/peru_departamentos.geojson").then((r) => r.json()).then((g) => { cacheGeo = g; setGeo(g); });
  }, []);

  const W = 420, H = 560;
  const ruta = useMemo(() => {
    if (!geo) return null;
    const proy = geoIdentity().reflectY(true).fitSize([W, H], geo);
    return geoPath(proy);
  }, [geo]);

  if (!geo) return <div className="cargando">Cargando mapa…</div>;
  const mover = (e, f) => {
    const r = caja.current.getBoundingClientRect();
    setHover({ x: e.clientX - r.left, y: e.clientY - r.top, dep: f.properties.NOMBDEP });
  };
  const h = hover && valores[hover.dep];

  return (
    <div className="mapa" ref={caja} style={{ position: "relative" }} onMouseLeave={() => setHover(null)}>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Mapa de incidencia por departamento">
        {geo.features.map((f) => {
          const dep = f.properties.NOMBDEP;
          return (
            <path key={dep} d={ruta(f)} fill={colorIncidencia(valores[dep]?.incidencia_por_100mil)}
              className={seleccionado === dep ? "sel" : ""} onMouseMove={(e) => mover(e, f)}
              onClick={() => onSeleccionar(dep)}>
              <title>{nombre(dep)}</title>
            </path>
          );
        })}
      </svg>
      {hover && (
        <div className="tooltip" style={{ position: "absolute", left: Math.min(hover.x + 14, 230), top: hover.y + 10, pointerEvents: "none" }}>
          <div className="tooltip-tit">{nombre(hover.dep)}</div>
          <div className="tooltip-fila"><span>Incidencia</span><b>{h ? num(h.incidencia_por_100mil, 1) : "–"}</b></div>
          <div className="tooltip-fila"><span>Confirmados</span><b>{h ? num(h.casos_confirmados) : "–"}</b></div>
          <div className="tooltip-fila"><span>Población</span><b>{h ? num(h.poblacion) : "–"}</b></div>
        </div>
      )}
      <div className="escala" aria-label="Escala de incidencia por 100 000 habitantes">
        {CLASES.map(([, , c, t]) => <div key={t}><i style={{ background: c }} />{t}</div>)}
      </div>
    </div>
  );
}
