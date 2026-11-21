import { useMemo, useState } from "react";
import { Bar, BarChart, CartesianGrid, Cell, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useApi } from "../api.js";
import { C1, C2, EJE, Estado, Kpi, Leyenda, Selector, Tarjeta, TooltipFilas } from "../componentes/comunes.jsx";
import { compacto, nombre, num, pct } from "../formato.js";

const FILAS_CP = [
  { clave: "total_notificaciones", etiqueta: "Notificaciones" },
  { clave: "casos_confirmados", etiqueta: "Confirmados", color: C1 },
  { clave: "casos_probables", etiqueta: "Probables", color: C2 },
];

export default function Panorama() {
  const [ano, setAno] = useState("");
  const [dep, setDep] = useState("");
  const filtros = useApi("/api/filtros");
  const anual = useApi(`/api/evolucion/anual${dep ? `?departamento=${encodeURIComponent(dep)}` : ""}`);
  const anoSemanal = ano || "2024";
  const semanal = useApi(`/api/evolucion/semanal?ano=${anoSemanal}`);
  const ranking = useApi(`/api/departamentos${ano ? `?ano=${ano}` : ""}`);
  const demo = useApi(`/api/demografia${ano ? `?ano=${ano}` : ""}`);

  const tot = useMemo(() => {
    if (!anual.datos) return null;
    const filas = ano ? anual.datos.filter((d) => d.ano === Number(ano)) : anual.datos;
    const s = (k) => filas.reduce((a, d) => a + d[k], 0);
    const pico = [...anual.datos].sort((a, b) => b.total_notificaciones - a.total_notificaciones)[0];
    return { n: s("total_notificaciones"), c: s("casos_confirmados"), p: s("casos_probables"), pico };
  }, [anual.datos, ano]);

  const ambito = `${dep ? nombre(dep) : "Perú"}${ano ? `, ${ano}` : ", 2000–2025"}`;
  const top = (ranking.datos || []).slice(0, 12);

  return (
    <>
      <h2 className="seccion-titulo">Panorama del dengue</h2>
      <p className="seccion-sub">Notificaciones de dengue registradas por la vigilancia epidemiológica. Los casos confirmados (C) y probables (P) son categorías distintas y no se suman como un mismo indicador.</p>

      <div className="filtros">
        <Selector etiqueta="Año" valor={ano} onChange={setAno}
          opciones={[["", "Todos (2000–2025)"], ...(filtros.datos?.anios || []).slice().reverse().map((a) => [String(a), a])]} />
        <Selector etiqueta="Departamento" valor={dep} onChange={setDep}
          opciones={[["", "Todo el Perú"], ...(filtros.datos?.departamentos || []).map((d) => [d, nombre(d)])]} />
      </div>

      <div className="kpis">
        <Kpi icono="registros" etiqueta={`Notificaciones · ${ambito}`} valor={tot ? num(tot.n) : "–"} detalle="Registros de vigilancia" />
        <Kpi icono="confirmado" etiqueta="Casos confirmados" color={C1} valor={tot ? num(tot.c) : "–"} detalle={tot && tot.n ? `${pct((tot.c / tot.n) * 100)} del total` : ""} />
        <Kpi icono="probable" etiqueta="Casos probables" color={C2} valor={tot ? num(tot.p) : "–"} detalle={tot && tot.n ? `${pct((tot.p / tot.n) * 100)} del total` : ""} />
        <Kpi icono="calendario" etiqueta={`Año con más notificaciones${dep ? ` (${nombre(dep)})` : ""}`} valor={tot?.pico ? tot.pico.ano : "–"}
          detalle={tot?.pico ? `${num(tot.pico.total_notificaciones)} notificaciones` : ""} />
      </div>

      <div className="grilla">
        <Tarjeta clase="c-7" titulo={`Evolución anual · ${dep ? nombre(dep) : "Perú"}`} nota="Notificaciones por año según tipo de diagnóstico. Pase el cursor sobre una barra para ver el detalle.">
          <Leyenda items={[["Confirmados", C1], ["Probables", C2]]} />
          <Estado {...anual}>
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={anual.datos || []} margin={{ top: 4, right: 8, left: 0, bottom: 0 }} barCategoryGap={2}>
                <CartesianGrid vertical={false} />
                <XAxis dataKey="ano" {...EJE} interval={2} />
                <YAxis {...EJE} tickFormatter={compacto} width={52} />
                <Tooltip cursor={{ fill: "var(--surface-2)" }} content={<TooltipFilas filas={FILAS_CP} />} />
                <Bar isAnimationActive={false} dataKey="casos_confirmados" stackId="a" fill={C1} stroke="var(--surface)" strokeWidth={1}>
                  {(anual.datos || []).map((d) => <Cell key={d.ano} fillOpacity={!ano || d.ano === Number(ano) ? 1 : 0.35} />)}
                </Bar>
                <Bar isAnimationActive={false} dataKey="casos_probables" stackId="a" fill={C2} stroke="var(--surface)" strokeWidth={1} radius={[3, 3, 0, 0]}>
                  {(anual.datos || []).map((d) => <Cell key={d.ano} fillOpacity={!ano || d.ano === Number(ano) ? 1 : 0.35} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Estado>
        </Tarjeta>

        <Tarjeta clase="c-5" titulo={`Semanas epidemiológicas · ${anoSemanal}`} nota={`Nivel nacional${ano ? "" : " (seleccione un año para cambiar; por defecto 2024, el año con más notificaciones)"}.`}>
          <Leyenda items={[["Confirmados", C1], ["Probables", C2]]} />
          <Estado {...semanal}>
            <ResponsiveContainer width="100%" height={280}>
              <LineChart data={semanal.datos || []} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
                <CartesianGrid vertical={false} />
                <XAxis dataKey="semana" {...EJE} interval={6} />
                <YAxis {...EJE} tickFormatter={compacto} width={52} />
                <Tooltip content={<TooltipFilas titulo={(d) => `Semana ${d.semana} de ${anoSemanal}`} filas={FILAS_CP} />} />
                <Line isAnimationActive={false} dataKey="casos_confirmados" stroke={C1} strokeWidth={2} dot={false} activeDot={{ r: 4 }} />
                <Line isAnimationActive={false} dataKey="casos_probables" stroke={C2} strokeWidth={2} dot={false} activeDot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </Estado>
        </Tarjeta>

        <Tarjeta clase="c-7" titulo={`Departamentos con más notificaciones · ${ano || "2000–2025"}`} nota="Cantidades absolutas: no reflejan el riesgo por habitante (ver la sección Incidencia).">
          <Estado {...ranking}>
            <ResponsiveContainer width="100%" height={Math.max(220, top.length * 26)}>
              <BarChart data={top} layout="vertical" margin={{ top: 0, right: 16, left: 8, bottom: 0 }} barCategoryGap={3}>
                <CartesianGrid horizontal={false} />
                <XAxis type="number" {...EJE} tickFormatter={compacto} />
                <YAxis type="category" dataKey="departamento" {...EJE} width={104} tickFormatter={nombre} />
                <Tooltip cursor={{ fill: "var(--surface-2)" }} content={<TooltipFilas titulo={(d) => nombre(d.departamento)} filas={FILAS_CP} />} />
                <Bar isAnimationActive={false} dataKey="total_notificaciones" fill={C1} radius={[0, 4, 4, 0]}>
                  {top.map((d) => <Cell key={d.departamento} fillOpacity={!dep || d.departamento === dep ? 1 : 0.35} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Estado>
        </Tarjeta>

        <Tarjeta clase="c-5" titulo={`Perfil demográfico · ${ano || "2000–2025"}`} nota="Nivel nacional. Edad en años cumplidos; se excluyen 12 registros con edad mayor a 120 años.">
          <Estado {...demo}>
            {demo.datos && <Demografia d={demo.datos} />}
          </Estado>
        </Tarjeta>
      </div>
    </>
  );
}

function Demografia({ d }) {
  const total = d.sexo.reduce((a, x) => a + x.total_notificaciones, 0);
  const f = d.sexo.find((x) => x.sexo === "F")?.total_notificaciones || 0;
  const m = d.sexo.find((x) => x.sexo === "M")?.total_notificaciones || 0;
  return (
    <>
      <div style={{ display: "flex", gap: 16, marginBottom: 12, fontSize: 13 }}>
        <div><b style={{ fontSize: 22, fontFamily: "var(--font-display)", fontWeight: 800 }}>{pct((f / total) * 100)}</b><div className="kpi-det">Mujeres · {num(f)}</div></div>
        <div><b style={{ fontSize: 22, fontFamily: "var(--font-display)", fontWeight: 800 }}>{pct((m / total) * 100)}</b><div className="kpi-det">Hombres · {num(m)}</div></div>
      </div>
      <ResponsiveContainer width="100%" height={200}>
        <BarChart data={d.edad} margin={{ top: 4, right: 8, left: 0, bottom: 0 }} barCategoryGap={4}>
          <CartesianGrid vertical={false} />
          <XAxis dataKey="grupo" {...EJE} />
          <YAxis {...EJE} tickFormatter={compacto} width={60} />
          <Tooltip cursor={{ fill: "var(--surface-2)" }} content={<TooltipFilas titulo={(x) => `${x.grupo} años`}
            filas={[{ clave: "total_notificaciones", etiqueta: "Notificaciones" }]} />} />
          <Bar isAnimationActive={false} dataKey="total_notificaciones" fill={C1} radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </>
  );
}
