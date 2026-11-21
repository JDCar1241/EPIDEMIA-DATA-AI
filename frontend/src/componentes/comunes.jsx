import { num } from "../formato.js";

export const C1 = "var(--series-1)";
export const C2 = "var(--series-2)";
export const EJE = { tickLine: false, axisLine: { stroke: "var(--border)" } };

export function Tarjeta({ titulo, nota, clase = "c-12", children }) {
  return (
    <section className={`tarjeta ${clase}`}>
      {titulo && <h3>{titulo}</h3>}
      {nota && <p className="nota">{nota}</p>}
      {children}
    </section>
  );
}

// Iconos de trazo (24x24) usados en navegación y KPIs.
const TRAZOS = {
  panorama: <><path d="M3 3v18h18" /><path d="M7 15l4-4 3 3 5-6" /></>,
  mapa: <><path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2-6-2z" /><path d="M9 4v14M15 6v14" /></>,
  cerebro: <><path d="M12 3v18" /><path d="M8 7a3 3 0 1 1 4-2.8M16 7a3 3 0 1 0-4-2.8" /><path d="M5 11a3 3 0 0 0 3 5h4M19 11a3 3 0 0 1-3 5h-4" /></>,
  red: <><circle cx="12" cy="5" r="2.5" /><circle cx="5" cy="19" r="2.5" /><circle cx="19" cy="19" r="2.5" /><path d="M12 7.5v4M12 11.5L6.5 17M12 11.5l5.5 5.5" /></>,
  sol: <><circle cx="12" cy="12" r="4" /><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" /></>,
  luna: <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z" />,
  registros: <><path d="M4 5h16M4 10h16M4 15h10M4 20h7" /></>,
  confirmado: <><circle cx="12" cy="12" r="9" /><path d="M8 12.5l2.5 2.5L16 9.5" /></>,
  probable: <><circle cx="12" cy="12" r="9" /><path d="M12 8v4.5M12 16h.01" /></>,
  calendario: <><rect x="3.5" y="5" width="17" height="15" rx="2" /><path d="M3.5 10h17M8 3v4M16 3v4" /></>,
  objetivo: <><circle cx="12" cy="12" r="8.5" /><circle cx="12" cy="12" r="4.5" /><circle cx="12" cy="12" r="0.8" /></>,
  rayo: <path d="M13 2L4 14h7l-1 8 9-12h-7l1-8z" />,
  dato: <><path d="M4 19V9M10 19V5M16 19v-7M22 19H2" /></>,
};
export function Icono({ nombre, tam = 16 }) {
  return (
    <svg width={tam} height={tam} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"
      strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{TRAZOS[nombre] || TRAZOS.dato}</svg>
  );
}

export function Kpi({ etiqueta, valor, detalle, color, icono }) {
  return (
    <div className="kpi" style={color ? { "--kpi-color": color } : undefined}>
      <div className="kpi-cab">
        <div className="kpi-etq">{etiqueta}</div>
        <span className="kpi-icono"><Icono nombre={icono} tam={17} /></span>
      </div>
      <div className="kpi-val">{valor}</div>
      {detalle && <div className="kpi-det">{detalle}</div>}
    </div>
  );
}

export function Leyenda({ items }) {
  return (
    <div className="leyenda">
      {items.map(([txt, color]) => (
        <span key={txt}><i className="punto" style={{ background: color }} />{txt}</span>
      ))}
    </div>
  );
}

// Tooltip genérico para Recharts: filas = [{clave, etiqueta, formato}]
export function TooltipFilas({ active, payload, label, titulo, filas }) {
  if (!active || !payload?.length) return null;
  const d = payload[0].payload;
  return (
    <div className="tooltip">
      <div className="tooltip-tit">{titulo ? titulo(d, label) : label}</div>
      {filas.map((f) => (
        <div className="tooltip-fila" key={f.clave}>
          <span>{f.color && <i className="punto" style={{ background: f.color, marginRight: 6 }} />}{f.etiqueta}</span>
          <b>{f.formato ? f.formato(d[f.clave], d) : num(d[f.clave])}</b>
        </div>
      ))}
    </div>
  );
}

export function Estado({ cargando, error, children }) {
  if (error) return <div className="error">No se pudo cargar: {error}</div>;
  if (cargando) return <div className="cargando">Cargando…</div>;
  return children;
}

export function Selector({ etiqueta, valor, onChange, opciones }) {
  return (
    <label className="campo">
      {etiqueta}
      <select value={valor} onChange={(e) => onChange(e.target.value)}>
        {opciones.map(([v, t]) => <option key={v} value={v}>{t}</option>)}
      </select>
    </label>
  );
}
