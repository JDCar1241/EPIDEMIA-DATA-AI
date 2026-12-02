import { useEffect, useRef, useState } from "react";
import { Bar, BarChart, CartesianGrid, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiGet, apiPost, useApi } from "../api.js";
import { C1, C2, EJE, Estado, Leyenda, Selector, Tarjeta, TooltipFilas } from "../componentes/comunes.jsx";
import Gantt from "../componentes/Gantt.jsx";
import { nombre, num, seg } from "../formato.js";

const etqModo = (m, w) => (m === "secuencial" ? "Secuencial" : `${m === "paralelo" ? "Paralelo" : "Distribuido"} · ${w}`);

export default function Distribuido() {
  const bm = useApi("/api/distribuido/benchmarks");
  const mr = (bm.datos?.mapreduce || []).map((d) => ({
    modo: etqModo(d.tipo_procesamiento, d.numero_trabajadores), proceso: d.t_proceso_mediana_s, init: d.t_init_s,
    total: d.t_total_s, speedup: d.speedup_proceso, eficiencia: d.eficiencia_proceso, memoria: d.memoria_pico_mb }));
  const ml = (bm.datos?.ml || []).filter((d) => d.busqueda === "ampliada").map((d) => ({
    modo: etqModo(d.modo, d.workers), proceso: d.t_proceso, init: d.t_init, total: d.t_total,
    speedup: d.speedup_busqueda, speedupTotal: d.speedup_total, eficiencia: d.eficiencia_busqueda }));
  const part = bm.datos?.particionamiento || [];

  const filasT = [
    { clave: "proceso", etiqueta: "Cómputo", color: C1, formato: seg },
    { clave: "init", etiqueta: "Inicialización", color: C2, formato: seg },
    { clave: "total", etiqueta: "Total", formato: seg },
    { clave: "speedup", etiqueta: "Speedup cómputo", formato: (v) => `×${num(v, 2)}` },
  ];

  return (
    <>
      <h2 className="seccion-titulo">Cómputo secuencial, paralelo y distribuido</h2>
      <p className="seccion-sub">La misma operación MapReduce (y el mismo entrenamiento LightGBM) se ejecuta en un solo proceso, con multiprocessing y con una arquitectura Master–Workers que se comunica por sockets TCP. El coordinador reparte tareas con una cola dinámica y las reasigna si un worker falla.</p>
      <div className="aviso" style={{ marginBottom: 16 }}>Los workers son procesos independientes que solo se comunican por red (TCP), pero en esta demostración se ejecutan en una misma computadora; no constituyen un clúster de varias máquinas.</div>

      <Ejecutor />

      <div className="grilla" style={{ marginTop: 16 }}>
        <Tarjeta clase="c-6" titulo="MapReduce · tiempo por modalidad" nota="1 065 274 registros, 16 particiones, mediana de 5 repeticiones. La inicialización incluye lanzar los procesos y cargar los datos en cada worker.">
          <Leyenda items={[["Cómputo (Map + Reduce)", C1], ["Inicialización", C2]]} />
          <Estado {...bm}>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={mr} layout="vertical" margin={{ top: 0, right: 16, left: 8, bottom: 0 }} barCategoryGap={6}>
                <CartesianGrid horizontal={false} />
                <XAxis type="number" {...EJE} tickFormatter={(v) => `${v} s`} />
                <YAxis type="category" dataKey="modo" {...EJE} width={98} />
                <Tooltip cursor={{ fill: "var(--surface-2)" }} content={<TooltipFilas titulo={(d) => d.modo} filas={filasT} />} />
                <Bar isAnimationActive={false} dataKey="proceso" stackId="t" fill={C1} stroke="var(--surface)" strokeWidth={2} />
                <Bar isAnimationActive={false} dataKey="init" stackId="t" fill={C2} stroke="var(--surface)" strokeWidth={2} radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Estado>
        </Tarjeta>

        <Tarjeta clase="c-6" titulo="ML distribuido · búsqueda de 25 configuraciones LightGBM" nota="Mediana de 3 repeticiones. Con suficiente trabajo, la distribución compensa el costo de inicialización.">
          <Leyenda items={[["Cómputo (búsqueda + modelo final + predicción)", C1], ["Inicialización", C2]]} />
          <Estado {...bm}>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={ml} layout="vertical" margin={{ top: 0, right: 16, left: 8, bottom: 0 }} barCategoryGap={10}>
                <CartesianGrid horizontal={false} />
                <XAxis type="number" {...EJE} tickFormatter={(v) => `${v} s`} />
                <YAxis type="category" dataKey="modo" {...EJE} width={98} />
                <Tooltip cursor={{ fill: "var(--surface-2)" }} content={<TooltipFilas titulo={(d) => d.modo} filas={[...filasT.slice(0, 3),
                  { clave: "speedup", etiqueta: "Speedup búsqueda", formato: (v) => `×${num(v, 2)}` },
                  { clave: "speedupTotal", etiqueta: "Speedup total", formato: (v) => `×${num(v, 2)}` }]} />} />
                <Bar isAnimationActive={false} dataKey="proceso" stackId="t" fill={C1} stroke="var(--surface)" strokeWidth={2} />
                <Bar isAnimationActive={false} dataKey="init" stackId="t" fill={C2} stroke="var(--surface)" strokeWidth={2} radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Estado>
        </Tarjeta>

        <Tarjeta clase="c-7" titulo="Rendimiento del MapReduce" nota="Speedup = T secuencial / T modo; eficiencia = speedup / trabajadores. Memoria: proceso principal + procesos hijos locales.">
          <Estado {...bm}>
            <div className="tabla-cont">
              <table>
                <thead><tr><th>Modalidad</th><th className="num">Cómputo</th><th className="num">Inicio</th><th className="num">Total</th><th className="num">Speedup</th><th className="num">Eficiencia</th><th className="num">Memoria</th></tr></thead>
                <tbody>{mr.map((d) => (
                  <tr key={d.modo}><td>{d.modo}</td><td className="num">{seg(d.proceso)}</td><td className="num">{seg(d.init)}</td><td className="num">{seg(d.total)}</td>
                    <td className="num"><b>×{num(d.speedup, 2)}</b></td><td className="num">{num(d.eficiencia, 2)}</td><td className="num">{num(d.memoria)} MB</td></tr>))}
                </tbody>
              </table>
            </div>
          </Estado>
        </Tarjeta>

        <Tarjeta clase="c-5" titulo="Estrategias de particionamiento" nota="Coeficiente de variación del tamaño de las particiones (0 = carga perfectamente equilibrada).">
          <Estado {...bm}>
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={part} layout="vertical" margin={{ top: 0, right: 16, left: 8, bottom: 0 }} barCategoryGap={5}>
                <CartesianGrid horizontal={false} />
                <XAxis type="number" {...EJE} domain={[0, 3]} />
                <YAxis type="category" dataKey="estrategia" {...EJE} width={138} />
                <Tooltip cursor={{ fill: "var(--surface-2)" }} content={<TooltipFilas titulo={(d) => d.estrategia} filas={[
                  { clave: "particiones", etiqueta: "Particiones" }, { clave: "min_registros", etiqueta: "Mínimo" },
                  { clave: "max_registros", etiqueta: "Máximo" }, { clave: "coef_variacion", etiqueta: "Coef. variación", formato: (v) => num(v, 3) }]} />} />
                <Bar isAnimationActive={false} dataKey="coef_variacion" fill={C1} radius={[0, 4, 4, 0]}>
                  <LabelList dataKey="coef_variacion" position="right" formatter={(v) => num(v, 2)} style={{ fill: "var(--text-2)", fontSize: 11 }} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
            <p className="nota">Se eligieron 16 bloques contiguos equilibrados con planificación dinámica.</p>
          </Estado>
        </Tarjeta>
      </div>
    </>
  );
}

