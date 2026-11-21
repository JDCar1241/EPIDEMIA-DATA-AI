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

export function Kpi({ etiqueta, valor, detalle, color }) {
  return (
    <div className="kpi">
      <div className="kpi-etq">{color && <i className="punto" style={{ background: color }} />}{etiqueta}</div>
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
