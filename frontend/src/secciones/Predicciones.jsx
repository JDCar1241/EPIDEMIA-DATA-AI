import { useEffect, useMemo, useState } from "react";
import { Bar, BarChart, CartesianGrid, Cell, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiPost, useApi } from "../api.js";
import { C1, C2, EJE, Estado, Kpi, Leyenda, Selector, Tarjeta, TooltipFilas } from "../componentes/comunes.jsx";
import { compacto, nombre, num, pct } from "../formato.js";

const REAL = "var(--text-2)";

export default function Predicciones() {
  const [dep, setDep] = useState("");
  const resumen = useApi("/api/ml/resumen");
  const p25 = useApi(`/api/ml/predicciones-2025${dep ? `?departamento=${encodeURIComponent(dep)}` : ""}`);
  const p26 = useApi("/api/ml/predicciones-2026");
  const todos25 = useApi("/api/ml/predicciones-2025");

  const met = resumen.datos?.metricas || [];
  const lgb = met.find((m) => m.modelo === "LightGBM");
  const base = met.find((m) => m.modelo !== "LightGBM");
  const deps = useMemo(() => [...new Set((todos25.datos?.distritos || []).map((d) => d.departamento))].sort(), [todos25.datos]);

  return (
    <>
      <h2 className="seccion-titulo">Predicción de casos con Machine Learning</h2>
      <p className="seccion-sub">Modelo LightGBM que estima los casos confirmados de un distrito en la semana siguiente a partir de las 4 semanas previas, la estacionalidad y la ubicación. Entrenado con 2000–2024 y evaluado con 2025, un año que no se usó para entrenar.</p>

      <div className="kpis">
        <Kpi icono="cerebro" etiqueta="MAE LightGBM (prueba 2025)" color={C1} valor={lgb ? num(lgb.MAE, 2) : "–"} detalle="casos de error medio por distrito-semana" />
        <Kpi icono="calendario" etiqueta="MAE modelo base (persistencia)" color={C2} valor={base ? num(base.MAE, 2) : "–"} detalle="«la próxima semana = esta semana»" />
        <Kpi icono="rayo" etiqueta="Reducción del error" valor={lgb && base ? pct((1 - lgb.MAE / base.MAE) * 100) : "–"} detalle={lgb && base ? `RMSE ${num(lgb.RMSE, 2)} vs ${num(base.RMSE, 2)}` : ""} />
        <Kpi icono="objetivo" etiqueta="R² LightGBM" valor={lgb ? num(lgb.R2, 3) : "–"} detalle="variabilidad explicada en 2025" />
      </div>

      <div className="grilla">
        <Tarjeta clase="c-8" titulo={`Casos reales vs. predichos por semana · 2025 · ${dep ? nombre(dep) : "todos los distritos evaluados"}`}
          nota="Suma de los distritos con 4 semanas previas consecutivas (2 539 observaciones distrito-semana).">
          <div className="filtros" style={{ marginBottom: 8 }}>
            <Selector etiqueta="Departamento" valor={dep} onChange={setDep} opciones={[["", "Todos"], ...deps.map((d) => [d, nombre(d)])]} />
          </div>
          <Leyenda items={[["Casos reales", REAL], ["LightGBM", C1], ["Modelo base", C2]]} />
          <Estado {...p25}>
            <ResponsiveContainer width="100%" height={270}>
              <LineChart data={p25.datos?.semanal || []} margin={{ top: 4, right: 12, left: 0, bottom: 0 }}>
                <CartesianGrid vertical={false} />
                <XAxis dataKey="semana" {...EJE} interval={4} />
                <YAxis {...EJE} tickFormatter={compacto} width={48} />
                <Tooltip content={<TooltipFilas titulo={(d) => `Semana ${d.semana} de 2025`} filas={[
                  { clave: "casos_reales", etiqueta: "Reales", color: REAL },
                  { clave: "casos_predichos_lightgbm", etiqueta: "LightGBM", color: C1, formato: (v) => num(v, 1) },
                  { clave: "casos_predichos_baseline", etiqueta: "Modelo base", color: C2, formato: (v) => num(v, 1) }]} />} />
                <Line isAnimationActive={false} dataKey="casos_reales" stroke={REAL} strokeWidth={2} dot={false} activeDot={{ r: 4 }} />
                <Line isAnimationActive={false} dataKey="casos_predichos_lightgbm" stroke={C1} strokeWidth={2} dot={false} activeDot={{ r: 4 }} />
                <Line isAnimationActive={false} dataKey="casos_predichos_baseline" stroke={C2} strokeWidth={2} strokeDasharray="5 4" dot={false} activeDot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </Estado>
        </Tarjeta>

        <Tarjeta clase="c-4" titulo="Importancia de las variables" nota="Porcentaje de la ganancia total del modelo. No implica causalidad.">
          <Estado {...resumen}>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={(resumen.datos?.importancia || []).slice(0, 10)} layout="vertical" margin={{ top: 0, right: 16, left: 8, bottom: 0 }} barCategoryGap={3}>
                <CartesianGrid horizontal={false} />
                <XAxis type="number" {...EJE} tickFormatter={(v) => `${v}%`} />
                <YAxis type="category" dataKey="variable" {...EJE} width={100} />
                <Tooltip cursor={{ fill: "var(--surface-2)" }} content={<TooltipFilas titulo={(d) => d.variable}
                  filas={[{ clave: "ganancia_pct", etiqueta: "Ganancia", formato: (v) => pct(v) }]} />} />
                <Bar isAnimationActive={false} dataKey="ganancia_pct" fill={C1} radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Estado>
        </Tarjeta>

        <Simulador />

        <Tarjeta clase="c-5" titulo="Predicción 2026 · semana 1" nota="Modelo de producción (2000–2025). Solo los 29 distritos con las semanas 50–53 de 2025 consecutivas; no es una cifra nacional ni oficial.">
          <Estado {...p26}>
            <div className="tabla-cont" style={{ maxHeight: 330 }}>
              <table>
                <thead><tr><th>Distrito</th><th>Departamento</th><th className="num">Casos estimados</th></tr></thead>
                <tbody>
                  {(p26.datos || []).map((d) => (
                    <tr key={d.ubigeo}><td>{nombre(d.distrito)}</td><td>{nombre(d.departamento)}</td><td className="num"><b>{num(d.casos_predichos, 1)}</b></td></tr>
                  ))}
                </tbody>
              </table>
            </div>
            {p26.datos && <p className="nota" style={{ marginTop: 8 }}>Total estimado: <b>{num(p26.datos.reduce((a, d) => a + d.casos_predichos_redondeados, 0))}</b> casos en {p26.datos.length} distritos.</p>}
          </Estado>
        </Tarjeta>
      </div>
    </>
  );
}