function Ejecutor() {
  const conf = useApi("/api/config").datos;
  const [cfg, setCfg] = useState({ tipo: "mapreduce", modo: "distribuido", workers: "4", busqueda: "notebook" });
  const [trabajo, setTrabajo] = useState(null);
  const [error, setError] = useState(null);
  const [historial, setHistorial] = useState([]);
  const sondeo = useRef(null);

  useEffect(() => () => clearInterval(sondeo.current), []);
  // Servidor con memoria limitada: solo modo secuencial y como máximo max_workers.
  useEffect(() => {
    if (!conf) return;
    setCfg((c) => ({
      ...c,
      ...(!conf.distribuido_disponible ? { modo: "secuencial" } : {}),
      ...(!conf.mapreduce_disponible ? { tipo: "ml", modo: conf.distribuido_disponible && c.modo !== "paralelo" ? c.modo : "secuencial" } : {}),
      workers: String(Math.min(Number(c.workers), Math.max(2, conf.max_workers))),
    }));
  }, [conf]);
  const soloSecuencial = conf && !conf.distribuido_disponible;
  const opcWorkers = [2, 3, 4, 6, 8].filter((w) => !conf || w <= conf.max_workers).map((w) => [String(w), String(w)]);
  const ocupado = trabajo && ["pendiente", "ejecutando"].includes(trabajo.estado);
  const set = (k) => (v) => setCfg((c) => ({ ...c, [k]: v, ...(k === "tipo" && v === "ml" && c.modo === "paralelo" ? { modo: "distribuido" } : {}) }));

  async function ejecutar() {
    setError(null);
    try {
      const t = await apiPost("/api/distribuido/ejecuciones", { ...cfg, workers: Number(cfg.workers) });
      setTrabajo(t);
      clearInterval(sondeo.current);
      sondeo.current = setInterval(async () => {
        try {
          const e = await apiGet(`/api/distribuido/ejecuciones/${t.id}`);
          setTrabajo(e);
          if (e.estado === "completado" || e.estado === "error") {
            clearInterval(sondeo.current);
            if (e.estado === "completado") setHistorial((h) => [e, ...h].slice(0, 8));
          }
        } catch (err) { clearInterval(sondeo.current); setError(err.message); }
      }, 600);
    } catch (e) { setError(e.message); }
  }

  const r = trabajo?.estado === "completado" ? trabajo.resultado : null;
  return (
    <div className="grilla">
      <Tarjeta clase="c-12" titulo="Ejecutar en vivo" nota="Lanza los workers TCP, reparte las tareas y valida el resultado contra la referencia. El MapReduce requiere el CSV completo del dataset en data/processed.">
        <div className="filtros">
          <Selector etiqueta="Tarea" valor={cfg.tipo} onChange={set("tipo")}
            opciones={[...(!conf || conf.mapreduce_disponible ? [["mapreduce", "MapReduce (1 065 274 registros)"]] : []), ["ml", "ML distribuido (LightGBM)"]]} />
          <Selector etiqueta="Modalidad" valor={cfg.modo} onChange={set("modo")}
            opciones={soloSecuencial ? [["secuencial", "Secuencial"]]
              : cfg.tipo === "mapreduce" ? [["secuencial", "Secuencial"], ["paralelo", "Paralelo (multiprocessing)"], ["distribuido", "Distribuido (workers TCP)"]] : [["secuencial", "Secuencial"], ["distribuido", "Distribuido (workers TCP)"]]} />
          {cfg.modo !== "secuencial" && <Selector etiqueta="Workers" valor={cfg.workers} onChange={set("workers")} opciones={opcWorkers} />}
          {cfg.tipo === "ml" && <Selector etiqueta="Búsqueda" valor={cfg.busqueda} onChange={set("busqueda")} opciones={[["notebook", "5 configuraciones (notebook 06)"], ["ampliada", "25 configuraciones (~15–35 s)"]]} />}
          <button className="boton" onClick={ejecutar} disabled={ocupado}>{ocupado ? `Ejecutando… ${num(trabajo.transcurrido || 0, 1)} s` : "Ejecutar"}</button>
        </div>
        {soloSecuencial && (
          <div className="aviso" style={{ marginBottom: 12 }}>Este servidor en línea tiene memoria y CPU limitadas, por lo que solo permite ejecuciones secuenciales.
            La ejecución paralela y distribuida con varios workers se demuestra en la instalación local; sus resultados medidos se muestran abajo.</div>
        )}
        {error && <div className="error">{error}</div>}
        {trabajo?.estado === "error" && <div className="error">La ejecución falló: {trabajo.error}</div>}
        {r && <Resultado r={r} />}
        {historial.length > 1 && (
          <div style={{ marginTop: 16 }}>
            <h3>Ejecuciones de esta sesión</h3>
            <table>
              <thead><tr><th>Tarea</th><th>Modalidad</th><th className="num">Inicialización</th><th className="num">Cómputo</th><th className="num">Total</th><th>Validación</th></tr></thead>
              <tbody>{historial.map((e) => (
                <tr key={e.id}><td>{e.resultado.tipo === "ml" ? `ML (${e.resultado.configuraciones} config.)` : "MapReduce"}</td><td>{etqModo(e.resultado.modo, e.resultado.workers)}</td>
                  <td className="num">{seg(e.resultado.tiempos.t_init)}</td><td className="num">{seg(e.resultado.tiempos.t_proceso)}</td>
                  <td className="num">{seg(e.resultado.tiempos.t_total)}</td><td>{validacion(e.resultado)}</td></tr>))}
              </tbody>
            </table>
          </div>
        )}
      </Tarjeta>
    </div>
  );
}

