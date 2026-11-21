import { num } from "../formato.js";

// Diagrama de Gantt: cada fila es un worker; cada bloque, una tarea (inicio_s, duración).
export default function Gantt({ tareas, etiquetaTarea = (t) => t.tarea ?? t.particion }) {
  const conInicio = tareas.filter((t) => t.inicio_s != null);
  if (!conInicio.length) return <div className="aviso">Esta modalidad no registra el instante de inicio de cada tarea.</div>;
  const dur = (t) => t.segundos_ida_vuelta ?? t.segundos ?? 0;
  const fin = Math.max(...conInicio.map((t) => t.inicio_s + dur(t)));
  const workers = [...new Set(conInicio.map((t) => t.worker))].sort();
  return (
    <div role="img" aria-label="Diagrama de Gantt de las tareas por worker">
      {workers.map((w) => {
        const propias = conInicio.filter((t) => t.worker === w);
        const pid = propias[0]?.pid_worker;
        return (
          <div className="gantt-fila" key={w}>
            <div title={w}><b>{w}</b><div className="kpi-det">{propias.length} tareas{pid ? ` · PID ${pid}` : ""}</div></div>
            <div className="gantt-pista">
              {propias.map((t, i) => (
                <div key={i} className="gantt-bloque"
                  style={{ left: `${(t.inicio_s / fin) * 100}%`, width: `${Math.max((dur(t) / fin) * 100, 0.6)}%` }}
                  title={`Tarea ${etiquetaTarea(t)}${t.fase ? ` (${t.fase})` : ""}: inicio ${num(t.inicio_s, 3)} s, duración ${num(dur(t), 3)} s`}>
                  {(dur(t) / fin) > 0.05 ? etiquetaTarea(t) : ""}
                </div>
              ))}
            </div>
          </div>
        );
      })}
      <div className="gantt-eje"><div /><div><span>0 s</span><span>{num(fin / 2, 2)} s</span><span>{num(fin, 2)} s</span></div></div>
    </div>
  );
}