function Simulador() {
  const distritos = useApi("/api/ml/distritos");
  const [busca, setBusca] = useState("moyobamba");
  const [ubigeo, setUbigeo] = useState("220101");
  const det = useApi(ubigeo ? `/api/ml/distritos/${ubigeo}` : null);
  const [form, setForm] = useState(null);
  const [res, setRes] = useState(null);
  const [error, setError] = useState(null);

  const lista = useMemo(() => {
    const q = busca.trim().toLowerCase();
    return (distritos.datos || []).filter((d) => !q || `${d.distrito} ${d.provincia} ${d.departamento} ${d.ubigeo}`.toLowerCase().includes(q)).slice(0, 60);
  }, [distritos.datos, busca]);

  // Al buscar, si el distrito actual ya no coincide, se selecciona la primera coincidencia.
  useEffect(() => {
    if (lista.length && !lista.some((d) => d.ubigeo === ubigeo)) setUbigeo(lista[0].ubigeo);
  }, [lista, ubigeo]);

  useEffect(() => {
    const p = det.datos?.prediccion;
    if (!p) return;
    setForm({ ano: p.ano, semana: p.semana, lags: [p.variables.lag_1, p.variables.lag_2, p.variables.lag_3, p.variables.lag_4] });
    setRes(p);
    setError(null);
  }, [det.datos]);

  async function predecir() {
    try {
      setError(null);
      setRes(await apiPost("/api/ml/predecir", { ubigeo, ano: Number(form.ano), semana: Number(form.semana), lags: form.lags.map(Number) }));
    } catch (e) { setError(e.message); }
  }

  const hist = (det.datos?.historial || []).map((h) => ({ etq: `${h.ano}-S${String(h.semana).padStart(2, "0")}`, casos: h.casos_confirmados, tipo: "real" }));
  const grafico = res ? [...hist, { etq: `${res.ano}-S${String(res.semana).padStart(2, "0")}`, casos: res.casos_predichos, tipo: "pred" }] : hist;

  return (
    <Tarjeta clase="c-7" titulo="Simulador: casos de la próxima semana" nota="Elija un distrito: la API toma sus 4 últimas semanas registradas y el modelo LightGBM de producción estima la semana siguiente. Puede editar los valores para simular otros escenarios.">
      <div className="filtros" style={{ marginBottom: 8 }}>
        <label className="campo">Buscar distrito
          <input value={busca} onChange={(e) => setBusca(e.target.value)} placeholder="Nombre o UBIGEO" style={{ minWidth: 170 }} />
        </label>
        <label className="campo">Distrito ({num(lista.length)}{lista.length === 60 ? "+" : ""})
          <select value={ubigeo} onChange={(e) => setUbigeo(e.target.value)} style={{ minWidth: 240 }}>
            {!lista.some((d) => d.ubigeo === ubigeo) && <option value={ubigeo}>{ubigeo}</option>}
            {lista.map((d) => <option key={d.ubigeo} value={d.ubigeo}>{nombre(d.distrito)} · {nombre(d.departamento)}</option>)}
          </select>
        </label>
      </div>
      <Estado cargando={det.cargando || !form} error={det.error}>
        {form && (
          <>
            <div className="filtros" style={{ marginBottom: 8 }}>
              <label className="campo">Año<input type="number" value={form.ano} onChange={(e) => setForm({ ...form, ano: e.target.value })} /></label>
              <label className="campo">Semana<input type="number" min="1" max="53" value={form.semana} onChange={(e) => setForm({ ...form, semana: e.target.value })} /></label>
              {["1 sem. antes", "2 sem. antes", "3 sem. antes", "4 sem. antes"].map((t, i) => (
                <label className="campo" key={t}>{t}
                  <input type="number" min="0" value={form.lags[i]} onChange={(e) => { const l = [...form.lags]; l[i] = e.target.value; setForm({ ...form, lags: l }); }} />
                </label>
              ))}
              <button className="boton" onClick={predecir}>Predecir</button>
            </div>
            {error && <div className="error">{error}</div>}
            {res && (
              <p style={{ margin: "4px 0 8px" }}>
                Casos confirmados estimados para <b>{nombre(res.distrito)}</b> ({nombre(res.departamento)}) en {res.ano}, semana {res.semana}:{" "}
                <b style={{ fontSize: 18, color: "var(--series-2)" }}>{num(res.casos_predichos, 1)}</b>
                {res.historial_consecutivo === false && <span className="nota"> · Aviso: las últimas 4 semanas registradas no son consecutivas.</span>}
              </p>
            )}
            <Leyenda items={[["Casos confirmados registrados", C1], ["Predicción del modelo", C2]]} />
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={grafico} margin={{ top: 4, right: 8, left: 0, bottom: 0 }} barCategoryGap={3}>
                <CartesianGrid vertical={false} />
                <XAxis dataKey="etq" {...EJE} interval={2} />
                <YAxis {...EJE} width={40} />
                <Tooltip cursor={{ fill: "var(--surface-2)" }} content={<TooltipFilas titulo={(d) => d.etq}
                  filas={[{ clave: "casos", etiqueta: "Casos", formato: (v, d) => `${num(v, d.tipo === "pred" ? 1 : 0)}${d.tipo === "pred" ? " (predicción)" : ""}` }]} />} />
                <Bar isAnimationActive={false} dataKey="casos" radius={[4, 4, 0, 0]}>
                  {grafico.map((d) => <Cell key={d.etq} fill={d.tipo === "pred" ? C2 : C1} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </>
        )}
      </Estado>
    </Tarjeta>
  );
}