function validacion(r) {
  const ok = r.tipo === "mapreduce" ? r.validacion_ok && r.diferencias_referencia === 0 : r.validacion_notebook === "OK";
  const txt = r.tipo === "mapreduce" ? (ok ? "OK · 0 diferencias" : "Revisar") : (ok ? "Reproduce notebook 06" : String(r.validacion_notebook));
  return <span className={`insignia ${ok || r.validacion_notebook === "no aplica" ? "ok" : "mal"}`}>{ok ? "✓" : "•"} {txt}</span>;
}

function Resultado({ r }) {
  const t = r.tiempos;
  const fases = r.tipo === "ml"
    ? [["Inicialización", t.t_init], ["Búsqueda", t.t_busqueda], ["Modelo final", t.t_final], ["Difusión del modelo", t.t_difusion], ["Predicción", t.t_prediccion], ["Total", t.t_total]]
    : [["Lectura CSV", t.t_lectura], ["Inicialización", t.t_init], ["Map", t.t_map], ["Reduce", t.t_reduce], ["Total", t.t_total]];
  const tareasGantt = r.tipo === "ml" ? r.tareas.filter((x) => x.fase === "busqueda") : r.tareas;
  return (
    <div className="grilla" style={{ marginTop: 12 }}>
      <div className="c-5">
        <div style={{ marginBottom: 8 }}>{validacion(r)}</div>
        <table>
          <tbody>
            {fases.map(([k, v]) => <tr key={k}><td>{k}</td><td className="num"><b>{seg(v)}</b></td></tr>)}
            {r.tipo === "mapreduce" ? (
              <>
                <tr><td>Notificaciones / confirmados / probables</td><td className="num">{num(r.totales.total_notificaciones)} / {num(r.totales.casos_confirmados)} / {num(r.totales.casos_probables)}</td></tr>
                <tr><td>Departamento con más notificaciones</td><td className="num">{nombre(r.top_departamentos[0]?.departamento)} ({num(r.top_departamentos[0]?.total_notificaciones)})</td></tr>
              </>
            ) : (
              <>
                <tr><td>Mejor configuración ({r.configuraciones} evaluadas)</td><td className="num">{r.mejor.num_leaves} hojas · lr {r.mejor.learning_rate} · {r.mejor.mejor_iteracion} árboles</td></tr>
                <tr><td>MAE prueba 2025</td><td className="num"><b>{num(r.metricas_prueba_2025.MAE, 4)}</b></td></tr>
                {r.bytes_modelo && <tr><td>Modelo difundido a los workers</td><td className="num">{num(r.bytes_modelo / 1024 / 1024, 2)} MB</td></tr>}
              </>
            )}
            {r.fallos_tolerados?.length > 0 && <tr><td colSpan={2} className="error">Fallos tolerados (tareas reasignadas): {r.fallos_tolerados.join("; ")}</td></tr>}
          </tbody>
        </table>
      </div>
      <div className="c-7">
        <h3 style={{ marginTop: 0 }}>{r.tipo === "ml" ? "Configuraciones entrenadas por cada worker" : "Particiones procesadas por cada worker"}</h3>
        <p className="nota">Cada bloque es una tarea; su ancho es la duración. Pase el cursor para ver el detalle.</p>
        <Gantt tareas={tareasGantt} />
        {r.info_workers?.length > 0 && (
          <p className="nota" style={{ marginTop: 8 }}>Workers: {r.info_workers.map((w) => `${w.worker} (${w.hostname}, PID ${w.pid})`).join(" · ")}</p>
        )}
      </div>
    </div>
  );
}
