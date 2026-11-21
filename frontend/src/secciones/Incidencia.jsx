import { useMemo, useState } from "react";
import { CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useApi } from "../api.js";
import { C1, EJE, Estado, Kpi, Selector, Tarjeta, TooltipFilas } from "../componentes/comunes.jsx";
import MapaPeru, { colorIncidencia } from "../componentes/MapaPeru.jsx";
import { nombre, num } from "../formato.js";

export default function Incidencia() {
  const [ano, setAno] = useState("2024");
  const [dep, setDep] = useState("ICA");
  const filtros = useApi("/api/filtros");
  const inc = useApi(`/api/incidencia?ano=${ano}`);
  const serie = useApi(`/api/incidencia/${encodeURIComponent(dep)}`);
  const tend = useApi("/api/tendencias");

  const porDep = useMemo(() => Object.fromEntries((inc.datos || []).map((d) => [d.departamento, d])), [inc.datos]);
  const lider = inc.datos?.[0];
  const masCasos = inc.datos ? [...inc.datos].sort((a, b) => b.casos_confirmados - a.casos_confirmados)[0] : null;
  const sel = porDep[dep];

  return (
    <>
      <h2 className="seccion-titulo">Incidencia por departamento</h2>
      <p className="seccion-sub">Casos confirmados por cada 100 000 habitantes (población estimada del INEI). Permite comparar territorios de distinto tamaño: un departamento con muchos casos no es necesariamente el de mayor riesgo.</p>

      <div className="filtros">
        <Selector etiqueta="Año" valor={ano} onChange={setAno}
          opciones={(filtros.datos?.anios || [2024]).slice().reverse().map((a) => [String(a), a])} />
        <Selector etiqueta="Departamento seleccionado" valor={dep} onChange={setDep}
          opciones={(filtros.datos?.departamentos || []).concat(["HUANCAVELICA", "TACNA"]).sort().map((d) => [d, nombre(d)])} />
      </div>

      <div className="kpis">
        <Kpi icono="objetivo" etiqueta={`Mayor incidencia ${ano}`} valor={lider ? nombre(lider.departamento) : "–"}
          detalle={lider ? `${num(lider.incidencia_por_100mil, 1)} por 100 000 hab.` : ""} />
        <Kpi icono="registros" etiqueta={`Más casos confirmados ${ano}`} valor={masCasos ? nombre(masCasos.departamento) : "–"}
          detalle={masCasos ? `${num(masCasos.casos_confirmados)} casos · ${num(masCasos.incidencia_por_100mil, 1)} por 100 000` : ""} />
        <Kpi icono="mapa" etiqueta={`${nombre(dep)} · ${ano}`} valor={sel ? num(sel.incidencia_por_100mil, 1) : "–"}
          detalle={sel ? `${num(sel.casos_confirmados)} casos · población ${num(sel.poblacion)}` : ""} />
      </div>

      <div className="grilla">
        <Tarjeta clase="c-5" titulo={`Mapa de incidencia · ${ano}`} nota="Haga clic en un departamento para ver su evolución.">
          <Estado {...inc}><MapaPeru valores={porDep} seleccionado={dep} onSeleccionar={setDep} /></Estado>
        </Tarjeta>

        <Tarjeta clase="c-7" titulo={`Ranking de incidencia · ${ano}`} nota="Clic en una fila para seleccionar el departamento.">
          <Estado {...inc}>
            <div className="tabla-cont" style={{ maxHeight: 560 }}>
              <table>
                <thead><tr><th>#</th><th>Departamento</th><th className="num">Confirmados</th><th className="num">Población</th><th className="num">Incidencia</th></tr></thead>
                <tbody>
                  {(inc.datos || []).map((d, i) => (
                    <tr key={d.departamento} className={`clic ${d.departamento === dep ? "sel" : ""}`} onClick={() => setDep(d.departamento)}>
                      <td>{i + 1}</td>
                      <td><i className="punto" style={{ background: colorIncidencia(d.incidencia_por_100mil), marginRight: 8 }} />{nombre(d.departamento)}</td>
                      <td className="num">{num(d.casos_confirmados)}</td>
                      <td className="num">{num(d.poblacion)}</td>
                      <td className="num"><b>{num(d.incidencia_por_100mil, 1)}</b></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Estado>
        </Tarjeta>

        <Tarjeta clase="c-7" titulo={`Evolución de la incidencia · ${nombre(dep)}`} nota="Casos confirmados por 100 000 habitantes, 2000–2025.">
          <Estado {...serie}>
            <ResponsiveContainer width="100%" height={260}>
              <LineChart data={serie.datos || []} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
                <CartesianGrid vertical={false} />
                <XAxis dataKey="ano" {...EJE} interval={2} />
                <YAxis {...EJE} tickFormatter={(v) => num(v)} width={52} />
                <ReferenceLine x={Number(ano)} stroke="var(--text-3)" strokeDasharray="3 3" />
                <Tooltip content={<TooltipFilas filas={[
                  { clave: "incidencia_por_100mil", etiqueta: "Incidencia", formato: (v) => num(v, 1), color: C1 },
                  { clave: "casos_confirmados", etiqueta: "Confirmados" },
                  { clave: "poblacion", etiqueta: "Población" }]} />} />
                <Line isAnimationActive={false} dataKey="incidencia_por_100mil" stroke={C1} strokeWidth={2} dot={{ r: 2 }} activeDot={{ r: 5 }} />
              </LineChart>
            </ResponsiveContainer>
          </Estado>
        </Tarjeta>

        <Tarjeta clase="c-5" titulo="Tendencia reciente 2023–2025" nota="Dirección observada de la incidencia; no es una categoría oficial de riesgo.">
          <Estado {...tend}>
            <div className="tabla-cont" style={{ maxHeight: 260 }}>
              <table>
                <thead><tr><th>Departamento</th><th className="num">2023</th><th className="num">2024</th><th className="num">2025</th><th>Tendencia</th></tr></thead>
                <tbody>
                  {(tend.datos || []).map((d) => (
                    <tr key={d.departamento} className={`clic ${d.departamento === dep ? "sel" : ""}`} onClick={() => setDep(d.departamento)}>
                      <td>{nombre(d.departamento)}</td>
                      <td className="num">{num(d.incidencia_2023, 1)}</td>
                      <td className="num">{num(d.incidencia_2024, 1)}</td>
                      <td className="num">{num(d.incidencia_2025, 1)}</td>
                      <td style={{ fontSize: 12 }}>{d.tendencia === "Aumento continuo" ? <b>▲ {d.tendencia}</b> : d.tendencia}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Estado>
        </Tarjeta>
      </div>
    </>
  );
}
